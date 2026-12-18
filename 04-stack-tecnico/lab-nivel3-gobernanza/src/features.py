"""Feature engineering -- reexporta `banca.features.build_features`.

Hasta esta actualización, este módulo tenía su propia copia de
`feature_engineering`/`construir_matriz_features` (duplicada respecto a
`lab-nivel1-semiautomatizado` y `lab-nivel2-cicd`) que usaba `genero`
como feature de entrada -- una variable que
`curated_banca.creditos_features` excluye explícitamente por gobierno
de datos (ver `infra-curso-mlops/infra/gobernanza-accesos.md`) precisamente por ser un eje
de discriminación. Es un hallazgo particularmente relevante para ESTE
lab: si el reporte de explicabilidad (`reporte_explicabilidad.py`)
hubiera seguido mostrando "Género" como una de las tres razones no
técnicas de una decisión de crédito, habría sido una violación visible
de la propia política de gobernanza que este lab enseña a monitorear.

Se reexporta desde
`caso-A-banca/proyecto-analitico` -- la definición
canónica del caso -- en vez de mantener una tercera copia. `src/pipeline.py`
sigue leyendo el CSV de `datasets-sinteticos/` sin cambios (este lab
sigue siendo ejecutable de forma independiente, sin bodega).

Requiere tener instalado el paquete `banca` en modo editable:

    pip install -e ../../../caso-A-banca-estudiante/proyecto-analitico
"""
from __future__ import annotations

from banca.config import cargar_config
from banca.features.build_features import (
    TARGET,
    columnas_features,
    construir_matriz_features as _construir_matriz_features_pkg,
    feature_engineering as _feature_engineering_pkg,
)

_CONFIG = cargar_config()

FEATURES = columnas_features(_CONFIG)

# Nombres legibles para el reporte de explicabilidad (Acto II/V de
# caso-A-banca: "tres razones en lenguaje no técnico", no un nombre de
# columna crudo). Sin entrada para "genero_cod": ya no es una feature.
NOMBRES_LEGIBLES = {
    "edad": "Edad del solicitante",
    "nivel_educativo_cod": "Nivel educativo",
    "tipo_empleo_cod": "Tipo de empleo",
    "antiguedad_laboral_meses": "Antigüedad laboral",
    "ingresos_mensuales": "Ingresos mensuales",
    "gastos_mensuales_estimados": "Gastos mensuales estimados",
    "ratio_deuda_ingreso": "Relación deuda/ingreso",
    "num_creditos_activos": "Número de créditos activos",
    "num_productos_bancarios": "Número de productos bancarios",
    "historial_pagos_atrasados_12m": "Pagos atrasados en los últimos 12 meses",
    "peor_mora_dias": "Peor mora histórica (días)",
    "score_buro_credito": "Score de buró de crédito",
    "monto_solicitado": "Monto solicitado",
    "plazo_meses": "Plazo del crédito (meses)",
    "tasa_interes_anual": "Tasa de interés anual",
}


def feature_engineering(data):
    return _feature_engineering_pkg(data, _CONFIG)


def construir_matriz_features(data):
    return _construir_matriz_features_pkg(data, _CONFIG)
