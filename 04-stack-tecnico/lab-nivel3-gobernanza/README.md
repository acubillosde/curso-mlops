# Lab Nivel 3 — Gobernanza: drift, rollback y explicabilidad

Lab técnico correspondiente al **Nivel 3** de
`02-modelos-madurez/modelo-madurez-mlops.md`. Toma el pipeline
campeón-vs-challenger de `04-stack-tecnico/lab-nivel2-cicd` y le agrega
lo único que le faltaba: vigilar lo que pasa **después** de que un
modelo se promueve.

| Fricción del Nivel 2 | Solución de este lab |
|---|---|
| Un pipeline de CI/CD puede seguir promoviendo modelos con confianza aunque el mundo ya cambió | `src/monitoreo_drift.py`: PSI automatizado por variable, con niveles de alerta |
| Nadie se entera si el campeón vigente se degrada en producción | `src/alertas.py`: log local + webhook opcional (Slack), sin depender de ningún servicio pago |
| Revertir un modelo degradado requiere que alguien lo note y lo haga a mano | `src/rollback.py`: revierte el alias `campeon` automáticamente, con una regla de dos criterios |
| No hay evidencia lista para un auditor o regulador sobre por qué el modelo decide lo que decide | `src/reporte_explicabilidad.py`: reporte SHAP en Markdown, regenerado en cada ciclo |

## Estructura

```
lab-nivel3-gobernanza/
├── src/
│   ├── features.py                 Reexporta banca.features.build_features (ver nota abajo)
│   ├── pipeline.py                 Carga de datos + entrenar/evaluar modelos
│   ├── alertas.py                  Log local + webhook opcional de alertas
│   ├── monitoreo_drift.py          PSI por variable + clasificación de severidad
│   ├── rollback.py                 Regla de rollback (función pura, testeada) + ejecución real
│   ├── reporte_explicabilidad.py   Reporte SHAP en Markdown (LogReg y GradientBoosting)
│   └── monitor_y_gobernanza.py     Orquesta los tres pasos en un solo ciclo
├── tests/
│   ├── test_monitoreo_drift.py     Incluye una prueba anclada a los números reales de caso-A-banca
│   └── test_rollback.py            Prueba los dos criterios de rollback por separado
├── reportes/                       Reportes de explicabilidad generados (gitignored, salvo .gitkeep)
└── README.md
```

**Nota:** `src/features.py` reexporta
[`banca.features.build_features`](../../../caso-A-banca-estudiante/proyecto-analitico/)
en vez de tener su propia copia -- la copia anterior usaba `genero`
como feature de entrada (y `NOMBRES_LEGIBLES["genero_cod"] = "Género"`
en el reporte de explicabilidad), algo que `curated_banca.creditos_features`
excluye por gobierno de datos (ver `infra-curso-mlops/infra/gobernanza-accesos.md`). Era
un hallazgo particularmente delicado para este lab en concreto: el
reporte SHAP que genera `reporte_explicabilidad.py` habría mostrado
"Género" como una de las tres razones no técnicas de una decisión de
crédito -- una violación visible de la política que este mismo lab
enseña a monitorear. `src/pipeline.py` sigue leyendo el CSV de
`datasets-sinteticos/` sin cambios. Requiere:

```bash
pip install -e ../../../caso-A-banca-estudiante/proyecto-analitico
```

> Requiere la rama `nivel-1-semiautomatizado` (o posterior) de ese repo: `nivel-0-manual` solo trae el notebook, no el paquete `banca`.

## 1. Monitoreo de drift — reproduce los números del caso de negocio

```bash
cd 04-stack-tecnico/lab-nivel3-gobernanza
python3 -c "
from src.pipeline import cargar_datos
from src.monitoreo_drift import generar_reporte_drift
print(generar_reporte_drift(cargar_datos('2022-Q4'), cargar_datos('2023-Q4')))
"
```

Vas a ver exactamente los mismos valores del Exhibit 1 de
`caso-A-banca` (PSI de `score_buro_credito` ≈ 1.27, de
`tasa_interes_anual` ≈ 2.17) — no es una coincidencia: es el mismo
cálculo, ahora convertido en código reutilizable con umbrales de alerta
explícitos (`UMBRAL_PSI_MODERADO = 0.10`, `UMBRAL_PSI_CRITICO = 0.25`,
los mismos de `01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md`).

## 2. Rollback automático — y por qué usa DOS criterios, no uno

`src/rollback.py` no dispara rollback solo por caída de `roc_auc`.
Cuando lo corras contra los datos reales del curso, vas a ver algo
importante: **el `roc_auc` del scorecard simple casi no cambia** entre
`2022-Q4` y `2023-Q4` (de ~0.751 a ~0.749), a pesar de que el drift de
entrada es severo. Si el rollback dependiera solo de `roc_auc`, nunca se
dispararía — y sin embargo el `recall` del mismo modelo colapsa a 3.1%
en el mundo real. Esta es exactamente la advertencia de
`modulo-03-monitoreo-basico.md` (sección 2.3): *"concept drift sin
degradación visible en un indicador agregado es la combinación más
peligrosa"*. Por eso la regla de rollback combina:

