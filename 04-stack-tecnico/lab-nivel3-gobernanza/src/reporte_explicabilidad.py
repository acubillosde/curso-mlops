"""Reporte de explicabilidad automático (SHAP) para cumplimiento regulatorio.

Genera un reporte en Markdown con:
1. Los factores globales que más pesan en las decisiones del modelo
   vigente (para un auditor/regulador).
2. Las "tres razones en lenguaje no técnico" por solicitante para un
   puñado de casos de alto riesgo (el formato que
   `caso-A-banca` exige explícitamente en su Acto II y
   en su RACI: "un reporte que un solicitante pueda entender").

Funciona tanto con el campeón simple (`LogisticRegression`, vía
`shap.LinearExplainer`) como con un challenger de árboles
(`GradientBoostingClassifier`, vía `shap.TreeExplainer`) -- el reporte no
asume qué tipo de modelo está vigente, porque justamente ese es el punto:
el reporte de gobernanza debe poder generarse sin importar qué estrategia
(A, B o C del Acto V de caso-A-banca) esté en producción hoy.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import shap
from sklearn.linear_model import LogisticRegression

from src.features import FEATURES, NOMBRES_LEGIBLES, construir_matriz_features
from src.pipeline import cargar_datos

RUTA_REPORTES = Path(__file__).resolve().parent.parent / "reportes"


def _construir_explainer(modelo, X_background: pd.DataFrame):
    if isinstance(modelo, LogisticRegression):
        return shap.LinearExplainer(modelo, X_background)
    return shap.TreeExplainer(modelo)


def _top_features_individuales(shap_row: np.ndarray, n: int = 3) -> list[tuple[str, float]]:
    orden = np.argsort(-np.abs(shap_row))[:n]
    return [(FEATURES[i], float(shap_row[i])) for i in orden]


def generar_reporte(
    modelo,
    version_modelo: str,
    periodo_eval: str = "2023-Q4",
    n_muestra: int = 200,
    n_casos_individuales: int = 3,
) -> Path:
    df_eval = cargar_datos(periodo_eval)
    X_eval, _ = construir_matriz_features(df_eval)

    muestra = X_eval.sample(n=min(n_muestra, len(X_eval)), random_state=42)
    explainer = _construir_explainer(modelo, muestra)
    shap_values = explainer(muestra)

    # SHAP para clasificación binaria a veces devuelve un array 3D
    # (muestras, features, clases) -- nos quedamos con la clase positiva
    # (default = 1), que es la que le importa a un regulador de crédito.
    valores = shap_values.values
    if valores.ndim == 3:
        valores = valores[:, :, 1]

    importancia_global = (
        pd.Series(np.abs(valores).mean(axis=0), index=FEATURES)
        .sort_values(ascending=False)
        .head(5)
    )

    proba_riesgo = modelo.predict_proba(muestra)[:, 1]
    idx_top_riesgo = np.argsort(-proba_riesgo)[:n_casos_individuales]

    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    RUTA_REPORTES.mkdir(exist_ok=True)
    ruta_salida = RUTA_REPORTES / f"reporte_explicabilidad_{fecha}.md"

    lineas = [
        "# Reporte de explicabilidad — scoring crediticio",
        "",
        f"- **Modelo vigente (campeón):** versión `{version_modelo}`",
        f"- **Tipo de modelo:** `{type(modelo).__name__}`",
        f"- **Periodo evaluado:** `{periodo_eval}`",
        f"- **Generado:** {fecha} (UTC)",
        f"- **Tamaño de muestra para SHAP:** {len(muestra)} solicitudes",
        "",
        "> Generado automáticamente por "
        "`04-stack-tecnico/lab-nivel3-gobernanza/src/reporte_explicabilidad.py`. "
        "Este documento es el insumo técnico del reporte regulatorio que "
        "`caso-A-banca` exige entregar a la Superintendencia "
        "(ver Exhibit 4 del caso).",
        "",
        "## 1. Factores globales que más pesan en las decisiones",
        "",
        "| Factor | Peso promedio (|SHAP|) |",
        "|---|---:|",
    ]
    for feature, peso in importancia_global.items():
        lineas.append(f"| {NOMBRES_LEGIBLES.get(feature, feature)} | {peso:.4f} |")

    lineas += [
        "",
        "## 2. Casos individuales de alto riesgo — tres razones por solicitud",
        "",
        "Formato exigido por el Acto II de `caso-A-banca`: cada rechazo debe "
        "poder explicarse con motivos concretos, no con un puntaje sin contexto.",
        "",
    ]
    for posicion in idx_top_riesgo:
        fila = muestra.iloc[posicion]
        shap_fila = valores[posicion]
        score_riesgo = proba_riesgo[posicion]
        top3 = _top_features_individuales(shap_fila, n=3)

        lineas.append(f"### Solicitud de muestra #{muestra.index[posicion]}")
        lineas.append(f"- **Probabilidad estimada de default:** {score_riesgo:.1%}")
        lineas.append("- **Top-3 motivos:**")
        for feature, valor_shap in top3:
            direccion = "aumenta" if valor_shap > 0 else "reduce"
            valor_original = fila[feature]
            nombre = NOMBRES_LEGIBLES.get(feature, feature)
            lineas.append(
                f"  - {nombre} = {valor_original:.2f} → {direccion} el riesgo estimado "
                f"(contribución SHAP: {valor_shap:+.4f})"
            )
        lineas.append("")

    ruta_salida.write_text("\n".join(lineas), encoding="utf-8")
    return ruta_salida
