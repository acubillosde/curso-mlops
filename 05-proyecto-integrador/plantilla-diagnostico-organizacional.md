# Plantilla de diagnóstico organizacional — Proyecto integrador

**Organización analizada:** [nombre — real anonimizado o simulado]
**Autor(es):** [nombre(s)]
**Fecha:** [fecha]

> Instrucciones de uso: reemplaza cada `[Completa aquí: ...]` con tu
> contenido. Las preguntas en cursiva bajo cada sección son guía para
> pensar, no una lista que debas responder una por una de forma
> mecánica — intégralas en una redacción coherente. Una sección con
> una sola frase genérica es una señal de diagnóstico incompleto (ver
> `brief-proyecto.md`, "Cómo se evalúa").

---

## 1. Contexto organizacional

[Completa aquí: sector, tamaño (empleados, ingresos si es información
que puedes compartir), años de operación, modelo de negocio en una o
dos frases.]

*¿Qué tan madura es la organización en el manejo de datos en general,
más allá de ML? (¿tiene un equipo de datos formal? ¿decisiones
basadas en reportes o en intuición? ¿hay cultura de medir resultados?)
¿Qué presión externa (competencia, regulación, inversionistas) está
empujando la conversación sobre MLOps ahora mismo, si la hay?*

[Completa aquí]

---

## 2. Modelo(s) de ML en uso o planeados

Si hay más de un modelo relevante, repite esta subsección por cada uno
(no hace falta documentar cada modelo menor de la organización — enfócate
en el que motiva este diagnóstico y, si aplica, uno o dos más que
compartan la misma infraestructura o equipo).

### Modelo 1: [nombre/descripción corta]

- **Problema de negocio que resuelve:** [Completa aquí]
- **¿Ya existe o está planeado?** [Completa aquí]
- **Tipo de decisión que influye:** [Completa aquí — ej. aprobar/rechazar
  un crédito, priorizar una alerta, recomendar un producto]
- **¿Quién usa la salida del modelo, y cómo?** [Completa aquí — ¿una
  persona lo revisa antes de actuar, o la acción es automática?]
