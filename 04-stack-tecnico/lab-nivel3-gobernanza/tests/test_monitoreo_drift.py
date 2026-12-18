"""Pruebas del cálculo de PSI y su clasificación en niveles de alerta."""
import numpy as np
import pandas as pd
import pytest

from src.monitoreo_drift import (
    UMBRAL_PSI_CRITICO,
    UMBRAL_PSI_MODERADO,
    calcular_psi,
    clasificar_psi,
    generar_reporte_drift,
    hay_drift_critico,
)


@pytest.fixture
def rng():
    return np.random.default_rng(42)


def test_psi_es_casi_cero_entre_dos_muestras_de_la_misma_distribucion(rng):
    referencia = pd.Series(rng.normal(0, 1, 5000))
    actual = pd.Series(rng.normal(0, 1, 5000))
    psi = calcular_psi(referencia, actual)
    assert psi is not None
    assert psi < UMBRAL_PSI_MODERADO


def test_psi_detecta_un_corrimiento_fuerte_de_media(rng):
    referencia = pd.Series(rng.normal(0, 1, 5000))
    actual = pd.Series(rng.normal(3, 1, 5000))  # corrimiento de 3 desviaciones estándar
    psi = calcular_psi(referencia, actual)
    assert psi is not None
    assert psi >= UMBRAL_PSI_CRITICO


def test_psi_none_si_la_variable_no_tiene_variacion_suficiente():
    referencia = pd.Series([1] * 100)  # constante -- no se pueden formar 10 deciles
    actual = pd.Series([1] * 100)
    assert calcular_psi(referencia, actual) is None


def test_clasificar_psi_respeta_los_umbrales():
    assert clasificar_psi(0.05) == "estable"
    assert clasificar_psi(0.15) == "moderado"
    assert clasificar_psi(0.30) == "critico"
    assert clasificar_psi(None) == "no_evaluable"


def test_generar_reporte_drift_reproduce_los_numeros_del_caso_A(rng):
    """Ancla el reporte a los valores reales del Exhibit 1 de
    `caso-A-banca` -- si alguien cambia el dataset
    sintético sin querer, esta prueba debe fallar."""
    from src.pipeline import cargar_datos

    referencia = cargar_datos("2022-Q4")
    actual = cargar_datos("2023-Q4")
    reporte = generar_reporte_drift(referencia, actual)

    fila_score = reporte.set_index("variable").loc["score_buro_credito"]
    assert fila_score["psi"] == pytest.approx(1.274, abs=0.01)
    assert fila_score["nivel"] == "critico"
    assert hay_drift_critico(reporte) is True
