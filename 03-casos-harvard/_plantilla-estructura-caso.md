# Plantilla narrativa reutilizable para los casos Harvard del curso

## Procedencia de esta plantilla

Extraída de `Caso_Harvard_PricedRight_Novela_Empresarial.docx` (Alfonso
Cubillos), la versión narrativa de un conjunto de borradores del caso
PricedRight (proptech de predicción de precios inmobiliarios). Es la
única de las variantes existentes que sigue la estructura de "novela
empresarial" en 15 partes que se documenta aquí; las otras variantes
(`_Extendido`, `_DobleRol`, `_Prediccion_Precios_Inmuebles`) son
formatos de caso de negocio más convencionales y **no** son la fuente
de esta plantilla.

Este documento no contiene ningún caso nuevo. Es el esqueleto
reutilizable — sección por sección — que se va a aplicar a los cinco
casos de `03-casos-harvard` (banca, retail, fintech, salud,
manufactura), documentando qué es fijo (la "esencia" del formato) y qué
debe adaptarse a cada industria.

## Los principios que no deben perderse al adaptar la plantilla

Antes de entrar sección por sección, estos son los invariantes que
hacen que un caso "se sienta" parte de la misma serie, sin importar la
industria:

1. **Dos protagonistas nombrados desde el Acto I**, uno de negocio y
   uno técnico — el Acto III no introduce personajes nuevos, activa la
   tensión entre los que ya conocimos.
2. **Artefactos textuales literales**, no resumidos: asuntos de correo
   entre comillas, diálogo con guion largo, citas textuales. El caso
   se lee como ficción de negocios, no como un informe.
3. **Métricas concretas y con dirección de cambio** (`+18%
   interanual`, no "las métricas empeoraron").
4. **Tensión sin resolver** en cada acto — ningún acto anterior al V
   dice quién tiene la razón.
5. **Exactamente 3 competidores/alternativas**, cada uno con una razón
   distinta de por qué amenaza.
6. **Exactamente 3 estrategias (A/B/C)**, cada una con consecuencia
   organizacional explícita, no solo técnica.
7. **El "doble futuro" del epílogo nunca es un final feliz simple**:
   uno de los dos futuros siempre desacopla éxito técnico de éxito
   organizacional.
8. **Cuatro equipos de clase, anclados a stakeholders ya presentados**
   en el caso — nunca un rol que el estudiante no vio actuar antes.

## Cómo usar este documento

Cada una de las 15 secciones sigue el mismo formato:

- **Función** — qué trabajo narrativo/pedagógico hace la sección.
- **Elementos obligatorios** — checklist concreto a cumplir al
  escribir la versión de cada industria.
- **Extracto de referencia (PricedRight)** — para anclar el tono.
- **Qué debe variar según la industria** — tabla con las cinco
  industrias del curso.

Al final hay tablas de síntesis cruzada (roles, competidores, peso de
Legal/Riesgo, dataset a usar) para consultar rápido sin releer las 15
secciones completas.

---

## 1. Título con tagline

**Función:** ancla emocional del caso completo en una frase; comunica
el conflicto central antes de leer una sola línea de trama.

**Elementos obligatorios:**
- Nombre de organización ficticia (nunca una marca real reconocible).
- Subtítulo con la fórmula *"una historia de [sustantivo], [sustantivo]
  y [sustantivo]"* — los tres sustantivos deben anticipar el arco
  emocional/técnico del caso.
- Línea secundaria de género: "caso narrativo extendido con dinámicas
  organizacionales y decisiones basadas en datos".

**Extracto de referencia:** *"PricedRight — Una historia de precio,
fricción y aprendizaje"*.

**Qué debe variar según la industria:**

| Industria | Adaptación |
|---|---|
| Banca | Tagline en torno a riesgo/confianza. Ej.: *"una historia de riesgo, confianza y números que deciden por alguien"*. |
| Retail | Tagline en torno a relevancia/ruido. Ej.: *"una historia de gustos, temporadas y la intuición que ya no basta"*. |
| Fintech (fraude) | Tagline en torno a velocidad/sospecha. Ej.: *"una historia de milisegundos, sospecha y confianza rota"*. |
| Salud | Tagline con tono más solemne, nunca "growth-hacky". Ej.: *"una historia de señales tempranas, dudas razonables y decisiones que no son solo del algoritmo"*. |
| Manufactura | Tagline en torno a desgaste/previsión. Ej.: *"una historia de metal fatigado, señales tempranas y decisiones a tiempo"*. |

