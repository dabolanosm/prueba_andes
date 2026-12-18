# Ejercicio 1 — Diseño de Arquitectura de Datos

## Situación

Diariamente se generan:

| Fuente | Volumen diario |
|---|---:|
| Comercial | 50.000 registros |
| Facturación | 20.000 registros |
| Historia Clínica Ocupacional | 100.000 registros |
| CRM | 15.000 registros |
| Formularios Web | 5.000 registros |
| **Total** | **190.000 registros** |

## Actividades

- Diseñar una arquitectura de datos en GCP para centralizar la información.
- Indicar qué servicios utilizaría.
- Explicar el flujo desde la captura hasta la capa analítica.
- Garantizar escalabilidad, seguridad, disponibilidad y gobierno de datos.

## Entregable

Diagrama de arquitectura y explicación técnica.

## Arquitectura propuesta

```mermaid
flowchart LR
    C[Sistema Comercial]
    F[Sistema de Facturación]
    H[Historia Clínica Ocupacional]
    R[CRM]
    W[Formularios Web]

    C --> I[Carga batch / API]
    F --> I
    H --> I
    R --> I
    W --> I

    I --> GCS[(Cloud Storage<br/>Landing / Raw)]
    GCS --> EV[Eventarc + Workflows]
    EV --> CR[Cloud Run Job]
    EV -. Solo si lo exige la escala .-> DF[Dataflow]
    CR --> ST[(BigQuery<br/>Staging)]
    DF --> ST
    ST --> CU[(BigQuery<br/>Curated)]
    CU --> BI[Looker / Herramienta BI]
    CR --> QE[(Cuarentena de errores)]
```

## Servicios utilizados

| Capa | Servicio GCP | Para qué se usa |
|---|---|---|
| Captura | Cloud Storage, API o carga programada | Recibir archivos y centralizar el dato original. |
| Orquestación | Eventarc, Workflows y Cloud Scheduler | Detectar llegadas, ordenar pasos y avisar si falta un archivo. |
| Transformación batch | Cloud Run Job | Validar y convertir lotes sencillos sin mantener un clúster permanente. |
| Streaming o escala grande | Pub/Sub y Dataflow | Solo si una fuente exige eventos continuos o un volumen/transformación que batch no resuelve. |
| Cambio de base de datos | Datastream | CDC opcional para fuentes relacionales que necesitan menor latencia. |
| Almacenamiento analítico | BigQuery | Conservar staging, tablas limpias, hechos, dimensiones y marts. |
| Gobierno | Dataplex, IAM y Cloud Audit Logs | Catálogo, propietarios, clasificación, acceso y trazabilidad. |
| Operación | Cloud Logging y Cloud Monitoring | Logs, métricas y alertas. |

Cloud Composer no sería la opción inicial. Sería útil si aparecen muchos DAGs, dependencias complejas o calendarios operativos que no puede resolver una orquestación sencilla.

## Flujo desde la captura hasta la analítica

1. La fuente entrega un archivo o llamada API.
2. El objeto original entra a Cloud Storage en una zona `landing/raw`.
3. Se guardan fecha de llegada, fuente, lote, esquema y checksum.
4. Eventarc detecta el objeto y Workflows ejecuta el proceso.
5. Cloud Run Job valida estructura y datos.
6. Las filas válidas pasan a BigQuery staging.
7. Las filas inválidas van a cuarentena con motivo y referencia al lote.
8. Las transformaciones conformadas pasan a BigQuery curated.
9. Las vistas, hechos y dimensiones alimentan Looker o la herramienta BI autorizada.

## Escalabilidad

- Separar almacenamiento de cómputo.
- Procesar por lotes incrementales.
- Usar jobs administrados y escalables.
- Particionar o clusterizar tablas solo según patrones reales.
- Incorporar Dataflow o Pub/Sub solo cuando exista latencia, volumen o complejidad demostrada.

## Seguridad

- Aplicar IAM de mínimo privilegio por proyecto, dataset y servicio.
- Usar identidades de servicio distintas por función.
- Guardar secretos en Secret Manager, no en código o archivos compartidos.
- Cifrar los datos en tránsito y en reposo.
- Clasificar desde la ingesta y restringir el detalle clínico.
- Registrar auditoría y evaluar CMEK o perímetros de servicio según regulación y política.

## Disponibilidad

- Conservar los archivos raw para repetir cargas.
- Hacer reintentos limitados y idempotentes.
- Separar fallos transitorios de datos inválidos.
- Definir región, redundancia, RPO y RTO con la organización.
- Alertar por archivos faltantes, fallos repetidos y retrasos.
- Probar la recuperación antes de poner el servicio en producción.

## Gobierno de datos

- Definir propietario y custodio por conjunto de datos.
- Mantener catálogo y glosario de negocios.
- Registrar esquemas, contratos, linaje y clasificación.
- Aplicar políticas de retención y acceso.
- Exponer al tablero ejecutivo solo campos y agregados autorizados.
- Mantener trazabilidad desde la fuente hasta el reporte.

## Supuestos que deben confirmarse

- Formato y frecuencia real de cada fuente.
- Región y residencia de datos.
- SLA, RPO y RTO.
- Regla de retención.
- Aplicación de regulatorias de salud y privacidad.
- Herramienta BI que consume BigQuery.

## Sustentación corta

> La plataforma separa recepción, validación, almacenamiento y consumo. Cloud Storage conserva la evidencia original. BigQuery separa dato limpio de dato analítico. Los servicios pequeños resuelven batch. Streaming, CDC o herramientas grandes entran solo si una fuente exige menor latencia o mayor escala.
