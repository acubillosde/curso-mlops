"""Monitoreo de data drift con PSI — la misma métrica y los mismos
umbrales que `01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md` y
que los exhibits de `caso-A-banca` (Exhibit 1) calculan
a mano sobre el mismo dataset. Aquí se automatiza: correr este módulo
reproduce esos números y decide, con una regla explícita, cuándo eso
amerita una alerta.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Umbrales estándar de la industria de riesgo de crédito (ver Exhibit 1
# de caso-A-banca y modulo-03-monitoreo-basico.md, sección 2.1).
UMBRAL_PSI_MODERADO = 0.10
UMBRAL_PSI_CRITICO = 0.25

# No todas las variables del dataset son aptas para PSI por deciles
# (algunas son casi discretas y generan bins duplicados, ver Exhibit 1
# de caso-A-banca). Estas son las que sí tienen suficiente variación
# continua para un PSI confiable con 10 bins.
VARIABLES_MONITOREADAS = [
    "score_buro_credito",
    "ratio_deuda_ingreso",
    "ingresos_mensuales",
    "tasa_interes_anual",
]


def calcular_psi(referencia: pd.Series, actual: pd.Series, bins: int = 10) -> float | None:
    """Population Stability Index entre dos muestras de una misma variable.

    Devuelve `None` (en vez de lanzar una excepción) si la variable no
    tiene suficiente variación para construir `bins` deciles distintos
    -- es preferible que el reporte marque la variable como "no evaluable"
    a que todo el monitoreo se caiga por una sola columna problemática.
    """
    breakpoints = np.quantile(referencia, np.linspace(0, 1, bins + 1))
    breakpoints = np.unique(breakpoints)
    if len(breakpoints) < 3:
        return None
    breakpoints[0] = -np.inf
    breakpoints[-1] = np.inf

    e_perc = pd.cut(referencia, breakpoints).value_counts(normalize=True, sort=False)
    a_perc = pd.cut(actual, breakpoints).value_counts(normalize=True, sort=False)
    e_perc = e_perc.reindex(e_perc.index, fill_value=0).replace(0, 1e-4)
    a_perc = a_perc.reindex(e_perc.index, fill_value=0).replace(0, 1e-4)

    return float(np.sum((a_perc - e_perc) * np.log(a_perc / e_perc)))


def clasificar_psi(psi: float | None) -> str:
    if psi is None:
        return "no_evaluable"
    if psi >= UMBRAL_PSI_CRITICO:
        return "critico"
    if psi >= UMBRAL_PSI_MODERADO:
        return "moderado"
    return "estable"


def generar_reporte_drift(
    df_referencia: pd.DataFrame,
    df_actual: pd.DataFrame,
    variables: list[str] = VARIABLES_MONITOREADAS,
) -> pd.DataFrame:
    filas = []
    for var in variables:
        psi = calcular_psi(df_referencia[var], df_actual[var])
        filas.append(
            {
                "variable": var,
                "psi": psi,
                "nivel": clasificar_psi(psi),
                "media_referencia": df_referencia[var].mean(),
                "media_actual": df_actual[var].mean(),
            }
        )
    return pd.DataFrame(filas).sort_values("psi", ascending=False, na_position="last")


def hay_drift_critico(reporte: pd.DataFrame) -> bool:
    return bool((reporte["nivel"] == "critico").any())
