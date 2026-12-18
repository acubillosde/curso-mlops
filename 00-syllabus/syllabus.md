# Syllabus — Semanas 6 a 13

> **Nota de alcance:** este archivo todavía no cubre las 16 semanas del curso (ver `README.md` en la raíz para el objetivo general y los tres ejes pedagógicos). Por ahora documenta solo el bloque de **Casos Harvard** (semanas 6-11) y el bloque de **Stack técnico** (semanas 12-13), porque es el rango que depende de que cada caso viva en su propio repositorio (ver `03-casos-harvard/README.md` y `03-casos-harvard/indice-casos.md`). Semanas 1-5 y 14-16 quedan pendientes de documentar.

## Semana 6 — Caso A: Aval360

El profesor presenta el dilema de negocio remitiéndose a **`caso-A-banca-estudiante`**; la discusión en clase usa la narrativa (`caso.md`, `exhibits/`) de la rama inicial `nivel-0-manual` de ese repositorio.

## Semana 7 — Caso B: Kivo

El profesor presenta el dilema de negocio remitiéndose a **`caso-B-retail-estudiante`**; la discusión en clase usa la narrativa (`caso.md`, `exhibits/`) de la rama inicial `nivel-0-manual` de ese repositorio.

## Semana 8 — Caso C: NimbusPay

El profesor presenta el dilema de negocio remitiéndose a **`caso-C-startup-fintech-estudiante`**; la discusión en clase usa la narrativa (`caso.md`, `exhibits/`) de la rama inicial `nivel-0-manual` de ese repositorio.

## Semana 9 — Caso D: Vitalis

El profesor presenta el dilema de negocio remitiéndose a **`caso-D-salud-estudiante`**; la discusión en clase usa la narrativa (`caso.md`, `exhibits/`) de la rama inicial `nivel-0-manual` de ese repositorio.

## Semana 10 — Caso E: Cintra

El profesor presenta el dilema de negocio remitiéndose a **`caso-E-manufactura-estudiante`**; la discusión en clase usa la narrativa (`caso.md`, `exhibits/`) de la rama inicial `nivel-0-manual` de ese repositorio.

## Semana 11 — Síntesis: la matriz de decisión de madurez

Semana de integración entre los cinco casos, no un caso nuevo. Se usa `02-modelos-madurez/matriz-decision-madurez.md` para comparar, con los cinco casos ya vistos (semanas 6-10), impacto del error vs. frecuencia de cambio, y argumentar qué nivel de madurez le corresponde a cada uno. No requiere abrir ningún repositorio de caso adicional.

## Semana 12 — Stack técnico: Nivel 1 y Nivel 2

- **Lab de MLflow + DVC (Nivel 1):** abrir `caso-A-banca-estudiante`, rama `nivel-1-semiautomatizado`.
- **Lab de CI/CD con Airflow (Nivel 2):** abrir `caso-A-banca-estudiante`, rama `nivel-2-cicd`.

Los labs de `04-stack-tecnico` están construidos sobre el dataset y el paquete analítico de `caso-A-banca` (scoring crediticio). Los otros cuatro casos tienen las mismas cuatro ramas de madurez, por si se quiere contrastar el mismo nivel en otra industria.

## Semana 13 — Stack técnico: Nivel 3

- **Lab de gobernanza — drift, rollback y explicabilidad (Nivel 3):** abrir `caso-A-banca-estudiante`, rama `nivel-3-gobernanza`.

Cierra el arco técnico iniciado en la Semana 12: el mismo caso, ahora con monitoreo de drift y explicabilidad para auditoría.
