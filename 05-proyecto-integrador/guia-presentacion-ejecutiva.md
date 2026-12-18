# Guía para la presentación ejecutiva final

## Qué estás simulando

No es una exposición académica sobre lo que aprendiste. Es la reunión
que, en cualquiera de los cinco casos de `03-casos-harvard`, ocurre en
la sala de juntas: alguien con evidencia técnica tiene que convencer a
personas que no van a leer tu análisis completo, que tienen agendas en
tensión entre sí, y que van a decidir si tu recomendación recibe
presupuesto o se archiva. Renata (Aval360), Isabela (Kivo), Daniela
(NimbusPay), el Dr. Amaya (Vitalis) y Esteban (Cintra) tuvieron que
hacer exactamente esto. Ahora te toca a ti.

## Formato

- **Duración de la presentación: máximo 10 minutos.** El panel te va a
  cortar si te pasas — practica con cronómetro, no calcules "más o
  menos". Una presentación de 14 minutos que se corta a la mitad
  transmite peor preparación que una de 9 minutos que cierra bien.
- **Q&A después:** normalmente 10-15 minutos adicionales, definidos por
  tu docente.
- El panel actúa como una **junta directiva simulada**: puede estar
  compuesto por tu docente, otros estudiantes en rol, o invitados
  externos, típicamente representando perfiles en tensión entre sí —
  igual que en los RACI de los casos del curso:
  - Alguien en rol de **Finanzas/CFO** (pregunta por ROI, costo,
    payback).
  - Alguien en rol de **Riesgo/Legal/Cumplimiento** (pregunta por
    exposición regulatoria, qué pasa si algo sale mal).
  - Alguien en rol de **Operaciones/CEO** (pregunta por velocidad,
    impacto en el día a día, "¿por qué ahora y no en seis meses?").
  - Opcionalmente, alguien en rol **técnico/CTO** (pregunta por
    supuestos técnicos, quiere ver que no estás improvisando cifras).

## Estructura recomendada (10 minutos)

No es obligatorio seguir esta distribución exacta, pero cualquier
desviación grande debe ser deliberada, no accidental.

| Sección | Minutos | Qué debe responder |
|---|---:|---|
| 1. Contexto y problema | 1 | ¿Por qué estamos hablando de esto hoy? ¿Qué disparó la necesidad de decidir? |
| 2. Diagnóstico | 2 | ¿Dónde está la organización hoy (nivel de madurez actual, ubicación en la matriz)? |
| 3. Recomendación | 2 | ¿Qué nivel de madurez propones, y por qué ese y no otro? |
| 4. Impacto financiero esperado | 2 | Costo, beneficio esperado, ROI — con el número y su interpretación, no solo el número |
| 5. Riesgos | 1.5 | Riesgo de insuficiencia, riesgo de sobre-inversión, y qué podría salir mal con TU propio plan |
| 6. Plan de implementación | 1.5 | Los hitos de la hoja de ruta a 12 meses, con el primer quick win explícito |

**Cierre en una frase, no en un resumen repetido:** termina con la
decisión concreta que le estás pidiendo a la junta que tome hoy (¿aprobar
presupuesto? ¿aprobar la fase 1 solamente? ¿aprobar contratar un rol?).
Una junta que sale de la sala sin saber qué le pediste que aprobara es
una presentación que falló, sin importar qué tan buenos fueron los
primeros nueve minutos.

## Qué debe incluir cada sección (con más detalle)

### 1. Contexto y problema

Una frase de quién es la organización (o el escenario simulado) y una
frase del disparador. Piensa en cómo cada caso de `03-casos-harvard`
abre con una escena disparadora concreta ("Tercera rebaja — urgencia",
"Parada no programada — Línea 3, 14 horas") — no con "queremos mejorar
nuestro MLOps".

### 2. Diagnóstico

Los dos ejes de la matriz de decisión, con la evidencia específica de tu
organización (no la teoría de la matriz en sí — la junta no necesita
que le expliques qué es MLOps).

### 3. Recomendación

El nivel de madurez propuesto, y la razón en el lenguaje de negocio que
lo justifica — no "Nivel 2 porque tenemos alta frecuencia de cambio"
(jerga del curso), sino algo como "necesitamos poder actualizar el
modelo cada dos semanas sin que eso le cueste la mitad del tiempo a
nuestro equipo de datos, como está pasando hoy".

### 4. Impacto financiero esperado

Trae los números de tu análisis costo-beneficio, pero interpretados:
*"la inversión de $X se recupera en Y meses porque evita, en promedio,
Z incidentes de [tipo] al año"* comunica más que enseñar la hoja de
cálculo completa. Si el ROI es negativo o marginal, dilo con la misma
claridad y presenta tu argumento no financiero de inmediato — ocultarlo
o minimizarlo es el error que más rápido pierde la confianza de una
junta.

### 5. Riesgos

