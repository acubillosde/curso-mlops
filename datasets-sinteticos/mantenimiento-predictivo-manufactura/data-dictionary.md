# Diccionario de datos — `mantenimiento_predictivo.csv`

Dataset 100% sintético de sensores IoT de 20 máquinas industriales, con
lecturas horarias durante 90 días (43,200 filas) y eventos de falla con
degradación progresiva previa. El diseño de las señales está inspirado
en la estructura de datasets públicos de referencia en mantenimiento
predictivo (NASA C-MAPSS, AI4I 2020 Predictive Maintenance de UCI).
Generado con `generar_dataset_mantenimiento.py` (semilla fija = 42).
Incluye además `eventos_falla.csv` con el resumen de fallas.

**Uso principal:** Caso Harvard E (manufactura) y labs de series de
tiempo / mantenimiento predictivo. Permite construir features de
"salud" de la máquina (tendencias, ventanas móviles) y entrenar
modelos de predicción de falla con distintos horizontes de
anticipación (RUL — *remaining useful life*).

## `mantenimiento_predictivo.csv`

| Columna | Tipo | Descripción | Relevancia para el caso de negocio |
|---|---|---|---|
| `timestamp` | datetime (hora) | Momento de la lectura del sensor. | Serie de tiempo horaria por máquina; base para features de ventana móvil. |
| `machine_id` | string | Identificador de la máquina (20 máquinas en total). | Llave para agrupar la serie de tiempo por equipo. |
| `tipo_maquina` | categórica | `compresor`, `bomba_centrifuga`, `motor_induccion`, `cnc`. | Cada tipo tiene rangos normales de operación distintos (temperatura, vibración, presión, RPM); relevante para normalizar features por tipo de activo. |
| `linea_produccion` | categórica | `linea_1` a `linea_4`. | Permite análisis agregados a nivel de línea de producción (p. ej. impacto de una falla en el throughput de la línea). |
| `temperatura_c` | float | Temperatura del equipo en grados Celsius. | Sube de forma marcada antes de fallas de tipo `sobrecalentamiento` o `desgaste_rodamiento`. |
| `vibracion_mm_s` | float | Nivel de vibración (mm/s), la señal más sensible a degradación mecánica. | Aumenta antes de casi todos los tipos de falla simulados; señal central para detección temprana. |
| `presion_bar` | float | Presión de operación (bar). 0 para `motor_induccion`, que no aplica. | Cae de forma marcada antes de una falla de tipo `fuga_presion`. |
| `rpm` | float | Revoluciones por minuto. | Cae antes de una falla de tipo `desalineacion`. |
| `horas_operacion_acumuladas` | float | Horas de operación acumuladas desde el último mantenimiento/reparación. | Proxy de desgaste acumulado; se reinicia parcialmente tras cada evento de falla (simulando mantenimiento correctivo). |
| `falla` | int (0/1) | 1 en la hora exacta en que ocurre un evento de falla. | Evento raro (38 fallas en 43,200 filas): el estudiante debe decidir cómo reformular el problema (clasificación de evento raro vs. regresión de RUL). |
| `tipo_falla` | categórica o vacío | `desgaste_rodamiento`, `sobrecalentamiento`, `desalineacion`, `fuga_presion`. Solo tiene valor en la fila donde `falla == 1`. | Permite un enfoque multiclase de diagnóstico, no solo de detección binaria. |
| `horas_para_siguiente_falla` | float o vacío | **Variable objetivo para RUL.** Horas restantes hasta la siguiente falla, solo poblada dentro de la ventana de degradación (24–72h previas a cada falla); vacía el resto del tiempo. | Target de regresión para *remaining useful life*; su vacío fuera de la ventana de degradación obliga a decidir cómo tratar los NaN (¿excluir, imputar con un valor grande, censurar?). |

## `eventos_falla.csv`

| Columna | Tipo | Descripción |
|---|---|---|
| `timestamp` | datetime | Momento exacto de cada evento de falla. |
| `machine_id` | string | Máquina afectada. |
| `tipo_maquina` | categórica | Tipo de máquina. |
| `tipo_falla` | categórica | Tipo de falla ocurrida. |

## Notas de diseño

- **Degradación progresiva:** antes de cada falla hay una ventana de
  24 a 72 horas donde las señales relevantes se desvían de su línea
  base de forma acelerada (no lineal) y con ruido creciente, simulando
  el patrón real de degradación mecánica documentado en la literatura.
- **Especificidad por tipo de falla:** cada tipo de falla afecta un
  subconjunto distinto de sensores (p. ej. `fuga_presion` solo baja
  `presion_bar` y sube algo de vibración; `desalineacion` baja `rpm` y
  sube vibración). Esto permite discutir diagnóstico (qué falló) además
  de detección (va a fallar).
- **Reinicio parcial tras mantenimiento:** `horas_operacion_acumuladas`
  se reduce tras cada falla, simulando una intervención de
  mantenimiento correctivo — relevante para features que dependen del
  tiempo desde el último servicio.
- **Evento raro en el tiempo:** solo 38 fallas en 43,200 lecturas
  horarias. Es intencional: obliga a discutir en el Caso E cómo
  convertir un problema de series de tiempo con eventos raros en un
  dataset de entrenamiento (ventanas etiquetadas, submuestreo de horas
  "sanas", etc.), un desafío típico de mantenimiento predictivo en
  manufactura.
