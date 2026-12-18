# Lab Nivel 2 — CI/CD automatizado (campeón vs. challenger)

Lab técnico correspondiente al **Nivel 2** de
`02-modelos-madurez/modelo-madurez-mlops.md`. Toma el alias `campeon`
que dejaste configurado a mano en
`04-stack-tecnico/lab-nivel1-semiautomatizado` y automatiza por completo
su ciclo de vida: un pipeline entrena un modelo candidato ("challenger"),
lo compara contra el campeón vigente con una regla de decisión explícita
y probada, y lo promueve **sin intervención manual** solo si la
evidencia lo justifica.

| Fricción del Nivel 1 | Solución de este lab |
|---|---|
| Promover un modelo a "campeón" era una línea de código que ejecutabas tú, a mano | Pipeline orquestado (Airflow) que lo hace por cadencia o disparo, sin que nadie mueva el alias manualmente |
| No había una regla explícita de "cuándo sí, cuándo no" reemplazar el modelo en producción | `src/decision.py`: una función pura, con pruebas exhaustivas, que define el criterio de promoción |
| El código no se validaba antes de llegar a `main` | CI (GitHub Actions) que corre el ciclo completo campeón-vs-challenger como gate de cada PR |
| Solo existía una forma documentada de orquestar (ninguna) | Airflow (ejecutable local, sin cloud) + referencia documentada de Azure ML Pipelines |

## Estructura

```
lab-nivel2-cicd/
├── src/
│   ├── features.py                 Reexporta banca.features.build_features (ver nota abajo)
│   ├── pipeline.py                 Carga de datos (curated_banca, Postgres) + entrenar/evaluar modelos
│   ├── decision.py                 Regla de promoción (función pura, testeada)
│   └── comparar_challenger.py      Orquesta: entrenar -> comparar -> decidir -> promover
├── dags/
│   └── dag_reentrenamiento_scoring.py   DAG de Airflow (3 tareas + XCom)
├── azure_ml_pipeline_referencia.py Equivalente documentado para Azure ML (no ejecutable sin Azure)
├── tests/
│   └── test_decision.py            Pruebas de la regla de promoción (6 casos, incluye bordes)
└── README.md
```

**Prerrequisito nuevo:** este lab ya no lee un CSV propio. `src/pipeline.py`
lee `curated_banca.creditos_features` de Postgres a través del paquete
`banca` de
[`caso-A-banca/proyecto-analitico`](../../../caso-A-banca-estudiante/proyecto-analitico/),
que también centraliza la definición de `feature_engineering` -- `src/features.py`
ahora solo la reexporta. Antes de correr nada de este lab:

```bash
pip install -e ../../../caso-A-banca-estudiante/proyecto-analitico
```

> Requiere la rama `nivel-1-semiautomatizado` (o posterior) de ese repo: `nivel-0-manual` solo trae el notebook, no el paquete `banca`.

y la bodega debe estar arriba y poblada (ver el README de ese proyecto
para el `docker compose up -d`, el generador y el ETL de banca).

**Por qué cambió (más allá de evitar duplicación):** la copia anterior
de `feature_engineering` en este lab usaba `genero` como feature de
entrada -- una variable que `curated_banca.creditos_features` excluye
explícitamente por gobierno de datos (ver
`infra-curso-mlops/infra/gobernanza-accesos.md`) precisamente por ser un eje de
discriminación. Ese uso incorrecto sobrevivió porque este lab leía el
CSV crudo, nunca la bodega gobernada. Al consumir el paquete `banca`, el
lab hereda automáticamente la misma restricción que ya aplica en
producción -- no fue necesario "acordarse" de quitar `genero` a mano.

## El corazón del lab: `src/decision.py`

Antes de tocar Airflow o Docker, lee `src/decision.py` y
`tests/test_decision.py`. Es una función pura (nada de MLflow, nada de
I/O) que decide si un challenger reemplaza al campeón, con tres reglas:

1. Si no hay campeón previo, se promueve directo.
2. Si el `recall` del challenger cae bajo un piso mínimo, se rechaza
   **aunque su `roc_auc` sea mejor** — evita optimizar una sola métrica
   a costa de otra que el negocio también necesita (la misma discusión
   del Acto V de `caso-A-banca`).
3. Se promueve solo si el `roc_auc` mejora por encima de un margen
   mínimo — evita promover por ruido estadístico.

```bash
cd 04-stack-tecnico/lab-nivel2-cicd
pytest tests/test_decision.py -v
```

## Cómo ejecutar el ciclo completo (sin Airflow, para entender la lógica)

```bash
cd 04-stack-tecnico/lab-nivel2-cicd

# 1. Sembrar un primer "campeón" (regresión logística, como en Nivel 1)
python -c "from src.comparar_challenger import sembrar_campeon_inicial; sembrar_campeon_inicial()"

# 2. Entrenar un challenger (gradient boosting) y decidir si lo reemplaza
python -m src.comparar_challenger
```