---

## 2. Acto I — Origen

**Función:** establece la promesa fundacional del producto/negocio y
plantea — sin resolverla — la tensión que el caso completo va a
desarrollar. Humaniza a los dos protagonistas antes de ponerlos en
conflicto.

**Elementos obligatorios:**
- Dos protagonistas con **nombre propio y rol**: uno de negocio, uno
  técnico (anticipan el doble rol del Acto III).
- Una frase-eslogan fundacional, citada textualmente entre comillas.
- Una promesa u objetivo cuantificado desde el origen.
- Un giro temporal breve (año 1 → año 2) que muestra que las
  expectativas del mercado/cliente subieron.

**Extracto de referencia:** Valeria Rojas (CEO, ex-directora de portal
inmobiliario) y Héctor Páez (científico de datos), promesa "precio
correcto desde el día uno"; año 1 vendieron dashboards, año 2 los
clientes pidieron un motor que *justificara* el precio.

**Qué debe variar según la industria:**

| Industria | Adaptación |
|---|---|
| Banca | Promesa sobre *inclusión financiera* en tensión con el riesgo que implica. Giro típico: "empezamos aprobando con reglas simples; ahora el consejo pide crecer sin disparar el default". |
| Retail | Promesa sobre *personalización a escala*. Giro típico: de "catálogo curado a mano" a "miles de SKUs, hace falta recomendar en tiempo real". |
| Fintech (fraude) | Promesa sobre *fricción cero y confianza en el pago*. Giro típico: de "reglas simples anti-fraude" a "los defraudadores ya aprendieron nuestras reglas". |
| Salud | Promesa sobre *acceso a una segunda opinión experta*. El co-fundador técnico casi siempre debe estar acompañado narrativamente de legitimidad clínica (aunque el segundo protagonista sea el data scientist, mencionar a un asesor médico fundador da credibilidad). Tono nunca comercial. |
| Manufactura | Promesa sobre *continuidad operativa y seguridad*. Giro típico: de "mantenimiento por calendario" a "el calendario para máquinas sanas y no anticipa las que van a fallar". |

---

## 3. Escena disparadora

**Función:** obliga a decidir *ahora*; ancla el caso en el tiempo con
un evento concreto e inmediato, no una descripción abstracta de
problema.

**Elementos obligatorios:**
- Encabezado "Escena N — [nombre corto]".
- Un correo o evento con **asunto textual entre comillas**.
- Un personaje secundario (no uno de los dos protagonistas) que
  presiona.
- Una réplica textual de un protagonista que revela una condición o
  límite técnico ya impuesto (planta la semilla de la fricción del
  Acto III).

**Extracto de referencia:** Asunto «Tercera rebaja — urgencia»; Lina
(gerente comercial) presiona; Héctor responde con condición técnica
explícita sobre validación temporal.

**Qué debe variar según la industria:**

| Industria | Adaptación |
|---|---|
| Banca | Evento disparador: hallazgo de auditoría/regulador o pico de mora, no presión comercial. Ej. asunto: «Hallazgo preliminar — visita SFC» o «Alerta mora: cartera Norte +140bps». |
| Retail | Evento estacional/comercial: campaña que no convierte, queja viral. Ej. asunto: «Black Friday: conversión cae 30% vs. plan». |
| Fintech (fraude) | Incidente operativo puntual: cliente corporativo grande amenaza con irse, o pico de contracargos. Ej. asunto: «Cliente Alfa amenaza con cancelar — fraude no detectado anoche». |
| Salud | **Requiere cuidado ético explícito**: nunca un caso clínico real con detalle mórbido. Preferir un hallazgo agregado (auditoría de calidad, alerta de aseguradora) o comunicación de un comité. Ej. asunto: «Comité de calidad: revisar falsos negativos del trimestre». |
| Manufactura | Falla real reciente con costo/tiempo de parada cuantificado, o un *near-miss* de seguridad. Ej. asunto: «Parada no programada — Línea 3, 14 horas». |

---

## 4. Acto II — El tablero político

**Función:** pone a los stakeholders en tensión en el mismo espacio,
muestra métricas concretas "en pantalla" y usa diálogo textual para
caracterizar posturas encontradas sin resolverlas. Introduce el
paisaje competitivo.

**Elementos obligatorios:**
- Descripción espacial de "quién se sienta dónde" (representa
  alianzas/tensiones sin decirlo explícitamente).
