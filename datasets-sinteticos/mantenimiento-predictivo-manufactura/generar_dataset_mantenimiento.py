"""
Genera un dataset sintetico de sensores IoT para mantenimiento
predictivo en una planta de manufactura (Caso Harvard E), con series de
tiempo por maquina y eventos de falla. El diseno de las senales
(temperatura, vibracion, presion, rpm) y su deterioro progresivo antes
de una falla esta inspirado en la estructura del dataset publico
"NASA C-MAPSS" (degradacion de turbinas) y en el "AI4I 2020 Predictive
Maintenance Dataset" (UCI), ambos referencias estandar en la literatura
de mantenimiento predictivo.

Cada maquina tiene lecturas horarias durante 90 dias. Antes de cada
falla simulada, las senales se degradan progresivamente (tendencia +
ruido creciente) en una ventana de 24-72 horas, para que el estudiante
pueda construir features de "salud" de la maquina y validar un modelo
de prediccion de falla con anticipacion (RUL - remaining useful life).

Todos los datos son 100% sinteticos. Reproducible: semilla fija = 42.

--------------------------------------------------------------------------
Ademas de generar el dataset limpio, este script:

1. Sube un CSV por maquina a MinIO (bucket raw-manufactura) -- las
   lecturas de sensores viven ahi, no en una tabla Postgres (ver
   infra-curso-mlops/infra/docker/init-db/sql/manufactura/01-schemas.sql). Para 3 de las
   20 maquinas, la temperatura se convierte a Fahrenheit antes de subir
   -- simulando un error real de calibracion de PLC que el ETL
   (infra-curso-mlops/infra/etl-raw-a-curated/manufactura.py) corrige explicitamente.
2. Inserta los eventos de falla (con nombre de campo opaco y un par de
   eventos duplicados) en raw_manufactura.eventos_falla_src.
3. Registra, por cada maquina, la ruta de su objeto en MinIO dentro de
   raw_manufactura.catalogo_objetos_minio -- el "puntero" que el ETL usa
   para saber que descargar.
"""

import io
import os
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

N_MAQUINAS = 20
DIAS_HISTORIA = 90
HORAS_TOTALES = DIAS_HISTORIA * 24
FECHA_INICIO = pd.Timestamp("2024-01-01")

TIPOS_MAQUINA = ["compresor", "bomba_centrifuga", "motor_induccion", "cnc"]
LINEAS_PRODUCCION = ["linea_1", "linea_2", "linea_3", "linea_4"]

# parametros base (media, desviacion) en condicion sana, por tipo de maquina
PARAMS_BASE = {
    "compresor":        {"temp": (72, 3.0), "vib": (2.2, 0.4), "presion": (8.5, 0.5), "rpm": (2950, 40)},
    "bomba_centrifuga":  {"temp": (58, 2.5), "vib": (1.8, 0.35), "presion": (4.2, 0.3), "rpm": (1750, 30)},
    "motor_induccion":  {"temp": (65, 3.5), "vib": (2.0, 0.4), "presion": (0.0, 0.0), "rpm": (1480, 25)},
    "cnc":              {"temp": (48, 2.0), "vib": (1.2, 0.25), "presion": (6.0, 0.4), "rpm": (8000, 120)},
}

TIPOS_FALLA = ["desgaste_rodamiento", "sobrecalentamiento", "desalineacion", "fuga_presion"]


