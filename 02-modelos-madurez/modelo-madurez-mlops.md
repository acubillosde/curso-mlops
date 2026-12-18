# El modelo de madurez de MLOps: cuatro niveles, una decisión gerencial

**Semanas 3-4** · Núcleo conceptual del curso

## Cómo leer este documento

Este no es un documento técnico sobre cómo implementar herramientas.
Es un documento para **tomar una decisión de inversión**. Cada nivel de
madurez que vas a leer aquí representa un punto distinto en una curva
de costo-riesgo: más automatización reduce ciertos riesgos operativos y
de gobernanza, pero tiene un costo — en dinero, en tiempo de personas
especializadas, y en velocidad de iteración — que no siempre está
justificado.

La pregunta que este módulo busca que sepas responder no es *"¿cómo
implementamos CI/CD para modelos?"* sino:

> **¿Qué nivel de madurez necesita, de verdad, este caso de uso
> específico — ni más, ni menos?**

Subestimar la madurez necesaria expone a la organización a riesgos que
pueden ser severos (una decisión de crédito no auditable, un modelo de
diagnóstico médico degradado sin que nadie lo note). Pero
sobreestimarla también tiene un costo real: presupuesto desviado,
tiempo de lanzamiento más lento, y un aparato de gobierno que puede
terminar paralizando iniciativas de bajo riesgo que no lo necesitaban.
Ambos errores son errores de gestión, no solo de ingeniería.

Ya viviste el Nivel 0 en carne propia en `01-fundamentos-tecnicos/lab-01-pipeline-manual`.
Este documento formaliza esa experiencia y la extiende a los tres
niveles siguientes.

## El modelo de un vistazo

| | **Nivel 0 — Manual** | **Nivel 1 — Semi-automatizado** | **Nivel 2 — CI/CD automatizado** | **Nivel 3 — CI/CD/CT con gobernanza total** |
|---|---|---|---|---|
| **Qué está automatizado** | Nada. Todo vive en notebooks y en la memoria de una persona. | Tracking de experimentos y versionado de datos/modelos. El despliegue sigue siendo manual. | Todo el pipeline de entrenamiento, validación y despliegue, disparado por integración continua. | Todo lo del Nivel 2, más reentrenamiento continuo (CT) disparado por monitoreo, con aprobación gobernada. |
| **Analogía** | Un artesano que hace todo a mano. | Un taller con inventario ordenado, pero que sigue ensamblando a mano. | Una línea de ensamblaje automatizada. | Una línea de ensamblaje con sensores de calidad que ajustan el proceso solos, bajo supervisión de un comité. |
| **Herramientas típicas del curso** | Ninguna (ver el lab de la Semana 1) | MLflow + DVC (`04-stack-tecnico/lab-nivel1-semiautomatizado`) | + Airflow/Azure ML Pipelines, comparación campeón-challenger (`lab-nivel2-cicd`) | + PSI/Evidently + rollback automático + SHAP + comité de gobierno (`lab-nivel3-gobernanza`) |

## Nivel 0 — Manual

### Características técnicas

Todo el ciclo de vida (`01-fundamentos-tecnicos/modulo-01-pipeline-ml.md`)
ocurre dentro de notebooks ejecutados a mano. No existe versionado
formal de datos ni de modelos; el código puede estar en Git, pero sin
disciplina de vincular una versión de código con la versión de datos y
el modelo que produjo. El despliegue consiste en copiar un archivo
serializado (`.pkl`, `.joblib`) a donde el sistema que sirve
predicciones lo pueda leer. No hay monitoreo automatizado: si el
modelo se degrada, alguien tiene que notarlo por accidente o por una
queja externa.

### Perfil organizacional típico

Empresas en etapa muy temprana, pilotos de innovación dentro de una
empresa más grande, o equipos que están validando si un caso de uso de
ML tiene valor antes de invertir en infraestructura. También es común
encontrar este nivel en equipos académicos o de investigación aplicada
que trabajan en proyectos aislados.

### Estructura de equipo requerida

Una persona — típicamente un data scientist "full-stack" que hace de
analista, modelador e ingeniero de despliegue al mismo tiempo. No hay
separación de roles ni proceso de revisión independiente.

### Costo aproximado de implementación

