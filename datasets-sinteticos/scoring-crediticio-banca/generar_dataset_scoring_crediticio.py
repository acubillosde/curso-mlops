"""
Genera un dataset sintetico de scoring crediticio para banca minorista
(Caso Harvard A), con dos periodos temporales que exhiben *data drift* y
*concept drift* deliberados, pensados para los tres labs de
04-stack-tecnico (tracking, CI/CD y gobernanza -- ver
04-stack-tecnico/lab-nivel3-gobernanza para el monitoreo de drift).

Diseno de variables inspirado en datasets publicos y ampliamente
documentados de scoring crediticio (p. ej. "Give Me Some Credit" de
Kaggle/FICO y HMEQ), y en los rangos de score de burós de credito
latinoamericanos (150-950). Todos los datos son 100% sinteticos.

Periodo 1 ("2022-Q4"): condiciones macro estables (linea base).
Periodo 2 ("2023-Q4"): shock macro simulado (alza de tasas + desempleo),
que desplaza las distribuciones de varias variables y sube la tasa de
default real -> util para practicar deteccion de drift y necesidad de
reentrenamiento.

Reproducible: semillas fijas (SEED = 42).

--------------------------------------------------------------------------
A partir de esta version, este script hace DOS cosas (antes solo hacia la
primera):

1. Genera el dataset limpio exactamente igual que antes (misma semilla,
   misma logica estadistica) -- los numeros ya publicados en los exhibits
   de caso-A-banca siguen siendo reproducibles a partir
   de este dataset limpio, que se guarda como respaldo de referencia en
   datasets-sinteticos/_csv-legacy/ (SOLO para consulta del docente; los
   labs y notebooks del estudiante ya no deben leer un CSV directamente,
   ver ese README).

2. Construye una version "legacy" del mismo dataset -- con nombres de
   campo opacos, un campo de fecha en formatos mixtos, nulos no
   documentados y filas duplicadas por una recarga de lote sin resolver
   -- y la inserta en raw_banca.core_creditos (la bodega de datos de
   infra-curso-mlops/infra/docker). Ningun tipo de friccion introducida aqui destruye
   informacion de forma irrecuperable: infra-curso-mlops/infra/etl-raw-a-curated/banca.sql
   la resuelve por completo, y el resultado en curated_banca.creditos_features
   es equivalente al dataset limpio de este mismo script.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
np.random.seed(SEED)
fake = Faker("es_CO")
Faker.seed(SEED)

N_POR_PERIODO = 5000

TIPOS_EMPLEO = ["asalariado", "independiente", "informal", "desempleado"]
NIVELES_EDUCATIVOS = ["secundaria", "tecnico", "pregrado", "posgrado"]
PROPOSITOS_CREDITO = ["vivienda", "vehiculo", "consumo", "educacion", "negocio"]
REGIONES = ["Bogota", "Medellin", "Cali", "Barranquilla", "Bucaramanga", "Otra"]


def generar_periodo(
    periodo: str, n: int, shock_macro: bool, rng: np.random.Generator
) -> pd.DataFrame:
    edad = rng.integers(18, 76, size=n)

    genero = rng.choice(["F", "M"], size=n, p=[0.51, 0.49])

    nivel_educativo = rng.choice(
        NIVELES_EDUCATIVOS, size=n, p=[0.35, 0.30, 0.27, 0.08]
    )

    # En el shock macro aumenta la proporcion de empleo informal/desempleo
    p_empleo = [0.55, 0.25, 0.15, 0.05] if not shock_macro else [0.45, 0.24, 0.22, 0.09]
    tipo_empleo = rng.choice(TIPOS_EMPLEO, size=n, p=p_empleo)

    antiguedad_laboral_meses = np.clip(
        rng.exponential(scale=48 if not shock_macro else 38, size=n), 0, 420
    ).astype(int)

    # Ingresos mensuales (USD equivalentes): log-normal, con caida real
    # de ~8% en el periodo de shock (inflacion + deterioro del empleo)
    mu_ingreso = 6.5 if not shock_macro else 6.42
    ingresos_mensuales = np.round(rng.lognormal(mean=mu_ingreso, sigma=0.55, size=n), 2)
    ingresos_mensuales = np.clip(ingresos_mensuales, 250, 15000)

    gastos_mensuales_estimados = np.round(
        ingresos_mensuales * rng.uniform(0.35, 0.85, size=n), 2
    )

    ratio_deuda_ingreso = np.round(
        np.clip(rng.normal(0.32 if not shock_macro else 0.40, 0.12, size=n), 0.0, 1.2), 3
    )

    num_creditos_activos = rng.poisson(lam=1.6 if not shock_macro else 2.0, size=n)
    num_productos_bancarios = rng.integers(1, 6, size=n)

    historial_pagos_atrasados_12m = rng.poisson(
        lam=0.6 if not shock_macro else 1.3, size=n
    )

    peor_mora_dias = np.where(
        historial_pagos_atrasados_12m == 0,
        0,
        rng.integers(1, 181, size=n),
    )

    # Score de buro estilo latinoamericano (150-950), correlacionado
    # negativamente con mora/DTI y positivamente con antiguedad laboral
    score_base = 900 - historial_pagos_atrasados_12m * 55 - ratio_deuda_ingreso * 120
    score_base += np.clip(antiguedad_laboral_meses / 6, 0, 60)
    score_base += rng.normal(0, 45, size=n)
    if shock_macro:
        score_base -= 35  # deterioro generalizado del score en el periodo de shock
    score_buro_credito = np.clip(score_base, 150, 950).astype(int)

    monto_solicitado = np.round(
        ingresos_mensuales * rng.uniform(1.5, 12, size=n), 2
    )
    plazo_meses = rng.choice([6, 12, 24, 36, 48, 60], size=n)

    # Tasa de interes anual sube en el periodo de shock (politica monetaria)
    tasa_base = 14.0 if not shock_macro else 19.5
    tasa_interes_anual = np.round(
        np.clip(rng.normal(tasa_base, 3.5, size=n), 6, 42), 2
    )

    proposito_credito = rng.choice(
        PROPOSITOS_CREDITO, size=n, p=[0.30, 0.20, 0.30, 0.10, 0.10]
    )
    region = rng.choice(
        REGIONES, size=n, p=[0.30, 0.18, 0.15, 0.12, 0.10, 0.15]
    )

    fecha_solicitud = [
        fake.date_between(start_date="-90d", end_date="today") for _ in range(n)
    ]

    # --- variable objetivo: default a 90 dias (logistica + shock macro) ---
    z = (
        -3.5
        + 1.9 * ratio_deuda_ingreso
        + 0.55 * historial_pagos_atrasados_12m
        + 0.004 * peor_mora_dias
        - 0.0035 * (score_buro_credito - 150)
        - 0.004 * (antiguedad_laboral_meses)
        + np.where(tipo_empleo == "desempleado", 1.6, 0)
        + np.where(tipo_empleo == "informal", 0.6, 0)
        + 0.05 * (monto_solicitado / (ingresos_mensuales + 1))
        + rng.normal(0, 0.6, size=n)
    )
    if shock_macro:
        z += 0.9  # el shock macro incrementa la probabilidad base de default

    prob_default = 1 / (1 + np.exp(-z))
    default_90dias = rng.binomial(1, prob_default)

    df = pd.DataFrame(
        {
            "cliente_id": [f"CLI-{periodo}-{i:06d}" for i in range(n)],
            "periodo": periodo,
            "fecha_solicitud": fecha_solicitud,
            "edad": edad,
            "genero": genero,
            "nivel_educativo": nivel_educativo,
            "tipo_empleo": tipo_empleo,
            "antiguedad_laboral_meses": antiguedad_laboral_meses,
            "ingresos_mensuales": ingresos_mensuales,
            "gastos_mensuales_estimados": gastos_mensuales_estimados,
            "ratio_deuda_ingreso": ratio_deuda_ingreso,
            "num_creditos_activos": num_creditos_activos,
            "num_productos_bancarios": num_productos_bancarios,
            "historial_pagos_atrasados_12m": historial_pagos_atrasados_12m,
            "peor_mora_dias": peor_mora_dias,
            "score_buro_credito": score_buro_credito,
            "monto_solicitado": monto_solicitado,
            "plazo_meses": plazo_meses,
            "tasa_interes_anual": tasa_interes_anual,
            "proposito_credito": proposito_credito,
            "region": region,
            "default_90dias": default_90dias,
        }
    )
    return df


def construir_raw_legacy(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Convierte el dataset limpio en su version "como llegaria" de un
    sistema fuente legacy -- exactamente el tipo de friccion que un data
    scientist encuentra en su primer dia contra una bodega real, no
    contra un CSV ya limpio.

    Ninguna de las transformaciones de aqui destruye informacion de forma
    irrecuperable: cada una se resuelve correctamente en
    infra-curso-mlops/infra/etl-raw-a-curated/banca.sql.
    """
    d = df.copy()
    n = len(d)

    # 1) Nombres de campo legacy + una inconsistencia de tipo de dato real:
    #    fld_042 (ingresos_mensuales) se guarda como TEXTO, con formato
    #    inconsistente segun la fila (sin separador, con separador de
    #    miles, o con espacios sobrantes) -- el estudiante/ETL debe
    #    parsearlo de vuelta a numerico.
    estilos = rng.integers(0, 3, size=n)

    def formatear_como_legacy(valor: float, estilo: int) -> str:
        if estilo == 0:
            return f"{valor:.2f}"
        if estilo == 1:
            return f"{valor:,.2f}"  # con separador de miles: "1,234.56"
        return f" {valor:.2f} "  # con espacios sobrantes

    d["fld_042"] = [
        formatear_como_legacy(v, e) for v, e in zip(d["ingresos_mensuales"], estilos)
    ]
    d["fld_057"] = d["gastos_mensuales_estimados"]
    d["fld_089"] = d["score_buro_credito"]
    d = d.drop(columns=["ingresos_mensuales", "gastos_mensuales_estimados", "score_buro_credito"])

    # 2) fecha_solicitud en dos formatos mixtos ('YYYY-MM-DD' y 'DD/MM/YYYY')
    usar_formato_alterno = rng.random(n) < 0.5
    d["fecha_solicitud"] = [
        fecha.strftime("%d/%m/%Y") if alterno else fecha.strftime("%Y-%m-%d")
        for fecha, alterno in zip(d["fecha_solicitud"], usar_formato_alterno)
    ]

    # 3) Nulos no documentados en ratio_deuda_ingreso (~1% de las filas).
    #    Es intencional que esto active la logica de imputacion que
    #    lab-nivel1-semiautomatizado/src/features.py ya trae (estaba
    #    "dormida" porque el CSV original no tenia nulos aqui).
    idx_nulos = rng.choice(n, size=max(1, int(n * 0.01)), replace=False)
    d.loc[d.index[idx_nulos], "ratio_deuda_ingreso"] = np.nan

    # 4) Metadata de ingestion (la carga "buena", version v2/mas reciente)
    hoy = pd.Timestamp.today().normalize()
    d["lote_origen"] = f"CORE_BANCA_{hoy.strftime('%Y%m%d')}_v2"
    d["fecha_carga_batch"] = hoy

    # 5) Filas duplicadas por una recarga de lote mal resuelta: ~1% de los
    #    (cliente_id, periodo) tuvieron una carga previa (v1) con un
    #    error de captura en el ingreso (le falta un digito), corregida
    #    despues por la version v2 que ya esta en `d`. El ETL debe
    #    quedarse con la fila mas reciente (fecha_carga_batch mas alta).
    idx_dup = rng.choice(n, size=max(1, int(n * 0.01)), replace=False)
    duplicados = d.iloc[idx_dup].copy()
    duplicados["fld_042"] = duplicados["fld_042"].apply(
        lambda s: f"{float(s.replace(',', '').strip()) / 10:.2f}"
    )
    duplicados["lote_origen"] = f"CORE_BANCA_{hoy.strftime('%Y%m%d')}_v1"
    duplicados["fecha_carga_batch"] = hoy - pd.Timedelta(days=2)

    return pd.concat([duplicados, d], ignore_index=True)