Incluye explícitamente:
- Qué pasa si **no** se implementa nada (riesgo de insuficiencia).
- Qué pasa si se **sobre-invierte** frente a lo que el caso realmente
  necesita.
- Qué podría salir mal específicamente **en tu plan** (no genérico) y
  qué harías si ocurre — ver la siguiente sección para el tipo exacto
  de pregunta que esto anticipa.

### 6. Plan de implementación

Los cuatro trimestres de tu hoja de ruta, resumidos a una línea cada
uno, con el primer resultado visible (quick win de los primeros 90 días)
destacado — es lo primero que una junta va a querer ver para creer que
el resto del plan es real.

## Preguntas típicas de junta directiva — anticípalas antes de que te las hagan

### Sobre retorno de inversión

- *"¿En cuántos meses se paga esto?"* — ten el número listo, no lo
  calcules en vivo.
- *"¿Qué pasa si el beneficio esperado no se materializa como
  estimaron?"* — ten un escenario pesimista pensado, no solo el caso
  base.
- *"¿Por qué esta inversión y no otra cosa que compite por el mismo
  presupuesto?"* — sé capaz de nombrar el costo de oportunidad
  explícitamente (ver la advertencia de `modelo-madurez-mlops.md` sobre
  el costo de *no* invertir, que corre en ambas direcciones).

### Sobre riesgo regulatorio y reputacional

- *"¿Qué pasa si un regulador nos audita antes de que esto esté
  terminado?"* (la pregunta central del Acto II de `caso-A-banca`).
- *"¿Quién es responsable si el modelo toma una mala decisión durante
  la implementación?"* — deberías poder responder con un RACI, aunque
  sea preliminar, no con "el equipo de datos, supongo".
- Si tu organización toca datos sensibles o decisiones sobre personas
  (crédito, salud, empleo): *"¿cómo sabemos que esto no introduce o
  perpetúa un sesgo?"* — ver el Acto IV de cualquiera de los cinco
  casos del curso.

### Sobre plan de contingencia

- *"Si esto falla a los 6 meses, ¿qué perdimos y qué hacemos?"* — ten
  un criterio explícito de "no seguir" (ver Paso 4 de
  `brief-proyecto.md`), no una respuesta impro. Que exista un plan de
  salida genera más confianza que prometer que no va a fallar.
- *"¿Qué pasa con las personas/procesos actuales mientras se
  implementa el cambio?"* — la transición también tiene costo y riesgo,
  no solo el estado final.

### Sobre velocidad y alternativas

- *"¿Por qué no comprar una solución ya hecha en vez de construir
  esto?"* — deberías poder responder con el marco de
  `04-stack-tecnico/guia-seleccion-herramientas.md` (tamaño de equipo,
  presupuesto, complejidad), no con una preferencia sin fundamento.
- *"¿Por qué 12 meses y no 3?"* — ten claro qué de tu cronograma es
  técnicamente imposible de acelerar (ej. tiempo de validación
  regulatoria) frente a qué es solo una elección de secuenciación que sí
  podría comprimirse con más presupuesto.

## Cómo manejar una pregunta que no puedes responder en el momento

Pasa en presentaciones reales, y a una junta le genera **más** confianza
una respuesta honesta que una improvisada con apariencia de certeza:
*"No tengo esa cifra exacta ahora mismo, pero puedo traerla en los
próximos [plazo concreto]"* es una respuesta profesional. Inventar un
número en el momento, y que después no cuadre, cuesta más credibilidad
que la pregunta original.

## Checklist final antes de presentar

- [ ] ¿Puedo decir, en una frase, qué le estoy pidiendo a la junta que
      apruebe hoy?
- [ ] ¿Practiqué con cronómetro y quedé dentro de los 10 minutos?
- [ ] ¿Tengo el número de ROI (o la razón de por qué es negativo)
      memorizado, no solo escrito en una diapositiva?
- [ ] ¿Puedo nombrar, sin dudar, el riesgo más fuerte en contra de mi
      propia recomendación?
- [ ] ¿Mi primera diapositiva podría explicársela a alguien que nunca
      tomó este curso, sin usar la palabra "MLOps"?

## Cómo se evalúa

- **Claridad y disciplina de tiempo:** ¿la estructura llegó completa
  dentro de los 10 minutos, o se quedó sin tiempo para lo importante?
- **Honestidad sobre riesgos y límites propios:** ¿reconoce debilidades
  reales de su propia recomendación, o la presenta sin puntos débiles?
- **Defensa en el Q&A:** ¿responde con evidencia del propio análisis
  cuando lo presionan, o cambia de posición ante la primera pregunta
  difícil sin justificación nueva?
- **Traducción a lenguaje de negocio:** ¿un miembro del panel sin
  formación técnica pudo seguir el argumento completo?

Tu docente puede tener una rúbrica más detallada y ponderada en
`rubricas-evaluacion/` — confírmalo antes del día de la presentación.