- 3-4 métricas concretas con dirección de cambio (ej. "+18%
  interanual").
- Mínimo 2 líneas de diálogo textual (guion largo —) de personajes con
  posturas opuestas.
- Cierre de escena que fija una fecha límite.
- Subsección **"Competidores (y por qué duelen)"** con exactamente 3
  competidores: nombre ficticio, arquetipo de amenaza, una frase de
  por qué "duele" específicamente.

**Extracto de referencia:** sala de juntas con Ventas/Datos/Finanzas/
Legal distribuidos espacialmente; DOM +18%, margen erosionado, acierto
cayendo en barrios premium; PortalMax / FlowCRM / Avaluos&Paz.

**Qué debe variar según la industria:**

| Industria | Métricas típicas en pantalla | Los 3 competidores/alternativas típicos |
|---|---|---|
| Banca | Tasa de default, PSI/drift del score, costo de adquisición vs. LTV, hallazgos del regulador. | Neobanco ágil sin fricción regulatoria percibida · banco tradicional con marca/confianza pero lento · buró de datos alternativos que amenaza con desintermediar el scoring propio. |
| Retail | Tasa de conversión, CTR, NPS, rotación de inventario. | Marketplace grande con algoritmo propietario (amenaza de escala) · boutique de nicho con curaduría humana (amenaza de "toque humano") · estimador/recomendador genérico gratuito que los clientes citan para exigir descuentos. |
| Fintech (fraude) | Tasa de fraude, falsos positivos (fricción al cliente legítimo), latencia (ms), pérdida mensual en USD. | Proveedor de reglas tradicionales (lento pero "probado") · startup de ML de fraude de última generación (amenaza de quedar atrás técnicamente) · red de pagos que empieza a incluir su propio scoring de fraude (amenaza de comoditización). |
| Salud | Sensibilidad/especificidad, tiempo hasta diagnóstico, tasa de reingreso, hallazgos de auditoría de calidad. **Tratar "competidores" como alternativas, nunca en tono agresivo.** | Sistema de otro proveedor certificado · práctica clínica tradicional sin apoyo de IA · startup con aprobación regulatoria más rápida. Evitar cualquier lenguaje que suene a "vender diagnósticos". |
| Manufactura | MTBF/MTTR, horas de parada no programada, costo correctivo vs. preventivo. | Proveedor establecido de sensores/software de mantenimiento predictivo · integrador que ofrece mantenimiento predictivo "gratis" atado a venta de equipos nuevos · el status quo del mantenimiento preventivo por calendario (la inercia organizacional como "competidor"). |

---

## 5. Acto III — Dos caminos, dos roles

**Función:** núcleo pedagógico del caso — el estudiante sostiene dos
perspectivas en tensión real, no una sola. Hace explícito el choque
con los demás stakeholders.

**Elementos obligatorios:**
- Encabezado explícito de que el estudiante vive ambos roles.
- **Rol A (negocio):** 2-3 responsabilidades/objetivos en bullets.
- **Rol B (técnico/datos):** 2-3 responsabilidades/objetivos en
  bullets, incluyendo al menos una restricción metodológica explícita
  (ej. "prevenir leakage").
- Subsección **"La fricción sana"** que menciona explícitamente a
  *cada uno* de los demás stakeholders relevantes (mínimo Finanzas +
  Legal + un tercero), qué quiere cada uno, en una frase por actor.

**Extracto de referencia:** Rol A = CMO (Valeria); Rol B = Científico
de Datos (Héctor); la fricción sana menciona a Lina (Ventas), Finanzas,
Legal y la Junta, cada uno con su propia frase de postura.

**Qué debe variar según la industria:**

| Industria | Rol A (negocio) | Rol B (técnico) | Quién pesa más en "la fricción sana" además de Finanzas/Legal |
|---|---|---|---|
| Banca | Chief Risk Officer / VP de Producto de Crédito (no CMO — el negocio gira en torno al riesgo). | Data Scientist de riesgo de crédito. | Legal/Cumplimiento pesa casi tanto como Riesgo mismo (SARLAFT, hábeas data, reportes al regulador). |
| Retail | CMO / Director de Growth (el más cercano al original). | Data Scientist de personalización. | Comercial/Categoría (dueños de marca que temen canibalización) pesa más que Legal. |
| Fintech (fraude) | Head of Trust & Safety / VP de Riesgo de Fraude. | ML Engineer / Data Scientist de fraude. | Producto/Experiencia de Usuario pesa casi tanto como Legal (costo de fricción de los falsos positivos). |
| Salud | Director Médico / Chief Medical Officer (nunca un rol puramente comercial). | Data Scientist / Bioestadístico. | Comité de Ética/Calidad y Cumplimiento regulatorio pesan tanto como el rol médico mismo. |
| Manufactura | Director de Planta / Operaciones. | Data Scientist / Ingeniero de Confiabilidad. | Seguridad Industrial (HSE) — en varias plantas con poder de veto mayor que Legal. |

---

## 6. Acto IV — Contexto y sesgo

**Función:** rompe la ilusión de neutralidad de los datos; conecta el
modelo con la historia/estructura que produjo esos datos, anticipando
la discusión de fairness/gobernanza (`readmision-hospitalaria` y
`modelo-madurez-mlops.md` ya trabajan esta idea).

**Elementos obligatorios:**
- Una metáfora espacial o temporal que sirva de vehículo narrativo (un
  mapa, una línea de tiempo, un recorrido).
- Al menos 3 ejemplos concretos de cómo un subgrupo/segmento es
  tratado de forma sistemáticamente distinta por los datos históricos.
- Una cita textual de un protagonista que reconoce la tensión **sin
  resolverla del todo** (este acto no da la respuesta; la plantea).

**Extracto de referencia:** barrios con sesgos distintos (Stone Brook
ignora remodelaciones, College Creek premia cocinas de lujo, Old Town
castiga cercanía al ferrocarril); cita de Valeria: "Predigan, sí, pero
cuenten la historia correcta a cada propietario".

**Qué debe variar según la industria:**

| Industria | La "metáfora espacial/temporal" | Los 3 ejemplos de sesgo típicos |
|---|---|---|
| Banca | El mapa de segmentos socioeconómicos/tipo de empleo. | Solicitantes de empleo informal sub-scoreados por falta de historial formal (no por riesgo real); regiones con menor penetración bancaria históricamente subestimadas; clientes nuevos penalizados por ausencia de historial, no por comportamiento. |
| Retail | El mapa del catálogo/categorías. | Sesgo de popularidad: productos de alta rotación histórica se refuerzan a sí mismos; catálogo nuevo o de nicho queda invisibilizado; categorías estacionales fuera de temporada "desaparecen" del sistema de recomendación. |
| Fintech (fraude) | El mapa geográfico/de canal. | Transacciones transfronterizas marcadas como sospechosas de forma desproporcionada; comercios informales o nuevos penalizados por falta de historial; ciertos canales (APIs de terceros) heredan la reputación de fraudes pasados no relacionados. |
| Salud | El mapa demográfico/socioeconómico (barrios, aseguradoras, tipo de hospital). Conecta directo con `readmision-hospitalaria`. **El acto más sensible de los cinco — máximo cuidado de tono.** | Menor acceso a seguimiento ambulatorio en niveles socioeconómicos bajos (no menor severidad clínica); pacientes sin seguro con menos datos de historial registrados; comorbilidades subregistradas en poblaciones con menor acceso histórico al sistema. |
| Manufactura | El mapa de generación/tipo de máquina o línea. | Máquinas antiguas o de proveedores menos instrumentados generan menos datos de calidad, quedando "invisibles" pese a mayor riesgo real; líneas nuevas sin historial de fallas suficiente; turnos con menos supervisión registran menos eventos aunque no fallen menos. |

---

## 7. Acto V — Tres estrategias (A/B/C)

**Función:** traduce la decisión de negocio en una decisión técnica
concreta con consecuencias organizacionales diferenciadas — el puente
directo hacia `02-modelos-madurez`.

**Elementos obligatorios:**
- Encabezado narrativo de cuándo/cómo llega la decisión.
- Exactamente 3 estrategias, cada una con:
  - Nombre corto + técnica entre paréntesis.
  - 1-2 líneas de descripción técnica (features, modelo, validación).
  - Línea de **"Entrega"** (artefacto concreto que produce).
  - Línea de **"Implicación organizacional"** (adopción, complejidad
    operativa, esfuerzo de MLOps — debe alinearse con los niveles de
    madurez de `02-modelos-madurez/modelo-madurez-mlops.md`).

**Extracto de referencia:** A) Elastic Net explicable — adopción
rápida, precisión moderada; B) CatBoost con quantiles — mayor esfuerzo
de MLOps, necesita "traductores" para Ventas; C) Híbrido por
segmentos — complejidad operativa, exige RACI claro.