Bajo en términos de infraestructura (no hay plataforma que mantener),
pero el costo real está escondido en el tiempo: cada tarea que en un
nivel superior estaría automatizada consume horas de una persona
calificada cada vez que se repite. No hay costo de licencias ni de
plataforma; el "presupuesto" es, en la práctica, el salario de esa
persona y su disponibilidad.

### Riesgo de que este nivel sea insuficiente

- **Imposibilidad de auditoría:** si el modelo toca decisiones sobre
  personas (crédito, salud, empleo) y no hay trazabilidad de qué datos
  y qué código produjeron una predicción específica, la organización
  queda expuesta ante cualquier requerimiento regulatorio o legal.
- **Bus factor de uno:** todo el conocimiento operativo vive en una
  persona. Si esa persona se va, cambia de rol o simplemente está de
  vacaciones, nadie más puede reproducir, depurar o reentrenar el
  modelo con confianza.
- **Degradación silenciosa:** sin monitoreo, un modelo puede estar
  tomando decisiones cada vez peores durante meses sin que nadie lo
  note — como viste en el lab de la Semana 1.
- **Fallas humanas no detectadas:** un error de copiar-pegar en el
  feature engineering, o una versión distinta de una librería, puede
  producir un modelo silenciosamente distinto sin que exista ningún
  mecanismo que lo detecte.

### Riesgo de sobre-invertir en mantenerse en este nivel

El Nivel 0 en sí mismo casi no tiene costo de infraestructura que
"sobre-invertir", pero sí existe un riesgo simétrico: **permanecer en
Nivel 0 más tiempo del que el caso de uso justifica**. Cada hora que
una persona calificada dedica a repetir manualmente un proceso que ya
demostró valor de negocio es una hora de costo de oportunidad — tiempo
que no se dedica a explorar nuevos casos de uso, y que además acumula
riesgo operativo cada vez que se repite el proceso a mano. La pregunta
gerencial correcta en Nivel 0 no es "¿cuánto cuesta subir de nivel?"
sino **"¿cuánto nos está costando ya, en riesgo acumulado y en tiempo
de personas caras, no haber subido?"**

## Nivel 1 — Semi-automatizado (tracking y versionado)

### Características técnicas

El entrenamiento sigue siendo iniciado manualmente, pero cada corrida
queda registrada: qué código, qué datos, qué hiperparámetros y qué
métricas produjo (MLflow). Los datasets están versionados de forma
reproducible (DVC), de modo que es posible volver a cualquier versión
anterior de datos y código a la vez. Existe un registro de modelos
(model registry) con estados básicos (`staging`, `production`), pero
la promoción entre estados y el despliegue final siguen requiriendo
una acción manual de una persona.

### Perfil organizacional típico

Empresas que ya tienen más de un modelo en producción, o que tuvieron
al menos un incidente (un modelo se rompió, o nadie pudo explicar por
qué una predicción específica salió como salió) que hizo evidente la
necesidad de poder reconstruir el pasado. Es habitual encontrar este
nivel en equipos de datos que están profesionalizándose pero que aún
no tienen presupuesto o prioridad para construir una plataforma
completa de MLOps.

### Estructura de equipo requerida

Entre dos y cuatro personas: uno o más data scientists, y típicamente
una persona (no necesariamente dedicada al 100%) que mantiene la
infraestructura de tracking y versionado — a menudo el data scientist
más senior del equipo, actuando parcialmente como ML engineer.

### Costo aproximado de implementación

Medio-bajo. El costo de licencias suele ser nulo o bajo (las
herramientas de este nivel — MLflow, DVC — son open source; el costo
real está en la infraestructura donde corren, que puede ser modesta).
El costo de tiempo es de semanas para el montaje inicial y horas
recurrentes de mantenimiento — significativamente menor que construir
una plataforma de CI/CD completa.

### Riesgo de que este nivel sea insuficiente

- **El despliegue manual se vuelve el cuello de botella crítico:**
  cuantos más modelos o más frecuencia de actualización necesite el
  negocio, más se siente el costo de que cada despliegue dependa de
  una persona ejecutando pasos a mano — y más probable es un error
  humano en ese proceso repetitivo.
- **Sin monitoreo automatizado**, seguir dependiendo de que alguien
  "se acuerde" de revisar el desempeño del modelo periódicamente sigue
  siendo un punto de falla, aunque ya exista trazabilidad para
  investigar el problema una vez detectado.
