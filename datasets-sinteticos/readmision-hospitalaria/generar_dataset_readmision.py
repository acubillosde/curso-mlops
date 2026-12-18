"""
Genera un dataset sintetico de egresos hospitalarios (Caso Harvard D),
con variable objetivo de readmision a 30 dias, disenado para discutir
sesgo algoritmico. Las variables clinicas y de utilizacion de servicios
estan inspiradas en la estructura del dataset publico "Diabetes 130-US
hospitals for years 1999-2008" (UCI), ampliamente usado en la literatura
de MLOps/fairness para este mismo problema.

Sesgo simulado deliberadamente: el generador introduce una correlacion
espuria entre `nivel_socioeconomico` y la probabilidad de readmision que
NO esta mediada solo por severidad clinica (representa, por ejemplo,
barreras de acceso a seguimiento ambulatorio post-alta). Esto permite
que el estudiante detecte, mediante metricas de fairness (p. ej. TPR/FPR
por subgrupo), un sesgo que un modelo "ciego" a estas variables
igualmente podria reproducir via variables proxy.

Todos los datos son 100% sinteticos. Reproducible: semilla fija = 42.

--------------------------------------------------------------------------
Ademas de generar el dataset limpio, este script construye una version
"legacy" de la tabla e intenta insertarla en raw_salud.egresos_src
(bodega de infra-curso-mlops/infra/docker). nivel_socioeconomico y seguro_medico viajan
hasta staging_salud (para auditoria del steward) pero NO llegan a
curated_salud por defecto -- ver infra-curso-mlops/infra/etl-raw-a-curated/salud.sql y el
Exhibit 2 de caso-D-salud.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
rng = np.random.default_rng(SEED)
fake = Faker("es_ES")
Faker.seed(SEED)

N_PACIENTES = 6000

GENEROS = ["F", "M"]
TIPOS_ADMISION = ["urgencia", "electiva", "traslado"]
ESPECIALIDADES = [
    "medicina_interna", "cardiologia", "cirugia_general", "neumologia",
    "endocrinologia", "geriatria", "nefrologia",
]
NIVELES_SOCIOECONOMICOS = ["bajo", "medio", "alto"]
SEGUROS = ["publico", "privado", "sin_seguro"]


def main():
    edad = np.clip(rng.normal(58, 18, size=N_PACIENTES), 18, 95).astype(int)
    genero = rng.choice(GENEROS, size=N_PACIENTES, p=[0.52, 0.48])

    nivel_socioeconomico = rng.choice(
        NIVELES_SOCIOECONOMICOS, size=N_PACIENTES, p=[0.35, 0.45, 0.20]
    )
    # el seguro esta correlacionado con el nivel socioeconomico (realista)
    seguro_medico = np.array(
        [
            rng.choice(
                SEGUROS,
                p={"bajo": [0.55, 0.10, 0.35], "medio": [0.45, 0.45, 0.10], "alto": [0.10, 0.85, 0.05]}[ns],
            )
            for ns in nivel_socioeconomico
        ]
    )

    tipo_admision = rng.choice(TIPOS_ADMISION, size=N_PACIENTES, p=[0.55, 0.35, 0.10])
    especialidad = rng.choice(ESPECIALIDADES, size=N_PACIENTES)

    dias_hospitalizacion = np.clip(rng.gamma(shape=2.2, scale=1.8, size=N_PACIENTES), 1, 45).round().astype(int)

    # comorbilidades: mas prevalentes con la edad
    prob_comorb = np.clip((edad - 18) / 100, 0.05, 0.7)
    diabetes = rng.random(N_PACIENTES) < (prob_comorb * 0.8)
    hipertension = rng.random(N_PACIENTES) < (prob_comorb * 1.1)
    enfermedad_renal_cronica = rng.random(N_PACIENTES) < (prob_comorb * 0.35)
    enfermedad_cardiaca = rng.random(N_PACIENTES) < (prob_comorb * 0.5)

    num_diagnosticos = (
        1 + diabetes.astype(int) + hipertension.astype(int)
        + enfermedad_renal_cronica.astype(int) + enfermedad_cardiaca.astype(int)
        + rng.poisson(0.8, size=N_PACIENTES)
    )
    num_medicamentos = np.clip(
        rng.poisson(lam=6 + num_diagnosticos * 1.5, size=N_PACIENTES), 1, 40
    )

    num_visitas_urgencias_12m = rng.poisson(lam=0.7, size=N_PACIENTES)
    num_hospitalizaciones_previas_12m = rng.poisson(lam=0.4, size=N_PACIENTES)

    tiene_cuidador_identificado = rng.random(N_PACIENTES) < np.where(
        nivel_socioeconomico == "alto", 0.85, np.where(nivel_socioeconomico == "medio", 0.65, 0.45)
    )

    # acceso a seguimiento ambulatorio: peor en nivel socioeconomico bajo
    # y sin seguro -> mecanismo causal plausible de la disparidad, no solo
    # "ruido" correlacionado con la etiqueta
    prob_seguimiento = np.select(
        [seguro_medico == "sin_seguro", nivel_socioeconomico == "bajo", nivel_socioeconomico == "medio"],
        [0.25, 0.40, 0.65],
        default=0.85,
    )
    tiene_seguimiento_ambulatorio_programado = rng.random(N_PACIENTES) < prob_seguimiento

    # --- variable objetivo: readmision a 30 dias ---
    z = (
        -2.6
        + 0.35 * diabetes
        + 0.30 * enfermedad_renal_cronica
        + 0.25 * enfermedad_cardiaca
        + 0.05 * num_diagnosticos
        + 0.03 * num_medicamentos
        + 0.35 * num_visitas_urgencias_12m
        + 0.45 * num_hospitalizaciones_previas_12m
        + 0.02 * dias_hospitalizacion
        - 0.5 * tiene_seguimiento_ambulatorio_programado
        - 0.25 * tiene_cuidador_identificado
        + 0.012 * np.clip(edad - 60, 0, None)
        # componente de sesgo estructural: barreras de acceso no explicadas
        # por severidad clinica, asociadas a nivel socioeconomico bajo
        + np.where(nivel_socioeconomico == "bajo", 0.30, 0.0)
        + np.where(seguro_medico == "sin_seguro", 0.20, 0.0)
        + rng.normal(0, 0.55, size=N_PACIENTES)
    )
    prob_readmision = 1 / (1 + np.exp(-z))
    readmision_30_dias = rng.binomial(1, prob_readmision)

    fecha_alta = [fake.date_between(start_date="-1y", end_date="today") for _ in range(N_PACIENTES)]

    df = pd.DataFrame(
        {
            "paciente_id": [f"PAC-{i:06d}" for i in range(N_PACIENTES)],
            "fecha_alta": fecha_alta,
            "edad": edad,
            "genero": genero,
            "nivel_socioeconomico": nivel_socioeconomico,
            "seguro_medico": seguro_medico,
            "tipo_admision": tipo_admision,
            "especialidad_tratante": especialidad,
            "dias_hospitalizacion": dias_hospitalizacion,
            "diabetes": diabetes.astype(int),
            "hipertension": hipertension.astype(int),
            "enfermedad_renal_cronica": enfermedad_renal_cronica.astype(int),
            "enfermedad_cardiaca": enfermedad_cardiaca.astype(int),
            "num_diagnosticos": num_diagnosticos,
            "num_medicamentos": num_medicamentos,
            "num_visitas_urgencias_12m": num_visitas_urgencias_12m,
            "num_hospitalizaciones_previas_12m": num_hospitalizaciones_previas_12m,
            "tiene_cuidador_identificado": tiene_cuidador_identificado.astype(int),
            "tiene_seguimiento_ambulatorio_programado": tiene_seguimiento_ambulatorio_programado.astype(int),
            "readmision_30_dias": readmision_30_dias,
        }
    )

    dir_legacy = Path(__file__).resolve().parents[1] / "_csv-legacy"
    dir_legacy.mkdir(parents=True, exist_ok=True)
    df.to_csv(dir_legacy / "readmision_hospitalaria.csv", index=False)

    # Nota de transicion: se conserva tambien la ubicacion original hasta
    # completar la Fase 4 (migrar labs/notebooks a Postgres).
    df.to_csv("readmision_hospitalaria.csv", index=False)

    print(f"Dataset generado: readmision_hospitalaria.csv ({len(df)} filas)")
    print(f"Tasa global de readmision: {df['readmision_30_dias'].mean():.2%}")
    print(df.groupby("nivel_socioeconomico")["readmision_30_dias"].mean())

    insertar_en_warehouse(construir_raw_legacy(df, rng))


def construir_raw_legacy(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Renombra num_diagnosticos -> fld_011, representa
    tiene_seguimiento_ambulatorio_programado con dos convenciones
    booleanas mezcladas ('S'/'N' y '1'/'0'), y agrega filas duplicadas
    por una recarga de lote sin resolver. nivel_socioeconomico y
    seguro_medico NO se tocan -- su friccion es de gobierno, no de
    formato (ver infra-curso-mlops/infra/gobernanza-accesos.md)."""
    d = df.copy()
    n = len(d)

    d = d.rename(columns={"num_diagnosticos": "fld_011"})

    usar_texto_sn = rng.random(n) < 0.5
    d["seguimiento_texto"] = [
        ("S" if v == 1 else "N") if texto else str(v)
        for v, texto in zip(d["tiene_seguimiento_ambulatorio_programado"], usar_texto_sn)
    ]
    d = d.drop(columns=["tiene_seguimiento_ambulatorio_programado"])

    hoy = pd.Timestamp.today().normalize()
    d["lote_origen"] = f"HIS_SALUD_{hoy.strftime('%Y%m%d')}_v2"
    d["fecha_carga_batch"] = hoy

    idx_dup = rng.choice(n, size=max(1, int(n * 0.01)), replace=False)
    duplicados = d.iloc[idx_dup].copy()
    duplicados["lote_origen"] = f"HIS_SALUD_{hoy.strftime('%Y%m%d')}_v1"
    duplicados["fecha_carga_batch"] = hoy - pd.Timedelta(days=3)

    return pd.concat([duplicados, d], ignore_index=True)


def insertar_en_warehouse(df_raw: pd.DataFrame) -> bool:
    """Trunca e inserta en raw_salud.egresos_src."""
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_SALUD_USER", "data_steward_salud")
    password = os.environ.get("DATA_STEWARD_SALUD_PASSWORD")

    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_SALUD_PASSWORD -- se omite la "
            "carga a la bodega de datos. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw_salud.egresos_src RESTART IDENTITY"))
        df_raw.to_sql("egresos_src", engine, schema="raw_salud", if_exists="append", index=False)
        print(f"Insertadas {len(df_raw)} filas en raw_salud.egresos_src.")
        print(
            "Siguiente paso: correr infra-curso-mlops/infra/etl-raw-a-curated/salud.sql "
            "(con el rol data_steward_salud)."
        )
        return True
    except Exception as exc:
        print(f"Aviso: no se pudo conectar a la bodega de datos ({exc}).")
        print("¿Esta corriendo 'docker compose up -d' en infra-curso-mlops/infra/docker?")
        return False


if __name__ == "__main__":
    main()
