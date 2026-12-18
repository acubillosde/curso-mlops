# Ejercicio guiado — Diagnóstico de madurez de MLOps

**Semanas 3-4** · Núcleo conceptual del curso

## Instrucciones

A continuación hay cinco descripciones breves de organizaciones
ficticias. Ninguna corresponde exactamente a los casos Harvard de
`03-casos-harvard` — es una práctica independiente antes de entrar de
lleno a esos casos.

Para **cada organización**, entrega un análisis breve (máximo media
página por organización) que responda:

1. **Ubicación en la matriz:** ¿dónde ubicarías a esta organización en
   los dos ejes de `matriz-decision-madurez.md` (impacto del error,
   frecuencia de cambio del patrón de datos)? Justifica con datos
   específicos de la descripción, no en abstracto.
2. **Nivel de madurez recomendado:** según `modelo-madurez-mlops.md`,
   ¿qué nivel (0 a 3) recomendarías, y por qué?
3. **Riesgo de insuficiencia:** si esta organización se quedara en un
   nivel *por debajo* del que recomendaste, ¿cuál es el riesgo
   concreto (no genérico) que correría?
4. **Riesgo de sobre-inversión:** si esta organización saltara
   directamente al Nivel 3 sin importar tu recomendación, ¿qué
   estaría desperdiciando o poniendo en riesgo?

No hay una única respuesta numéricamente correcta para la posición en
la matriz — lo que se evalúa es la **calidad del razonamiento** y que
uses evidencia concreta de la descripción, no intuición sin
justificar. Prepárate para defender tu diagnóstico en la discusión de
clase: es probable que dos personas ubiquen a la misma organización en
cuadrantes distintos y ambas tengan argumentos defendibles.

---

## Organización 1 — NovaCred

NovaCred es una fintech de 8 meses de operación que otorga
microcréditos de consumo entre 50 y 200 dólares a población sin
historial crediticio formal, a través de una app móvil. Un único data
scientist construyó un modelo de scoring en un notebook, entrenado una
vez con los primeros 3,000 clientes; no se ha vuelto a tocar desde
entonces. El producto y el mercado objetivo se han mantenido
prácticamente iguales desde el lanzamiento. El equipo completo son 6
personas.

## Organización 2 — QuickCart

QuickCart es un marketplace de e-commerce de tamaño mediano (200
empleados) con 15 modelos de recomendación en producción, uno por cada
categoría de producto (electrónica, moda, hogar, etc.). El catálogo
cambia semanalmente y hay fuertes picos estacionales. Los modelos
actualmente se reentrenan cada dos semanas de forma manual por un
equipo de 4 data scientists; el mayor problema reportado es que ese
proceso manual les consume casi la mitad de su tiempo y a veces se
retrasa una semana cuando alguien está de vacaciones. Un error de
recomendación reduce la tasa de clics, pero no genera pérdida
financiera directa ni reclamos de clientes.

## Organización 3 — MedAssist Diagnóstico

MedAssist es una startup de 6 personas que desarrolló un modelo de
pre-diagnóstico de radiografías de tórax, actualmente en piloto en 3
clínicas pequeñas de una misma red. El modelo señala regiones
sospechosas para que un radiólogo humano las revise — no reemplaza el
diagnóstico médico, pero influye en qué casos un radiólogo revisa con
más atención primero. La tecnología de captura de imágenes y el tipo
de pacientes atendidos han sido estables desde el inicio del piloto.
El equipo no tiene presupuesto para contratar más de un ingeniero
adicional este año.

## Organización 4 — FraudShield Pagos

FraudShield es un procesador de pagos B2B que evalúa cada transacción
en tiempo real (latencia objetivo: menos de 200 ms) para bloquear
transacciones fraudulentas antes de que se completen. Procesan
alrededor de 2 millones de transacciones diarias. En el último
trimestre, el equipo de riesgo reportó que las tácticas de fraude que
ven cambian notablemente semana a semana, a medida que los
defraudadores prueban nuevas formas de evadir las reglas vigentes. Un
fraude no detectado genera pérdida financiera directa para la empresa;
un falso positivo bloquea a un comercio legítimo y genera pérdida de
confianza de sus clientes empresariales.

## Organización 5 — AgroSensor

AgroSensor vende un sistema de sensores IoT para agricultura de
precisión, con un modelo que recomienda cuándo y cuánto regar un
cultivo según humedad del suelo, clima y tipo de cultivo. Un error de
recomendación (regar de más o de menos) genera una pérdida económica
moderada para el agricultor en esa temporada, pero no compromete la
cosecha completa ni la seguridad de nadie. El patrón climático que el
modelo debe interpretar cambia con las estaciones del año, de forma
gradual y predecible, más que de forma abrupta. La empresa tiene 10
empleados y este es su único producto.

---

## Entregable

Para cada una de las cinco organizaciones, entrega tu análisis
siguiendo los cuatro puntos de las instrucciones. Al final, agrega un
párrafo breve identificando **cuál de las cinco organizaciones te
generó más incertidumbre al decidir el nivel de madurez, y por qué**
— esa incertidumbre suele ser la parte más interesante de la
discusión en clase.

> **Nota docente:** la clave de respuesta con el razonamiento esperado
> para cada organización vive en el repositorio del equipo docente
> (fuera de este repositorio) y no debe compartirse con los estudiantes
> antes de la discusión en clase.
