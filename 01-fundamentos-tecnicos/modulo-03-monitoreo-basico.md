# Módulo 3 — Monitoreo básico: drift, métricas técnicas y métricas de negocio

**Semana 2** · Fundamentos técnicos

## Objetivo de aprendizaje

Al finalizar este módulo, el estudiante podrá distinguir *data drift*
de *model (concept) drift*, describir métricas básicas para detectar
cada uno, y diferenciar el monitoreo técnico de un sistema de ML del
monitoreo de su impacto de negocio — dos capas de observabilidad que
suelen tener dueños distintos en la organización.

## 1. Por qué un modelo se degrada sin que nadie cambie el código

A diferencia de una aplicación de software tradicional, un modelo de
ML puede empezar a fallar **sin que nadie haya tocado el código ni el
modelo**. La razón es que un modelo aprende una relación estadística
entre los datos de entrada y una variable objetivo, válida para el
mundo que existía cuando se entrenó. Si ese mundo cambia — nuevos
clientes, nueva competencia, una crisis económica, una nueva
regulación —, la relación que el modelo aprendió puede dejar de ser
válida aunque el modelo, técnicamente, siga funcionando sin errores.

Esto es exactamente lo que vas a poder observar en el dataset de
`scoring-crediticio-banca` (Caso A): el mismo tipo de modelo entrenado
con datos de `2022-Q4` se comporta de forma distinta al evaluarlo con
datos de `2023-Q4`, sin que haya ningún error de software de por medio.

## 2. Data drift vs. model drift (concept drift)

Son dos fenómenos relacionados pero distintos, y confundirlos lleva a
diagnósticos equivocados.

### 2.1 Data drift (covariate shift)

**Definición:** la distribución de las variables de entrada (`X`)
cambia entre el momento de entrenamiento y el momento de producción,
mientras que la relación entre `X` y `Y` se mantiene igual.

**Ejemplo concreto:** en el dataset de scoring crediticio, la
proporción de solicitantes con `tipo_empleo = "informal"` sube en el
periodo de shock macroeconómico. El modelo no cambió, pero la
población a la que ahora se aplica es distinta a la población con la
que se entrenó.

**Cómo se detecta:** comparando la distribución de cada variable de
entrada entre el conjunto de entrenamiento (*referencia*) y el tráfico
reciente en producción (*actual*). Métricas comunes:

| Métrica | Uso típico |
|---|---|
| PSI (*Population Stability Index*) | Estándar en banca/crédito; regla general: PSI < 0.1 sin cambio relevante, 0.1–0.25 cambio moderado, > 0.25 cambio importante. |
| Test de Kolmogorov-Smirnov (KS) | Compara distribuciones continuas; útil variable por variable. |
| Divergencia de Jensen-Shannon | Compara distribuciones categóricas o discretizadas. |
| Cambio en estadísticos simples | Media, mediana, proporción de nulos — barato de calcular, buena primera alerta. |

### 2.2 Model drift (concept drift)

**Definición:** la relación entre `X` y `Y` cambia — la misma
combinación de variables de entrada ahora produce (o debería producir)
un resultado distinto.

**Ejemplo concreto:** antes de una crisis económica, un cliente con
`ratio_deuda_ingreso = 0.3` y buen historial de pago tenía baja
probabilidad de default. Durante la crisis, ese mismo perfil puede
tener una probabilidad de default más alta porque el contexto externo
cambió — no porque el perfil del cliente en sí sea distinto.

**Cómo se detecta:** requiere conocer la variable objetivo real
(*ground truth*), lo cual casi siempre llega con retraso (en crédito,
hay que esperar 90 días para saber si un crédito entró en default).
Por eso el concept drift se mide típicamente comparando el desempeño
del modelo (accuracy, AUC, precision/recall) en ventanas de tiempo
sucesivas, una vez que el ground truth está disponible.

### 2.3 La combinación más peligrosa

Data drift **sin** degradación de desempeño puede ser inofensivo (el
modelo sigue funcionando bien con la nueva población). Concept drift
**sin** data drift visible es el escenario más peligroso: las variables
de entrada se ven "normales", pero el modelo ya está tomando peores
decisiones — y como nadie está monitoreando el desempeño real
(solo la distribución de entradas), nadie lo nota a tiempo.

## 3. Monitoreo técnico vs. monitoreo de negocio

Un error común es asumir que "monitorear un modelo en producción" se
resuelve con las mismas prácticas de observabilidad que cualquier
servicio de software. Eso cubre solo una parte del problema.

