# Casos Harvard — índice liviano

Cada caso vive en su **propio repositorio independiente** (`caso-X-estudiante`), no en esta carpeta. Lo que queda aquí es solo el índice para decidir qué caso clonar y cuándo.

## Cómo clonar un caso

Clona el repo del caso como **hermano** de `curso-mlops` e `infra-curso-mlops` (mismo directorio padre): el código asume ese layout para leer `datasets-sinteticos/` y el `.env` del stack de infraestructura.

```bash
git clone <URL-DEL-REPO> caso-X-estudiante
cd caso-X-estudiante
git checkout <rama>          # ver la tabla de abajo
```

El nombre de cada repo está en [`indice-casos.md`](indice-casos.md). Por ahora existen solo **localmente**, como hermanos de este repositorio; todavía no están publicados en ningún remoto.

## Ramas: la progresión de madurez del mismo caso

Cada repo tiene **cuatro ramas acumulativas**: cada una nace de la anterior. No hay una rama `main` aparte: `nivel-0-manual` es la rama inicial y ya trae la narrativa del caso.

| Rama | Nivel | Qué agrega (acumulativo) |
|---|---|---|
| `nivel-0-manual` | 0 | Rama inicial: `caso.md` + `exhibits/` (la narrativa para la discusión de clase) y `proyecto-analitico/notebooks/00-analisis-manual.ipynb`, el pipeline completo en un solo notebook, sin herramientas de MLOps. |
| `nivel-1-semiautomatizado` | 1 | El proyecto modular (`proyecto-analitico/src/<paquete>/`), con MLflow ya integrado en `models/train.py`, y `nivel1-versionado-dvc.ipynb` para el versionado del dataset. En `caso-A-banca` además `lab-nivel1-semiautomatizado/`. |
| `nivel-2-cicd` | 2 | `proyecto-analitico/pipelines/dag_reentrenamiento.py`: el DAG de Airflow que orquesta el pipeline modular. |
| `nivel-3-gobernanza` | 3 | Monitoreo de drift (`monitoring/drift.py`) y explicabilidad (`monitoring/explicabilidad.py`); `cli.py monitorear-drift` vuelve a estar disponible. |

Para ver exactamente qué cambia al subir de nivel: `git diff nivel-0-manual nivel-1-semiautomatizado`.

**Qué herramienta de gobernanza usa cada caso (Nivel 3).** No es "Evidently + SHAP en todos": cada caso usa la que responde su pregunta real. Banca, fintech, salud y manufactura envuelven Evidently AI para el drift y usan SHAP para explicar el modelo. Retail (`caso-B-retail`) no usa ninguno de los dos, a propósito: su métrica de drift es el overlap del top-N semanal que el propio caso define, y su "modelo" son tablas de popularidad y afinidad, no una caja negra que SHAP pueda explicar.

Qué nivel necesita realmente cada caso es lo que [`02-modelos-madurez/matriz-decision-madurez.md`](../02-modelos-madurez/matriz-decision-madurez.md) enseña a argumentar: que exista la rama no significa que el caso la necesite.

## Qué se conserva en este repositorio

- [`indice-casos.md`](indice-casos.md) — la tabla de los 5 casos.
- [`_plantilla-estructura-caso.md`](_plantilla-estructura-caso.md) — la referencia de cómo se escribe un `caso.md` nuevo.
