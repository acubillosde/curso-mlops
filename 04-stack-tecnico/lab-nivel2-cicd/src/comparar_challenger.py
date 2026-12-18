"""Ciclo de reentrenamiento con comparación campeón vs. challenger.

Este módulo es el corazón del Nivel 2: entrena un modelo candidato, lo
compara contra el modelo vigente en el MLflow Model Registry (alias
`campeon`, el mismo que dejaste configurado en
`lab-nivel1-semiautomatizado`), y promueve automáticamente el challenger
solo si supera el umbral definido en `src/decision.py`.

Se expone en dos funciones separables -- `entrenar_y_registrar_challenger`
y `comparar_y_decidir` -- en vez de una sola, para que un orquestador como
Airflow pueda ejecutarlas como dos tareas independientes conectadas por
XCom (ver `dags/dag_reentrenamiento_scoring.py`), en vez de un solo
bloque monolítico. `ejecutar_ciclo_reentrenamiento` las encadena para los
casos donde no hace falta esa separación (CI, línea de comandos).

Lo invocan, sin cambios en la lógica, los tres orquestadores de este lab:

- `dags/dag_reentrenamiento_scoring.py` (Airflow, disparado por cadencia
  o manualmente).
- `azure_ml_pipeline_referencia.py` (equivalente documentado para Azure
  ML Pipelines -- no requiere ejecutarse para completar el lab).
- `.github/workflows/ci-lab-nivel2-cicd.yml` (como gate de un PR: si el
  challenger no mejora, el pipeline lo deja registrado pero sin
  promover, y lo informa en el log del job).

Uso:
    cd 04-stack-tecnico/lab-nivel2-cicd
    python -m src.comparar_challenger
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import mlflow
import mlflow.sklearn
from mlflow.exceptions import MlflowException
from mlflow.tracking import MlflowClient

from src.decision import decidir_promocion
from src.pipeline import entrenar_campeon_inicial, entrenar_challenger, evaluar

NOMBRE_EXPERIMENTO = "scoring-crediticio-banca-nivel2"
NOMBRE_MODELO_REGISTRO = "scoring-crediticio-banca"
ALIAS_CAMPEON = "campeon"
RUTA_DECISIONES = Path(__file__).resolve().parent.parent / "decisiones_promocion.jsonl"


def entrenar_y_registrar_challenger(
    tracking_uri: str = "sqlite:///mlflow.db",
    periodo_train: str = "2022-Q4",
    periodo_eval: str = "2023-Q4",
) -> dict:
    """Tarea 1 del pipeline: entrena el candidato y lo registra (sin
    promoverlo todavía) en el Model Registry.

    Devuelve solo tipos serializables en JSON (run_id, version, métricas)
    -- lo que puede viajar por XCom de Airflow sin problema. El objeto
    del modelo en sí nunca sale de esta función: vive en el artifact
    store de MLflow, no en la base de datos de metadata de Airflow.
    """
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(NOMBRE_EXPERIMENTO)

    with mlflow.start_run(run_name=f"challenger-{periodo_train}") as run:
        mlflow.log_param("modelo", "GradientBoostingClassifier")
        mlflow.log_param("periodo_train", periodo_train)
        mlflow.log_param("periodo_eval", periodo_eval)

        modelo_challenger = entrenar_challenger(periodo_train=periodo_train)
        metricas_challenger = evaluar(modelo_challenger, periodo_eval=periodo_eval)
        for k, v in metricas_challenger.items():
            mlflow.log_metric(f"challenger_{k}", v)

        mlflow.sklearn.log_model(
            modelo_challenger, name="modelo", serialization_format="cloudpickle"
        )
        resultado_registro = mlflow.register_model(
            f"runs:/{run.info.run_id}/modelo", NOMBRE_MODELO_REGISTRO
        )
        run_id = run.info.run_id

    return {
        "run_id": run_id,
        "version_challenger": resultado_registro.version,
        "metricas_challenger": metricas_challenger,
        "periodo_eval": periodo_eval,
    }


def _obtener_metricas_campeon_vigente(
    client: MlflowClient, periodo_eval: str
) -> tuple[dict[str, float] | None, str | None]:
    """Si hay un campeón registrado, lo carga y lo reevalúa en caliente
    sobre `periodo_eval` (no confía en métricas logueadas hace tiempo con
    una versión distinta del código de evaluación)."""
    try:
        version_campeon = client.get_model_version_by_alias(
            NOMBRE_MODELO_REGISTRO, ALIAS_CAMPEON
        )
    except MlflowException:
        return None, None

    modelo_campeon = mlflow.sklearn.load_model(
        f"models:/{NOMBRE_MODELO_REGISTRO}@{ALIAS_CAMPEON}"
    )
    metricas = evaluar(modelo_campeon, periodo_eval=periodo_eval)
    return metricas, version_campeon.version


def comparar_y_decidir(
    resultado_challenger: dict,
    tracking_uri: str = "sqlite:///mlflow.db",
) -> dict:
    """Tarea 2 del pipeline: compara el challenger (recibido como el
    dict que devolvió `entrenar_y_registrar_challenger`, típicamente vía
    XCom) contra el campeón vigente, decide, y promueve si corresponde.
    """
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)

    periodo_eval = resultado_challenger["periodo_eval"]
    metricas_challenger = resultado_challenger["metricas_challenger"]
    version_challenger = resultado_challenger["version_challenger"]
    run_id = resultado_challenger["run_id"]

    metricas_campeon, version_campeon = _obtener_metricas_campeon_vigente(
        client, periodo_eval
    )

    decision = decidir_promocion(metricas_campeon, metricas_challenger)

    client.set_tag(run_id, "decision_promocion", str(decision.promover))
    client.set_tag(run_id, "razon_decision", decision.razon)
    client.set_tag(run_id, "version_campeon_comparada", version_campeon)

    if decision.promover:
        client.set_registered_model_alias(
            name=NOMBRE_MODELO_REGISTRO,
            alias=ALIAS_CAMPEON,
            version=version_challenger,
        )

    resumen = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "version_challenger": version_challenger,
        "version_campeon_previa": version_campeon,
        "metricas_campeon": metricas_campeon,
        "metricas_challenger": metricas_challenger,
        "promovido": decision.promover,
        "razon": decision.razon,
    }
    _registrar_decision(resumen)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return resumen


def _registrar_decision(resumen: dict) -> None:
    """Deja un log append-only de cada ciclo de reentrenamiento -- el
    insumo más simple posible de auditoría de gobernanza (ver
    `lab-nivel3-gobernanza`, que construye el rollback automático y el
    reporte de explicabilidad sobre el mismo tipo de registro)."""
    with open(RUTA_DECISIONES, "a", encoding="utf-8") as f:
        f.write(json.dumps(resumen, ensure_ascii=False) + "\n")


def ejecutar_ciclo_reentrenamiento(
    tracking_uri: str = "sqlite:///mlflow.db",
    periodo_train: str = "2022-Q4",
    periodo_eval: str = "2023-Q4",
) -> dict:
    """Encadena las dos tareas para uso en CI o línea de comandos, donde
    no hace falta la granularidad de un DAG."""
    resultado_challenger = entrenar_y_registrar_challenger(
        tracking_uri=tracking_uri, periodo_train=periodo_train, periodo_eval=periodo_eval
    )
    return comparar_y_decidir(resultado_challenger, tracking_uri=tracking_uri)


def sembrar_campeon_inicial(tracking_uri: str = "sqlite:///mlflow.db") -> None:
    """Utilidad de bootstrap: registra un primer campeón para que la
    comparación tenga contra qué medirse. Un pipeline real no necesita
    esto -- lo usarías una sola vez, al arrancar el proyecto (o lo
    resuelve la regla 1 de `decidir_promocion`, que promueve directo si
    no hay campeón previo)."""
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(NOMBRE_EXPERIMENTO)
    with mlflow.start_run(run_name="campeon-inicial"):
        modelo = entrenar_campeon_inicial()
        mlflow.sklearn.log_model(modelo, name="modelo", serialization_format="cloudpickle")
        run_id = mlflow.active_run().info.run_id
    resultado = mlflow.register_model(f"runs:/{run_id}/modelo", NOMBRE_MODELO_REGISTRO)
    MlflowClient(tracking_uri=tracking_uri).set_registered_model_alias(
        NOMBRE_MODELO_REGISTRO, ALIAS_CAMPEON, resultado.version
    )
    print(f"Campeón inicial registrado: versión {resultado.version}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracking-uri", default="sqlite:///mlflow.db")
    parser.add_argument("--periodo-train", default="2022-Q4")
    parser.add_argument("--periodo-eval", default="2023-Q4")
    args = parser.parse_args()
    ejecutar_ciclo_reentrenamiento(
        tracking_uri=args.tracking_uri,
        periodo_train=args.periodo_train,
        periodo_eval=args.periodo_eval,
    )


if __name__ == "__main__":
    main()
