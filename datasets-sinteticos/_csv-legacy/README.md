# CSV legacy — respaldo de referencia, solo para el docente

Esta carpeta contiene una copia en CSV del dataset **limpio** de cada
caso (el mismo que producían los generadores de `datasets-sinteticos/`
antes de que la capa de datos se migrara a la bodega de Postgres de
`infra-curso-mlops/infra/docker`).

## Qué es y para qué sirve

- Es la misma tabla que terminarías obteniendo si consultaras
  `curated_<caso>` en la bodega **más** las columnas sensibles que la
  gobernanza de datos excluye de `curated` por defecto (ver
  `infra-curso-mlops/infra/gobernanza-accesos.md`) — o sea, es más completa que
  `curated_<caso>`, no idéntica a ella.
- Sirve para que el equipo docente pueda abrir un archivo y verificar un
  número rápidamente (por ejemplo, recalcular una cifra de un exhibit de
  `03-casos-harvard`) sin tener que levantar el stack de `infra-curso-mlops/infra/docker`.
- Los exhibits ya publicados en `caso-A-banca/exhibits/`
  fueron calculados sobre este dataset limpio — siguen siendo exactos y
  reproducibles a partir de estos archivos.

## Qué NO es

- **No es la fuente de datos para los labs ni notebooks del estudiante.**
  A partir de la migración a la bodega de datos, esos archivos se
  conectan a Postgres (`curated_<caso>`, o `staging_<caso>`/`raw_<caso>`
  cuando el ejercicio lo pide explícitamente) — ver el README de cada
  lab para el detalle de conexión.
- No refleja la fricción de datos real (nombres de campo opacos, nulos,
  duplicados, tipos inconsistentes) que sí existe en `raw_<caso>` y que
  el estudiante debe descubrir y resolver como parte del ejercicio — leer
  directamente de aquí se salta ese aprendizaje por diseño.

## Cómo se genera

Cada archivo lo produce el script `generar_dataset_<caso>.py`
correspondiente, como un efecto secundario de generar los datos que
también se insertan en `raw_<caso>` (ver el docstring de cada script).
No edites estos CSV a mano — se regeneran en cada corrida del generador.
