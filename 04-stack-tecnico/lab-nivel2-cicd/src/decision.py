"""Regla de promoción campeón vs. challenger — el corazón del Nivel 2.

Deliberadamente NO depende de MLflow ni de ningún I/O: es una función
pura que recibe dos diccionarios de métricas y devuelve una decisión.
Esto es lo que la hace fácil de probar exhaustivamente en
`tests/test_decision.py` sin necesitar un tracking server ni entrenar
ningún modelo real -- exactamente el tipo de "testing automatizado de
modelos" que un pipeline de CI/CD debe poder ejecutar en segundos, en
cada corrida, antes de decidir si un modelo candidato reemplaza al que
está en producción.
"""
from __future__ import annotations

from dataclasses import dataclass

# Un challenger debe superar al campeón por más que ruido estadístico
# para justificar el riesgo operativo de un despliegue nuevo -- no basta
# con "ganó por 0.0003 de AUC en esta corrida".
MARGEN_MINIMO_ROC_AUC = 0.01

# Aunque el challenger gane en roc_auc, no se promueve si el recall cae
# por debajo de este piso: en scoring crediticio, recall bajo significa
# dejar pasar defaults reales -- el tipo de regresión que un solo
# indicador agregado (roc_auc) puede esconder. Ver Acto V del
# `caso-A-banca`: elegir estrategia no es solo "cuál
# métrica es más alta".
RECALL_MINIMO_ACEPTABLE = 0.01


@dataclass
class DecisionPromocion:
    promover: bool
    razon: str
    metrica_comparada: str = "roc_auc"
    delta_roc_auc: float | None = None


def decidir_promocion(
    metricas_campeon: dict[str, float] | None,
    metricas_challenger: dict[str, float],
    margen_minimo: float = MARGEN_MINIMO_ROC_AUC,
    recall_minimo: float = RECALL_MINIMO_ACEPTABLE,
) -> DecisionPromocion:
    """Decide si el challenger reemplaza al campeón vigente.

    Reglas, en orden:
    1. Si no hay campeón todavía (primer modelo del proyecto), se
       promueve directo -- no hay nada contra qué comparar.
    2. Si el challenger no alcanza el piso mínimo de recall, se rechaza
       sin importar qué tan bien le vaya en roc_auc (evita optimizar una
       sola métrica a costa de otra que el negocio también necesita).
    3. Se promueve solo si el roc_auc del challenger supera al del
       campeón por al menos `margen_minimo` (evita promover por ruido).
    """
    if metricas_campeon is None:
        return DecisionPromocion(
            promover=True,
            razon="No existe un modelo campeón previo: se promueve el primero disponible.",
        )

    if metricas_challenger["recall"] < recall_minimo:
        return DecisionPromocion(
            promover=False,
            razon=(
                f"Challenger rechazado: recall={metricas_challenger['recall']:.4f} "
                f"por debajo del piso mínimo aceptable ({recall_minimo})."
            ),
        )

    delta = metricas_challenger["roc_auc"] - metricas_campeon["roc_auc"]
    if delta >= margen_minimo:
        return DecisionPromocion(
            promover=True,
            razon=(
                f"Challenger promovido: roc_auc mejora en {delta:.4f} "
                f"(>= margen mínimo {margen_minimo})."
            ),
            delta_roc_auc=delta,
        )

    return DecisionPromocion(
        promover=False,
        razon=(
            f"Challenger rechazado: mejora de roc_auc ({delta:.4f}) no alcanza "
            f"el margen mínimo requerido ({margen_minimo}) para justificar el "
            "riesgo de reemplazar el modelo en producción."
        ),
        delta_roc_auc=delta,
    )
