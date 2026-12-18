# Índice de casos

Resumen de los 5 casos del curso, suficiente para decidir si necesitas
clonar el repositorio completo antes de hacerlo. Narrativa completa,
exhibits y proyecto analítico viven en el repo de cada caso (ver
convención de ramas en [`README.md`](README.md)).

| Caso | Industria | Tensión central | Repo | Semana |
|---|---|---|---|---|
| **A — Aval360** | Banca / scoring de crédito de consumo, fintech en expansión regional | Un modelo de aprobación de crédito quedó calibrado con datos de hace un año mientras la mora se triplicaba, y la presión comercial pedía más volumen justo cuando el riesgo exigía frenar y recalibrar. Roles duales: Renata Salcedo (fundadora, límite de negocio) y Mateo Lozano (analista cuantitativo, método). | `caso-A-banca-estudiante` | 6 |
| **B — Kivo** | Retail / e-commerce, motor de recomendación de productos | Un motor de recomendación entrenado cada trimestre no puede seguirle el paso a un calendario de picos de demanda que cambia cada seis semanas, y el negocio pide recortar presupuesto de cómputo justo cuando la solución exige reentrenar más seguido. Roles duales: Isabela Franco (Gerente de Producto, experiencia de compra) y Andrés Bermúdez (Data Scientist Lead, degradación del modelo). | `caso-B-retail-estudiante` | 7 |
| **C — NimbusPay** | Fintech / pagos, startup en ronda de inversión Serie A | La detección de fraude depende de dos analistas revisando transacciones a mano, un proceso que no escala al volumen que exige la debida diligencia de un fondo antes de invertir. Roles duales: Daniela Rey (fundadora/CEO, promesa al cliente y al fondo) y Sebastián Ochoa (CTO, qué tan rápido escala la detección real). | `caso-C-startup-fintech-estudiante` | 8 |
| **D — Vitalis** | Salud / gestión hospitalaria, priorización de seguimiento post-alta | Priorizar qué pacientes dar de alta primero, bajo presión de ocupación de camas casi al límite, sin que el algoritmo reemplace el juicio clínico ni esconda un sesgo socioeconómico detrás de una variable proxy. Roles duales: Dr. Ricardo Amaya (Director Médico, decisión clínica) y Dra. Lucía Ferreira (bioestadística, qué tan confiable es la priorización). | `caso-D-salud-estudiante` | 9 |
| **E — Cintra** | Manufactura / mantenimiento predictivo vía sensores IoT | Un modelo de mantenimiento predictivo entrenó con reportes de fallas incompletos — ajustes informales que el personal de planta nunca registró —, por lo que "la línea que falla menos" podía ser en realidad "la línea que menos reporta lo que le pasa". Roles duales: Esteban Solano (Gerente de Planta, presión operativa) y Valentina Rueda (ingeniera de datos, calidad del dato de entrenamiento). | `caso-E-manufactura-estudiante` | 10 |

**Nota sobre la columna "Semana":** corresponde a la semana del
syllabus en la que el profesor presenta el dilema de negocio de ese
caso (semanas 6-10). La semana 11 es de síntesis/integración entre los
cinco casos usando `02-modelos-madurez/matriz-decision-madurez.md`, y no
corresponde a un caso individual.

**Nota sobre la columna "Repo":** los cinco repositorios ya existen **localmente**, como hermanos de este repo (`~/caso-A-banca-estudiante`, etc.). Todavía no están publicados en ningún remoto -- reemplaza el nombre por la URL real en cuanto se publiquen. Cada uno tiene las cuatro ramas de madurez descritas en [`README.md`](README.md).