La salida es un JSON con la decisión y sus métricas, y queda además en
`decisiones_promocion.jsonl` (log append-only — el insumo de auditoría
que `lab-nivel3-gobernanza` extiende con rollback y reportes de
explicabilidad).

**Resultado real que vas a ver la primera vez que lo corras:** el
challenger (gradient boosting) suele tener *peor* `roc_auc` que el
campeón simple en el periodo de shock (`2023-Q4`), a pesar de tener
mejor `recall`. El pipeline lo **rechaza** correctamente según la regla
1 (necesita superar el margen mínimo de `roc_auc`). Esto no es un error
del lab — es exactamente el tipo de resultado real, no ajustado a modo,
que motiva la pregunta de si la regla de decisión debería ponderar
`recall` de otra forma para este caso de uso. Discútelo antes de "arreglar"
el resultado cambiando el umbral. (Verificado en vivo contra la bodega
real tras este refactor, incluso sin `genero` como feature: el
challenger sigue siendo rechazado por la misma razón.)

## Cómo ejecutarlo orquestado con Airflow (local, sin cloud)

```bash
# 1. Symlink del DAG hacia la carpeta que Airflow sí escanea
cd 04-stack-tecnico/lab-nivel2-cicd
ln -s "$(pwd)/dags/dag_reentrenamiento_scoring.py" \
    ../../../infra-curso-mlops/infra/docker/airflow/dags/dag_reentrenamiento_scoring.py

# 2. Levantar el stack (MLflow + Airflow + Postgres)
cd ../../../infra-curso-mlops/infra/docker
cp .env.example .env   # solo la primera vez
docker compose up -d

# 3. Abrir Airflow: http://localhost:8080 (admin/admin)
#    Activar el DAG "reentrenamiento_scoring_crediticio" y disparar
#    manualmente ("Trigger DAG").

# 4. Ver el resultado en MLflow: http://localhost:5000
#    (experimento "scoring-crediticio-banca-nivel2")
```

El DAG corre **dentro** del contenedor de Airflow, por lo que usa el
MLflow del propio `docker-compose` (`http://mlflow:5000`, alcanzable por
nombre de servicio en la red interna) en vez del archivo SQLite local
que usaste en el lab de Nivel 1 — dos contenedores no deberían escribir
a la vez sobre el mismo archivo SQLite. El repositorio completo se monta
como volumen (ver `infra-curso-mlops/infra/docker/docker-compose.yml`) para que el DAG
pueda importar `src/` y el paquete `banca` (que a su vez lee
`curated_banca.creditos_features` del servicio `warehouse` del mismo
docker-compose) sin duplicar nada. `pyyaml` y `typer` -- dependencias de
`banca`/`cli.py` -- ya están en `infra-curso-mlops/infra/docker/requirements.txt`, así que
no hace falta un `pip install` adicional dentro del contenedor.

Las tres tareas del DAG (`validar_datos_disponibles` →
`entrenar_challenger_task` → `comparar_y_decidir_task` →
`notificar_resultado`) se comunican por XCom pasando solo diccionarios
serializables (run ids, métricas, la decisión) — el modelo entrenado en
sí nunca viaja por XCom, vive en el artifact store de MLflow.

## Azure ML Pipelines (referencia, no obligatorio)

`azure_ml_pipeline_referencia.py` documenta la traducción 1:1 de este
mismo DAG a componentes de Azure ML Pipelines, para quienes ya trabajan
con Azure. **No hace falta ejecutarlo ni tener una suscripción de Azure
para completar el lab** — el `docker-compose` local con Airflow es
suficiente y es lo que evalúa el CI.

## CI: el gate automatizado

`.github/workflows/ci-lab-nivel2-cicd.yml` corre en cada PR que toque
esta carpeta:

1. Lint + pruebas de `src/decision.py` (rápido, sin entrenar nada).
2. Si lo anterior pasa: siembra un campeón, entrena un challenger, y
   corre el ciclo completo de comparación — el mismo gate que en
   producción decidiría si un modelo nuevo reemplaza al vigente.

Importante: que el challenger sea **rechazado** no hace fallar el PR —
rechazar es un resultado válido del gate. Lo que sí lo haría fallar es
que la lógica de decisión tenga un bug (detectado en el paso 1) o que el
entrenamiento truene con una excepción.

## Qué sigue

Este lab decide *si* promover un modelo mejor. Todavía no vigila lo que
pasa *después* de promoverlo: si el modelo campeón empieza a degradarse
en producción, nada en este lab te avisa. Eso es exactamente
`04-stack-tecnico/lab-nivel3-gobernanza`: monitoreo de drift, alertas,
rollback automático, y reportes de explicabilidad para auditoría
regulatoria.
