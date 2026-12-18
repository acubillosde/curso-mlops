# La matriz de decisión: impacto del error vs. frecuencia de cambio

**Semanas 3-4** · Núcleo conceptual del curso

## Propósito de esta herramienta

`modelo-madurez-mlops.md` describió cuatro niveles de madurez y cerró
con una idea central: el nivel correcto depende del caso de uso, no de
una preferencia general por "estar lo más automatizado posible". Este
documento convierte esa idea en una **herramienta de diagnóstico** que
puedes usar en una conversación de 15 minutos con un responsable de
negocio, sin necesidad de que esa persona entienda ninguna herramienta
técnica.

La matriz cruza dos preguntas gerenciales, no técnicas:

- **Eje vertical — Impacto del error:** si este modelo se equivoca,
  ¿qué tan grave es la consecuencia? (pérdida económica, daño a una
  persona, exposición regulatoria, daño reputacional).
- **Eje horizontal — Frecuencia de cambio en el patrón de datos:**
  ¿con qué velocidad cambia el contexto que el modelo aprendió a
  reconocer? (comportamiento de usuarios, condiciones macro, patrones
  de fraude, catálogo de productos).

Ninguno de los dos ejes se mide con una fórmula exacta — se estiman
con criterio, en conversación con quien conoce el negocio. El valor de
la matriz no es la precisión numérica, sino que **obliga a hacer esas
dos preguntas explícitamente antes de discutir cualquier herramienta.**

## La matriz

```mermaid
quadrantChart
    title Matriz de decision de madurez MLOps
    x-axis Baja frecuencia de cambio del patron de datos --> Alta frecuencia de cambio del patron de datos
    y-axis Bajo impacto del error --> Alto impacto del error
    quadrant-1 Inversion maxima justificada
    quadrant-2 Gobernar sin necesariamente acelerar
    quadrant-3 Nivel base suele ser suficiente
    quadrant-4 Automatizar por eficiencia, no por riesgo
    Scoring crediticio banca: [0.60, 0.85]
    Deteccion de fraude tiempo real: [0.90, 0.90]
    Recomendacion retail: [0.85, 0.25]
    Mantenimiento predictivo industrial: [0.30, 0.72]
    Diagnostico medico asistido: [0.30, 0.95]
```

> Si tu visor no renderiza el diagrama anterior, la tabla de la
> siguiente sección contiene exactamente la misma información.

### La misma matriz, en tabla (referencia confiable)

| | **Baja frecuencia de cambio** | **Alta frecuencia de cambio** |
|---|---|---|
| **Alto impacto del error** | **Cuadrante 2 — Gobernar sin necesariamente acelerar.**<br>El error es grave, pero el patrón de datos no exige reentrenar seguido. Prioridad: validación rigurosa, monitoreo confiable y gobernanza — no necesariamente velocidad de reentrenamiento. Nivel recomendado: **2 fuerte, frontera con 3** (el impacto por sí solo puede empujar a Nivel 3 aunque la frecuencia sea baja). | **Cuadrante 1 — Inversión máxima justificada.**<br>El error es grave y el contexto cambia rápido: la peor combinación posible. Sin CT y sin gobernanza, el modelo se degrada rápido *y* las consecuencias de esa degradación son severas. Nivel recomendado: **3**. |
| **Bajo impacto del error** | **Cuadrante 3 — Nivel base suele ser suficiente.**<br>Ni el error es grave ni el contexto cambia rápido. Invertir en automatización aquí compra velocidad de iteración, no reducción de riesgo — legítimo, pero debe competir por presupuesto con otras prioridades. Nivel recomendado: **0-1**. | **Cuadrante 4 — Automatizar por eficiencia, no por riesgo.**<br>El error no es grave, pero el contexto cambia tan seguido que hacerlo a mano es un cuello de botella operativo. Automatizar aquí se justifica por **productividad del equipo**, no por mitigar un riesgo severo. Nivel recomendado: **1-2**. |

## Los cinco ejemplos, con el razonamiento completo

### 1. Scoring crediticio en banca → Cuadrante 1 (alto impacto / alta-media frecuencia)

- **Impacto del error:** alto. Un falso negativo (aprobar un crédito
  que termina en default) genera pérdida financiera directa; un falso
  positivo (rechazar a un buen pagador) genera exclusión financiera y
  posible exposición regulatoria por discriminación. Además, el sector
  está sujeto a supervisión externa formal.
- **Frecuencia de cambio del patrón:** media-alta. Como viste en el
  dataset del Caso A, un shock macroeconómico puede desplazar de forma
  significativa tanto las variables de entrada (empleo, ingresos) como
  la relación entre esas variables y el riesgo real de default en
  cuestión de trimestres.
- **Nivel recomendado:** **3.** Es exactamente el perfil que motiva
  gobernanza total: alto impacto que exige trazabilidad auditable, y
  frecuencia de cambio suficiente para que el monitoreo de drift y el
  reentrenamiento gobernado no sean un lujo sino una necesidad
  operativa.

### 2. Detección de fraude en tiempo real → Cuadrante 1 (alto impacto / alta frecuencia)

