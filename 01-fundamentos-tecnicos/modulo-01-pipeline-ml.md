# Módulo 1 — El ciclo de vida de un modelo de ML en producción

**Semana 1** · Fundamentos técnicos

## Objetivo de aprendizaje

Al finalizar este módulo, el estudiante podrá describir las etapas del
ciclo de vida completo de un modelo de machine learning en producción,
identificar qué artefacto y qué decisión se produce en cada etapa, y
explicar por qué MLOps no es "DevOps aplicado a modelos" sino una
disciplina con un ciclo adicional que DevOps clásico no contempla: el
**ciclo de reentrenamiento continuo**.

## 1. Por qué el ciclo de vida importa antes que las herramientas

Antes de aprender MLflow, Airflow o Evidently, es indispensable tener
un mapa mental del proceso completo que esas herramientas automatizan.
Un error común de equipos que adoptan MLOps es instalar herramientas
sin haber acordado primero **qué etapas tiene su proceso y quién es
responsable de cada una**. Ese acuerdo — no la herramienta — es lo que
realmente determina si un equipo puede llevar un modelo a producción de
forma confiable y repetible.

En el lab de esta semana (`lab-01-pipeline-manual`) vas a ejecutar este
ciclo completo a mano, sin ninguna herramienta de MLOps, para sentir en
carne propia por qué cada etapa necesita automatización antes de ver la
teoría de niveles de madurez (`02-modelos-madurez`).

## 2. Las etapas del ciclo de vida

| Etapa | Pregunta que responde | Artefacto de salida | Rol típicamente responsable |
|---|---|---|---|
| **Ingesta de datos** | ¿De dónde vienen los datos y son confiables? | Dataset crudo versionado | Ingeniería de datos |
| **Feature engineering** | ¿Qué transformación de los datos es predictiva? | Dataset de features (feature set) | Data scientist / ML engineer |
| **Entrenamiento** | ¿Qué modelo, con qué hiperparámetros, aprende mejor el patrón? | Modelo candidato + métricas de entrenamiento | Data scientist |
| **Validación** | ¿El modelo candidato es lo suficientemente bueno para producción? | Reporte de validación (aprobado/rechazado) | Data scientist + revisor independiente |
| **Despliegue** | ¿Cómo llega el modelo a servir predicciones reales? | Endpoint / batch job en producción | ML engineer / plataforma |
| **Monitoreo** | ¿El modelo se sigue comportando como se esperaba? | Dashboards y alertas | ML engineer / equipo de operaciones |
| **Reentrenamiento** | ¿Cuándo y con qué datos se debe repetir el ciclo? | Nuevo modelo candidato (vuelve a "Entrenamiento") | Data scientist + dueño de negocio |

Nota algo importante: **la última etapa no es el final, es el inicio de
un nuevo ciclo**. Esta es la diferencia estructural entre un pipeline de
software tradicional (que termina cuando se despliega) y un pipeline de
ML (que empieza a degradarse desde el momento en que se despliega,
porque el mundo que generó los datos de entrenamiento sigue cambiando).

## 3. Diagrama del ciclo completo

```mermaid
flowchart TB
    subgraph OFFLINE["Ciclo offline (desarrollo del modelo)"]
        A[Ingesta de datos] --> B[Feature engineering]
        B --> C[Entrenamiento]
        C --> D{Validación}
        D -- "no cumple umbral" --> C
    end

    subgraph ONLINE["Ciclo online (producción)"]
        E[Despliegue]
        F[Inferencia en producción]
        G[Monitoreo]
    end

    D -- "cumple umbral" --> E
    E --> F
    F --> G
    G -- "drift o degradación detectada" --> H[Trigger de reentrenamiento]
    H -.-> A
    G -- "desempeño estable" --> F
```

Dos observaciones sobre el diagrama que conviene discutir en clase:

1. **El ciclo offline y el ciclo online tienen ritmos distintos.** El
   offline puede tardar días o semanas (experimentación); el online
   corre continuamente, a veces con latencias de milisegundos. Un error
   frecuente es diseñar el pipeline de monitoreo con la misma
   cadencia lenta del entrenamiento, perdiendo la ventana de reacción.