**Qué debe variar según la industria:**

| Industria | Estrategia A (simple/explicable) | Estrategia B (alto desempeño) | Estrategia C (híbrida) |
|---|---|---|---|
| Banca | Scorecard/regresión logística, aceptado por el regulador. | Gradient boosting con capas de explicabilidad (SHAP) para auditoría. | Modelo distinto por segmento de riesgo (cliente nuevo vs. recurrente). |
| Retail | Reglas/heurísticas de recomendación. | Collaborative filtering/embeddings, mayor esfuerzo de feature store. | Modelo por categoría o segmento de usuario (nuevo vs. VIP). |
| Fintech (fraude) | Reglas + modelo simple de baja latencia. | Ensamble/red neuronal, mayor precisión pero riesgo de "caja negra" ante disputas. | Reglas duras para casos evidentes + modelo para zona gris, diseñado para tiempo real. |
| Salud | Modelo simple y explicable, con revisión humana obligatoria siempre. | Modelo de mayor desempeño, exige validación clínica más extensa y proceso regulatorio más largo. | Modelo por subpoblación/tipo de caso, priorizando revisión humana en los de mayor incertidumbre. |
| Manufactura | Umbrales/reglas de sensor, ya "explicable" para el operario. | Modelo de series de tiempo (detección de anomalías/RUL), exige infraestructura de streaming. | Modelo por tipo de máquina/línea (la física de degradación difiere entre equipos). |

