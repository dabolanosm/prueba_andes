# Ejercicio 2 — Diseño de Pipeline de Datos

**Puntaje:** 25 puntos

## Situación

Todos los días se recibe un archivo de facturación con la siguiente estructura:

| Fecha | Cliente | Servicio | Valor |
|---|---|---|---:|

## Requerimiento

El pipeline debe:

- Recibir el archivo automáticamente.
- Validar calidad de datos.
- Detectar registros duplicados.
- Estandarizar formatos.
- Almacenar la información para análisis.

## Actividades

Se respondió la arquitectura propuesta, las herramientas GCP utilizadas, el flujo de procesamiento, el manejo de errores y la estrategia de monitoreo.

## Entregables asociados

**Anexo gráfico:** [Pipeline de facturación](../anexos/02-pipeline-facturacion.png)

## Qué se hizo

Se diseñó un pipeline batch controlado por evento para recibir el archivo sin descarga manual, guardar la evidencia original, validar el lote y cargar solo registros aprobados. El diseño separa datos aceptados, datos rechazados y operación, de modo que los errores sean visibles y reproducibles.

## Arquitectura propuesta

```mermaid
flowchart LR
    SRC[Proveedor / Sistema] --> RAW[(Cloud Storage<br/>Landing / Raw)]
    RAW --> EV[Eventarc]
    EV --> WF[Workflows]
    WF --> JOB[Cloud Run Job]
    JOB --> VAL[Validación]
    VAL --> ST[(BigQuery Staging)]
    VAL --> QE[(Cuarentena)]
    ST --> MERGE[MERGE por clave acordada]
    MERGE --> CU[(BigQuery Curated)]
    CU --> LOG[Cloud Logging]
    CU --> MON[Cloud Monitoring]
```

## Herramientas GCP utilizadas

| Herramienta | Uso específico |
|---|---|
| Cloud Storage | Conservar el archivo original y habilitar reproceso. |
| Eventarc | Detectar la llegada del objeto. |
| Cloud Scheduler | Confirmar que el archivo llegue dentro de su ventana. |
| Workflows | Coordinar validación, carga, alertas y estado del lote. |
| Cloud Run Job | Ejecutar validaciones y transformaciones. |
| BigQuery | Mantener staging, deduplicación y datos curated. |
| Cloud Logging | Registrar lote, archivo, filas y errores. |
| Cloud Monitoring | Medir disponibilidad y generar alertas. |
| Secret Manager | Conservar credenciales si la fuente requiere autenticación. |

Dataflow no fue seleccionado como componente inicial porque el volumen diario no exige streaming ni una transformación distribuida. Se incorporaría si el lote se vuelve recurrentemente grande o si la fuente pasa a entregar eventos.

## Contrato y calidad de datos

| Campo | Tipo objetivo | Validación aplicada |
|---|---|---|
| Fecha | `DATE` o `TIMESTAMP` | Formato declarado, fecha válida y zona horaria definida. |
| Cliente | `STRING` o clave maestra | No vacío y existente en el maestro autorizado. |
| Servicio | `STRING` o clave maestra | No vacío y existente en el catálogo. |
| Valor | `NUMERIC` | Conversión estricta, valor requerido y política monetaria aprobada. |

El procesamiento adicional contempla espacios exteriores, nombres de columnas, separadores, codificación, número de columnas y tamaño del archivo.

## Flujo de procesamiento

1. El proveedor carga el archivo en una ruta por fuente y fecha.
2. El objeto se copia a `landing/raw` sin modificar su contenido.
3. Se calcula un checksum y se registra el identificador del lote.
4. El proceso valida nombre, extensión, formato, cantidad de columnas y esquema.
5. Se valida tamaño mínimo o máximo y el conteo esperado del archivo.
6. Se estandarizan fecha, cliente, servicio y valor.
7. Las filas válidas se insertan en staging con archivo y número de fila.
8. Las filas inválidas se envían a cuarentena con la regla incumplida.
9. El proceso ejecuta deduplicación y un `MERGE` idempotente.
10. El resultado final se concilia con las filas recibidas y válidas.

## Estándar de cada campo

- **Fecha:** se convirtió al tipo acordado; no se aceptaron fechas ambiguas.
- **Cliente:** se eliminan espacios exteriores y se resuelve contra el maestro.
- **Servicio:** se normaliza contra el catálogo del negocio.
- **Valor:** se utiliza `NUMERIC`, no `FLOAT`, y se rechaza una conversión incierta.
- **Moneda:** no viene definida en el archivo. Si existe más de una moneda, debe añadirse al contrato.

## Manejo de registros duplicados

La estructura no incluye `FacturaID`. Por esta razón, combinar `Fecha + Cliente + Servicio + Valor` no identifica de forma exclusiva una factura: podrían existir facturas legales con los mismos datos.

La solución implementaría el siguiente proceso:

1. Solicitar a la fuente un identificador único de factura o de línea.
2. Si no existe, acordar una clave compuesta y una política de colisiones.
3. Mantener una tabla de claves procesadas por lote.
4. Rechazar o enviar a revisión los candidatos ambiguos.
5. Ejecutar `MERGE` sobre la clave aprobada.

Ejemplo conceptual de carga idempotente:

```sql
MERGE `proyecto.curated.Facturacion` AS destino
USING `proyecto.staging.FacturacionDelta` AS origen
ON destino.FacturaID = origen.FacturaID
WHEN MATCHED THEN UPDATE SET
  Fecha = origen.Fecha,
  ClienteID = origen.ClienteID,
  ServicioID = origen.ServicioID,
  Valor = origen.Valor,
  UltimaActualizacion = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT (
  FacturaID, Fecha, ClienteID, ServicioID, Valor, UltimaActualizacion
)
VALUES (
  origen.FacturaID, origen.Fecha, origen.ClienteID,
  origen.ServicioID, origen.Valor, CURRENT_TIMESTAMP()
);
```

Reprocesar el mismo archivo no insertaría dos veces el mismo `FacturaID`.

## Manejo de errores

| Situación | Respuesta del pipeline |
|---|---|
| Archivo ausente | Marcar lote como pendiente o fallido y generar alerta. |
| Archivo corrupto | Conservar el objeto, detallar el error y no continuar. |
| Esquema incompatible | Detener el lote y evitar cargas parciales no controladas. |
| Fila inválida | Enviar a cuarentena con archivo, lote, número de fila y regla. |
| Fallo transitorio | Reintentar con espera creciente y límite máximo. |
| Reproceso | Leer el archivo raw original y ejecutar carga idempotente. |

## Estrategia de monitoreo

Las métricas mínimas serían:

- Número de archivos esperados y recibidos.
- Hora de llegada y retraso.
- Filas leídas, válidas, rechazadas y duplicadas.
- Duración total del lote.
- Reintentos y fallos.
- Diferencia entre staging y tabla curated.
- Bytes y costo procesado.

Las alertas se dispararían ante ausencia o retraso del archivo, aumento anormal de rechazos, variación inesperada de registros o valores, errores repetidos y consumo inusual.

