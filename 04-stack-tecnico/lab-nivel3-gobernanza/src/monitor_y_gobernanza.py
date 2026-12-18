"""Punto de entrada único del Nivel 3: drift + rollback + explicabilidad.

Encadena, en un solo ciclo de monitoreo, los tres módulos de este lab:

1. `monitoreo_drift` — ¿cambió la distribución de los datos de entrada?
2. `rollback` — ¿se degradó el desempeño real del campeón vigente lo
   suficiente como para revertirlo automáticamente?
3. `reporte_explicabilidad` — genera (siempre, haya o no drift/rollback)
   el reporte de explicabilidad del modelo que quede como campeón al
   final del ciclo, para que exista evidencia de cumplimiento
   actualizada en todo momento, no solo cuando algo sale mal.

Este es el script que dispara el cron de
`.github/workflows/ci-lab-nivel3-gobernanza.yml`, simulando el
"monitoreo automatizado" que en una organización real correría con una
cadencia definida (diaria, semanal) sin intervención humana.

Uso:
    cd 04-stack-tecnico/lab-nivel3-gobernanza
    python -m src.monitor_y_gobernanza
"""
from __future__ import annotations

import argparse

import mlflow
import mlflow.sklearn
from mlflow.exceptions import MlflowException
from mlflow.tracking import MlflowClient

from src.alertas import enviar_alerta
from src.monitoreo_drift import generar_reporte_drift, hay_drift_critico
from src.pipeline import cargar_datos, entrenar_campeon_inicial
from src.reporte_explicabilidad import generar_reporte
from src.rollback import ALIAS_CAMPEON, NOMBRE_MODELO_REGISTRO, ejecutar_monitoreo_y_rollback


def _asegurar_campeon(tracking_uri: str) -> None:
    """Bootstrap: si este lab se corre de forma aislada (sin haber hecho
    lab-nivel1 o lab-nivel2 antes), siembra un primer campeón para que
    haya algo que monitorear."""
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)
    try:
        client.get_model_version_by_alias(NOMBRE_MODELO_REGISTRO, ALIAS_CAMPEON)
        return
    except MlflowException:
        pass

    mlflow.set_experiment("scoring-crediticio-banca-nivel3")
    with mlflow.start_run(run_name="campeon-bootstrap-nivel3"):
        modelo = entrenar_campeon_inicial()
        mlflow.sklearn.log_model(modelo, name="modelo", serialization_format="cloudpickle")
        run_id = mlflow.active_run().info.run_id
    resultado = mlflow.register_model(f"runs:/{run_id}/modelo", NOMBRE_MODELO_REGISTRO)
    client.set_registered_model_alias(NOMBRE_MODELO_REGISTRO, ALIAS_CAMPEON, resultado.version)
    enviar_alerta(
        f"Bootstrap: no había campeón registrado, se sembró la versión {resultado.version}.",
        nivel="info",
    )


def ejecutar_ciclo_completo(
    tracking_uri: str = "sqlite:///mlflow.db",
    periodo_referencia: str = "2022-Q4",
    periodo_actual: str = "2023-Q4",
) -> dict:
    """Orquesta, en un solo ciclo, los tres módulos ya implementados de este
    lab (`monitoreo_drift`, `rollback`, `reporte_explicabilidad`) -- el
    ejercicio de este lab es esta orquestación, no los módulos en sí
    (ya están completos y testeados en `tests/`).

    TODO (estudiante), en orden:
    1. Asegura que haya un campeón (`_asegurar_campeon`, ya implementada).
    2. Monitoreo de drift: carga los dos periodos con `cargar_datos`, genera
       el reporte con `generar_reporte_drift`, decide si hay drift crítico
       con `hay_drift_critico`, y envía una alerta con `enviar_alerta`
       (nivel "critico" con las variables críticas si lo hay, "info" si no).
    3. Rollback: llama `ejecutar_monitoreo_y_rollback` con los mismos
       periodos -- esta función ya decide y ejecuta el rollback si
       corresponde.
    4. Explicabilidad: carga el campeón VIGENTE (post-rollback, vía
       `MlflowClient.get_model_version_by_alias` + `mlflow.sklearn.load_model`)
       y genera su reporte con `generar_reporte`.
    5. Devuelve un diccionario con `drift_critico`, `reporte_drift` (como
       lista de registros), `resultado_rollback`, `version_campeon_final`
       y `ruta_reporte_explicabilidad` (como string).
    """
    raise NotImplementedError("TODO: implementar según las instrucciones del lab")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracking-uri", default="sqlite:///mlflow.db")
    parser.add_argument("--periodo-referencia", default="2022-Q4")
    parser.add_argument("--periodo-actual", default="2023-Q4")
    args = parser.parse_args()

    resultado = ejecutar_ciclo_completo(
        tracking_uri=args.tracking_uri,
        periodo_referencia=args.periodo_referencia,
        periodo_actual=args.periodo_actual,
    )
    print()
    print("=" * 70)
    print(f"Campeón vigente al final del ciclo: versión {resultado['version_campeon_final']}")
    print(f"Drift crítico detectado: {resultado['drift_critico']}")
    print(f"Rollback ejecutado: {resultado['resultado_rollback'].get('rollback_ejecutado')}")
    print(f"Reporte de explicabilidad: {resultado['ruta_reporte_explicabilidad']}")
    print("=" * 70)


if __name__ == "__main__":
    main()
