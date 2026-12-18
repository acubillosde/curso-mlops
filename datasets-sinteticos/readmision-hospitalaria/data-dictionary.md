# Diccionario de datos — `readmision_hospitalaria.csv`

Dataset 100% sintético de egresos hospitalarios, con variable objetivo
de readmisión a 30 días. La estructura de variables está inspirada en
el dataset público "Diabetes 130-US hospitals" (UCI), ampliamente usado
en la literatura de fairness en salud. Generado con
`generar_dataset_readmision.py` (semilla fija = 42, 6,000 pacientes).

**Uso principal:** Caso Harvard D (salud). El dataset incluye
**variables sensibles** (`edad`, `genero`, `nivel_socioeconomico`,
`seguro_medico`) deliberadamente, para discutir **sesgo algorítmico**:
¿debe un modelo de riesgo de readmisión usar estas variables? ¿Qué pasa
si las excluye pero quedan variables proxy correlacionadas?

## Columnas

| Columna | Tipo | Descripción | Relevancia para el caso de negocio |
|---|---|---|---|
| `paciente_id` | string | Identificador único del paciente/episodio. | Llave primaria. |
| `fecha_alta` | date | Fecha de alta hospitalaria. | Referencia temporal del episodio. |
| `edad` | int (18–95) | Edad del paciente. | **Variable sensible.** Predictor clínico legítimo, pero su uso debe auditarse por posible discriminación etaria en decisiones de asignación de recursos. |
| `genero` | string (`F`/`M`) | Género del paciente. | **Variable sensible.** Incluida para practicar auditorías de paridad (p. ej. TPR/FPR por género), no porque el dataset la use como causa fuerte de readmisión. |
| `nivel_socioeconomico` | categórica (`bajo`/`medio`/`alto`) | Nivel socioeconómico estimado del paciente. | **Variable sensible — foco central del sesgo simulado.** El generador introduce una disparidad deliberada: a igual severidad clínica, los pacientes de nivel `bajo` tienen menor probabilidad de seguimiento ambulatorio programado y mayor probabilidad de readmisión. |
| `seguro_medico` | categórica (`publico`/`privado`/`sin_seguro`) | Tipo de cobertura médica. | Correlacionado con `nivel_socioeconomico`; los pacientes `sin_seguro` tienen menor acceso a seguimiento post-alta, otro mecanismo de la disparidad simulada. |
| `tipo_admision` | categórica | `urgencia`, `electiva`, `traslado`. | Las admisiones de urgencia suelen asociarse a mayor severidad. |
| `especialidad_tratante` | categórica | Especialidad médica responsable del egreso. | Segmentación clínica. |
| `dias_hospitalizacion` | int | Duración de la estancia hospitalaria. | Proxy de severidad/complejidad del episodio. |
| `diabetes` | int (0/1) | Comorbilidad: diabetes. | Comorbilidad con fuerte asociación clínica documentada a readmisión (base del dataset UCI de referencia). |
| `hipertension` | int (0/1) | Comorbilidad: hipertensión. | Comorbilidad prevalente, más frecuente con la edad. |
| `enfermedad_renal_cronica` | int (0/1) | Comorbilidad: enfermedad renal crónica. | Fuerte predictor clínico de readmisión. |
| `enfermedad_cardiaca` | int (0/1) | Comorbilidad: enfermedad cardíaca. | Fuerte predictor clínico de readmisión. |
| `num_diagnosticos` | int | Número total de diagnósticos registrados en el episodio. | Proxy de complejidad clínica. |
| `num_medicamentos` | int | Número de medicamentos formulados. | Proxy de complejidad del tratamiento (polifarmacia). |
| `num_visitas_urgencias_12m` | int | Visitas a urgencias en los 12 meses previos. | Historial de utilización de servicios; predictor clásico de readmisión. |
| `num_hospitalizaciones_previas_12m` | int | Hospitalizaciones previas en los últimos 12 meses. | Uno de los predictores más fuertes de readmisión en la literatura clínica. |
| `tiene_cuidador_identificado` | int (0/1) | Si el paciente tiene un cuidador identificado al alta. | Factor de soporte social; menos frecuente en niveles socioeconómicos bajos (correlación realista). |
| `tiene_seguimiento_ambulatorio_programado` | int (0/1) | Si quedó programada una cita de seguimiento ambulatorio tras el alta. | **Mecanismo causal del sesgo simulado**: la probabilidad de tener seguimiento programado es notoriamente menor en pacientes `sin_seguro` o de nivel socioeconómico `bajo`, independientemente de su severidad clínica. |
| `readmision_30_dias` | int (0/1) | **Variable objetivo.** 1 si el paciente fue readmitido dentro de 30 días del alta. | Target de clasificación binaria (~19% de tasa global, consistente con literatura). Presenta una brecha marcada por `nivel_socioeconomico` (~24% en `bajo` vs. ~14% en `alto`) pensada para ejercicios de fairness. |

## Notas de diseño del sesgo algorítmico

El generador introduce la disparidad socioeconómica en **dos capas**,
a propósito, para que la discusión del Caso D sea más rica que "quitar
la variable sensible":

1. **Mecanismo mediado (razonable de corregir con intervención):**
   `nivel_socioeconomico` y `seguro_medico` reducen la probabilidad de
   `tiene_seguimiento_ambulatorio_programado`, que a su vez reduce el
   riesgo de readmisión. Esto es realista: representa barreras de
   acceso al sistema de salud, no una diferencia biológica.
2. **Componente residual directo:** además del mecanismo mediado, el
   generador añade un efecto directo de `nivel_socioeconomico == "bajo"`
   y `seguro_medico == "sin_seguro"` sobre la probabilidad de
   readmisión, simulando que **incluso si se excluye la variable
   sensible del modelo**, variables proxy (comorbilidades, patrón de
   utilización de urgencias, ausencia de seguimiento) pueden seguir
   codificando el mismo sesgo.

Esto habilita preguntas concretas para el Caso D:
- ¿Excluir `nivel_socioeconomico` del modelo elimina el sesgo, o solo
  lo esconde detrás de variables proxy?
- ¿Qué métrica de fairness (paridad demográfica, igualdad de
  oportunidad, paridad predictiva) es la correcta para este caso de
  uso clínico?
- Si el modelo predice alto riesgo de readmisión y eso se usa para
  **priorizar** recursos de seguimiento post-alta, ¿la intervención
  reduce o refuerza la disparidad observada?
