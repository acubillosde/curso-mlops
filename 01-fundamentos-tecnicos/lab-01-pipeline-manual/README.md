# Lab 01 — Pipeline de ML manual (Nivel 0 de madurez)

## Objetivo

Ejecutar de principio a fin, sin ninguna herramienta de MLOps, un
pipeline de scoring crediticio sobre el dataset sintético de
`datasets-sinteticos/scoring-crediticio-banca`. El propósito no es que
el pipeline funcione perfecto, sino que experimentes directamente las
limitaciones del **Nivel 0 de madurez** (todo manual, sin versionado,
sin tracking, sin monitoreo) antes de estudiar la teoría en
`02-modelos-madurez`.

## Cómo ejecutarlo

Requiere `pandas`, `numpy` y `scikit-learn` (incluidas en
`infra-curso-mlops/infra/docker/requirements.txt`, la imagen base de los labs del curso).

```bash
cd 01-fundamentos-tecnicos/lab-01-pipeline-manual
jupyter lab lab-01-pipeline-manual.ipynb
```

Ejecuta las celdas en orden. El notebook incluye notas marcadas con ⚠️
que señalan los puntos de fricción del enfoque manual, y cierra con
preguntas de reflexión que vas a retomar en el lab equivalente de
`04-stack-tecnico/lab-nivel1-semiautomatizado` (MLflow + DVC).

## Nota sobre `modelo_final.pkl`

Al ejecutar el notebook se genera un archivo `modelo_final.pkl` en esta
misma carpeta — sin versión, sin metadata, sin registro de qué datos o
código lo produjeron. Es intencional: es exactamente el anti-patrón que
el lab busca hacer visible. Ese archivo está excluido del control de
versiones (`*.pkl` en el `.gitignore` raíz del curso).
