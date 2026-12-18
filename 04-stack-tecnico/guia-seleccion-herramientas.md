# Guía de selección de herramientas — open source vs. comercial, por nivel de madurez

## El principio que organiza todo este documento

`02-modelos-madurez/modelo-madurez-mlops.md` y
`02-modelos-madurez/matriz-decision-madurez.md` te dan un método para
responder *"¿qué nivel de madurez necesita este caso de uso?"* sin
mencionar una sola herramienta. Eso es deliberado: la secuencia correcta
de decisiones es

```mermaid
flowchart LR
    A["1. ¿Qué tan grave es el error?\n¿Con qué frecuencia cambia el patrón?"] --> B["2. Nivel de madurez necesario\n(matriz-decision-madurez.md)"]
    B --> C["3. Categoría de herramienta que ese nivel exige\n(tracking, orquestación, monitoreo...)"]
    C --> D["4. Herramienta específica\n(open source vs. comercial)"]
```

Elegir la herramienta **antes** de saber el nivel es el error más común
y más costoso que un equipo de datos puede cometer: adoptar Kubeflow o
un feature store administrado para un solo modelo de bajo riesgo no
"acelera" nada, es sobre-ingeniería que compite por presupuesto y
tiempo con trabajo que sí importa (ver la sección "Riesgo de
sobre-invertir" de cada nivel en `modelo-madurez-mlops.md`).

Este documento asume que **ya** resolviste los pasos 1-2 (con la matriz
de decisión) y te ayuda con los pasos 3-4.

## Tabla comparativa por nivel

| Nivel | Categoría | Herramienta(s) open source | Alternativa(s) comercial/managed | Este curso usa |
|---|---|---|---|---|
| **1** | Tracking de experimentos | **MLflow** | Weights & Biases, Comet ML, Neptune.ai | MLflow (`lab-nivel1-semiautomatizado`) |
| **1** | Versionado de datos | **DVC** | DagsHub (Git+DVC+MLflow hospedado), Pachyderm | DVC (`lab-nivel1-semiautomatizado`) |
| **2** | Orquestación de pipelines | **Airflow**, Prefect, Dagster, Kedro | Azure ML Pipelines, AWS SageMaker Pipelines, Databricks Workflows, Dagster+ (Cloud) | Airflow local + referencia de Azure ML (`lab-nivel2-cicd`) |
| **2** | Feature store | Feast, Featureform | Tecton, Databricks Feature Store | Featureform (mencionado en `recomendacion-retail`, no obligatorio) |
| **2** | Orquestación ML end-to-end | Metaflow, Kubeflow Pipelines | Vertex AI Pipelines (GCP), SageMaker Pipelines | — |
| **3** | Monitoreo de drift | **Evidently AI**, Deepchecks | Arize AI, WhyLabs, Fiddler, TruEra | Evidently AI / PSI propio (`lab-nivel3-gobernanza`) |
| **3** | Explicabilidad | **SHAP**, LIME | Fiddler, TruEra (explicabilidad integrada a su plataforma) | SHAP (`lab-nivel3-gobernanza`) |
| **3** | Serving / despliegue | **BentoML**, Ray Serve, Seldon Core | Azure ML Endpoints, SageMaker Endpoints, Databricks Model Serving | BentoML (mencionado en `fraude-fintech`, no obligatorio en los labs de este repo) |
| **3** | Gobernanza / model risk management | — (rara vez hay OSS maduro en esta categoría) | DataRobot MLOps, Azure ML Model Registry + Purview, SAS Model Risk Management | Registro + reglas propias (`lab-nivel3-gobernanza`) |

**Nota sobre la columna "Este curso usa":** todos los labs de
`04-stack-tecnico` corren 100% local, sin cuenta cloud obligatoria (ver
`infra-curso-mlops/infra/docker`). Donde el curso menciona una alternativa comercial
(Azure ML Pipelines), es como **referencia documentada**, no como
requisito — ver `lab-nivel2-cicd/azure_ml_pipeline_referencia.py`.

## Los tres criterios de selección (una vez que ya sabes la categoría)

### 1. Tamaño del equipo

| Tamaño del equipo | Qué suele ser razonable |
|---|---|
| 1 persona (data scientist "full-stack") | Herramientas que no requieren mantenimiento de infraestructura propia: MLflow con tracking local (`sqlite:///`), o un tier gratuito de un SaaS (Weights & Biases free tier) |
| 2-4 personas | Empieza a justificarse un servidor de MLflow compartido (como el `docker-compose` de este curso) y DVC con un remoto compartido (una carpeta de red, o un bucket barato) |
| 5-10 personas | Un orquestador compartido (Airflow/Prefect) empieza a pagar su costo de mantenimiento; alguien del equipo necesita rol parcial de "dueño de la plataforma" |
| 10+ personas, roles especializados | Aquí es donde las plataformas comerciales todo-en-uno (Databricks, SageMaker, Vertex AI) suelen compensar su costo de licencia con menor carga de mantenimiento de infraestructura propia |

### 2. Presupuesto

No es solo "¿cuánto cuesta la licencia?" — el costo real de una
herramienta open source **no es cero**, es el tiempo de alguien
calificado manteniéndola (ver "Costo aproximado de implementación" en
cada nivel de `modelo-madurez-mlops.md`). La pregunta correcta es:

> ¿El costo de licencia de la alternativa comercial es menor que el
> costo de oportunidad de tener a mi ingeniero de ML más senior
> operando Airflow en vez de mejorando modelos?

Para un equipo pequeño con tiempo de ingeniería escaso pero algo de
presupuesto, una plataforma administrada (aunque tenga costo de
licencia) puede ser la opción *más barata* en términos reales. Para un
equipo con tiempo de ingeniería disponible pero presupuesto ajustado, el
stack open source autogestionado (como el de este curso) es la opción
correcta.

### 3. Complejidad del caso de uso

| Señal de complejidad | Qué implica para la herramienta |
|---|---|
| Un solo modelo, actualización poco frecuente | Herramientas simples de Nivel 1 bastan — no adoptes un orquestador de Nivel 2 "por si acaso" |
| Varios modelos compartiendo features | Justifica un feature store (Nivel 2) — la duplicación de lógica de features entre labs de este mismo curso, ver la nota en `lab-nivel2-cicd/src/features.py`, es exactamente el problema que un feature store resuelve en un proyecto real |
| Sector regulado (banca, salud, seguros) | Aunque el equipo sea pequeño, el impacto del error empuja hacia herramientas de Nivel 3 con capacidades de auditoría — ver `caso-A-banca` y `caso-D-salud` |
| Alta frecuencia de cambio del patrón de datos (fraude, recomendación estacional) | Empuja hacia CI/CD (Nivel 2) y monitoreo continuo (Nivel 3) sin importar el tamaño del equipo — ver `caso-B-retail` y `caso-C-startup-fintech` |

## Cómo se aplican estos criterios a los cinco casos del curso

| Caso | Nivel recomendado (`matriz-decision-madurez.md`) | Categorías de herramienta que de verdad necesita | Categorías que **no** valen la pena todavía |
|---|---|---|---|
| A — Banca | 3 | Tracking, versionado, CI/CD, monitoreo de drift, explicabilidad (regulatorio) | — (el caso justifica invertir en las cinco categorías) |
| B — Retail | 1-2 según estacionalidad | Tracking, reentrenamiento activado por umbral de drift | Gobernanza de Nivel 3 completa (comité, model risk officer) — sobredimensionado para el riesgo real del caso |
| C — Fintech (Serie A) | Automatización incremental, no Nivel 3 de entrada | Tracking básico, un pipeline acotado al canal de mayor riesgo | Feature store, orquestador completo — el runway no lo permite y el caso no lo exige todavía |
| D — Salud | 3 (por impacto, aunque la frecuencia de cambio sea menor) | Explicabilidad y auditoría de equidad ante todo; CI/CD con revisión humana obligatoria | Reentrenamiento continuo sin supervisión (Nivel 3 "puro" con CT automático) — el caso pide human-in-the-loop, no automatización total |
| E — Manufactura | 2, con el problema real siendo organizacional, no técnico | Pipeline de datos confiable (Nivel 1-2) | Cualquier herramienta de gobernanza sofisticada — el cuello de botella es el flujo planta-datos, no la falta de una plataforma |

**La lección que se repite en los cinco casos:** ninguno necesita "todas
las herramientas de la tabla comparativa a la vez". El caso de manufactura
en particular (Caso E) es la advertencia más clara del curso de que un
problema puede *parecer* que necesita mejor tecnología cuando en realidad
necesita mejor comunicación organizacional — ninguna herramienta de esta
guía resuelve eso.

## Checklist antes de adoptar una herramienta nueva

- [ ] ¿Ya usé `matriz-decision-madurez.md` para justificar el nivel de
      madurez, o estoy eligiendo la herramienta primero?
- [ ] ¿Alguien del equipo va a ser dueño explícito de mantener esta
      herramienta, o va a quedar "en el aire" después del entusiasmo
      inicial?
- [ ] Si es open source: ¿el costo de tiempo de mantenerla es menor que
      el costo de licencia de la alternativa comercial equivalente,
      dado el tamaño real de mi equipo?
- [ ] Si es comercial: ¿el contrato me deja exportar mis datos/modelos
      si decido migrar después (evitar *vendor lock-in* innecesario)?
- [ ] ¿Esta herramienta resuelve la categoría de problema que la matriz
      de decisión identificó, o es una categoría distinta que "también
      suena útil"?