- **Frecuencia de uso / volumen:** [Completa aquí — ej. "12,000
  transacciones/día", "200 solicitudes/semana"]
- **Estado actual de madurez técnica** (si ya existe): [Completa aquí —
  ¿vive en un notebook? ¿tiene tracking? ¿se reentrena? ¿alguien lo
  monitorea?]

*Si tu organización no tiene ningún modelo todavía: documenta aquí el
caso de uso candidato más discutido internamente, y sé explícito sobre
que es hipotético.*

---

## 3. Estructura de equipo actual

[Completa aquí: cuántas personas trabajan en datos/ML (o lo harían si
el proyecto arrancara), sus roles actuales, y qué tan dedicadas están
a esto vs. otras responsabilidades.]

*¿Hay separación de responsabilidades (quién construye vs. quién
aprueba), o la misma persona hace todo? ¿Existe ya algún rol de
"traductor" entre negocio y datos (ver Caso E — Cintra,
`caso-E-manufactura`), o esa función no existe? Si
tuvieras que contratar una sola persona más este año para este
esfuerzo, ¿qué rol sería y por qué ese antes que otro?*

[Completa aquí]

---

## 4. Apetito de riesgo

[Completa aquí: ¿qué tan tolerante es la organización a que el modelo
se equivoque? ¿Hay antecedentes de incidentes (un modelo que falló, una
decisión que generó una queja o una multa)?]

*¿La organización opera en un sector regulado? Si sí, ¿qué autoridad y
qué tipo de exigencia (ver el peso de Legal/Cumplimiento en cada caso
de `03-casos-harvard` — no es el mismo en banca que en retail)? ¿La
cultura organizacional castiga el error individual (lo que dificulta
reportar problemas a tiempo) o tiene, aunque sea de forma incipiente,
una práctica de aprender del error sin señalar culpables (ver la
sección "Cultura" de cualquiera de los cinco casos)?*

[Completa aquí]

---

## 5. Restricciones presupuestales

[Completa aquí: presupuesto disponible (aproximado, si es sensible)
para este esfuerzo en los próximos 12 meses, y de dónde sale
—¿presupuesto de tecnología existente, una ronda de inversión, un
proyecto especial aprobado por la junta?]

*¿Hay headcount adicional ya aprobado, o cualquier contratación nueva
requiere una justificación de negocio independiente? ¿El presupuesto es
una cifra fija de una vez, o un gasto recurrente mensual/anual que debe
sostenerse? ¿Qué pasa con el proyecto si el presupuesto se recorta a la
mitad a mitad de año — tienes un plan B, o el plan colapsa por
completo?*

[Completa aquí]

---

## 6. Ubicación en la matriz de decisión

Usa el método de `02-modelos-madurez/matriz-decision-madurez.md`.
Responde los dos ejes por separado antes de concluir un nivel — mezclarlos
en un solo juicio de "riesgo" es el error más común en este paso.

### Eje 1 — Impacto del error

[Completa aquí: si el modelo se equivoca, ¿qué tan grave es la
consecuencia? Distingue impacto financiero directo, impacto en personas
(exclusión, daño), y exposición regulatoria/reputacional.]

### Eje 2 — Frecuencia de cambio del patrón de datos

[Completa aquí: ¿con qué velocidad cambia el contexto que el modelo
debe interpretar? Distingue cambio *gradual y predecible* (como la
estacionalidad de AgroSensor) de cambio *abrupto o adversarial* (como
un shock macroeconómico o tácticas de fraude activamente cambiantes).]

### Cuadrante resultante y nivel recomendado (primera aproximación)

[Completa aquí: ¿en qué cuadrante cae tu organización? ¿Qué nivel
(0-3) sugiere ese cuadrante, antes de cruzarlo con costo-beneficio y
capacidad real de la organización?]

---

## 7. Resultado del análisis costo-beneficio

Completa primero `plantilla-analisis-costo-beneficio.xlsx` y resume aquí
los resultados clave.

| Métrica | Valor |
|---|---:|
| Costo anual — nivel actual | [Completa aquí] |
| Costo anual — nivel propuesto | [Completa aquí] |
| Costo incremental de subir de nivel | [Completa aquí] |
| Beneficio anual esperado (reducción de costo de incidentes) | [Completa aquí] |
| Beneficio neto anual | [Completa aquí] |
| ROI simple | [Completa aquí] |

*Si el ROI es negativo o marginal: ¿hay algún beneficio no cuantificado
en la hoja (cumplimiento regulatorio no negociable, riesgo reputacional,
condición para operar en el mercado) que justifique invertir de todas
formas? Sé explícito — "la hoja dice que no compensa, pero recomiendo
invertir de todas formas porque..." es una respuesta legítima si el
"porque" es concreto.*

[Completa aquí]

---

## 8. Diagnóstico final: nivel de madurez recomendado, con justificación

Esta es la síntesis de todo lo anterior — no debe introducir información
nueva que no haya aparecido en las secciones 1-7.

**Nivel de madurez recomendado:** [Completa aquí — 0, 1, 2 o 3, o una
posición intermedia justificada con el mismo patrón que usaste en el
ejercicio de diagnóstico guiado: "necesidad de Nivel X, capacidad real
de Nivel Y, con [estrategia concreta] para cerrar la brecha"]

**Justificación (síntesis en un párrafo):**

[Completa aquí: conecta explícitamente el cuadrante de la sección 6, el
resultado financiero de la sección 7, y las restricciones reales de las
secciones 3-5. Un buen párrafo de síntesis podría sonar como: "El
impacto del error es alto y el patrón cambia con frecuencia media
(Cuadrante X), lo que sugiere Nivel Y. El análisis costo-beneficio
muestra un ROI de Z, principalmente por [tipo de incidente evitado]. Sin
embargo, el equipo actual de N personas y el presupuesto de $M no
alcanzan para el aparato completo de Nivel Y de inmediato, por lo que
recomiendo [secuencia/alianza/alternativa concreta]."]

### Riesgo de insuficiencia (si la organización se queda por debajo de
este nivel)

[Completa aquí — concreto, anclado en tu organización, no genérico]

### Riesgo de sobre-inversión (si la organización salta directo a Nivel 3
sin importar esta recomendación)

[Completa aquí — concreto, anclado en tu organización, no genérico]

---

## 9. Siguiente paso

Con este diagnóstico completo, continúa con la hoja de ruta a 12 meses
(Paso 4 de `brief-proyecto.md`) y la preparación de tu presentación
ejecutiva (`guia-presentacion-ejecutiva.md`).