def insertar_en_warehouse(df_raw: pd.DataFrame) -> bool:
    """Trunca e inserta `df_raw` en raw_banca.core_creditos.

    Devuelve True si tuvo exito, False si no se pudo conectar (por
    ejemplo, si infra-curso-mlops/infra/docker no esta corriendo) -- en ese caso el script
    sigue siendo util porque el respaldo CSV ya se genero antes de
    llegar aqui.
    """
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_BANCA_USER", "data_steward_banca")
    password = os.environ.get("DATA_STEWARD_BANCA_PASSWORD")

    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_BANCA_PASSWORD -- se omite la "
            "carga a la bodega de datos. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw_banca.core_creditos RESTART IDENTITY"))
        df_raw.to_sql(
            "core_creditos", engine, schema="raw_banca", if_exists="append", index=False
        )
        print(
            f"Insertadas {len(df_raw)} filas en raw_banca.core_creditos "
            "(incluye duplicados intencionales -- ver construir_raw_legacy)."
        )
        print(
            "Siguiente paso: correr infra-curso-mlops/infra/etl-raw-a-curated/banca.sql "
            "(con el rol data_steward_banca) para poblar staging y curated."
        )
        return True
    except Exception as exc:  # conexion no disponible, credenciales invalidas, etc.
        print(f"Aviso: no se pudo conectar a la bodega de datos ({exc}).")
        print(
            "¿Esta corriendo 'docker compose up -d' en infra-curso-mlops/infra/docker? "
            "El respaldo CSV ya se genero de todas formas."
        )
        return False


