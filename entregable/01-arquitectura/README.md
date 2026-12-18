# Ejercicio 1 — Diseño de Arquitectura de Datos

**Puntaje:** 20 puntos

## Situación

La organización recibe información de cinco fuentes que actualmente descargan y consolidan manualmente. El volumen diario informado fue el siguiente:

| Fuente | Volumen diario |
|---|---:|
| Comercial | 50.000 registros |
| Facturación | 20.000 registros |
| Historia Clínica Ocupacional | 100.000 registros |
| CRM | 15.000 registros |
| Formularios Web | 5.000 registros |
| **Total** | **190.000 registros** |

## Actividades

1. Diseñar una arquitectura de datos en GCP para centralizar la información.
2. Indicar qué servicios se utilizarían.
3. Explicar el flujo desde la captura hasta la capa analítica.
4. Describir cómo se garantizarían escalabilidad, seguridad, disponibilidad y gobierno de datos.

## Entregable solicitado

Diagrama de arquitectura y explicación técnica.

**Anexo gráfico:** [Arquitectura de datos en GCP](../anexos/01-arquitectura-gcp.png)

## Qué se hizo

Se diseñó una plataforma analítica que separa recepción, transformación y consumo. Esta separación permite que cada fuente llegue con su frecuencia propia, que el dato original se conserve como evidencia y que las transformaciones no dependan de la herramienta utilizada por cada área.

La solución utiliza un patrón batch para los 190.000 registros diarios informados. Los servicios de streaming o CDC quedan definidos como opciones de ampliación, no como componentes obligatorios sin una necesidad real.

## Arquitectura propuesta

```mermaid
flowchart LR
    S1[Sistema Comercial]
    S2[Sistema de Facturación]
    S3[Historia Clínica]
    S4[CRM]
    S5[Formularios Web]

    S1 --> C[API o carga programada]
    S2 --> C
    S3 --> C
    S4 --> C
    S5 --> C

    C --> GCS[(Cloud Storage<br/>Landing / Raw)]
    GCS --> EV[Eventarc]
    EV --> WF[Workflows]
    WF --> JOB[Cloud Run Job]
    JOB --> ST[(BigQuery Staging)]
    ST --> CU[(BigQuery Curated)]
    CU --> BM[Capas analíticas / marts]
    BM --> BI[Looker / herramienta BI]
    JOB --> QE[(Cuarentena)]

    WF -. alternativa de escala .-> DF[Dataflow]
    DF -. -> ST
```

## Servicios GCP utilizados

| Capa | Servicio | Función dentro de la solución |
|---|---|---|
| Captura batch | Cloud Storage y carga API/programada | Recibe archivos y mantiene el dato original en `landing/raw`. |
| Orquestación | Eventarc, Cloud Scheduler y Workflows | Detecta llegadas, ejecuta pasos en orden y controla archivos faltantes o tardíos. |
| Procesamiento batch | Cloud Run Job | Ejecuta validaciones y transformaciones sin administrar servidores permanentes. |
| Streaming opcional | Pub/Sub y Dataflow | Atiende eventos continuos o transformaciones distribuidas que el batch no pueda resolver. |
| Replicación opcional | Datastream | Replica cambios de bases relacionales cuando se requiera menor latencia. |
| Analítica | BigQuery | Mantiene staging, datos conformados, hechos, dimensiones y agregados. |
| Consumo | Looker o herramienta BI autorizada | Publica indicadores y permite explorar la información. |
| Gobierno | Dataplex, IAM y Cloud Audit Logs | Administra catálogo, políticas, propietarios, clasificación y auditoría. |
| Operación | Cloud Logging y Cloud Monitoring | Conserva trazas, métricas, alertas y estados de ejecución. |

Cloud Composer se evaluaría cuando existan dependencias complejas o muchos procesos con calendarios avanzados. No se seleccionó como componente inicial porque los lotes descritos pueden coordinarse con servicios administrados más simples.

## Flujo desde la captura hasta la capa analítica

1. Cada fuente entrega su archivo o respuesta API en una ruta identificada por fuente y fecha.
2. Cloud Storage conserva el objeto original en `landing/raw`.
3. La carga registra origen, fecha de recepción, checksum, esquema esperado y número de lote.
4. Eventarc detecta la llegada y Workflows inicia el proceso correspondiente.
5. Cloud Run Job valida nombre, formato, estructura, tipos y reglas de calidad.
6. Las filas aprobadas se cargan en BigQuery staging.
7. Las filas rechazadas se envían a una tabla o zona de cuarentena con motivo, lote y ubicación del dato.
8. Las transformaciones conforman llaves, tipos, fechas y modelos del dominio.
9. Los datos conformados pasan a BigQuery curated.
10. Hechos, dimensiones y vistas crean los marts que consume Looker o la herramienta BI.

## Cómo se garantiza la escalabilidad

- El almacenamiento se mantiene desacoplado del cómputo.
- Los procesos se particionan por lote y por fecha.
- Cloud Run Job y BigQuery permiten crecimiento sin aprovisionar clústeres permanentes.
- Las cargas son incrementales para no volver a procesar todo el historial.
- Se usa particionamiento y clustering solo después de revisar filtros y consultas reales.
- Pub/Sub y Dataflow se habilitan únicamente si una fuente exige eventos continuos o una escala que exceda el procesamiento batch.

## Cómo se garantiza la seguridad

- IAM aplica el principio de mínimo privilegio sobre proyectos, datasets y objetos.
- Cada job utiliza una identidad de servicio propia y no una cuenta humana.
- Secret Manager conserva credenciales y configuraciones sensibles.
- Los datos se cifran en tránsito y en reposo.
- Dataplex o IAM clasifican las fuentes y restringen información sensible.
- Los datos de Historia Clínica Ocupacional se separan del resto y solo están disponibles para roles autorizados.
- Cloud Audit Logs mantiene registros de acceso y administración.
- CMEK y perímetros de servicio se evaluarían si las políticas del cliente o el cumplimiento regulatorio lo exigen.

## Cómo se garantiza la disponibilidad

- Cloud Storage conserva el archivo original para repetir cargas.
- Los jobs aplican reintentos limitados y espera creciente.
- Los errores transitorios se diferencian de datos inválidos.
- Los procesos son idempotentes: repetir un lote no duplica registros.
- Se registran RPO y RTO acordados con la organización.
- Se implementan alertas por archivo faltante, retraso, error repetido y variación inesperada.
- Las cargas críticas se someten a pruebas de recuperación y reproceso.

## Cómo se garantiza el gobierno de datos

- Cada conjunto de datos tiene propietario, custodio y política de acceso.
- Dataplex mantiene catálogo, clasificación y linaje.
- Los esquemas y contratos de datos se versionan.
- Se documentan definiciones de negocio y reglas de calidad.
- Se establecen tiempos de retención y eliminación.
- Los indicadores utilizan agregados autorizados y no exponen datos clínicos innecesarios.
- Se puede rastrear desde el tablero hasta el lote fuente y el registro original.

## Supuestos que deben confirmar implementación

- Región y residencia de datos.
- Frecuencia real y mecanismo de entrega por fuente.
- SLA, RPO y RTO.
- Políticas de conservación y eliminación.
- Mapeo de usuarios y grupos.
- Herramienta de BI.
- Normativa aplicable a información clínica.

