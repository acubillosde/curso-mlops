"""Feature engineering -- reexporta `banca.features.build_features`.

Hasta esta actualización, este módulo tenía su propia copia de
`feature_engineering`/`construir_matriz_features` (duplicada respecto a
`lab-nivel1-semiautomatizado/src/features.py`) que, además, usaba
`genero` como feature de entrada -- una variable que
`curated_banca.creditos_features` excluye explícitamente por gobierno
de datos (ver `infra-curso-mlops/infra/gobernanza-accesos.md`) precisamente porque es un
eje de discriminación. Ese código quedó así porque este lab leía un CSV
crudo (con todas las columnas) en vez de la bodega gobernada -- el mismo
vacío de "Fase 4" que
`caso-A-banca/proyecto-analitico` corrigió para el
caso. Ahora que `src/pipeline.py` lee de `curated_banca` a través de ese
paquete, mantener una copia local de `feature_engineering` habría
significado mantener DOS definiciones de qué es una feature válida --
una sin `genero` (la del paquete) y una con `genero` (la de este
archivo). Se reexporta en vez de reimplementar para que solo pueda
existir una respuesta a esa pregunta.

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


def feature_engineering(data):
    return _feature_engineering_pkg(data, _CONFIG)


def construir_matriz_features(data):
    return _construir_matriz_features_pkg(data, _CONFIG)