def simular_maquina(machine_id: str, tipo: str, linea: str, rng: np.random.Generator):
    p = PARAMS_BASE[tipo]
    horas = pd.date_range(FECHA_INICIO, periods=HORAS_TOTALES, freq="h")

    temp = rng.normal(p["temp"][0], p["temp"][1], size=HORAS_TOTALES)
    vib = np.abs(rng.normal(p["vib"][0], p["vib"][1], size=HORAS_TOTALES))
    presion = rng.normal(p["presion"][0], p["presion"][1], size=HORAS_TOTALES) if p["presion"][0] > 0 else np.zeros(HORAS_TOTALES)
    rpm = rng.normal(p["rpm"][0], p["rpm"][1], size=HORAS_TOTALES)

    # ciclo diurno leve (mas carga en turno diurno 6am-10pm)
    hora_del_dia = horas.hour.to_numpy()
    factor_carga = 1.0 + 0.08 * np.isin(hora_del_dia, range(6, 22))
    temp *= factor_carga
    vib *= factor_carga

    horas_operacion_acumuladas = np.arange(1, HORAS_TOTALES + 1, dtype=float)

    falla_flags = np.zeros(HORAS_TOTALES, dtype=int)
    tipo_falla_arr = np.array([""] * HORAS_TOTALES, dtype=object)
    rul_horas = np.full(HORAS_TOTALES, np.nan)

    # entre 1 y 3 eventos de falla por maquina en los 90 dias, espaciados
    n_fallas = rng.integers(1, 4)
    posibles_horas_falla = rng.choice(
        np.arange(200, HORAS_TOTALES - 10), size=n_fallas, replace=False
    )
    posibles_horas_falla.sort()

    # evitar fallas demasiado cercanas entre si (< 5 dias de separacion)
    horas_falla = []
    ultima = -999
    for h in posibles_horas_falla:
        if h - ultima > 120:
            horas_falla.append(h)
            ultima = h

    for h_falla in horas_falla:
        ventana_deg = rng.integers(24, 73)  # 24-72 horas de degradacion previa
        inicio_deg = max(0, h_falla - ventana_deg)
        tipo_f = rng.choice(TIPOS_FALLA)

        idx = np.arange(inicio_deg, h_falla + 1)
        progreso = np.linspace(0, 1, len(idx)) ** 1.5  # degradacion acelerada cerca de la falla

        if tipo_f == "sobrecalentamiento":
            temp[idx] += progreso * rng.uniform(18, 30)
            vib[idx] += progreso * rng.uniform(0.5, 1.2)
        elif tipo_f == "desgaste_rodamiento":
            vib[idx] += progreso * rng.uniform(2.5, 4.5)
            temp[idx] += progreso * rng.uniform(5, 12)
        elif tipo_f == "desalineacion":
            vib[idx] += progreso * rng.uniform(1.8, 3.5)
            rpm[idx] -= progreso * rng.uniform(80, 200)
        elif tipo_f == "fuga_presion" and p["presion"][0] > 0:
            presion[idx] -= progreso * rng.uniform(1.5, 3.5)
            vib[idx] += progreso * rng.uniform(0.3, 0.8)

        # ruido creciente cerca de la falla (inestabilidad de la senal)
        ruido_extra = progreso * rng.normal(0, 0.6, size=len(idx))
        vib[idx] += np.abs(ruido_extra)

        falla_flags[h_falla] = 1
        tipo_falla_arr[h_falla] = tipo_f
        rul_horas[idx] = h_falla - idx  # remaining useful life dentro de la ventana de degradacion

        # tras la falla, "reparacion": las senales vuelven a linea base
        # y horas_operacion_acumuladas se reinicia parcialmente (mantenimiento)
        if h_falla + 1 < HORAS_TOTALES:
            horas_operacion_acumuladas[h_falla + 1:] -= horas_operacion_acumuladas[h_falla]

    df = pd.DataFrame(
        {
            "timestamp": horas,
            "machine_id": machine_id,
            "tipo_maquina": tipo,
            "linea_produccion": linea,
            "temperatura_c": np.round(temp, 2),
            "vibracion_mm_s": np.round(np.clip(vib, 0, None), 3),
            "presion_bar": np.round(presion, 2),
            "rpm": np.round(np.clip(rpm, 0, None), 0),
            "horas_operacion_acumuladas": np.round(np.clip(horas_operacion_acumuladas, 0, None), 1),
            "falla": falla_flags,
            "tipo_falla": tipo_falla_arr,
            "horas_para_siguiente_falla": rul_horas,
        }
    )
    return df


def main():
    tipos_por_maquina = rng.choice(TIPOS_MAQUINA, size=N_MAQUINAS)
    lineas_por_maquina = rng.choice(LINEAS_PRODUCCION, size=N_MAQUINAS)

    dfs = []
    for i in range(N_MAQUINAS):
        machine_id = f"MAQ-{i:03d}"
        df_m = simular_maquina(machine_id, tipos_por_maquina[i], lineas_por_maquina[i], rng)
        dfs.append(df_m)

    df = pd.concat(dfs, ignore_index=True)
    df["tipo_falla"] = df["tipo_falla"].replace("", np.nan)

    eventos_falla = df[df["falla"] == 1][
        ["timestamp", "machine_id", "tipo_maquina", "tipo_falla"]
    ]

    dir_legacy = Path(__file__).resolve().parents[1] / "_csv-legacy"
    dir_legacy.mkdir(parents=True, exist_ok=True)
    df.to_csv(dir_legacy / "mantenimiento_predictivo.csv", index=False)
    eventos_falla.to_csv(dir_legacy / "eventos_falla.csv", index=False)

    # Nota de transicion: se conserva tambien la ubicacion original hasta
    # completar la Fase 4 (migrar labs/notebooks a Postgres/MinIO).
    df.to_csv("mantenimiento_predictivo.csv", index=False)
    eventos_falla.to_csv("eventos_falla.csv", index=False)

    print(
        f"Dataset generado: mantenimiento_predictivo.csv ({len(df)} filas, "
        f"{N_MAQUINAS} maquinas, {DIAS_HISTORIA} dias)"
    )
    print(f"Total de eventos de falla: {df['falla'].sum()}")
    print(eventos_falla["tipo_falla"].value_counts())

    subir_lecturas_a_minio(df, rng)
    insertar_eventos_falla_en_warehouse(construir_eventos_falla_raw_legacy(eventos_falla, rng))


# Mismas 3 maquinas que infra-curso-mlops/infra/etl-raw-a-curated/manufactura.py espera
# corregir -- deben coincidir exactamente entre generador y ETL.
MAQUINAS_CON_TEMPERATURA_EN_FAHRENHEIT = {"MAQ-003", "MAQ-011", "MAQ-017"}