2. **El trigger de reentrenamiento puede ser automático o humano.**
   Que sea técnicamente posible disparar un reentrenamiento
   automáticamente no significa que deba ser automático — en sectores
   regulados, ese trigger casi siempre requiere una aprobación humana
   documentada (ver Módulo 2).

## 4. Qué puede fallar en cada etapa (y por qué "funciona en mi notebook" no es suficiente)

- **Ingesta:** el esquema de los datos cambia sin aviso (una columna
  nueva, un tipo de dato distinto, un cambio de unidad de medida) y el
  pipeline sigue corriendo "sin errores" pero con datos incorrectos.
- **Feature engineering:** la lógica de transformación vive solo en un
  notebook y se vuelve a escribir manualmente al momento de servir el
  modelo en producción, con inconsistencias sutiles entre el
  entrenamiento y la inferencia (*training-serving skew*).
- **Entrenamiento:** el resultado no es reproducible porque la semilla
  aleatoria, la versión de las librerías o el orden de las filas no
  están fijados ni registrados.
- **Validación:** se valida contra un solo conjunto de prueba histórico
  y nunca contra segmentos específicos (por región, por tipo de
  cliente), ocultando que el modelo funciona mal para un subgrupo.
- **Despliegue:** se sobrescribe el modelo en producción sin dejar
  registro de cuál era el modelo anterior ni cómo revertir el cambio.
- **Monitoreo:** se mide la disponibilidad del servicio (uptime) pero
  nunca la calidad de las predicciones, así que el modelo puede estar
  "arriba" y "prediciendo mal" al mismo tiempo, sin que nadie lo note.
- **Reentrenamiento:** se reentrena "cuando alguien se acuerda", sin
  un criterio explícito ni un dueño claro de esa decisión.

Cada una de estas fallas es exactamente lo que vas a experimentar de
forma controlada en `lab-01-pipeline-manual`.

## 5. Relación con el resto del curso

Este ciclo de vida es el hilo conductor de todo el curso:

- `02-modelos-madurez` describe **qué tan automatizada** está cada
  etapa de este ciclo en una organización, y usa eso como definición
  operativa de "madurez de MLOps".
- `04-stack-tecnico` mapea una herramienta concreta a cada etapa:
  DVC/MLflow (ingesta y entrenamiento versionado), Airflow (orquestación
  del ciclo completo), Featureform (feature engineering reutilizable),
  Evidently (monitoreo), BentoML (despliegue).
- Cada caso Harvard en `03-casos-harvard` presenta una organización que
  falla en una o más etapas de este ciclo, y tu trabajo será
  diagnosticar cuál.

## Preguntas de reflexión

1. En una organización que conozcas (o en la que trabajas/trabajaste),
   ¿podrías nombrar, etapa por etapa, quién es responsable de cada una
   de las siete etapas de este ciclo? Si no puedes, ¿qué riesgo
   organizacional implica esa ambigüedad?
2. El diagrama muestra el reentrenamiento como un ciclo que puede
   activarse automáticamente. ¿En qué tipo de producto o industria te
   parece razonable automatizar completamente ese trigger, y en cuál
   te parece peligroso? Justifica con un ejemplo concreto.
3. Piensa en un modelo que "funciona en el notebook" de un data
   scientist. ¿Qué tendría que ser verdad sobre la etapa de
   *feature engineering* para que ese mismo modelo funcione igual en
   producción? ¿Quién en tu organización garantizaría eso hoy?
4. Si tuvieras que elegir **una sola etapa** del ciclo para automatizar
   primero con presupuesto limitado, ¿cuál elegirías y por qué? ¿Qué le
   dirías a un gerente que te pregunta "por qué esa y no otra"?
5. ¿Qué información necesitaría un responsable de negocio (no técnico)
   para poder participar en la decisión de "¿aprobamos este modelo para
   producción?" en la etapa de validación?
