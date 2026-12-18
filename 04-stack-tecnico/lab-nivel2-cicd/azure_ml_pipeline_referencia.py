# flake8: noqa
# Archivo de referencia/documentacion (ver docstring) -- contiene una
# tabla comparativa y pseudocodigo ilustrativo con lineas largas a
# proposito; no forma parte del pipeline que el CI del lab valida
# (.github/workflows/ci-lab-nivel2-cicd.yml solo lintea src/ y tests/).
"""Equivalente de referencia en Azure ML Pipelines (SDK v2).

┌──────────────────────────────────────────────────────────────────────┐
│ ESTE ARCHIVO ES SOLO DOCUMENTACIÓN. No es necesario ejecutarlo para   │
│ completar el lab, y requiere una suscripción de Azure (el curso NO    │
│ exige eso -- ver "Requisitos previos" en el README raíz del repo).    │
│ El lab se completa con `dags/dag_reentrenamiento_scoring.py`, que     │
│ corre 100% local con el docker-compose de `infra-curso-mlops/infra/docker`.             │
└──────────────────────────────────────────────────────────────────────┘

Por qué existe este archivo
----------------------------
El README raíz del curso menciona Azure ML Pipelines como alternativa de
orquestación para el Nivel 2 (junto a Airflow), y varios estudiantes del
curso trabajan en organizaciones que ya usan Azure. Este archivo muestra
la traducción 1:1 de los tres pasos del DAG de Airflow a componentes de
Azure ML, para que puedas reconocer la equivalencia conceptual entre
ambos orquestadores -- el pipeline es el mismo, solo cambia quién lo
ejecuta y dónde vive el registro de modelos.

| Concepto                          | Airflow (`dags/dag_...py`)        | Azure ML (este archivo)                  |
|------------------------------------|------------------------------------|-------------------------------------------|
| Orquestador                        | Scheduler + LocalExecutor          | Azure ML Pipeline (managed compute)        |
| Unidad de trabajo                  | `@task` (función Python)           | `command` component (contenedor)           |
| Paso de datos entre tareas         | XCom (JSON en la base de Airflow)  | `Output`/`Input` de tipo `uri_file`/`json` |
| Registro de modelos                | MLflow Model Registry (`mlflow:5000`) | MLflow Model Registry (Azure ML lo integra de forma nativa: cada workspace de Azure ML expone un tracking server de MLflow compatible) |
| Disparo                            | Manual o `schedule=` del DAG       | Manual, `JobSchedule`, o evento de Azure Event Grid |
| Cómputo                            | El contenedor de Airflow (LocalExecutor) | Un compute cluster de Azure ML (escala a 0 nodos cuando no hay jobs) |

La ventaja real de Azure ML Pipelines frente a este Airflow local no es
conceptual -- es operativa: cómputo administrado que escala solo cuando
hay trabajo, integración nativa con Azure Key Vault para secretos, y un
tracking de MLflow que no necesitas levantar tú mismo (el workspace de
Azure ML ya expone uno). El costo de esa ventaja es depender de una
suscripción cloud, que es exactamente lo que este curso evita como
requisito obligatorio.

Instalación (si quieres probarlo con una suscripción propia):
    pip install azure-ai-ml azure-identity
"""
from __future__ import annotations

# Importes de Azure ML SDK v2 -- comentados porque este archivo no se
# ejecuta como parte del lab. Descoméntalos si tienes una suscripción de
# Azure y quieres adaptarlo.
#
# from azure.ai.ml import Input, MLClient, Output, command, dsl
# from azure.ai.ml.entities import Environment
# from azure.identity import DefaultAzureCredential


def construir_pipeline_referencia():
    """Boceto de la definición del pipeline -- no se invoca en el lab.

    Muestra cómo los mismos tres pasos del DAG de Airflow
    (`entrenar_challenger_task`, `comparar_y_decidir_task`,
    `notificar_resultado`) se expresarían como componentes de Azure ML
    encadenados con `dsl.pipeline`.
    """
    codigo_referencia = '''
    # --- 1. Definir el entorno de ejecución (equivalente a la imagen de
    #        infra-curso-mlops/infra/docker/Dockerfile + requirements.txt) ---
    entorno = Environment(
        name="scoring-crediticio-nivel2",
        conda_file="environment.yml",  # mismas deps que infra-curso-mlops/infra/docker/requirements.txt
        image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu20.04",
    )

    # --- 2. Definir cada paso como un componente reutilizable ---
    entrenar_challenger_component = command(
        name="entrenar_challenger",
        display_name="Entrenar modelo challenger",
        inputs={"periodo_train": Input(type="string"), "periodo_eval": Input(type="string")},
        outputs={"resultado": Output(type="uri_file")},
        code="./src",  # el mismo codigo de src/pipeline.py y src/comparar_challenger.py
        command=(
            "python -c \\"from comparar_challenger import entrenar_y_registrar_challenger; "
            "import json; "
            "r = entrenar_y_registrar_challenger(tracking_uri='azureml://', "
            "periodo_train='${{inputs.periodo_train}}', periodo_eval='${{inputs.periodo_eval}}'); "
            "json.dump(r, open('${{outputs.resultado}}', 'w'))\\""
        ),
        environment=entorno,
    )

    comparar_y_decidir_component = command(
        name="comparar_y_decidir",
        display_name="Comparar contra campeon vigente y decidir promocion",
        inputs={"resultado_challenger": Input(type="uri_file")},
        outputs={"decision": Output(type="uri_file")},
        code="./src",
        command=(
            "python -c \\"from comparar_challenger import comparar_y_decidir; "
            "import json; "
            "rc = json.load(open('${{inputs.resultado_challenger}}')); "
            "d = comparar_y_decidir(rc, tracking_uri='azureml://'); "
            "json.dump(d, open('${{outputs.decision}}', 'w'))\\""
        ),
        environment=entorno,
    )

    # --- 3. Encadenar los componentes en un pipeline (dsl.pipeline) ---
    @dsl.pipeline(
        display_name="reentrenamiento_scoring_crediticio",
        description="Equivalente Azure ML del DAG de Airflow de este lab.",
    )
    def pipeline_reentrenamiento(periodo_train: str = "2022-Q4", periodo_eval: str = "2023-Q4"):
        paso_1 = entrenar_challenger_component(periodo_train=periodo_train, periodo_eval=periodo_eval)
        paso_2 = comparar_y_decidir_component(resultado_challenger=paso_1.outputs.resultado)
        return {"decision_final": paso_2.outputs.decision}

    # --- 4. Enviar el job a un compute cluster administrado ---
    ml_client = MLClient.from_config(credential=DefaultAzureCredential())
    job = ml_client.jobs.create_or_update(
        pipeline_reentrenamiento(),
        experiment_name="scoring-crediticio-banca-nivel2",
    )
    '''
    return codigo_referencia


if __name__ == "__main__":
    print(__doc__)
    print(
        "\nEste archivo es de referencia -- no ejecuta ningún pipeline real. "
        "Ver docstring del módulo y de construir_pipeline_referencia()."
    )
