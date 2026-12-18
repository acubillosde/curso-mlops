# Curso MLOps — Especialización / Maestría (16 semanas)

> **Este es el repositorio de estudiante.** No contiene soluciones. Cada
> repositorio de caso (`caso-X-estudiante`, ver `03-casos-harvard/`) trae
> en `proyecto-analitico/src/<paquete>/` la
> estructura completa del proyecto (paquete instalable, configuración,
> tests, CLI, DAG de Airflow, notebook de EDA) pero con el cuerpo de las
> funciones marcado con `# TODO` o `raise NotImplementedError(...)` --
> ese es el trabajo esperado del curso. Los `docstrings` y las firmas de
> función sí están completos: describen qué debe hacer cada función y
> con qué contrato (parámetros, tipo de retorno), sin resolver la
> lógica. Usa `pytest tests/ -v` dentro de cada `proyecto-analitico/`
> para autoevaluar tu implementación contra el mismo esqueleto.
>
> Los notebooks de EDA (`notebooks/01-eda-exploratorio.ipynb`) conservan
> la narrativa y las preguntas guía de cada Sprint, pero las celdas de
> código están vacías (`# TODO: tu código aquí`) y no tienen salidas
> guardadas -- son tuyas para completar y ejecutar, no para leer ya
> resueltas.

## Objetivo del curso

Formar a estudiantes de posgrado en la práctica de **MLOps** no solo como
un conjunto de herramientas, sino como una disciplina que combina
madurez técnica, decisiones organizacionales y capacidad de análisis
crítico ante casos reales. Al finalizar, el estudiante debe poder:

- Diagnosticar el nivel de madurez de MLOps de una organización y
  proponer una ruta de evolución realista.
- Implementar el stack técnico correspondiente a cada nivel de madurez
  (tracking, orquestación, feature stores, monitoreo de drift, serving).
- Analizar decisiones de MLOps con el rigor de un caso de negocio
  (método de caso Harvard), considerando trade-offs técnicos,
  organizacionales y de costo.
- Entregar un proyecto integrador que despliegue infraestructura
  reproducible, no solo notebooks.

## Los tres ejes pedagógicos

Cada semana del curso combina, en distinta proporción, estos tres ejes:

1. **Niveles de madurez de MLOps** (`02-modelos-madurez`,
   `04-stack-tecnico`): del entrenamiento manual al MLOps completo con
   CI/CD, monitoreo y reentrenamiento automático. Cada nivel de madurez
   se aterriza con un stack técnico concreto y un lab reproducible.
2. **Análisis organizacional**: MLOps como problema de personas,
   procesos y estructura, no solo de herramientas. ¿Quién es dueño del
   modelo en producción? ¿Cómo se coordinan Data Science, Ingeniería y
   Negocio? ¿Qué estructura organizacional habilita (o bloquea) cada
   nivel de madurez.
3. **Método de caso Harvard** (`03-casos-harvard`): discusión de casos
   reales/realistas de distintas industrias (banca, retail, startup
   fintech, salud, manufactura) para practicar la toma de decisiones
   bajo ambigüedad, sin una única respuesta correcta.

## Cómo navegar el repositorio

```
curso-mlops/
├── 00-syllabus/                     Programa, cronograma y logística del curso
├── 01-fundamentos-tecnicos/         Prerrequisitos técnicos (Python, ML, Docker, Git)
├── 02-modelos-madurez/              Marcos de madurez de MLOps y diagnóstico organizacional
├── 03-casos-harvard/                Índice liviano: cada caso vive en su propio repositorio (ver su README)
├── 04-stack-tecnico/                Labs técnicos organizados por nivel de madurez
│   ├── lab-nivel1-semiautomatizado/      MLflow (tracking + registry) + DVC + CI básico
│   ├── lab-nivel2-cicd/                  Airflow (+ referencia Azure ML Pipelines):
│   │                                       comparación campeón vs. challenger automatizada
│   ├── lab-nivel3-gobernanza/            Monitoreo de drift (PSI), rollback automático
│   │                                       y reportes de explicabilidad (SHAP)
│   └── guia-seleccion-herramientas.md    Open source vs. comercial, por nivel de madurez
├── 05-proyecto-integrador/          Proyecto capstone: diagnóstico + hoja de ruta + panel ejecutivo
│   ├── brief-proyecto.md                 Instrucciones y entregables del proyecto final
│   ├── plantilla-diagnostico-organizacional.md
│   └── guia-presentacion-ejecutiva.md    Cómo presentar ante un panel simulando junta directiva
├── datasets-sinteticos/             Datos sintéticos usados en labs y casos
├── rubricas-evaluacion/             Rúbricas de evaluación de labs, casos y proyecto
├── notas-docente/                   Material solo para el equipo docente
└── .github/workflows/ci-modelo.yml  Workflow base de CI/CD para los labs
```