---

## 8. Dinámicas organizacionales: dueños + RACI

**Función:** hace explícito y auditable quién es responsable de qué,
ancla el caso a una estructura de gobierno replicable en la vida real.

**Elementos obligatorios:**
- Lista de 5 roles, cada uno con una frase "dueño de qué": negocio,
  técnico, "adopción/uso", Finanzas, Legal/Riesgo.
- Tabla RACI de 4 actividades clave del piloto × roles, con siglas
  R/A/C/I explícitas.

**Extracto de referencia:** CMO dueña del outcome; Head of Data dueño
del método; Ventas dueña de la adopción; Finanzas dueña del ROI; Legal
dueña de disclaimers. RACI: recomendar modelo, definir métricas,
reporte al propietario, monitoreo y reentreno.

**Qué debe variar según la industria:**

| Industria | Diferencia clave en el RACI respecto al original |
|---|---|
| Banca | Agrega un rol de "Oficial de Cumplimiento/Riesgo de Modelo" que suele ser **Aprobador (A)**, no solo Consultado — a diferencia de retail. |
| Retail | El rol de "adopción" es Categoría/Comercial o Marketing de Producto; Legal casi siempre queda como Informado (I). |
| Fintech (fraude) | Agrega "Operaciones/Soporte al cliente", que gestiona disputas de falsos positivos: Consultado en la definición del umbral, Responsable del proceso de apelación. |
| Salud | El "dueño del outcome" debe ser un rol clínico (Director Médico), no comercial. Agrega un Comité de Ética/Calidad que casi siempre es **Aprobador (A)** del despliegue. |
| Manufactura | Agrega Seguridad Industrial/HSE, que puede tener **poder de veto unilateral** sobre el despliegue si hay implicación de seguridad física — distinto a cualquier otro caso. |

---

## 9. Cultura: regla + ritual

**Función:** hace tangible que la madurez de MLOps no es solo
tecnología sino cultura organizacional (conecta con
`01-fundamentos-tecnicos/modulo-02-versionado.md`); modela
comportamiento deseable de forma memorable.

**Elementos obligatorios:**
- 1-2 reglas de seguridad psicológica citadas textualmente entre
  comillas, atribuidas a un protagonista.
- 1 ritual concreto con cadencia explícita y nombre propio.

**Extracto de referencia:** "La métrica manda, no el ego" / "Si un
barrio sale mal, aprendemos, no señalamos"; ritual: "postmortem sin
culpables" cada viernes.

**Qué debe variar según la industria:**

