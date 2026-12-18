# Diccionario de datos — `scoring_crediticio_banca.csv`

Dataset 100% sintético de solicitudes de crédito de consumo en un banco
minorista latinoamericano. Generado con `generar_dataset_scoring_crediticio.py`
(semilla fija = 42, 10,000 filas: 5,000 por periodo).

**Uso principal:** Caso Harvard A (banca) y los tres labs de
`04-stack-tecnico` (`lab-nivel1-semiautomatizado`, `lab-nivel2-cicd`,
`lab-nivel3-gobernanza`), que usan este dataset como hilo conductor de
principio a fin. El dataset contiene dos periodos (`2022-Q4` baseline y
`2023-Q4` con un shock macroeconómico simulado) para practicar
detección de *data drift* y *concept drift* (PSI, ver
`lab-nivel3-gobernanza/src/monitoreo_drift.py`), y decidir cuándo
reentrenar un modelo en producción.

## Columnas

| Columna | Tipo | Descripción | Relevancia para el caso de negocio |
|---|---|---|---|
| `cliente_id` | string | Identificador único de la solicitud/cliente. | Llave primaria; no debe usarse como feature de modelado. |
| `periodo` | string (`2022-Q4` / `2023-Q4`) | Periodo temporal de la solicitud. | Columna de segmentación para comparar distribuciones entre periodos y detectar drift. |
| `fecha_solicitud` | date | Fecha en que se radicó la solicitud (dentro del trimestre correspondiente). | Trazabilidad temporal; útil para construir ventanas de monitoreo. |
| `edad` | int (18–75) | Edad del solicitante. | Variable demográfica estándar en scoring; en este caso de banca no es el foco de sesgo (ver caso de salud para esa discusión). |
| `genero` | string (`F`/`M`) | Género del solicitante. | Variable de control; permite auditar paridad de aprobación por género. |
| `nivel_educativo` | categórica | `secundaria`, `tecnico`, `pregrado`, `posgrado`. | Proxy de estabilidad de ingresos futura. |
| `tipo_empleo` | categórica | `asalariado`, `independiente`, `informal`, `desempleado`. | Fuerte predictor de riesgo; su distribución empeora en el periodo de shock (más informalidad/desempleo), generando *data drift*. |
| `antiguedad_laboral_meses` | int | Meses en el empleo/actividad actual. | A mayor antigüedad, menor riesgo de default. |
| `ingresos_mensuales` | float (USD equiv.) | Ingreso mensual declarado. | Variable central de capacidad de pago; cae ~8% en términos reales en el periodo de shock. |
| `gastos_mensuales_estimados` | float | Gasto mensual estimado del hogar. | Insumo para calcular capacidad de pago residual. |
| `ratio_deuda_ingreso` | float (0–1.2) | Relación deuda/ingreso (DTI). | Uno de los predictores más fuertes de default en literatura de crédito; sube en el shock. |
| `num_creditos_activos` | int | Número de créditos vigentes en el sistema financiero. | Sobreendeudamiento. |
| `num_productos_bancarios` | int (1–5) | Productos que el cliente tiene con la entidad. | Proxy de relación/lealtad con el banco. |
| `historial_pagos_atrasados_12m` | int | Número de pagos atrasados en los últimos 12 meses. | Historial de comportamiento de pago; predictor directo de riesgo. |
| `peor_mora_dias` | int | Días de la peor mora registrada (0 si nunca ha tenido mora). | Severidad histórica del incumplimiento. |
| `score_buro_credito` | int (150–950) | Score de buró de crédito estilo latinoamericano (p. ej. escala DataCrédito/TransUnion). | Score externo de referencia; se degrada de forma generalizada en el periodo de shock. |
| `monto_solicitado` | float | Monto de crédito solicitado. | Exposición del banco por operación. |
| `plazo_meses` | int | Plazo del crédito solicitado (6 a 60 meses). | Afecta la cuota mensual y por tanto el riesgo. |
| `tasa_interes_anual` | float (%) | Tasa de interés anual ofrecida. | Sube en el periodo de shock (política monetaria contractiva), afectando la cuota y el riesgo de default. |
| `proposito_credito` | categórica | `vivienda`, `vehiculo`, `consumo`, `educacion`, `negocio`. | Segmentación de producto/riesgo. |
| `region` | categórica | Ciudad/región del solicitante. | Permite análisis de riesgo geográfico. |
| `default_90dias` | int (0/1) | **Variable objetivo.** 1 si el crédito entra en mora ≥90 días. | Target de clasificación binaria. La tasa base sube de ~2% (2022-Q4) a ~12% (2023-Q4): útil para ilustrar *concept drift* y la urgencia de reentrenamiento. |

## Notas de diseño del drift

El periodo `2023-Q4` simula un shock macroeconómico (alza de tasas +
deterioro del mercado laboral) que desplaza deliberadamente:

- **Data drift (covariate shift):** distribución de `tipo_empleo`,
  `ingresos_mensuales`, `tasa_interes_anual`, `historial_pagos_atrasados_12m`
  y `score_buro_credito`.
- **Concept drift:** la relación entre las variables y `default_90dias`
  también cambia (el intercepto del modelo generador sube), no solo la
  tasa base.

Esto permite que, en el lab de monitoreo, el estudiante distinga entre
ambos tipos de drift y discuta con qué estrategia debería reaccionar el
banco en cada caso (reentrenar, recalibrar el umbral, o solo alertar).
