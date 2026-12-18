# Proyecto integrador — Diagnóstico y hoja de ruta de madurez MLOps

**Semanas finales del curso** · Proyecto capstone

## Qué es este proyecto y por qué existe

Todo el curso construyó, por separado, las piezas que este proyecto te
pide integrar en una sola recomendación gerencial:

- `02-modelos-madurez` te dio el **método de diagnóstico** (la matriz de
  impacto vs. frecuencia, los cuatro niveles de madurez).
- `03-casos-harvard` te hizo **vivir** la tensión entre negocio y datos
  en cinco industrias distintas, siempre con dos roles en fricción.
- `04-stack-tecnico` te mostró **qué implica técnicamente** cada nivel
  — no en abstracto, sino con datasets reales y pipelines que corren.

Ninguno de esos tres bloques, por sí solo, es lo que te van a pedir en
tu primer trabajo relevante en esta disciplina. Ahí te van a pedir esto:
*"tenemos un modelo (o queremos tener uno), decinos qué tan sofisticado
debe ser nuestro proceso a su alrededor, cuánto cuesta, y qué hacemos
primero"*. Eso es exactamente este proyecto.

## El entregable en una frase

Un diagnóstico de madurez de MLOps para una organización (real o
simulada), con una recomendación de nivel justificada en costo-beneficio,
una hoja de ruta de implementación a 12 meses, y una defensa de esa
recomendación ante un panel que simula una junta directiva.

## Paso 1 — Elige tu organización

Tienes tres caminos válidos. Elige **uno** y consérvalo durante todo el
proyecto (cambiar de organización a mitad de camino rara vez sale
gratis, exactamente como en la vida real).

### Opción A — Una organización real que conozcas

La opción con más aprendizaje real si tienes acceso genuino a información
(tu trabajo actual, una empresa familiar, una organización donde hiciste
una práctica). Requisitos:

- **Anonimiza lo que haga falta.** Puedes cambiar el nombre de la
  organización y omitir cifras exactas de negocio si son sensibles —
  pero no inventes datos que contradigan la realidad que sí conoces. Es
  preferible decir "estimo, sin acceso a la cifra exacta, que..." que
  fabricar un número falso con apariencia de precisión.
- Si la organización **todavía no tiene ningún modelo de ML**, el
  proyecto es igual de válido: tu diagnóstico entonces recomienda si
  vale la pena empezar, y en qué nivel de madurez debería nacer ese
  primer esfuerzo (rara vez es Nivel 0 "informal" ni Nivel 3 desde el
  día uno).

### Opción B — Una organización simulada de este curso

Puedes retomar y **extender** cualquiera de estas ocho organizaciones ya
trabajadas en el curso:

- Las cinco de `03-casos-harvard` (Aval360 — banca, Kivo — retail,
  NimbusPay — fintech, Vitalis — salud, Cintra — manufactura).
- Las cinco de `02-modelos-madurez/ejercicio-diagnostico.md` (NovaCred,
  QuickCart, MedAssist Diagnóstico, FraudShield Pagos, AgroSensor).

**Importante si eliges esta opción:** los casos Harvard describen un
*momento de decisión* (un día, una crisis puntual), no una organización
completa a lo largo de 12 meses. Tu trabajo no es repetir el Acto V del
caso — es **extender** la historia: asumir que la estrategia se
implementó (o no) y construir el diagnóstico organizacional completo que
el caso no desarrolla (estructura de equipo detallada, presupuesto,
apetito de riesgo explícito). Documenta qué asumiste que no estaba en el
caso original.

### Opción C — Asignación del docente

Si tu docente asigna una organización (real, anonimizada, o de otro
sector no cubierto por el curso), sigue el mismo proceso descrito aquí.

## Paso 2 — Diagnóstico organizacional

Completa `plantilla-diagnostico-organizacional.md` en su totalidad. No
es un documento decorativo: cada sección que dejes vacía o genérica
("la empresa tiene apetito de riesgo moderado", sin explicar por qué,
es una respuesta débil — la misma advertencia que ya viste en
`ejercicio-diagnostico.md`) te va a costar en la calidad de todo lo que
viene después.

Este paso reutiliza directamente el método de
`02-modelos-madurez/matriz-decision-madurez.md`: vas a ubicar a tu
organización en los dos ejes (impacto del error, frecuencia de cambio),
con evidencia específica, no con intuición sin justificar.

## Paso 3 — Análisis costo-beneficio

Usa `02-modelos-madurez/plantilla-analisis-costo-beneficio.xlsx` para
poner número a tu recomendación:

1. Estima el costo del nivel de madurez **actual** de tu organización y
   del nivel **propuesto**.
2. Estima el costo esperado de incidentes (reentrenamiento tardío,
   decisión errónea de alto impacto, hallazgo regulatorio, tiempo de
   inactividad, sesgo detectado públicamente) en ambos escenarios.
3. Deja que la hoja calcule el costo incremental, el beneficio
   esperado, el beneficio neto y el ROI simple.