| Industria | Adaptación del ritual/regla |
|---|---|
| Banca | Ritual formal: comité de riesgo de modelo periódico, no solo un "postmortem" informal — la regla de seguridad psicológica debe convivir con consecuencias regulatorias reales. |
| Retail | Ritual más informal y frecuente (retro semanal de campaña), tono ágil/startup — el más cercano al original. |
| Fintech (fraude) | Ritual de cadencia muy corta (diaria o semanal): revisión de incidentes de fraude/falsos positivos. |
| Salud | La regla debe distinguir explícitamente "error de sistema para aprender sin culpar" de la seguridad del paciente, que **nunca** es negociable; el ritual incluye siempre presencia clínica, no solo de datos/negocio. |
| Manufactura | Ritual anclado a revisión de incidentes de seguridad/paradas no programadas — encaja con culturas de *near-miss reporting* ya existentes en HSE industrial. |

---

## 10. Microescenas

**Función:** aporta textura y datos "de pasillo" sin extender la
narrativa principal; da evidencia concreta desde la voz de
stakeholders secundarios.

**Elementos obligatorios:**
- 3-4 fragmentos, cada uno de máximo ~3 líneas.
- Etiqueta de formato + autor (ej. "Correo de Finanzas:").
- Canales distintos entre sí (correo, chat, nota).
- Al menos uno con un número/dato concreto.
- Al menos uno desde Legal/cumplimiento.

**Extracto de referencia:** correo de Finanzas con sensibilidad de
payback; chat de Ventas citando una exclusividad ganada; nota de Legal
sobre el disclaimer de bandas de precio.

**Qué debe variar según la industria:**

| Industria | Microescena adicional/distintiva a incluir |
|---|---|
| Banca | Microescena de Riesgo/Cumplimiento citando una norma o hallazgo específico (ej. reporte a la Superintendencia); tono más formal que las demás. |
| Retail | Puede incluir una cita textual de una reseña/queja de cliente en redes sociales como "voz externa". |
| Fintech (fraude) | Microescena desde Soporte al Cliente citando una disputa de falso positivo — el "costo humano" de la fricción. |
| Salud | **Máximo cuidado ético:** ninguna microescena debe simular un caso clínico real reconocible ni detalle mórbido. Preferir nota de comité de calidad o retroalimentación agregada/anonimizada de pacientes. |
| Manufactura | Microescena desde el operario de planta/mantenimiento (voz de piso) citando una alerta útil o una falsa alarma que generó desconfianza. |

---

## 11. Plan analítico técnico (2 sprints)

**Función:** da al rol técnico un plan operativo concreto y
verificable; es el puente directo entre el caso narrativo y los labs
de `04-stack-tecnico`.

**Elementos obligatorios:**
- **Sprint 1:** objetivo de una línea, EDA (variables concretas),
  features (técnica concreta), modelo (algoritmo nombrado), métricas
  nombradas explícitamente, entregable concreto.
- **Sprint 2:** estructura equivalente de mayor sofisticación,
  incluyendo explícitamente una política anti-leakage o de validación
  temporal/robustez, y un entregable de tablero técnico o runbook de
  monitoreo.

**Extracto de referencia:** Sprint 1 — Elastic Net + SHAP + reporte de
1 página; Sprint 2 — CatBoost con quantiles + validación temporal +
anti-leakage + tablero técnico.

**Qué debe variar según la industria:**

| Industria | Dataset del curso a usar | Particularidad técnica obligatoria en el plan |
|---|---|---|
| Banca | `datasets-sinteticos/scoring-crediticio-banca` | Debe abordar el drift entre periodos (`2022-Q4` vs. `2023-Q4`); anti-leakage típico: variables posteriores a la decisión de crédito. |
| Retail | `datasets-sinteticos/recomendacion-retail` | Métricas de precisión@k y conversión incremental; anti-leakage típico: usar el evento de compra actual como feature de sí mismo. |
| Fintech (fraude) | `datasets-sinteticos/fraude-fintech` | Métricas PR-AUC/recall a FPR fijo (nunca accuracy, clases desbalanceadas); Sprint 2 debe abordar explícitamente latencia/tiempo real. |
| Salud | `datasets-sinteticos/readmision-hospitalaria` | EDA debe incluir análisis de disparidad por subgrupo; Sprint 2 debe incluir auditoría de fairness (TPR/FPR por subgrupo) como entregable obligatorio, no opcional. |
| Manufactura | `datasets-sinteticos/mantenimiento-predictivo-manufactura` | EDA de series de tiempo (ventanas de degradación); métrica de horizonte de anticipación (RUL), no solo clasificación binaria. |

---

## 12. Decisión doble

