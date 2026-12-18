# Módulo 2 — Versionado de datos, código y modelos

**Semana 2** · Fundamentos técnicos

## Objetivo de aprendizaje

Al finalizar este módulo, el estudiante podrá explicar los tres ejes de
versionado que requiere un sistema de ML (código, datos, modelos),
distinguir las herramientas asociadas a cada eje, y — más importante —
argumentar por qué el versionado en MLOps es, ante todo, **una decisión
de gobernanza organizacional** y no únicamente una práctica de
ingeniería.

## 1. Por qué versionar software no alcanza

Un ingeniero de software versiona código con Git y con eso puede
reconstruir cualquier estado pasado de su aplicación. En ML eso no
alcanza, porque el comportamiento de un modelo no depende solo del
código: depende de una combinación de tres cosas que cambian de forma
independiente:

```mermaid
flowchart LR
    Codigo["Código\n(lógica de features + entrenamiento)"] --> Modelo
    Datos["Datos\n(dataset de entrenamiento)"] --> Modelo
    Hiperparametros["Configuración\n(hiperparámetros, semilla)"] --> Modelo
    Modelo["Modelo entrenado\n(artefacto binario + metadata)"]
```

Si no puedes reconstruir **las tres** ramas exactas que produjeron un
modelo específico, no puedes responder con certeza a la pregunta más
básica que te va a hacer un auditor, un regulador o tu propio equipo
seis meses después: *"¿qué modelo, entrenado con qué datos y qué
código, es el que tomó esta decisión?"*

## 2. Los tres ejes de versionado

### 2.1 Versionado de código — Git

Es el eje más familiar. Cubre la lógica de feature engineering, el
código de entrenamiento, el código de validación y el código de
serving. Las prácticas estándar de ingeniería de software aplican sin
modificación: ramas por experimento, pull requests con revisión, tags
para releases.

Lo que cambia en un contexto de ML es que **el código por sí solo no
es determinista**: el mismo `train.py` produce modelos distintos según
qué datos reciba. Por eso Git resuelve solo un tercio del problema.

### 2.2 Versionado de datos — DVC (y similares)

Git no fue diseñado para versionar archivos binarios grandes (un CSV de
varios GB, un directorio de imágenes). **DVC (Data Version Control)**
resuelve esto separando dos capas:

- Git versiona un archivo `.dvc` pequeño (un puntero con el hash del
  contenido).
- El contenido real del dataset vive en un almacenamiento remoto (S3,
  Azure Blob, un servidor local) y se sincroniza con `dvc pull` /
  `dvc push`.

Esto permite hacer `git checkout` de una versión antigua del código
**y** obtener automáticamente la versión exacta del dataset que se usó
en ese momento, con `dvc checkout`. El dataset y el código quedan
atados por el mismo commit de Git.

Un dataset versionado con DVC responde preguntas como:
- ¿Qué filas se agregaron o eliminaron entre la v3 y la v4 del dataset?
- ¿Qué transformación (script) generó exactamente este dataset de
  features a partir del dataset crudo?

Vas a practicar esto en el lab de
`04-stack-tecnico/lab-nivel1-semiautomatizado`.

### 2.3 Versionado de modelos — registro de modelos (MLflow Model Registry y equivalentes)

Un modelo entrenado no es solo un archivo `.pkl`: es un artefacto que
necesita metadata para ser útil en producción:

- Qué métricas obtuvo en validación.
- Con qué versión exacta de código y de datos fue entrenado (enlace a
  los dos ejes anteriores).
- En qué **etapa del ciclo de vida** está: `staging`, `production`,
  `archived`.
- Quién lo aprobó para pasar de `staging` a `production`, y cuándo.

Un **registro de modelos** (MLflow Model Registry, por ejemplo) es
justamente eso: una base de datos de modelos con su linaje completo y
su estado, no solo un repositorio de archivos. La diferencia entre
"guardar un `.pkl` en una carpeta" y "registrar un modelo" es la
diferencia entre el Nivel 0 y el Nivel 1 de madurez de MLOps — la vas a
sentir directamente en `lab-01-pipeline-manual` de esta semana.

