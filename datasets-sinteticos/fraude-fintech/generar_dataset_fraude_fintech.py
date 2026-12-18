"""
Genera un dataset sintetico de transacciones de una fintech de pagos
(Caso Harvard C), con clases fuertemente desbalanceadas (el fraude es un
evento raro, ~0.6% de las transacciones -- consistente con benchmarks
publicos como el dataset de fraude de tarjetas de credito de Kaggle/ULB,
donde el fraude es ~0.17%) y un volumen de transacciones por hora que
simula la necesidad de deteccion en tiempo (casi) real.

Todos los datos son 100% sinteticos. Reproducible: semilla fija = 42.

--------------------------------------------------------------------------
Ademas de generar el dataset limpio, este script construye una version
"legacy" de las dos tablas fuente e intenta insertarlas en raw_fintech.*
(bodega de infra-curso-mlops/infra/docker). La columna es_cuenta_riesgo viaja hasta
staging_fintech (para auditoria del steward) pero NUNCA llega a
curated_fintech -- es la variable "oraculo" que se uso para generar el
fraude sintetico (ver infra-curso-mlops/infra/etl-raw-a-curated/fintech.sql).
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
rng = np.random.default_rng(SEED)
fake = Faker("es_MX")
Faker.seed(SEED)

N_DIAS = 14
TRANSACCIONES_POR_HORA_BASE = 550  # simula un volumen "tiempo real" (~13k/dia)
N_USUARIOS = 6000
TASA_FRAUDE_OBJETIVO = 0.006  # 0.6%: evento raro

FECHA_INICIO = pd.Timestamp("2024-03-01")

CANALES = ["app_movil", "web", "pos_fisico", "api_terceros"]
CATEGORIAS_COMERCIO = [
    "supermercado", "restaurante", "electronica", "viajes", "suscripciones",
    "transferencia_p2p", "retiro_cajero", "servicios", "entretenimiento",
]
PAISES = ["MX", "CO", "AR", "CL", "PE", "US"]


def perfil_horario(hora: int) -> float:
    """Multiplicador de volumen segun hora del dia (patron tipico de pagos)."""
    # baja actividad de madrugada, picos al mediodia y en la noche
    perfil = np.array([
        0.25, 0.15, 0.10, 0.10, 0.12, 0.20,  # 0-5
        0.40, 0.70, 1.00, 1.20, 1.30, 1.50,  # 6-11
        1.70, 1.55, 1.30, 1.20, 1.25, 1.40,  # 12-17
        1.65, 1.55, 1.35, 1.05, 0.70, 0.45,  # 18-23
    ])
    return perfil[hora]


def main():
    usuarios = pd.DataFrame(
        {
            "user_id": [f"USR-{i:05d}" for i in range(N_USUARIOS)],
            "pais_residencia": rng.choice(PAISES, size=N_USUARIOS, p=[0.35, 0.20, 0.13, 0.12, 0.12, 0.08]),
            "antiguedad_cuenta_dias": rng.integers(1, 2000, size=N_USUARIOS),
            "limite_transaccion": np.round(rng.lognormal(mean=6.5, sigma=0.7, size=N_USUARIOS), 2).clip(50, 20000),
        }
    )
    # un pequenio subconjunto de "cuentas de riesgo" concentra mucho mas fraude
    usuarios["es_cuenta_riesgo"] = rng.random(N_USUARIOS) < 0.03

    registros = []
    tx_counter = 0
    horas = pd.date_range(FECHA_INICIO, periods=N_DIAS * 24, freq="h")

    for hora_ts in horas:
        vol_hora = int(rng.poisson(TRANSACCIONES_POR_HORA_BASE * perfil_horario(hora_ts.hour)))
        if vol_hora == 0:
            continue

        user_idx = rng.integers(0, N_USUARIOS, size=vol_hora)
        canal = rng.choice(CANALES, size=vol_hora, p=[0.45, 0.30, 0.18, 0.07])
        categoria = rng.choice(CATEGORIAS_COMERCIO, size=vol_hora)

        # la mayoria de transacciones ocurren en el pais de residencia del
        # usuario; solo una minoria son transfronterizas (senal de riesgo)
        residencia_hora = usuarios["pais_residencia"].to_numpy()[user_idx]
        es_transfronteriza = rng.random(vol_hora) < 0.07
        pais_transaccion = np.where(
            es_transfronteriza,
            rng.choice(PAISES, size=vol_hora),
            residencia_hora,
        )

        monto = np.round(rng.lognormal(mean=3.4, sigma=1.1, size=vol_hora), 2)
        monto = np.clip(monto, 1, 15000)

        segundos_del_dia = hora_ts.hour * 3600 + rng.integers(0, 3600, size=vol_hora)
        timestamps = [
            hora_ts.normalize() + pd.Timedelta(seconds=int(s)) for s in segundos_del_dia
        ]

        for i in range(vol_hora):
            u = usuarios.iloc[user_idx[i]]
            pais_dif = pais_transaccion[i] != u["pais_residencia"]
            monto_alto = monto[i] > 0.6 * u["limite_transaccion"]
            hora_inusual = hora_ts.hour in (0, 1, 2, 3, 4)
            canal_riesgo = canal[i] == "api_terceros"

            # probabilidad de fraude: evento raro, pero con senales claras
            # que un modelo deberia poder aprender
            p_fraude = 0.0008
            if u["es_cuenta_riesgo"]:
                p_fraude += 0.06
            if pais_dif:
                p_fraude += 0.02
            if monto_alto:
                p_fraude += 0.015
            if hora_inusual:
                p_fraude += 0.01
            if canal_riesgo:
                p_fraude += 0.008
            if categoria[i] == "transferencia_p2p" and monto_alto:
                p_fraude += 0.02

            es_fraude = rng.random() < min(p_fraude, 0.85)

            registros.append(
                (
                    f"TX-{tx_counter:08d}",
                    timestamps[i],
                    u["user_id"],
                    round(monto[i], 2),
                    canal[i],
                    categoria[i],
                    u["pais_residencia"],
                    pais_transaccion[i],
                    int(pais_dif),
                    u["antiguedad_cuenta_dias"],
                    int(u["es_cuenta_riesgo"]),
                    int(es_fraude),
                )
            )
            tx_counter += 1

    df = pd.DataFrame(
        registros,
        columns=[
            "transaction_id", "timestamp", "user_id", "monto", "canal",
            "categoria_comercio", "pais_residencia_usuario", "pais_transaccion",
            "pais_distinto_residencia", "antiguedad_cuenta_dias", "es_cuenta_riesgo",
            "es_fraude",
        ],
    )
    df = df.sort_values("timestamp").reset_index(drop=True)

    dir_legacy = Path(__file__).resolve().parents[1] / "_csv-legacy"
    dir_legacy.mkdir(parents=True, exist_ok=True)
    df.to_csv(dir_legacy / "fraude_fintech.csv", index=False)
    usuarios.to_csv(dir_legacy / "catalogo_usuarios_fintech.csv", index=False)

    # Nota de transicion: se conserva tambien la ubicacion original hasta
    # completar la Fase 4 (migrar labs/notebooks a Postgres).
    df.to_csv("fraude_fintech.csv", index=False)
    usuarios.to_csv("catalogo_usuarios_fintech.csv", index=False)

    print(f"Dataset generado: fraude_fintech.csv ({len(df)} filas, {N_DIAS} dias)")
    print(f"Tasa de fraude: {df['es_fraude'].mean():.4%}")
    print(f"Transacciones/dia promedio: {len(df) / N_DIAS:,.0f}")

    insertar_en_warehouse(
        construir_transacciones_raw_legacy(df, rng),
        construir_catalogo_usuarios_raw_legacy(usuarios, rng),
    )


def construir_transacciones_raw_legacy(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """`monto` como texto con separador de miles inconsistente (fld_003),
    `timestamp` en dos formatos mixtos, y filas duplicadas por una
    recarga de lote sin resolver. `es_cuenta_riesgo` se conserva sin
    tocar -- su fricción no es de formato, es de gobierno (ver
    infra-curso-mlops/infra/gobernanza-accesos.md)."""
    d = df.copy()
    n = len(d)

    usar_separador_miles = rng.random(n) < 0.3
    d["fld_003"] = [
        f"{m:,.2f}" if sep else f"{m:.2f}"
        for m, sep in zip(d["monto"], usar_separador_miles)
    ]
    d = d.drop(columns=["monto"])

    usar_formato_alterno = rng.random(n) < 0.5
    d["ts_texto"] = [
        ts.strftime("%d-%m-%Y %H:%M:%S") if alterno else ts.strftime("%Y-%m-%d %H:%M:%S")
        for ts, alterno in zip(d["timestamp"], usar_formato_alterno)
    ]
    d = d.drop(columns=["timestamp"])

    hoy = pd.Timestamp.today().normalize()
    d["lote_origen"] = f"PAGOS_FINTECH_{hoy.strftime('%Y%m%d')}_v2"
    d["fecha_carga_batch"] = hoy

    idx_dup = rng.choice(n, size=max(1, int(n * 0.005)), replace=False)
    duplicados = d.iloc[idx_dup].copy()
    duplicados["fld_003"] = duplicados["fld_003"].apply(
        lambda s: f"{float(s.replace(',', '')) / 10:.2f}"
    )
    duplicados["lote_origen"] = f"PAGOS_FINTECH_{hoy.strftime('%Y%m%d')}_v1"
    duplicados["fecha_carga_batch"] = hoy - pd.Timedelta(days=1)

    return pd.concat([duplicados, d], ignore_index=True)


def construir_catalogo_usuarios_raw_legacy(
    usuarios: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    """`es_cuenta_riesgo` representado con dos convenciones booleanas
    mezcladas ('True'/'False' y '1'/'0') segun el lote de carga."""
    d = usuarios.copy()
    usar_texto = rng.random(len(d)) < 0.5
    d["es_cuenta_riesgo_texto"] = [
        str(bool(v)) if texto else str(int(v))
        for v, texto in zip(d["es_cuenta_riesgo"], usar_texto)
    ]
    return d.drop(columns=["es_cuenta_riesgo"])


def insertar_en_warehouse(
    df_transacciones_raw: pd.DataFrame, df_usuarios_raw: pd.DataFrame
) -> bool:
    """Trunca e inserta ambas tablas en raw_fintech.*."""
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_FINTECH_USER", "data_steward_fintech")
    password = os.environ.get("DATA_STEWARD_FINTECH_PASSWORD")

    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_FINTECH_PASSWORD -- se omite la "
            "carga a la bodega de datos. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw_fintech.transacciones_src RESTART IDENTITY"))
            conn.execute(text("TRUNCATE TABLE raw_fintech.catalogo_usuarios_src"))
        df_transacciones_raw.to_sql(
            "transacciones_src", engine, schema="raw_fintech", if_exists="append", index=False
        )
        df_usuarios_raw.to_sql(
            "catalogo_usuarios_src", engine, schema="raw_fintech", if_exists="append", index=False
        )
        print(
            f"Insertadas {len(df_transacciones_raw)} transacciones y "
            f"{len(df_usuarios_raw)} usuarios en raw_fintech.*."
        )
        print(
            "Siguiente paso: correr infra-curso-mlops/infra/etl-raw-a-curated/fintech.sql "
            "(con el rol data_steward_fintech)."
        )
        return True
    except Exception as exc:
        print(f"Aviso: no se pudo conectar a la bodega de datos ({exc}).")
        print("¿Esta corriendo 'docker compose up -d' en infra-curso-mlops/infra/docker?")
        return False


if __name__ == "__main__":
    main()
