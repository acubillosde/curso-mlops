# Diccionario de datos — `recomendacion_retail.csv`

Dataset 100% sintético de interacciones usuario-producto en un
e-commerce, con estacionalidad simulada a lo largo de un año completo
(2023). Generado con `generar_dataset_recomendacion_retail.py` (semilla
fija = 42). Incluye además dos catálogos auxiliares:
`catalogo_productos.csv` y `catalogo_usuarios.csv`.

**Uso principal:** Caso Harvard B (retail) y como base para practicar
features de comportamiento de usuario (p. ej. interacciones en los
últimos 7/30 días) y sistemas de recomendación — ver
`04-stack-tecnico/guia-seleccion-herramientas.md` para cuándo un feature
store (Featureform, Feast) se justifica para este tipo de caso.

## `recomendacion_retail.csv`

| Columna | Tipo | Descripción | Relevancia para el caso de negocio |
|---|---|---|---|
| `interaction_id` | string | Identificador único de la interacción. | Llave primaria del evento. |
| `fecha` | date | Día en que ocurrió la interacción. | Base para analizar estacionalidad y construir features de ventana temporal. |
| `user_id` | string | Identificador del usuario. | Llave para unir con `catalogo_usuarios.csv` y agregar features por usuario. |
| `segmento_usuario` | categórica | `nuevo`, `recurrente`, `vip`. | Los usuarios VIP concentran mucha más actividad; relevante para priorizar a quién recomendar. |
| `product_id` | string | Identificador del producto. | Llave para unir con `catalogo_productos.csv`. |
| `categoria` | categórica | Categoría del producto (electrónica, moda, hogar, etc.). | Las categorías tienen picos estacionales distintos (p. ej. `utiles_escolares` en enero/agosto, `electronica` en Black Friday). |
| `evento` | categórica | `view`, `cart`, `purchase`. | Embudo de conversión: la probabilidad de `cart`/`purchase` sube en periodos de alta estacionalidad. |
| `precio_final` | float | Precio pagado/mostrado, ya con descuento aplicado. | Refleja campañas de descuento en Black Friday y Navidad. |
| `descuento_aplicado` | float (0–1) | Porcentaje de descuento sobre el precio base del catálogo. | Mayor en Black Friday (15–45%) y Navidad (5–30%); 0 el resto del año. |
| `rating` | float (1–5) o vacío | Calificación dejada por el usuario tras una compra (solo ~40% de las compras tienen rating). | Señal explícita de satisfacción, útil para sistemas de recomendación híbridos (implícito + explícito) y para practicar manejo de valores faltantes. |

## `catalogo_productos.csv`

| Columna | Tipo | Descripción |
|---|---|---|
| `product_id` | string | Identificador único del producto. |
| `categoria` | categórica | Una de las 10 categorías del catálogo. |
| `precio_base` | float | Precio de lista sin descuentos. |
| `rating_promedio_catalogo` | float (1–5) | Rating promedio histórico del producto (independiente de las interacciones generadas). |

## `catalogo_usuarios.csv`

| Columna | Tipo | Descripción |
|---|---|---|
| `user_id` | string | Identificador único del usuario. |
| `segmento` | categórica | `nuevo`, `recurrente`, `vip` — determina el nivel de actividad esperado. |
| `ciudad` | string | Ciudad del usuario (dato sintético generado con Faker). |

## Notas de diseño de la estacionalidad

El generador aplica multiplicadores de actividad por fecha y categoría
para simular, dentro del año 2023:

- **Black Friday / Cyber Monday** (finales de noviembre): pico fuerte,
  especialmente en `electronica`, con descuentos de 15–45%.
- **Navidad** (dic): pico en `juguetes`, `moda`, `electronica`, con
  descuentos de 5–30%; caída de actividad en la última semana del año.
- **Vuelta al cole**: dos ventanas (enero y agosto, para cubrir tanto
  hemisferio norte como sur) con pico en `utiles_escolares`.
- **Día de las madres** (~mayo): pico en `belleza` y `hogar`.
- **Estacionalidad semanal**: mayor actividad los fines de semana.

Esto genera un patrón mensual de volumen claramente irregular (ver
`eda_recomendacion_retail.ipynb`), útil para discutir en el Caso B cómo
una tienda debe anticipar demanda y ajustar recomendaciones/inventario
en campañas.