**Función:** cristaliza el Acto III en una acción concreta y
verificable por rol — el "entregable de decisión" que cierra el arco
antes del epílogo.

**Elementos obligatorios:**
- 2-3 sub-decisiones para el Rol A, en verbos de acción (elige,
  define, redacta).
- 2-3 sub-decisiones para el Rol B, en verbos de acción (selecciona,
  fija, define).

**Extracto de referencia:** CMO elige A/B/C, define ciudades piloto,
redacta mensaje a agentes; Data Scientist selecciona baseline/bandas,
fija umbrales de éxito, define reentreno y alertas de drift.

**Qué debe variar según la industria:** la *forma* no cambia (siempre
verbos de acción concretos); el *contenido* hereda directamente de las
adaptaciones ya hechas en el Acto III y el Acto V. Nota específica: en
salud, la decisión del Rol A casi siempre debe incluir definir el
protocolo de intervención humana obligatoria, no solo elegir A/B/C.

---

## 13. Epílogo — dos futuros probables

**Función:** evita el cierre falso de "todo salió bien"; enseña que
éxito técnico y adopción organizacional son ejes independientes
(conecta con `01-fundamentos-tecnicos/modulo-03-monitoreo-basico.md`,
monitoreo técnico/modelo vs. de negocio).

**Elementos obligatorios:**
- **Futuro A "Convergencia":** 2-3 resultados cuantificados positivos
  + una consecuencia de negocio concreta.
- **Futuro B "Disonancia":** invierte la relación éxito
  técnico/adopción (en cualquiera de los dos sentidos) + una acción de
  mitigación concreta.

**Extracto de referencia:** Convergencia = cobertura >80%, DOM -22%,
genera referidos. Disonancia = precisión sin adopción; se activa el
plan C con nuevo RACI.

**Qué debe variar según la industria:**

| Industria | Forma típica de la "Disonancia" |
|---|---|
| Banca | El modelo mejora el AUC pero Riesgo/Legal no lo aprueba para producción por falta de explicabilidad ante el regulador — fallo de gobernanza, no de adopción comercial. |
| Retail | El modelo mejora la relevancia pero Comercial/Categoría lo bloquea porque canibaliza productos propios — fricción de incentivos internos. |
| Fintech (fraude) | El modelo reduce el fraude pero dispara falsos positivos y clientes grandes amenazan con irse — el trade-off central del caso reaparece en el epílogo. |
| Salud | **Máximo cuidado:** nunca dramatizar un desenlace clínico negativo con detalle explícito. Preferir "el comité de ética exige un periodo de validación adicional antes de escalar" — fricción de gobernanza, no tragedia individual. |
| Manufactura | El modelo predice bien pero los operarios ignoran las alertas por desconfianza (fatiga de alarmas) — fallo de adopción humana en planta. |

---

## 14. Material para clase: 4 equipos

**Función:** convierte el caso en actividad de aula operativa con
entregables diferenciados y complementarios por rol.

**Elementos obligatorios:**
- Exactamente 4 equipos, cada uno anclado a un stakeholder **ya
  presentado en el caso** (nunca un rol nuevo).
- Un entregable concreto y verificable por equipo (formato +
  contenido).

**Extracto de referencia:** Equipo 1 (CMO) correo + script de agente;
Equipo 2 (Datos) EDA + baseline + cobertura de bandas; Equipo 3
(Finanzas) sensibilidad de ROI; Equipo 4 (Legal/Brand) disclaimers +
tono de marca.

**Qué debe variar según la industria:** el Equipo 2 (Datos) cambia de
entregable según el dataset/modelo de la industria (ver sección 11);
el Equipo 1 cambia de nombre según quién sea el Rol A (Riesgo en
banca, Trust & Safety en fintech, Dirección Médica en salud,
Operaciones en manufactura); el Equipo 4 cambia de "Legal/Brand" a
"Legal/Cumplimiento" (banca, salud, con mayor peso relativo) o a
"Legal/Seguridad" (manufactura, si aplica HSE).

---

## 15. Guía de evaluación: 4 criterios

**Función:** comunica explícitamente qué se premia, evitando que el
estudiante optimice solo la parte técnica o solo la narrativa de
negocio.

**Elementos obligatorios (los 4 criterios son fijos en su *tipo*,
varía su formulación exacta):**
1. Coherencia entre decisión de negocio y evidencia técnica.
2. Manejo del riesgo (sesgo, leakage) y claridad de las explicaciones.
3. Diseño del piloto: métricas, adopción, aprendizaje, escalamiento.
4. Un criterio "humano" de cierre: ¿el resultado es comprensible y
   confiable para el stakeholder no técnico final?

