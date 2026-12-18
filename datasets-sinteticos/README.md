# Datasets sintéticos del curso

Cinco datasets 100% sintéticos, uno por caso Harvard (`03-casos-harvard`),
generados con semillas fijas para reproducibilidad total. Ningún dato
proviene de una organización real; los rangos y distribuciones están
inspirados en literatura pública de cada dominio (ver cada
`data-dictionary.md` para las referencias específicas).

Cada carpeta contiene:
- `generar_dataset_*.py` — script reproducible (Faker + NumPy + Pandas, `SEED = 42`).
- El dataset ya generado en `.csv`, listo para usar en labs y notebooks.
- `data-dictionary.md` — descripción de cada columna, tipo y relevancia de negocio.
- `eda_*.ipynb` — notebook de análisis exploratorio ya ejecutado, como punto de partida visual.

| Carpeta | Caso Harvard | Tema central | Filas |
|---|---|---|---|
| [`scoring-crediticio-banca/`](scoring-crediticio-banca/) | A — Banca | Scoring crediticio con *drift* simulado entre dos periodos | 10,000 |
| [`recomendacion-retail/`](recomendacion-retail/) | B — Retail | Interacciones usuario-producto con estacionalidad (Black Friday, Navidad, vuelta al cole) | ~66,000 |
| [`fraude-fintech/`](fraude-fintech/) | C — Startup fintech | Transacciones con clases desbalanceadas (fraude ~0.5%) y volumen tipo tiempo real | ~170,000 |
| [`readmision-hospitalaria/`](readmision-hospitalaria/) | D — Salud | Readmisión a 30 días, con variables sensibles para discutir sesgo algorítmico | 6,000 |
| [`mantenimiento-predictivo-manufactura/`](mantenimiento-predictivo-manufactura/) | E — Manufactura | Series de tiempo de sensores IoT con eventos de falla | 43,200 |

## Regenerar un dataset

Cada script es independiente y determinista (misma semilla → mismo
resultado). Para regenerar cualquiera:

```bash
cd datasets-sinteticos/<carpeta-del-caso>
python3 generar_dataset_*.py
```

Dependencias: `pandas`, `numpy`, `faker` (incluidas en
`infra-curso-mlops/infra/docker/requirements.txt`, la imagen base de los labs).
