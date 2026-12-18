"""Rollback automático ante degradación de desempeño.

Simula el escenario de `01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md`
(sección 2.2, concept drift): el ground truth de crédito llega con
retraso (hay que esperar a que se cumplan los 90 días de mora). Este
módulo evalúa al campeón vigente contra el mundo que conocía al momento
de entrenar (`2022-Q4`, su "referencia") y contra el mundo real que
enfrenta ahora que ya hay ground truth disponible (`2023-Q4`, su
"actual") -- exactamente como se enteraría un equipo de riesgo en la
vida real, con meses de retraso.

Se dispara rollback si se cumple **cualquiera** de dos condiciones --la
misma lección de "no confiar en un solo indicador" de
`lab-nivel2-cicd/src/decision.py`, aplicada ahora al monitoreo en vez de
a la promoción:

1. **Degradación relativa de `roc_auc`** frente a la referencia: el
   modelo perdió capacidad de discriminación frente al mundo que conocía.
2. **Piso absoluto de `recall`**: incluso si el `roc_auc` se mantiene
   estable, si el modelo está detectando muy pocos defaults reales en
   términos absolutos, no está cumpliendo su propósito de negocio --
   pase lo que pase con su ranking interno.

Esta segunda condición existe porque, en el dataset de este curso, el
`roc_auc` del scorecard simple apenas cambia entre `2022-Q4` y
`2023-Q4` (ver README de este lab) mientras que su `recall` colapsa --
exactamente el escenario que
`01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md` (sección 2.3)
describe como "la combinación más peligrosa": un indicador agregado que
no alcanza a mostrar que el modelo ya está tomando peores decisiones.

Cuando se dispara, se revierte el alias `campeon` a la versión
inmediatamente anterior en el Model Registry -- sin esperar a que una
persona lo note y lo decida a mano.
"""
from __future__ import annotations

from dataclasses import dataclass

import mlflow
import mlflow.sklearn
from mlflow.exceptions import MlflowException
from mlflow.tracking import MlflowClient

from src.alertas import enviar_alerta
from src.pipeline import evaluar

NOMBRE_MODELO_REGISTRO = "scoring-crediticio-banca"
ALIAS_CAMPEON = "campeon"

# Una caída de más de 5 puntos de roc_auc entre el mundo de entrenamiento
# y el mundo real (una vez llega el ground truth) se considera
# degradación suficiente para actuar sin esperar aprobación humana previa
# -- la aprobación humana ocurre DESPUÉS, revisando el rollback ya hecho
# (ver Acto V / RACI de caso-A-banca: el Comité de Riesgo de Modelo
# revisa, no aprueba en el momento cada reentreno).
UMBRAL_DEGRADACION_ROC_AUC = 0.05

# Piso de negocio, independiente de cualquier referencia histórica: un
# modelo que en el mundo actual detecta menos del 5% de los defaults
# reales no está cumpliendo su propósito, sin importar qué tan estable
# se vea su roc_auc.
PISO_MINIMO_RECALL = 0.05


@dataclass
class DecisionRollback:
    rollback: bool
    razon: str
    delta_roc_auc: float


def decidir_rollback(
    metricas_referencia: dict[str, float],
    metricas_actual: dict[str, float],
    umbral_degradacion_roc_auc: float = UMBRAL_DEGRADACION_ROC_AUC,
    piso_minimo_recall: float = PISO_MINIMO_RECALL,
) -> DecisionRollback:
    """Función pura -- ver `tests/test_rollback.py` para los casos de borde."""
    delta = metricas_referencia["roc_auc"] - metricas_actual["roc_auc"]

    if delta >= umbral_degradacion_roc_auc:
        return DecisionRollback(
            rollback=True,
            razon=(
                f"roc_auc cayó {delta:.4f} frente a la referencia "
                f"(umbral: {umbral_degradacion_roc_auc}). Se dispara rollback."
            ),
            delta_roc_auc=delta,
        )

    if metricas_actual["recall"] < piso_minimo_recall:
        return DecisionRollback(
            rollback=True,
            razon=(
                f"recall actual ({metricas_actual['recall']:.4f}) por debajo del "
                f"piso mínimo de negocio ({piso_minimo_recall}), aunque roc_auc se "
                f"mantenga estable (delta={delta:.4f}). El modelo casi no está "
                "detectando defaults reales -- se dispara rollback."
            ),
            delta_roc_auc=delta,
        )

    return DecisionRollback(
        rollback=False,
        razon=(
            f"Degradación de roc_auc ({delta:.4f}) y recall actual "
            f"({metricas_actual['recall']:.4f}) dentro de rangos aceptables."
        ),
        delta_roc_auc=delta,
    )


def _version_anterior_disponible(client: MlflowClient, version_actual: str) -> str | None:
    """Busca, entre todas las versiones registradas, la más reciente que
    sea anterior a la vigente -- el objetivo de rollback."""
    versiones = client.search_model_versions(f"name='{NOMBRE_MODELO_REGISTRO}'")
    anteriores = [v for v in versiones if int(v.version) < int(version_actual)]
    if not anteriores:
        return None
    return max(anteriores, key=lambda v: int(v.version)).version


def ejecutar_monitoreo_y_rollback(
    tracking_uri: str = "sqlite:///mlflow.db",
    periodo_referencia: str = "2022-Q4",
    periodo_actual: str = "2023-Q4",
) -> dict:
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)

    try:
        version_campeon = client.get_model_version_by_alias(
            NOMBRE_MODELO_REGISTRO, ALIAS_CAMPEON
        )
    except MlflowException:
        enviar_alerta(
            "No hay un modelo campeón registrado todavía -- nada que monitorear. "
            "Corre lab-nivel1-semiautomatizado o lab-nivel2-cicd primero.",
            nivel="advertencia",
        )
        return {"rollback": False, "razon": "sin_campeon_registrado"}

    modelo_campeon = mlflow.sklearn.load_model(
        f"models:/{NOMBRE_MODELO_REGISTRO}@{ALIAS_CAMPEON}"
    )
    metricas_referencia = evaluar(modelo_campeon, periodo_eval=periodo_referencia)
    metricas_actual = evaluar(modelo_campeon, periodo_eval=periodo_actual)

    decision = decidir_rollback(metricas_referencia, metricas_actual)

    resultado = {
        "version_evaluada": version_campeon.version,
        "metricas_referencia": metricas_referencia,
        "metricas_actual": metricas_actual,
        "rollback_ejecutado": False,
        "razon": decision.razon,
    }

    if not decision.rollback:
        enviar_alerta(
            f"Campeón v{version_campeon.version} dentro de rango esperado "
            f"({decision.razon})",
            nivel="info",
            contexto=resultado,
        )
        return resultado

    version_objetivo = _version_anterior_disponible(client, version_campeon.version)
    if version_objetivo is None:
        enviar_alerta(
            f"Campeón v{version_campeon.version} degradado ({decision.razon}) pero "
            "no existe una versión anterior a la cual revertir. Se requiere "
            "intervención humana inmediata -- no hay rollback automático posible.",
            nivel="critico",
            contexto=resultado,
        )
        return resultado

    client.set_registered_model_alias(
        name=NOMBRE_MODELO_REGISTRO, alias=ALIAS_CAMPEON, version=version_objetivo
    )
    resultado["rollback_ejecutado"] = True
    resultado["version_restaurada"] = version_objetivo

    enviar_alerta(
        f"ROLLBACK AUTOMÁTICO: campeón v{version_campeon.version} degradado "
        f"({decision.razon}). Se restauró la versión {version_objetivo}.",
        nivel="critico",
        contexto=resultado,
    )
    return resultado