def main():
    rng = np.random.default_rng(SEED)

    df_p1 = generar_periodo("2022-Q4", N_POR_PERIODO, shock_macro=False, rng=rng)
    df_p2 = generar_periodo("2023-Q4", N_POR_PERIODO, shock_macro=True, rng=rng)
    df = pd.concat([df_p1, df_p2], ignore_index=True)

    # Respaldo de referencia rapida (SOLO para el docente -- ver
    # datasets-sinteticos/_csv-legacy/README.md). Los labs y notebooks del
    # estudiante deben conectarse a curated_banca en Postgres, no leer
    # este archivo.
    ruta_legacy = (
        Path(__file__).resolve().parents[1] / "_csv-legacy" / "scoring_crediticio_banca.csv"
    )
    ruta_legacy.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(ruta_legacy, index=False)
    print(f"Respaldo CSV (referencia docente): {ruta_legacy} ({len(df)} filas)")
    print(df.groupby("periodo")["default_90dias"].mean().rename("tasa_default"))

    # Nota de transicion: mientras la Fase 4 (migrar labs/notebooks a
    # Postgres) no se haya hecho, tambien se deja el CSV en su ubicacion
    # original para no romper el material existente.
    ruta_original = Path(__file__).resolve().parent / "scoring_crediticio_banca.csv"
    df.to_csv(ruta_original, index=False)

    df_raw = construir_raw_legacy(df, rng)
    insertar_en_warehouse(df_raw)


if __name__ == "__main__":
    main()
