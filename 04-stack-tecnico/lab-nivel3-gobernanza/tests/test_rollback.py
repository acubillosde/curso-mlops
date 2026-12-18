"""Pruebas de la regla de rollback (función pura, sin MLflow).

Cubre los dos caminos de disparo por separado -- degradación de roc_auc
y piso de recall -- para que cada uno se pueda razonar de forma aislada,
sin depender de qué tan dramático (o no) resulte el drift real del
dataset del curso (ver README de este lab para la diferencia entre lo
que prueban estos tests y lo que arroja `ejecutar_monitoreo_y_rollback`
con los datos reales).
"""
import pytest

from src.rollback import (
    PISO_MINIMO_RECALL,
    UMBRAL_DEGRADACION_ROC_AUC,
    decidir_rollback,
)


def test_no_dispara_si_todo_esta_estable():
    referencia = {"roc_auc": 0.75, "recall": 0.20}
    actual = {"roc_auc": 0.74, "recall": 0.18}
    decision = decidir_rollback(referencia, actual)
    assert decision.rollback is False


def test_dispara_por_degradacion_de_roc_auc():
    referencia = {"roc_auc": 0.80, "recall": 0.20}
    actual = {"roc_auc": 0.80 - UMBRAL_DEGRADACION_ROC_AUC - 0.01, "recall": 0.20}
    decision = decidir_rollback(referencia, actual)
    assert decision.rollback is True
    assert "roc_auc cayó" in decision.razon


def test_dispara_por_piso_de_recall_aunque_roc_auc_este_estable():
    """El caso real que motivó agregar esta segunda condición: roc_auc
    casi no cambia, pero el recall colapsa por debajo del piso de
    negocio."""
    referencia = {"roc_auc": 0.75, "recall": 0.00}
    actual = {"roc_auc": 0.749, "recall": PISO_MINIMO_RECALL - 0.001}
    decision = decidir_rollback(referencia, actual)
    assert decision.rollback is True
    assert "piso mínimo de negocio" in decision.razon


def test_no_dispara_si_recall_esta_justo_en_el_piso():
    referencia = {"roc_auc": 0.75, "recall": 0.10}
    actual = {"roc_auc": 0.749, "recall": PISO_MINIMO_RECALL}
    decision = decidir_rollback(referencia, actual)
    assert decision.rollback is False


def test_delta_roc_auc_se_reporta_incluso_sin_rollback():
    referencia = {"roc_auc": 0.75, "recall": 0.10}
    actual = {"roc_auc": 0.72, "recall": 0.10}  # delta bajo umbral, recall sobre el piso
    decision = decidir_rollback(referencia, actual)
    assert decision.rollback is False
    assert decision.delta_roc_auc == pytest.approx(0.03)
