# Diccionario de datos — `fraude_fintech.csv`

Dataset 100% sintético de transacciones de una fintech de pagos, con
clases fuertemente desbalanceadas (fraude ≈ 0.5% de las transacciones,
en línea con benchmarks públicos de fraude en pagos como el dataset
ULB/Kaggle de tarjetas de crédito) y un volumen horario que simula la
necesidad de un pipeline de inferencia cercano a tiempo real (~12,000
transacciones/día). Generado con `generar_dataset_fraude_fintech.py`
(semilla fija = 42, 14 días de historia). Incluye además
`catalogo_usuarios_fintech.csv`.

**Uso principal:** Caso Harvard C (startup fintech) y como base para
practicar el despliegue de un modelo de detección de fraude que debe
responder con baja latencia (ver `04-stack-tecnico/guia-seleccion-herramientas.md`,
categoría "Serving", para opciones como BentoML), y para discutir el
trade-off precision/recall en un problema de clases muy desbalanceadas.

## `fraude_fintech.csv`

| Columna | Tipo | Descripción | Relevancia para el caso de negocio |
|---|---|---|---|
| `transaction_id` | string | Identificador único de la transacción. | Llave primaria. |
| `timestamp` | datetime (segundo) | Momento exacto de la transacción. | Granularidad fina para simular streaming/tiempo real; permite construir features de ventana (p. ej. transacciones del mismo usuario en los últimos 10 min). |
| `user_id` | string | Identificador del usuario. | Llave para unir con `catalogo_usuarios_fintech.csv`. |
| `monto` | float | Monto de la transacción. | Distribución con cola larga (log-normal); montos altos relativos al límite del usuario son señal de riesgo. |
| `canal` | categórica | `app_movil`, `web`, `pos_fisico`, `api_terceros`. | `api_terceros` tiene mayor tasa de fraude en el diseño del dataset (integraciones de terceros son un vector de riesgo típico en fintech). |
| `categoria_comercio` | categórica | Rubro del comercio/transacción (supermercado, viajes, transferencia_p2p, etc.). | `transferencia_p2p` con monto alto es una combinación de mayor riesgo. |
| `pais_residencia_usuario` | string (ISO-2) | País de residencia declarado del usuario. | Línea base para detectar transacciones fuera de patrón. |
| `pais_transaccion` | string (ISO-2) | País desde el que se originó la transacción. | La mayoría de transacciones ocurren en el país de residencia (~93%); el resto son transfronterizas. |
| `pais_distinto_residencia` | int (0/1) | 1 si `pais_transaccion` ≠ `pais_residencia_usuario`. | Señal clásica de riesgo de fraude (compra desde un país distinto al habitual). |
| `antiguedad_cuenta_dias` | int | Antigüedad de la cuenta del usuario en días. | Cuentas muy nuevas suelen asociarse a mayor riesgo en fintech. |
| `es_cuenta_riesgo` | int (0/1) | Marca sintética de una cuenta "comprometida" (~3% de los usuarios). | Concentra gran parte del fraude simulado; representa cuentas robadas/comprometidas. |
| `es_fraude` | int (0/1) | **Variable objetivo.** 1 si la transacción es fraudulenta. | Target de clasificación binaria extremadamente desbalanceado (~0.5%): obliga a discutir métricas (precision/recall/PR-AUC en vez de accuracy), muestreo (SMOTE, undersampling) y el costo de falsos negativos vs. falsos positivos en un producto fintech. |

## `catalogo_usuarios_fintech.csv`

| Columna | Tipo | Descripción |
|---|---|---|
| `user_id` | string | Identificador único del usuario. |
| `pais_residencia` | string (ISO-2) | País de residencia. |
| `antiguedad_cuenta_dias` | int | Antigüedad de la cuenta. |
| `limite_transaccion` | float | Límite de transacción individual del usuario. |
| `es_cuenta_riesgo` | bool | Marca de cuenta comprometida (usada para generar el fraude, no debe filtrarse a un modelo "honesto" sin justificar por qué se conoce a priori). |

## Notas de diseño

- **Volumen/tiempo real:** el perfil horario simula el patrón típico de
  pagos (bajo de madrugada, picos al mediodía y en la noche), y el
  `timestamp` tiene granularidad de segundo — pensado para que el
  estudiante diseñe un pipeline de *scoring* de baja latencia (BentoML)
  en vez de un batch job nocturno.
- **Desbalance de clases:** la tasa de fraude (~0.5%) es intencional y
  representativa de la industria; **no** se debe rebalancear el CSV
  fuente — el rebalanceo (si aplica) debe ocurrir en el pipeline de
  entrenamiento, para discutir esa decisión de diseño en el Caso C.
- `es_cuenta_riesgo` es una variable "oráculo" usada para *generar* el
  dataset; en un caso real esta señal no estaría disponible de forma
  tan directa — es una buena oportunidad para discutir fuga de
  información (*data leakage*) si el estudiante la usa sin cuidado como
  feature de entrada.
