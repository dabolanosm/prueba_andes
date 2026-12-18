# Entregable completo — Prueba técnica GCP

Este documento reúne la portada, el índice y las respuestas resumidas en el mismo orden del PDF. Cada punto tiene además una carpeta propia con su explicación completa.

## Índice

1. [Ejercicio 1 — Arquitectura de Datos](#ejercicio-1--diseño-de-arquitectura-de-datos-20-puntos)
2. [Ejercicio 2 — Pipeline de Datos](#ejercicio-2--diseño-de-pipeline-de-datos-25-puntos)
3. [Ejercicio 3 — SQL y Modelado Analítico](#ejercicio-3--sql-y-modelado-analítico-20-puntos)
4. [Ejercicio 4 — Optimización en BigQuery](#ejercicio-4--optimización-en-bigquery-15-puntos)
5. [Ejercicio 5 — Automatización y DevOps](#ejercicio-5--automatización-y-devops-de-datos-10-puntos)
6. [Ejercicio 6 — Caso Analítico](#ejercicio-6--caso-analítico-10-puntos)

## Anexos gráficos

Todos los diagramas solicitados o necesarios para comprender los ejercicios están disponibles en [anexos/README.md](anexos/README.md):

- [Arquitectura GCP](anexos/01-arquitectura-gcp.png)
- [Pipeline de facturación](anexos/02-pipeline-facturacion.png)
- [Modelo dimensional](anexos/03-modelo-dimensional.png)
- [Optimización en BigQuery](anexos/04-estrategia-bigquery.png)
- [CI/CD de datos](anexos/05-cicd-datos.png)
- [Modelo del indicador ocupacional](anexos/06-modelo-indicador.png)

## Paquete descargable

[Descargar prueba-tecnica-gcp.zip](prueba-tecnica-gcp.zip)

## Ejecución demostrativa

La entrega incluye código ejecutable para demostrar el comportamiento del pipeline de facturación:

- [Código y instrucciones](codigo/README.md)
- [Ejemplo Python](codigo/pipeline_facturacion.py)
- [Consultas SQL](codigo/sql_clientes_facturacion.sql)

## Ejercicio 1 — Diseño de Arquitectura de Datos (20 puntos)

**Situación:** cinco fuentes generan entre 5.000 y 100.000 registros diarios.

**Actividades:**

- Diseñar una arquitectura de datos en GCP.
- Indicar los servicios utilizados.
- Explicar el flujo desde la captura hasta la analítica.
- Garantizar escalabilidad, seguridad, disponibilidad y gobierno.

**Respuesta completa:** [01-arquitectura/README.md](01-arquitectura/README.md)

**Respuesta resumida:** Cloud Storage recibe el dato original y BigQuery concentra staging y datos analíticos. Eventarc/Workflows coordinan, Cloud Run Job transforma y Dataflow queda disponible para escenarios distribuidos o streaming. IAM mínimo, cifrado, auditoría y clasificación protegen la información; la escala se logra separando cómputo y almacenamiento.

## Ejercicio 2 — Diseño de Pipeline de Datos (25 puntos)

**Situación:** el archivo diario contiene `Fecha`, `Cliente`, `Servicio` y `Valor`.

**Actividades:**

- Recibir automáticamente.
- Validar calidad.
- Detectar duplicados.
- Estandarizar formatos.
- Almacenar para análisis.
- Describir arquitectura, herramientas GCP, flujo, errores y monitoreo.

**Respuesta completa:** [02-pipeline/README.md](02-pipeline/README.md)

**Respuesta resumida:** el archivo entra a Cloud Storage, Eventarc activa Workflows y Cloud Run Job valida esquema, filas, formatos y duplicados. Las filas válidas pasan a staging y un `MERGE` las carga de forma idempotente. Las inválidas quedan en cuarentena y los lotes se monitorizan por errores, retrasos y reconciliación.

## Ejercicio 3 — SQL y Modelado Analítico (20 puntos)

**Situación:** se entregan las tablas `Clientes` y `Facturación`.

**Actividades:**

- Obtener facturación total por cliente.
- Identificar el cliente con mayor facturación.
- Proponer un modelo dimensional comercial y financiero.
- Explicar hechos y dimensiones.

**Respuesta completa:** [03-sql-modelado/README.md](03-sql-modelado/README.md)

**Respuesta resumida:** Empresa A facturó `750.000` y Empresa B `800.000`; por tanto, Empresa B tiene la mayor facturación. El modelo usa `FactFactura` como hecho y dimensiones de cliente, fecha, servicio y sede; no se inventan datos que no estén en el enunciado.

## Ejercicio 4 — Optimización en BigQuery (15 puntos)

**Situación:** una tabla tiene 500 millones de registros y presenta consultas lentas/caras.

**Actividades:**

- Explicar qué se revisaría inicialmente.
- Explicar cómo optimizarla.
- Indicar estrategias de reducción de costos.
- Definir cuándo usar particionamiento, clustering, vistas materializadas y vistas.

**Respuesta completa:** [04-bigquery/README.md](04-bigquery/README.md)

**Respuesta resumida:** primero se revisan las consultas reales, bytes, duración, plan y concurrencia. Particionar requiere filtros temporales frecuentes; clustering requiere filtros o agrupaciones frecuentes; las vistas materializadas sirven para agregados repetidos medibles y las vistas lógicas para abstracción y acceso.

## Ejercicio 5 — Automatización y DevOps de Datos (10 puntos)

**Situación:** los pipelines deben pasar entre desarrollo y producción.

**Actividades:**

- Gestionar DEV, QA y PROD.
- Implementar versionamiento.
- Elegir herramientas CI/CD en GCP.
- Manejar parámetros y secretos.

**Respuesta completa:** [05-devops/README.md](05-devops/README.md)

**Respuesta resumida:** DEV, QA y PROD usan proyectos o datasets separados. Git conserva SQL, código, esquemas, pruebas e infraestructura; CI/CD promueve el mismo artefacto con aprobación; Cloud Build/GitHub Actions, Terraform, Dataform y Artifact Registry forman el flujo. Los secretos quedan fuera del repositorio.

## Ejercicio 6 — Caso Analítico (10 puntos)

**Situación:** la gerencia pide exámenes ocupacionales por cliente, sede y mes con crecimiento.

**Actividades:**

- Diseñar el modelo.
- Identificar tablas.
- Definir reglas de negocio.
- Automatizar actualización diaria.
- Garantizar calidad.

**Respuesta completa:** [06-caso-analitico/README.md](06-caso-analitico/README.md)

**Respuesta resumida:** `FactExamenOcupacional` contiene un examen realizado y se relaciona con dimensiones de fecha, cliente y sede. El conteo diario usa `ExamenID`, estado realizado y fecha efectiva. El crecimiento compara el mes actual contra el anterior por cliente y sede, devolviendo `NULL` si no hay base o esta vale cero.