- Para casos de uso donde el patrón de datos cambia rápido (fraude,
  por ejemplo), este nivel no ofrece ninguna vía para reaccionar más
  rápido que "alguien decide manualmente reentrenar".

### Riesgo de sobre-invertir en este nivel

Construir disciplina de tracking y versionado elaborada para un solo
modelo de bajo impacto y de muy baja frecuencia de actualización (por
ejemplo, un modelo que se reentrena una vez al año para un reporte
interno) puede ser desproporcionado. El riesgo aquí no es tanto
financiero como de **fricción de proceso**: exigir a un equipo pequeño
que documente exhaustivamente cada experimento cuando el caso de uso
no lo amerita retrasa la iteración sin reducir un riesgo real.

## Nivel 2 — CI/CD automatizado

### Características técnicas

El pipeline completo — desde la ingesta hasta el despliegue — está
orquestado (Airflow, Azure ML Pipelines) y se ejecuta sin intervención
manual una vez disparado. La integración continua valida
automáticamente que un modelo candidato cumple umbrales mínimos antes
de promoverlo. Existe un feature store que garantiza que la misma
lógica de features se use en entrenamiento y en inferencia,
eliminando el *training-serving skew* que viste en el lab manual. El
despliegue es reproducible (contenedores) y puede revertirse a una
versión anterior de forma controlada.

### Perfil organizacional típico

Organizaciones donde los modelos de ML son parte **crítica del
producto**, no solo analítica interna de apoyo — por ejemplo, un motor
de recomendación que afecta directamente los ingresos, o un sistema de
scoring que procesa un volumen alto de solicitudes. Suele coincidir
con empresas que ya tienen cultura de ingeniería de software madura
(CI/CD para software tradicional ya es una práctica establecida) y
están extendiendo esa disciplina a ML.

### Estructura de equipo requerida

Entre cinco y diez personas, con roles empezando a diferenciarse:
data scientists dedicados a experimentación, uno o más ML engineers
dedicados a mantener los pipelines de producción, y frecuentemente
soporte compartido de una plataforma/DevOps más amplia de la empresa.
Empieza a tener sentido hablar de un "equipo de plataforma de ML".

### Costo aproximado de implementación

Medio-alto. Requiere inversión sostenida en infraestructura de
orquestación y cómputo, y varios meses de trabajo especializado para
consolidar pipelines confiables — no es un proyecto de una sola
persona en unas semanas, como el Nivel 1. El costo de mantenimiento
también sube: una plataforma orquestada necesita a alguien que la
opere y la actualice.

### Riesgo de que este nivel sea insuficiente

- **"Tuberías rápidas pero sin ojos":** un pipeline de CI/CD impecable
  puede seguir desplegando, automáticamente y con confianza, un modelo
  que se está degradando frente a un mundo que cambió — si no existe
  monitoreo continuo de drift y desempeño, la automatización del
  despliegue no resuelve el problema de saber *cuándo* hace falta un
  modelo nuevo.
- En sectores regulados, la ausencia de un aparato de gobierno formal
  (más allá de tests automatizados) puede no satisfacer requisitos de
  auditoría que exigen aprobación humana documentada, no solo
  validación técnica automática.

### Riesgo de sobre-invertir en este nivel

Construir un feature store y una orquestación compleja para uno o dos
modelos de bajo riesgo y baja frecuencia de cambio es sobre-ingeniería
clásica: la carga de mantener la plataforma (alguien tiene que operar
Airflow, actualizar el feature store, dar soporte) puede superar
fácilmente el valor que esos modelos específicos generan. Es un error
frecuente de equipos de plataforma que replican, por defecto, la
arquitectura de su caso de uso más exigente a casos que no lo
necesitaban.

## Nivel 3 — CI/CD/CT con gobernanza total

### Características técnicas

Todo lo del Nivel 2, más **reentrenamiento continuo (CT)**: el sistema
detecta señales de drift o degradación de desempeño
(`01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md`) y dispara
automáticamente un ciclo de reentrenamiento — pero la promoción de ese
modelo candidato a producción pasa por una **aprobación humana
gobernada**, no automática. Existe un registro de modelos con
auditoría completa (quién aprobó qué, cuándo, con qué evidencia),
políticas de rollback documentadas, y monitoreo en las tres capas
(técnica, de modelo, de negocio) descritas en el Módulo 3 de la
Semana 2.