**Un ROI negativo no invalida tu proyecto.** La plantilla lo advierte
explícitamente: hay beneficios que no se cuantifican bien en una hoja de
cálculo (un requisito regulatorio no negociable, el costo de no poder
operar en un sector regulado sin cierto nivel de gobernanza). Si tu ROI
es negativo, tu trabajo es explicar **por qué recomiendas invertir de
todas formas** (o, si no hay ninguna razón no financiera de peso,
recomendar honestamente que no se invierta todavía — esa es también una
recomendación gerencial legítima).

## Paso 4 — Hoja de ruta de implementación a 12 meses

Con el nivel de madurez ya justificado, diseña cómo se llega ahí en un
año. La hoja de ruta debe incluir, como mínimo:

- **División en trimestres (Q1-Q4)**, cada uno con:
  - Objetivo concreto del trimestre (no "mejorar MLOps" — algo
    verificable, ej. "todo modelo en producción tiene tracking de
    experimentos y registro de versiones").
  - Entregables técnicos específicos (referencia las categorías de
    herramienta de `04-stack-tecnico/guia-seleccion-herramientas.md` —
    tracking, orquestación, monitoreo, etc. — sin necesidad de nombrar
    ya una herramienta exacta en el Q1 si el Q1 es solo diagnóstico).
  - Cambios organizacionales necesarios (¿un rol nuevo? ¿un comité?
    ¿una política de aprobación?).
  - Riesgo principal de ese trimestre si algo no sale como se planeó.
- **Secuencia realista, no todo en paralelo.** Si tu organización tiene
  3 personas de datos, no propongas construir tracking, orquestación y
  gobernanza simultáneamente en el Q1 — la estructura de equipo
  requerida por nivel (`modelo-madurez-mlops.md`) es tu restricción de
  entrada.
  Un patrón común, aunque no obligatorio: Nivel 1 en el Q1 (semanas de
  montaje), la mayor parte de Q2-Q3 llegando a Nivel 2 si el caso lo
  justifica (meses de trabajo especializado), y solo si el diagnóstico
  lo exige, empezar a construir el aparato de Nivel 3 en Q4 — nunca al
  revés.
- **Quick wins vs. inversión estructural.** Identifica explícitamente al
  menos un resultado visible en los primeros 90 días (para sostener la
  credibilidad del proyecto frente a la organización) separado de la
  inversión de fondo que toma el año completo.
- **Criterio explícito de "no seguir".** ¿Qué señal, en cualquier punto
  del año, te haría recomendar pausar o revertir el plan? (Ver la
  cultura de seguridad psicológica y postmortems de
  `03-casos-harvard` — un buen plan admite que puede estar equivocado).

## Paso 5 — Presentación ejecutiva

Sigue `guia-presentacion-ejecutiva.md` para preparar y dar una
presentación de máximo 10 minutos ante un panel que simula una junta
directiva, seguida de preguntas.

## Entregables finales

1. `plantilla-diagnostico-organizacional.md` completa (documento).
2. El archivo `.xlsx` de costo-beneficio completado con tus estimaciones.
3. Documento o presentación de la hoja de ruta a 12 meses (puedes
   integrarlo en las diapositivas de la presentación ejecutiva o
   entregarlo aparte — confirma el formato con tu docente).
4. La presentación ejecutiva en vivo (o grabada, si tu curso es remoto).

## Cómo se evalúa (criterios generales)

Tu docente puede tener una rúbrica más detallada en
`rubricas-evaluacion/`. Como guía general, un proyecto sobresaliente:

- Usa evidencia específica de la organización elegida en cada
  decisión, no argumentos genéricos que aplicarían a cualquier empresa.
- Distingue explícitamente los dos ejes de la matriz de decisión (no
  los mezcla en un juicio único de "riesgo").
- Reconoce honestamente los riesgos de su propia recomendación —tanto
  de insuficiencia como de sobre-inversión— en vez de presentar el plan
  como si no tuviera puntos débiles.
- Conecta la recomendación técnica con el lenguaje que una junta
  directiva realmente usa (impacto financiero, riesgo, cronograma), sin
  perder rigor técnico en el proceso.
- Si el diagnóstico revela una tensión entre lo que la organización
  necesita y lo que puede costear (como en el caso MedAssist de
  `ejercicio-diagnostico.md`), la aborda explícitamente en vez de
  ignorarla.

## Preguntas frecuentes

**¿Puedo recomendar quedarme en el nivel de madurez actual (no subir de
nivel)?** Sí, si el diagnóstico lo sostiene. Es una recomendación tan
válida como subir de nivel — de hecho, es la respuesta correcta para
organizaciones tipo "Cuadrante 3" de la matriz de decisión.

**¿Qué tan detallada debe ser la hoja de ruta técnica si mi organización
(o yo) no tiene perfil de ingeniería?** El nivel de detalle técnico
puede variar; lo que no puede faltar es la secuencia lógica y el
razonamiento de negocio detrás de cada fase. Consulta con tu docente si
tu programa es de perfil más gerencial o más técnico.

**¿Qué pasa si mi organización real no tiene (ni planea tener) ningún
modelo de ML?** Es un diagnóstico válido igual: a veces la recomendación
correcta es "todavía no es el momento de invertir en esto" — ver el
Nivel 0 de `modelo-madurez-mlops.md` y la advertencia sobre el costo de
oportunidad de quedarse ahí *más tiempo del que el caso de uso
justifica*, que corre en ambas direcciones.