Cada carpeta numerada (`00` a `05`) corresponde a un bloque temático del
curso; dentro de `03-casos-harvard` y `04-stack-tecnico` hay una
subcarpeta por caso/nivel con su propio material y, cuando aplica, su
propio lab reproducible.

**`infra/` no vive en este repositorio.** Es el stack compartido
(Postgres, Airflow, MLflow, ETL, gobernanza de accesos) que usan los 5
casos por igual -- vive en su propio repositorio,
[`infra-curso-mlops`](../infra-curso-mlops/README.md), que debes clonar
como hermano de este repo (mismo directorio padre).

## Requisitos previos

- Python intermedio/avanzado (POO, entornos virtuales, testing con
  pytest).
- Fundamentos de Machine Learning (entrenamiento, validación, métricas).
- Uso de Git/GitHub (branches, pull requests).
- Docker y Docker Compose instalados y funcionando.
- Línea de comandos (bash) y nociones de YAML.
- Recomendado, no obligatorio: una cuenta de Azure con crédito
  académico/gratuito para la referencia documentada de Azure ML
  Pipelines en `lab-nivel2-cicd` y para `terraform-azure`. **Ningún lab
  obligatorio del curso requiere una suscripción paga**: el stack local
  (`infra-curso-mlops/infra/docker`) cubre MLflow y Airflow sin depender
  de servicios cloud.

## Cómo levantar el entorno local (MLflow + Airflow)

El stack local permite ejecutar los labs de tracking, versionado y
orquestación sin depender de servicios cloud pagos.

### 1. Clonar el repositorio

```bash
git clone <url-del-repo>
cd curso-mlops
```

### 2. Configurar variables de entorno (solo Linux/macOS, primera vez)

`infra/` vive en su propio repositorio compartido por los 5 casos --
clónalo como hermano de este repo (ver
[`infra-curso-mlops`](../infra-curso-mlops/README.md)):

```bash
git clone <url-de-infra-curso-mlops> ../infra-curso-mlops
cd ../infra-curso-mlops/infra/docker
cp .env.example .env
```

`.env` fija `AIRFLOW_UID` al UID del host para evitar problemas de
permisos en los volúmenes de Airflow. En Windows con Docker Desktop este
paso no es necesario.

### 3. Levantar el stack

```bash
docker compose up -d
```

La primera vez, el servicio `airflow-init` inicializa la base de datos
de metadatos y crea el usuario administrador. Puede tardar 1–2 minutos.

### 4. Acceder a las interfaces

| Servicio | URL                                            | Usuario / clave |
|----------|-------------------------------------------------|------------------|
| MLflow   | [http://localhost:5000](http://localhost:5000) | —                |
| Airflow  | [http://localhost:8080](http://localhost:8080) | `admin` / `admin` |

### 5. Ubicar tus DAGs de Airflow

Coloca los DAGs de cada lab en
`../infra-curso-mlops/infra/docker/airflow/dags/`; Airflow los detecta
automáticamente (montado como volumen).

### 6. Apagar el stack

```bash
docker compose down          # detiene los contenedores
docker compose down -v       # además borra los datos (Postgres, MLflow, Airflow)
```

### Imagen base para los labs

`../infra-curso-mlops/infra/docker/Dockerfile` define la imagen base
(Python 3.11 + stack común de ML: pandas, scikit-learn, MLflow, DVC,
Evidently, SHAP, BentoML, etc.) que reutilizan los labs individuales.
Cada lab puede extenderla:

```dockerfile
FROM curso-mlops-base:latest
# dependencias específicas del lab
```

```bash
docker build -t curso-mlops-base:latest \
  -f ../infra-curso-mlops/infra/docker/Dockerfile ../infra-curso-mlops/infra/docker
```

### CI/CD de los labs

`.github/workflows/ci-modelo.yml` es la plantilla base de CI que corre
lint + tests en cada pull request. Los labs de `04-stack-tecnico` la
extienden con pasos de entrenamiento y validación de métricas (ver
`infra-curso-mlops/infra/github-actions/README.md`).

## Licencia y uso

Material desarrollado con fines educativos para el curso. Ver rúbricas
de evaluación en `rubricas-evaluacion/` y lineamientos docentes en
`notas-docente/`.