def subir_lecturas_a_minio(df: pd.DataFrame, rng: np.random.Generator) -> bool:
    """Sube un CSV por maquina al bucket raw-manufactura de MinIO, con la
    temperatura en Fahrenheit para las maquinas "con PLC mal calibrado".
    Tambien registra cada objeto en raw_manufactura.catalogo_objetos_minio.
    """
    try:
        from minio import Minio
    except ImportError:
        print("Aviso: paquete 'minio' no instalado -- se omite la carga a MinIO.")
        return False

    endpoint = os.environ.get("MINIO_ENDPOINT", "localhost:9000")
    access_key = os.environ.get("MINIO_ROOT_USER")
    secret_key = os.environ.get("MINIO_ROOT_PASSWORD")
    if not access_key or not secret_key:
        print(
            "Aviso: no se definieron MINIO_ROOT_USER/MINIO_ROOT_PASSWORD -- "
            "se omite la carga a MinIO. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    bucket = "raw-manufactura"
    try:
        client = Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=False)
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)

        catalogo_filas = []
        for machine_id, df_maquina in df.groupby("machine_id"):
            df_subida = df_maquina.copy()
            if machine_id in MAQUINAS_CON_TEMPERATURA_EN_FAHRENHEIT:
                df_subida["temperatura_c"] = df_subida["temperatura_c"] * 9 / 5 + 32

            buffer = io.BytesIO(df_subida.to_csv(index=False).encode("utf-8"))
            ruta_objeto = f"sensores/machine_id={machine_id}/lecturas.csv"
            client.put_object(
                bucket, ruta_objeto, buffer, length=buffer.getbuffer().nbytes,
                content_type="text/csv",
            )
            catalogo_filas.append(
                {"machine_id": machine_id, "bucket": bucket, "ruta_objeto": ruta_objeto}
            )

        print(f"Subidos {len(catalogo_filas)} objetos a MinIO (bucket '{bucket}').")
        print(
            f"Maquinas con temperatura en Fahrenheit (a proposito): "
            f"{sorted(MAQUINAS_CON_TEMPERATURA_EN_FAHRENHEIT)}"
        )
        _registrar_catalogo_objetos(catalogo_filas)
        return True
    except Exception as exc:
        print(f"Aviso: no se pudo conectar a MinIO ({exc}).")
        print("¿Esta corriendo 'docker compose up -d' en infra-curso-mlops/infra/docker?")
        return False


def _registrar_catalogo_objetos(catalogo_filas: list[dict]) -> None:
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_MANUFACTURA_USER", "data_steward_manufactura")
    password = os.environ.get("DATA_STEWARD_MANUFACTURA_PASSWORD")
    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_MANUFACTURA_PASSWORD -- no se "
            "registra el catalogo de objetos de MinIO en Postgres."
        )
        return

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    engine = create_engine(url, connect_args={"connect_timeout": 5})
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw_manufactura.catalogo_objetos_minio"))
    pd.DataFrame(catalogo_filas).assign(
        fecha_carga_batch=pd.Timestamp.today().normalize()
    ).to_sql(
        "catalogo_objetos_minio", engine, schema="raw_manufactura",
        if_exists="append", index=False,
    )


def construir_eventos_falla_raw_legacy(
    eventos_falla: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    """Renombra tipo_falla -> fld_falla y duplica un par de eventos
    (doble captura operario + sistema de alarmas)."""
    d = eventos_falla.rename(columns={"tipo_falla": "fld_falla", "timestamp": "ts"}).copy()
    n = len(d)

    hoy = pd.Timestamp.today().normalize()
    d["lote_origen"] = f"PLANTA_MANUFACTURA_{hoy.strftime('%Y%m%d')}_v1"
    d["fecha_carga_batch"] = hoy

    n_dup = min(2, n)
    if n_dup > 0:
        idx_dup = rng.choice(n, size=n_dup, replace=False)
        duplicados = d.iloc[idx_dup].copy()
        d = pd.concat([d, duplicados], ignore_index=True)

    return d


def insertar_eventos_falla_en_warehouse(df_raw: pd.DataFrame) -> bool:
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_MANUFACTURA_USER", "data_steward_manufactura")
    password = os.environ.get("DATA_STEWARD_MANUFACTURA_PASSWORD")
    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_MANUFACTURA_PASSWORD -- se omite "
            "la carga de eventos_falla a la bodega. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw_manufactura.eventos_falla_src RESTART IDENTITY"))
        df_raw.to_sql(
            "eventos_falla_src", engine, schema="raw_manufactura", if_exists="append", index=False
        )
        print(f"Insertados {len(df_raw)} eventos de falla en raw_manufactura.eventos_falla_src.")
        print(
            "Siguiente paso: correr infra-curso-mlops/infra/etl-raw-a-curated/manufactura.py "
            "(con el rol data_steward_manufactura)."
        )
        return True
    except Exception as exc:
        print(f"Aviso: no se pudo conectar a la bodega de datos ({exc}).")
        return False


if __name__ == "__main__":
    main()