### Perfil organizacional típico

Sectores regulados (banca, salud, seguros) donde existe una función
formal de gestión de riesgo de modelos, o empresas a una escala donde
operan decenas o cientos de modelos simultáneamente y la supervisión
caso por caso ya no es viable. Suele existir un comité
interdisciplinario (negocio, riesgo/legal, técnico) que revisa
modelos de alto impacto antes de su despliegue o de cambios mayores.

### Estructura de equipo requerida

Diez o más personas, con roles especializados: ingenieros de MLOps
dedicados, un responsable de riesgo de modelos (*model risk officer*
o equivalente), función de auditoría de IA, y un comité de gobierno
con representación de negocio y legal/cumplimiento, además de los
equipos técnicos de los niveles anteriores.

### Costo aproximado de implementación

Alto, y sostenido en el tiempo — no es una inversión de una sola vez.
Incluye plataforma, personal especializado (que suele ser escaso y
costoso en el mercado), y el costo de proceso de las revisiones de
gobierno (tiempo de comité, documentación de cumplimiento). Puede
representar una fracción significativa del presupuesto de tecnología
del área que posee esos modelos.

### Riesgo de que este nivel sea insuficiente

Incluso en el nivel más alto, la madurez puede ser insuficiente **en
efectividad, no en aparato**: un comité de gobierno que aprueba
modelos sin realmente entender la evidencia técnica que revisa
("gobierno de sello de goma") da una falsa sensación de control. Un
sistema de CT que reentrena automáticamente pero cuya aprobación
humana es una formalidad sin escrutinio real no reduce el riesgo que
en teoría existe para mitigar — solo lo esconde detrás de más proceso.
La madurez de Nivel 3 exige cultura de responsabilidad genuina, no
solo la existencia de un comité en el organigrama.

### Riesgo de sobre-invertir en este nivel

Este es, con frecuencia, el error más costoso del curso completo:
construir el aparato completo de Nivel 3 para una startup con uno o
dos modelos de bajo riesgo mata la velocidad de iteración que
probablemente es su ventaja competitiva principal, consume presupuesto
desproporcionado en relación con el riesgo real que mitiga, y puede
ahuyentar al talento técnico que prefiere moverse rápido. Es un error
particularmente tentador porque "hacerlo todo bien desde el principio"
suena responsable — pero aplicar gobernanza de banco regulado a un
experimento de bajo riesgo no es prudencia, es una asignación
equivocada de un recurso escaso (tiempo y presupuesto) frente a un
riesgo que no lo justificaba.

## La idea que debes llevarte de este módulo

No existe un nivel de madurez "correcto" en abstracto. Existe un nivel
de madurez correcto **para un caso de uso específico**, determinado
por dos preguntas: *¿qué tan grave es el error de este modelo?* y
*¿con qué frecuencia cambia el patrón de datos que este modelo
aprendió?* Esas dos preguntas son exactamente los dos ejes de la
matriz de decisión que vas a usar en
`matriz-decision-madurez.md`.

## Preguntas para el comité de decisión

1. Piensa en un modelo de ML que exista (o debería existir) en tu
   organización. Si tuvieras que defender frente a un comité de
   presupuesto por qué necesita subir un nivel de madurez, ¿cuál sería
   tu argumento en una frase, sin usar ningún término técnico?
2. ¿Qué pasaría si, en tu organización, el criterio para decidir el
   nivel de madurez de un modelo fuera simplemente "el nivel más alto
   que podamos costear"? ¿Qué se estaría dejando de considerar?
3. Describe una señal de negocio (no técnica) que te haría sospechar
   que un modelo está en un nivel de madurez insuficiente para el
   riesgo que representa.
4. Describe una señal de negocio (no técnica) que te haría sospechar
   que un equipo está sobre-invirtiendo en madurez para un caso de uso
   que no lo justifica.
5. En el Nivel 3, el documento advierte sobre el riesgo de un
   "gobierno de sello de goma". ¿Qué preguntarías, como responsable de
   negocio no técnico, para distinguir un comité de gobierno que
   realmente escrutina modelos de uno que solo firma por firmar?
