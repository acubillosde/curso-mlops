"""Pruebas de la regla de promoción campeón vs. challenger.

Esto es el "testing automatizado de modelos" del Nivel 2: valida la
lógica de decisión en segundos, sin entrenar nada, para que el pipeline
de CI/CD (o el DAG de Airflow) pueda confiar en ella antes de tocar el
Model Registry real.
"""
import pytest

from src.decision import (
    MARGEN_MINIMO_ROC_AUC,
    RECALL_MINIMO_ACEPTABLE,
    decidir_promocion,
)


def test_promueve_si_no_hay_campeon_previo():
    decision = decidir_promocion(
        metricas_campeon=None,
        metricas_challenger={"roc_auc": 0.60, "recall": 0.02},
    )
    assert decision.promover is True
    assert "no existe" in decision.razon.lower()


def test_promueve_si_challenger_supera_margen_minimo():
    campeon = {"roc_auc": 0.70, "recall": 0.05}
    challenger = {"roc_auc": 0.70 + MARGEN_MINIMO_ROC_AUC + 0.001, "recall": 0.05}
    decision = decidir_promocion(campeon, challenger)
    assert decision.promover is True
    assert decision.delta_roc_auc == pytest.approx(MARGEN_MINIMO_ROC_AUC + 0.001)


def test_rechaza_si_mejora_no_alcanza_el_margen_minimo():
    campeon = {"roc_auc": 0.70, "recall": 0.05}
    # Mejora real pero menor al margen mínimo -- no debe promoverse.
    challenger = {"roc_auc": 0.70 + MARGEN_MINIMO_ROC_AUC / 2, "recall": 0.05}
    decision = decidir_promocion(campeon, challenger)
    assert decision.promover is False
    assert "margen mínimo" in decision.razon


def test_rechaza_si_challenger_es_peor():
    campeon = {"roc_auc": 0.75, "recall": 0.05}
    challenger = {"roc_auc": 0.60, "recall": 0.05}
    decision = decidir_promocion(campeon, challenger)
    assert decision.promover is False
    assert decision.delta_roc_auc < 0


def test_rechaza_por_recall_bajo_aunque_roc_auc_mejore_mucho():
    """El caso que un solo indicador agregado (roc_auc) escondería.

    Un challenger puede "ganar" en roc_auc y aun así ser inaceptable si
    su recall es tan bajo que en la práctica no detecta casi ningún
    default real -- justo la discusión del Acto V de caso-A-banca sobre
    elegir estrategia sin mirar una sola métrica.
    """
    campeon = {"roc_auc": 0.70, "recall": 0.05}
    challenger = {"roc_auc": 0.95, "recall": RECALL_MINIMO_ACEPTABLE / 2}
    decision = decidir_promocion(campeon, challenger)
    assert decision.promover is False
    assert "recall" in decision.razon.lower()


def test_empate_exacto_en_margen_minimo_se_promueve():
    """El umbral es un '>=', no un '>': se documenta el comportamiento
    exacto en el límite para que no cambie sin darse cuenta en un futuro
    refactor.
    """
    campeon = {"roc_auc": 0.70, "recall": 0.05}
    challenger = {"roc_auc": 0.70 + MARGEN_MINIMO_ROC_AUC, "recall": 0.05}
    decision = decidir_promocion(campeon, challenger)
    assert decision.promover is True