```mermaid
flowchart TB
    subgraph TECNICO["Monitoreo técnico (¿el sistema funciona?)"]
        T1[Latencia de inferencia]
        T2[Disponibilidad / uptime]
        T3[Tasa de errores del servicio]
        T4[Volumen de requests]
    end
    subgraph MODELO["Monitoreo del modelo (¿predice bien?)"]
        M1[Data drift por variable]
        M2[Distribución de predicciones]
        M3[Desempeño vs. ground truth]
    end
    subgraph NEGOCIO["Monitoreo de negocio (¿genera el impacto esperado?)"]
        N1[KPI que el modelo debía mejorar]
        N2[Costo de falsos positivos / negativos]
        N3[Tasa de adopción por usuarios finales]
    end
    TECNICO --- MODELO --- NEGOCIO
```

### 3.1 Monitoreo técnico

Responde: *¿el sistema que sirve el modelo está funcionando?* Latencia,
disponibilidad, throughput, tasa de errores HTTP. Es prácticamente
idéntico al monitoreo de cualquier servicio backend, y normalmente lo
posee el equipo de plataforma/SRE. **Un modelo puede tener monitoreo
técnico perfecto (100% uptime, latencia baja) y estar prediciendo mal.**

### 3.2 Monitoreo del modelo

Responde: *¿el modelo sigue prediciendo con la calidad esperada?* Data
drift, distribución de las predicciones (¿de repente el modelo aprueba
90% de las solicitudes cuando históricamente aprobaba 60%?), y
desempeño contra ground truth cuando está disponible. Normalmente lo
posee el equipo de ML/data science, con herramientas como Evidently AI
o un cálculo propio de PSI (`04-stack-tecnico/lab-nivel3-gobernanza`).

### 3.3 Monitoreo de negocio

Responde: *¿el modelo está generando el impacto de negocio para el que
se construyó?* Esta es la capa que con más frecuencia falta, y la más
importante para quien no es técnico. Un modelo de detección de fraude
(Caso C) puede tener excelente AUC y aun así estar generando pérdidas
de negocio si el costo de los falsos positivos (bloquear transacciones
legítimas y frustrar clientes) supera el ahorro por fraude evitado. Esa
pregunta no la responde ninguna métrica de machine learning por sí
sola — requiere traducir las métricas del modelo al KPI que el negocio
realmente le pidió mejorar al equipo de datos.

**La pregunta que conecta las tres capas:** si el negocio pidió
"reducir pérdidas por fraude sin afectar la experiencia del cliente", el
monitoreo técnico dice si el servicio está arriba, el monitoreo del
modelo dice si sigue clasificando bien, pero solo el monitoreo de
negocio dice si, en conjunto, se está cumpliendo lo que realmente se
pidió.

## 4. Consecuencia organizacional: monitoreo sin dueño no sirve

Tener dashboards de las tres capas no es suficiente si no está claro
quién revisa cada uno y qué acción dispara una alerta. Una alerta de
drift que nadie lee es equivalente a no tener monitoreo. En el Módulo 2
viste que el reentrenamiento requiere una decisión gobernada; el
monitoreo es la señal de entrada a esa decisión — y por lo tanto
necesita, igual que el versionado, un dueño explícito por capa.

## Preguntas de reflexión

1. En una organización que conozcas, si el desempeño de un modelo cayera
   un 15% mañana, ¿cuánto tiempo pasaría antes de que alguien lo
   note? ¿Quién lo notaría primero: el equipo técnico o el área de
   negocio?
2. Diseña, en términos generales, a quién asignarías la responsabilidad
   de cada una de las tres capas de monitoreo (técnico, del modelo, de
   negocio) en un equipo típico de tu industria. ¿Alguna persona
   debería tener visibilidad de las tres?
3. Para el Caso C (fraude fintech): ¿qué métrica de negocio, además de
   precision/recall del modelo, le pedirías al equipo que reportara
   semanalmente a la gerencia? ¿Por qué esa y no otra?
4. ¿Qué información necesitarías ver en un dashboard de monitoreo para
   decidir, con confianza, que es momento de reentrenar un modelo (y no
   solo ajustar un umbral)? ¿Quién debería tomar esa decisión final?
5. Piensa en un caso donde el monitoreo técnico esté perfecto (100%
   disponibilidad) pero el monitoreo de negocio muestre una caída del
   KPI. ¿Qué pasos seguirías para diagnosticar si la causa es data
   drift, concept drift, o algo completamente ajeno al modelo?