- **Impacto del error:** alto. Un falso negativo es pérdida financiera
  directa e inmediata; un falso positivo bloquea una transacción
  legítima y daña la confianza del cliente — con volumen alto de
  transacciones, ambos costos se multiplican rápido.
- **Frecuencia de cambio del patrón:** muy alta, y **adversarial**: a
  diferencia de otros casos, aquí hay actores activamente tratando de
  encontrar los puntos ciegos del modelo y explotarlos, por lo que el
  patrón de fraude cambia más rápido que la mayoría de los fenómenos
  que un modelo de ML intenta capturar.
- **Nivel recomendado:** **3**, y frecuentemente el caso más urgente
  de los cinco para justificar CT: un modelo de fraude entrenado hace
  tres meses puede estar ciego a las tácticas de fraude de esta
  semana.

### 3. Recomendación de productos en e-commerce → Cuadrante 4 (bajo impacto / alta frecuencia)

- **Impacto del error:** bajo-medio. Una mala recomendación cuesta una
  oportunidad de conversión, no un daño grave a una persona ni una
  pérdida financiera catastrófica. El "peor caso" es un cliente
  insatisfecho con la experiencia, no un incidente regulatorio.
- **Frecuencia de cambio del patrón:** alta. Como viste en el dataset
  del Caso B, el catálogo, la estacionalidad (Black Friday, Navidad,
  vuelta al cole) y el comportamiento de los usuarios cambian
  constantemente.
- **Nivel recomendado:** **2.** Automatizar el pipeline completo y
  reentrenar seguido se justifica por eficiencia operativa (sería
  inviable mantener esto a mano dado el ritmo de cambio), pero no hace
  falta el aparato de gobierno de Nivel 3: el costo de un error
  individual es bajo.

### 4. Mantenimiento predictivo industrial → Cuadrante 2 (alto impacto / baja-media frecuencia)

- **Impacto del error:** alto. Un falso negativo (no anticipar una
  falla) puede causar pérdida de producción, daño al equipo o, en
  casos más graves, riesgo de seguridad para las personas que operan
  la máquina.
- **Frecuencia de cambio del patrón:** relativamente baja. Como viste
  en el dataset del Caso E, la física de degradación de una máquina
  (vibración, temperatura, presión antes de una falla) es un proceso
  relativamente estable — cambia si se reemplaza el equipo o el
  proceso productivo, pero no de un trimestre a otro como el
  comportamiento de un mercado.
- **Nivel recomendado:** **2 fuerte**, con una frontera clara hacia
  **3** si el "alto impacto" incluye riesgo directo a la seguridad de
  las personas (no solo pérdida económica). Aquí el foco debe estar en
  validación rigurosa y monitoreo confiable de las señales de sensor,
  más que en reentrenar con alta frecuencia — el patrón no lo exige.

### 5. Diagnóstico médico asistido → Cuadrante 2, pero empujado a Nivel 3 por asimetría de impacto

- **Impacto del error:** altísimo. Un falso negativo puede significar
  que una condición grave no se detecte a tiempo; un falso positivo
  genera ansiedad, procedimientos innecesarios y costo para el
  paciente. El sector está sujeto a regulación sanitaria estricta.
- **Frecuencia de cambio del patrón:** baja-media. La fisiología
  humana y la tecnología de captura (p. ej. equipos de imagenología)
  cambian lentamente comparado con un mercado financiero — aunque la
  población atendida o el equipo médico pueden introducir cambios
  graduales.
- **Nivel recomendado:** **3**, a pesar de estar del lado de "baja
  frecuencia" de la matriz. Este es el ejemplo clave para entender que
  **la matriz no es un cálculo mecánico**: cuando el impacto de un
  error es lo suficientemente severo (seguridad de vida humana), ese
  eje por sí solo justifica el aparato completo de gobernanza — con
  aprobación humana documentada y trazabilidad total — incluso si la
  urgencia de reentrenar frecuentemente (CT) es menor que en fraude o
  crédito. Gobernanza y velocidad de reentrenamiento son decisiones
  parcialmente independientes.

## Cómo usar esta matriz en una conversación con negocio

1. Antes de mencionar cualquier herramienta, pide a quien conoce el
   negocio que ubique el caso de uso en los dos ejes, en sus propias
   palabras: *"si este modelo se equivoca, ¿qué tan grave es? ¿Y qué
   tan rápido cambia el contexto en el que opera?"*
2. Ubica el caso en un cuadrante y contrasta con la tabla de arriba.
3. Presenta el nivel recomendado como **punto de partida para
   discusión, no como veredicto final** — la asimetría del caso de
   diagnóstico médico muestra que a veces un solo eje pesa más que el
   otro, y eso requiere criterio, no solo la posición en la matriz.
4. Lleva esa recomendación a `plantilla-analisis-costo-beneficio.xlsx`
   para poner número (aunque sea aproximado) a la decisión.

Practica este razonamiento completo, con organizaciones ficticias
nuevas, en `ejercicio-diagnostico.md`.
