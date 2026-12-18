"""DAG de Airflow: reentrenamiento con comparación campeón vs. challenger.

Debe orquestar, como tareas independientes conectadas por XCom, el mismo
ciclo que puedes correr a mano con `python -m src.comparar_challenger`:

    validar_datos_disponibles --> entrenar_challenger_task -->
    comparar_y_decidir_task --> notificar_resultado

TODO (estudiante): completa el cuerpo de cada `@task` (la estructura del
DAG -- tasks, dependencias, decoradores -- ya está armada, no la
cambies). Cada tarea debe llamar a una función ya implementada de
`src/pipeline.py`/`src/comparar_challenger.py` -- no reimplementes esa
lógica aquí, el ejercicio de este lab es la orquestación, no el
entrenamiento en sí.

Cómo ponerlo a correr
----------------------
1. Copia (o symlink) este archivo dentro de `infra-curso-mlops/infra/docker/airflow/dags/`:

       ln -s $(pwd)/dag_reentrenamiento_scoring.py \
           ../../../../infra-curso-mlops/infra/docker/airflow/dags/dag_reentrenamiento_scoring.py

   (Airflow solo descubre DAGs dentro de esa carpeta -- ver
   `infra-curso-mlops/infra/docker/docker-compose.yml`, que la monta como volumen.)

2. Levanta el stack local (si no está arriba):

       cd infra-curso-mlops/infra/docker && docker compose up -d

3. Abre http://localhost:8080 (admin/admin), activa el DAG
   `reentrenamiento_scoring_crediticio` y dispáralo manualmente
   ("Trigger DAG"), o espera a su cadencia (`schedule`, ver abajo).

Este DAG corre DENTRO del contenedor de Airflow, no en tu máquina local
directamente -- por eso importa `src` y `banca` desde las rutas montadas
`/opt/airflow/curso-mlops/...` (ver el volumen del repo completo en
`docker-compose.yml`) en vez de rutas relativas, y usa el MLflow del
propio docker-compose (`http://mlflow:5000`) en vez de un archivo SQLite
local -- dos contenedores no deberían escribir concurrentemente sobre el
mismo archivo SQLite.

`src/pipeline.py` lee de `curated_banca.creditos_features` (Postgres) a
través del paquete `banca` de
`caso-A-banca/proyecto-analitico` -- este DAG necesita
esa bodega arriba y poblada (mismo `docker-compose`, ver el README de
ese proyecto para el generador y el ETL) además de Airflow, y necesita
que ya hayas completado el esqueleto de ese paquete (`src/banca/`).
"""
from __future__ import annotations

import sys
from datetime import datetime

from airflow.decorators import dag, task

RUTA_LAB_EN_CONTENEDOR = "/opt/airflow/curso-mlops/04-stack-tecnico/lab-nivel2-cicd"
RUTA_PAQUETE_BANCA_EN_CONTENEDOR = (
    "/opt/airflow/casos/caso-A-banca/proyecto-analitico/src"
)
for ruta in (RUTA_LAB_EN_CONTENEDOR, RUTA_PAQUETE_BANCA_EN_CONTENEDOR):
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

TRACKING_URI = "http://mlflow:5000"  # servicio `mlflow` del mismo docker-compose
PERIODO_TRAIN = "2022-Q4"
PERIODO_EVAL = "2023-Q4"


@dag(
    dag_id="reentrenamiento_scoring_crediticio",
    description=(
        "Nivel 2: entrena un challenger, lo compara contra el campeón vigente "
        "en el MLflow Model Registry, y lo promueve solo si supera el umbral "
        "definido en src/decision.py."
    ),
    start_date=datetime(2024, 1, 1),
    # None = solo disparo manual, pensado para el lab. En un caso real esto
    # sería una cadencia (ej. "@weekly") o un sensor de drift, como el que
    # construyes en lab-nivel3-gobernanza.
    schedule=None,
    catchup=False,
    tags=["nivel2", "caso-A-banca", "cicd"],
)
def reentrenamiento_scoring_crediticio():

    @task
    def validar_datos_disponibles() -> str:
        """Valida que la bodega (curated_banca.creditos_features) tenga filas
        para ambos periodos antes de entrenar nada -- si la bodega no está
        arriba o no se ha corrido el generador/ETL, esta tarea debe fallar
        aquí con un error claro, no a mitad del entrenamiento."""
        # TODO: importa cargar_datos (src.pipeline), cuenta filas de
        # PERIODO_TRAIN y PERIODO_EVAL, levanta ValueError si alguno está
        # vacío, y devuelve un mensaje de estado (str) para el log.
        raise NotImplementedError("TODO: implementar según las instrucciones del lab")

    @task
    def entrenar_challenger_task(validacion: str) -> dict:
        """Reusa `src.comparar_challenger.entrenar_y_registrar_challenger`."""
        # TODO: importa entrenar_y_registrar_challenger (src.comparar_challenger)
        # y llámalo con TRACKING_URI, PERIODO_TRAIN y PERIODO_EVAL.
        raise NotImplementedError("TODO: implementar según las instrucciones del lab")

    @task
    def comparar_y_decidir_task(resultado_challenger: dict) -> dict:
        """Reusa `src.comparar_challenger.comparar_y_decidir`."""
        # TODO: importa comparar_y_decidir (src.comparar_challenger) y
        # llámalo con resultado_challenger y TRACKING_URI.
        raise NotImplementedError("TODO: implementar según las instrucciones del lab")

    @task
    def notificar_resultado(decision: dict) -> None:
        """Simula la notificación (Slack/email/webhook) que en
        `lab-nivel3-gobernanza` sí se conecta a un canal real. Aquí basta
        con dejarlo en el log de la tarea -- visible en la UI de Airflow
        para cualquiera que revise la corrida."""
        # TODO: imprime un resumen legible de `decision` (promovido o no,
        # versión challenger/campeón previa, razón, métricas de ambos).
        raise NotImplementedError("TODO: implementar según las instrucciones del lab")

    validacion = validar_datos_disponibles()
    resultado_challenger = entrenar_challenger_task(validacion)
    decision = comparar_y_decidir_task(resultado_challenger)
    notificar_resultado(decision)


reentrenamiento_scoring_crediticio()
