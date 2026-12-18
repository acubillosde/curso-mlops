"""Funciones de datos/entrenamiento reutilizadas por Airflow, Azure ML y CI.

Mantener esta lógica separada de `comparar_challenger.py` es lo que
permite que el mismo código se invoque desde tres orquestadores distintos
(un DAG de Airflow, un pipeline de Azure ML, o un job de GitHub Actions)
sin duplicar la lógica de negocio -- solo cambia quién la dispara y con
qué cadencia.

`cargar_datos` lee de `curated_banca.creditos_features` en Postgres (rol
`data_scientist_banca`) a través de
`caso-A-banca/proyecto-analitico` -- ya no de un CSV
propio de este lab. Requiere la bodega arriba y poblada (ver el README
de ese proyecto) y el paquete `banca` instalado:

    pip install -e ../../../caso-A-banca-estudiante/proyecto-analitico
"""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score

from banca.config import cargar_config
from banca.data.loader import cargar_creditos_features

from src.features import construir_matriz_features

_CONFIG = cargar_config()


def cargar_datos(periodo: str) -> pd.DataFrame:
    return cargar_creditos_features(_CONFIG, periodo=periodo)


def entrenar_campeon_inicial(periodo_train: str = "2022-Q4") -> LogisticRegression:
    """El modelo "de siempre": regresión logística simple (Estrategia A
    del Acto V de `caso-A-banca` -- rápida y explicable)."""
    df_train = cargar_datos(periodo_train)
    X, y = construir_matriz_features(df_train)
    modelo = LogisticRegression(C=1.0, max_iter=2000)
    modelo.fit(X, y)
    return modelo


def entrenar_challenger(periodo_train: str = "2022-Q4") -> GradientBoostingClassifier:
    """El modelo candidato: gradient boosting (Estrategia B -- alto
    desempeño), representando el tipo de mejora que un pipeline de
    reentrenamiento evaluaría periódicamente contra el campeón vigente."""
    df_train = cargar_datos(periodo_train)
    X, y = construir_matriz_features(df_train)
    modelo = GradientBoostingClassifier(random_state=42)
    modelo.fit(X, y)
    return modelo


def evaluar(modelo, periodo_eval: str = "2023-Q4") -> dict[str, float]:
    """Evalúa cualquier modelo sklearn-compatible sobre un periodo dado.

    Se usa tanto para el campeón como para el challenger, sobre el MISMO
    periodo de evaluación -- la comparación solo es válida si ambos se
    miden con la misma vara.
    """
    df_eval = cargar_datos(periodo_eval)
    X, y = construir_matriz_features(df_eval)
    y_pred = modelo.predict(X)
    y_proba = modelo.predict_proba(X)[:, 1]
    return {
        "accuracy": accuracy_score(y, y_pred),
        "precision": precision_score(y, y_pred, zero_division=0),
        "recall": recall_score(y, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y, y_proba),
    }