## 3. El versionado como decisión de gobernanza, no solo técnica

Esta es la idea central del módulo. Versionar código, datos y modelos
es *técnicamente* sencillo una vez que existen las herramientas. Lo
difícil — y lo que realmente distingue a una organización madura — son
las decisiones de **gobernanza** que rodean ese versionado:

| Decisión de gobernanza | Pregunta que responde | Por qué no es "solo técnica" |
|---|---|---|
| Política de retención | ¿Cuánto tiempo se conserva cada versión de datos y modelos? | Determinada por requisitos regulatorios (p. ej. reglamentos de gestión de riesgo de modelos en banca), no por espacio en disco. |
| Política de aprobación | ¿Quién puede promover un modelo de `staging` a `production`? | Es una decisión de quién tiene autoridad para asumir el riesgo de negocio de esa decisión, no de quién tiene permisos de escritura en el repositorio. |
| Trazabilidad exigida | ¿Qué se debe poder reconstruir ante una auditoría? | Definido por el marco regulatorio del sector (financiero, salud), no por preferencia del equipo de ingeniería. |
| Separación de responsabilidades | ¿Puede la misma persona entrenar y aprobar su propio modelo? | Es un control de gobierno corporativo (evitar conflicto de interés), análogo a la separación entre quien codifica y quien aprueba un despliegue en software crítico. |
| Versionado de datos sensibles | ¿Se puede versionar un dataset con información personal igual que uno sin ella? | Sujeto a regulación de protección de datos (p. ej. habeas data, GDPR-like), que puede prohibir conservar ciertas versiones indefinidamente. |

### Por qué esto importa más en sectores regulados

En banca (Caso A), un regulador puede exigir — años después de tomada
una decisión de crédito — que la entidad reconstruya exactamente qué
modelo, con qué datos y qué lógica de features, produjo el score que
llevó a aprobar o rechazar un crédito específico. Sin un versionado
disciplinado y **gobernado** (no solo técnicamente posible, sino
efectivamente aplicado con políticas claras), esa reconstrucción es
imposible.

En salud (Caso D), la trazabilidad de qué modelo predijo el riesgo de
readmisión de un paciente específico, y con qué datos fue entrenado ese
modelo, puede ser relevante tanto para una auditoría de calidad clínica
como para una eventual disputa legal. El versionado técnico (DVC,
registro de modelos) es la *condición necesaria*; la política de
gobierno que define quién debe consultarlo, cuándo y con qué autoridad,
es la *condición suficiente*.

**La conclusión que debes llevarte de este módulo:** instalar DVC o un
registro de modelos no resuelve el problema de gobernanza. Resuelve el
problema técnico de que *sea posible* gobernar. Que efectivamente se
gobierne depende de decisiones organizacionales — políticas, roles,
procesos de aprobación — que ninguna herramienta impone por sí sola.

## Preguntas de reflexión

1. En tu organización (o en una que conozcas), si tuvieras que
   reconstruir hoy exactamente qué modelo y qué datos produjeron una
   predicción específica de hace seis meses, ¿podrías hacerlo? ¿Qué te
   lo impediría?
2. ¿Quién en tu organización debería tener autoridad para aprobar el
   paso de un modelo de `staging` a `production`, y por qué esa persona
   (o rol) y no otra? ¿Es la misma persona que entrena el modelo?
3. Piensa en un sector regulado que conozcas (financiero, salud,
   seguros, energía). ¿Qué requisito regulatorio específico obligaría a
   esa organización a versionar datos y modelos de una forma particular
   (por ejemplo, tiempo mínimo de retención)?
4. ¿Qué pasaría si una organización tiene las herramientas técnicas de
   versionado (DVC, MLflow) pero ninguna política de gobierno sobre su
   uso? Describe un escenario de falla concreto.
5. ¿Cómo cambiaría tu respuesta a la pregunta 2 si el modelo en
   cuestión tomara decisiones automatizadas sobre personas (crédito,
   salud, contratación) en vez de, por ejemplo, optimizar rutas de
   entrega?
