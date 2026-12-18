"""Carga de datos, entrenamiento y evaluación — mismas funciones que
`lab-nivel2-cicd/src/pipeline.py`, reutilizadas aquí para que este lab
sea ejecutable de forma independiente."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score

from src.features import construir_matriz_features

RUTA_DATASET = (
    Path(__file__).resolve().parents[3]
    / "datasets-sinteticos"
    / "scoring-crediticio-banca"
    / "scoring_crediticio_banca.csv"
)


def cargar_datos(periodo: str) -> pd.DataFrame:
    df = pd.read_csv(RUTA_DATASET)
    return df[df["periodo"] == periodo].copy()


def entrenar_campeon_inicial(periodo_train: str = "2022-Q4") -> LogisticRegression:
    df_train = cargar_datos(periodo_train)
    X, y = construir_matriz_features(df_train)
    modelo = LogisticRegression(C=1.0, max_iter=2000)
    modelo.fit(X, y)
    return modelo


def entrenar_challenger(periodo_train: str = "2022-Q4") -> GradientBoostingClassifier:
    df_train = cargar_datos(periodo_train)
    X, y = construir_matriz_features(df_train)
    modelo = GradientBoostingClassifier(random_state=42)
    modelo.fit(X, y)
    return modelo


def evaluar(modelo, periodo_eval: str = "2023-Q4") -> dict[str, float]:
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