1. Degradación relativa de `roc_auc` frente a su propia referencia.
2. Un **piso absoluto de `recall`** (0.05): si el modelo detecta menos
   del 5% de los defaults reales, se revierte sin importar qué tan
   estable se vea su `roc_auc`.

```bash
python -m src.monitor_y_gobernanza
```

La primera vez que lo corras (sin un campeón previo), el bootstrap
siembra una versión inicial, detecta que su recall real ya está bajo el
piso, pero **no ejecuta rollback** porque no existe una versión anterior
a la cual volver — en cambio, emite una alerta crítica pidiendo
intervención humana. Esto es intencional: un sistema de gobernanza
maduro reconoce sus propios límites en vez de fallar silenciosamente.

Para ver un rollback real ejecutarse, promueve una segunda versión
(exactamente lo que haría `lab-nivel2-cicd/src/comparar_challenger.py`
en un ciclo real) y vuelve a correr el monitoreo — el README incluye el
comando exacto en la sección "Probar un rollback real" más abajo.

### Probar un rollback real

```bash
python3 -c "
import mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from src.pipeline import entrenar_campeon_inicial

mlflow.set_tracking_uri('sqlite:///mlflow.db')
mlflow.set_experiment('scoring-crediticio-banca-nivel3')
with mlflow.start_run():
    m = entrenar_campeon_inicial()
    mlflow.sklearn.log_model(m, name='modelo', serialization_format='cloudpickle')
    run_id = mlflow.active_run().info.run_id
r = mlflow.register_model(f'runs:/{run_id}/modelo', 'scoring-crediticio-banca')
MlflowClient(tracking_uri='sqlite:///mlflow.db').set_registered_model_alias(
    'scoring-crediticio-banca', 'campeon', r.version)
print('Nueva versión promovida:', r.version)
"
python -m src.monitor_y_gobernanza   # ahora sí debería ejecutar el rollback
```

## 3. Reporte de explicabilidad — para el regulador, no solo para el equipo de datos

```bash
cat reportes/reporte_explicabilidad_*.md
```

El reporte se genera automáticamente al final de cada ciclo (haya o no
drift/rollback) con: (1) los factores globales que más pesan en las
decisiones del modelo vigente, y (2) el detalle de "top-3 motivos" para
varios casos de alto riesgo, en el mismo formato que
`caso-A-banca` exige en su Acto II ("un reporte que un
propietario -- o un solicitante -- pueda entender"). Funciona sin
importar si el campeón vigente es la regresión logística simple o el
challenger de gradient boosting (`shap.LinearExplainer` vs.
`shap.TreeExplainer`, seleccionado automáticamente según el tipo de
modelo).

## Correr las pruebas

```bash
pytest tests/ -v
flake8 src/ tests/ --max-line-length=100
```

`tests/test_monitoreo_drift.py` incluye una prueba (`..._reproduce_los_numeros_del_caso_A`)
que ancla el cálculo de PSI a los valores reales del Exhibit 1 de
`caso-A-banca` — si alguien regenera el dataset sintético con otra
semilla sin querer, esta prueba lo detecta.

## CI: monitoreo "automatizado" de verdad

`.github/workflows/ci-lab-nivel3-gobernanza.yml` corre en cada PR **y**
con una cadencia (`schedule: cron`) — la forma más simple de tener
"monitoreo automatizado" sin pagar por una plataforma de observabilidad:
GitHub Actions ya lo dispara solo, sube el reporte de explicabilidad y
el log de alertas como artefactos descargables del job, y solo falla si
el código tiene un bug real (no si detecta drift o ejecuta un rollback
-- eso es un resultado válido y esperado del monitoreo).

## Alertas sin infraestructura paga

`src/alertas.py` siempre escribe a `alertas.jsonl` (local, versionable
como evidencia de auditoría). Si además defines la variable de entorno
`SLACK_WEBHOOK_URL` (gratuita en el free tier de cualquier workspace de
Slack), la misma alerta se reenvía ahí. Ninguna de las dos rutas es
obligatoria para completar el lab.

```bash
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
python -m src.monitor_y_gobernanza
```

## Cómo se conecta con el resto del curso

Este lab cierra el arco técnico que empezó en `lab-01-pipeline-manual`
(Nivel 0, todo manual y sin memoria) y pasó por
`lab-nivel1-semiautomatizado` (tracking) y `lab-nivel2-cicd`
(promoción automatizada). La pregunta que motiva todo el Nivel 3 —¿qué
pasa cuando el modelo que promovimos automáticamente empieza a fallar?—
es la misma que `02-modelos-madurez/matriz-decision-madurez.md` usa para
argumentar que el scoring crediticio de `caso-A-banca` necesita Nivel 3
completo: alto impacto del error, y frecuencia de cambio del patrón de
datos alta. Un modelo de bajo impacto y baja frecuencia de cambio no
necesitaría nada de lo que construiste en este lab — esa es,
precisamente, la decisión gerencial que el curso te pide poder
argumentar, no solo la habilidad técnica de construirlo.