**Extracto de referencia:** *"Narrativa: ¿puede un propietario
entender y confiar en el precio?"*

**Qué debe variar según la industria (el criterio 4 cambia de actor):**

| Industria | Formulación del criterio 4 |
|---|---|
| Banca | ¿Puede un solicitante de crédito entender por qué fue aprobado o rechazado? |
| Retail | ¿Puede un cliente entender por qué se le recomienda esto? |
| Fintech (fraude) | ¿Puede un comercio entender por qué se bloqueó su transacción? |
| Salud | ¿Puede un profesional clínico confiar y actuar sobre esta señal sin que sustituya su juicio? |
| Manufactura | ¿Puede un operario de planta confiar y actuar sobre esta alerta? |

---

## Tablas de síntesis cruzada

### Rol A / Rol B por caso

| Caso | Rol A (negocio) | Rol B (técnico) |
|---|---|---|
| A — Banca | Chief Risk Officer / VP Producto de Crédito | Data Scientist de riesgo de crédito |
| B — Retail | CMO / Director de Growth | Data Scientist de personalización |
| C — Fintech (fraude) | Head of Trust & Safety / VP Riesgo de Fraude | ML Engineer / Data Scientist de fraude |
| D — Salud | Director Médico / Chief Medical Officer | Data Scientist / Bioestadístico |
| E — Manufactura | Director de Planta / Operaciones | Data Scientist / Ingeniero de Confiabilidad |

### Quién pesa más además de Finanzas (peso relativo de gobierno/riesgo)

| Caso | Actor de mayor peso narrativo además del Rol A/B y Finanzas |
|---|---|
| A — Banca | Legal/Cumplimiento (SARLAFT, hábeas data, regulador) — casi Aprobador en el RACI. |
| B — Retail | Comercial/Categoría (temor a canibalización de marca). |
| C — Fintech (fraude) | Producto/Experiencia de Usuario (costo de fricción de falsos positivos). |
| D — Salud | Comité de Ética/Calidad — Aprobador del despliegue. |
| E — Manufactura | Seguridad Industrial/HSE — puede tener veto unilateral. |

### Dataset del curso por caso

| Caso | Dataset (`datasets-sinteticos/`) | Reto técnico central heredado del dataset |
|---|---|---|
| A — Banca | `scoring-crediticio-banca` | Drift entre periodos (2022-Q4 vs. 2023-Q4) |
| B — Retail | `recomendacion-retail` | Estacionalidad (Black Friday, Navidad, vuelta al cole) |
| C — Fintech | `fraude-fintech` | Clases desbalanceadas + volumen/latencia tiempo real |
| D — Salud | `readmision-hospitalaria` | Sesgo algorítmico mediado por acceso, no solo severidad |
| E — Manufactura | `mantenimiento-predictivo-manufactura` | Series de tiempo con eventos de falla raros |

## Checklist final antes de escribir un caso nuevo

- [ ] ¿Los dos protagonistas del Acto I son exactamente los dos roles
      del Acto III (nadie nuevo aparece en el III)?
- [ ] ¿El asunto de correo de la Escena disparadora está entre
      comillas y es específico del dominio (no genérico)?
- [ ] ¿Hay exactamente 3 competidores/alternativas y 3 estrategias
      A/B/C?
- [ ] ¿El Acto IV nombra al menos 3 ejemplos concretos de sesgo
      histórico en los datos, ligados al data-dictionary real del
      dataset del curso?
- [ ] ¿El RACI incluye el actor de mayor peso de gobierno específico
      de esa industria (tabla de síntesis arriba)?
- [ ] ¿El plan de 2 sprints referencia el dataset real del curso y su
      reto técnico central?
- [ ] ¿El epílogo desacopla éxito técnico de éxito organizacional en
      el Futuro B?
- [ ] ¿Los 4 equipos de clase están anclados a stakeholders ya
      presentados, sin roles nuevos?
- [ ] ¿El criterio 4 de evaluación nombra al stakeholder no técnico
      correcto de esa industria?
- [ ] Para salud en particular: ¿se revisó el tono en las secciones 3
      (escena disparadora), 10 (microescenas) y 13 (epílogo) para
      evitar dramatizar desenlaces clínicos individuales?
