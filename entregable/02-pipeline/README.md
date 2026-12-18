# Ejercicio 2 — Diseño de Pipeline de Datos

## Situación

Todos los días se recibe un archivo con esta estructura:

| Fecha | Cliente | Servicio | Valor |
|---|---|---|---:|

## Requerimiento

- Recibir el archivo automáticamente.
- Validar calidad de datos.
- Detectar registros duplicados.
- Estandarizar formatos.
- Almacenar la información para análisis.

## Actividades

Describir:

- Arquitectura propuesta.
- Herramientas GCP utilizadas.
- Flujo de procesamiento.
- Manejo de errores.
- Estrategia de monitoreo.

## Arquitectura propuesta

```mermaid
flowchart LR
    S[Proveedor / Sistema] --> G[(Cloud Storage<br/>Landing / Raw)]
    G --> E[Eventarc]
    E --> W[Workflows]
    W --> J[Cloud Run Job]
    J --> V[Validación de archivo y filas]
    V --> OK[(BigQuery Staging<br/>Filas válidas)]
    V --> Q[(Cuarentena<br/>Filas con error)]
    OK --> M[MERGE por clave acordada]
    M --> C[(BigQuery<br/>Tabla curated)]
    C --> L[Cloud Logging]
    C --> M2[Cloud Monitoring]
```

## Herramientas GCP utilizadas

| Herramienta | Uso |
|---|---|
| Cloud Storage | Guardar el archivo original y permitir reproceso. |
| Eventarc | Detectar la llegada del objeto. |
| Workflows | Coordinar los pasos y el estado del lote. |
| Cloud Run Job | Ejecutar validaciones y transformaciones ligeras. |
| BigQuery | Staging, deduplicación, transformación y almacenamiento analítico. |
| Cloud Scheduler | Comprobar si el archivo no llega en la ventana esperada. |
| Cloud Logging | Registrar trazas y errores por lote/fila. |
| Cloud Monitoring | Generar métricas y alertas. |
| Secret Manager | Guardar credenciales necesarias, si existen. |

Dataflow no sería necesario para este volumen descrito. Se añadiría si aparecen transformaciones distribuidas, streaming o un volumen mucho mayor.

## Contrato de datos

| Campo | Tipo esperado | Validación |
|---|---|---|
| Fecha | `DATE` o `TIMESTAMP` | Formato acordado, zona horaria y fecha válida. |
| Cliente | `STRING` / clave natural | No vacío y resoluble contra maestro de clientes. |
| Servicio | `STRING` / clave natural | No vacío y resoluble contra catálogo de servicios. |
| Valor | `NUMERIC` | Parseo estricto, no nulo y política monetaria aprobada. |

La estructura no incluye moneda ni `FacturaID`. Si la fuente trae monedas distintas o cambios, debe incorporarse moneda al contrato y acordar conversión, reversos y notas crédito.

## Flujo de procesamiento

1. El proveedor deposita el archivo en una ruta por fuente y fecha.
2. El proceso calcula checksum y guarda el archivo original.
3. Se valida nombre, formato, número de columnas y esquema.
4. Se valida el tamaño y el conteo esperado.
5. Se estandarizan fecha, texto, identificadores y valor numérico.
6. Las filas válidas llegan a staging.
7. Las filas inválidas llegan a cuarentena con regla, lote y número de fila.
8. Se ejecuta el `MERGE` por la clave de negocio aprobada.
9. La tabla curated queda disponible para análisis.
10. Se registra conciliación entre archivo, staging y tabla final.

## Calidad y estandarización

- `Fecha`: convertir a `DATE` o `TIMESTAMP`, según el contrato.
- `Cliente`: quitar espacios exteriores, normalizar mayúsculas y resolver el identificador.
- `Servicio`: resolver contra catálogo.
- `Valor`: usar `NUMERIC`, no `FLOAT`; rechazar conversiones ambiguas.
- Zona horaria: acordar antes de convertir timestamps.
- Archivo: rechazar esquemas y cantidades que no cumplan el contrato.

## Duplicados

El archivo no trae identificador de factura. Por eso no se puede deduplicar solo por coincidencia de `Fecha + Cliente + Servicio + Valor`: dos facturas válidas pueden tener exactamente esos datos.

Primero se solicita un `FacturaID` o una clave de línea al sistema fuente. Si no existe, se acuerda una clave compuesta y una política de colisiones. Se valida que el mismo ID no se procesó antes. Los candidatos ambiguos van a revisión y no se borran silenciosamente.

La carga usa `MERGE` y registra el ID del lote. Reprocesar el mismo archivo no puede duplicar la tabla.

## Manejo de errores

| Tipo | Acción |
|---|---|
| Archivo ausente o corrupto | Marcar lote como fallido y alertar. |
| Esquema incompatible | Detener lote y guardar evidencia. |
| Fila inválida | Enviar a cuarentena con la regla incumplida. |
| Fallo transitorio | Reintentar con espera creciente y límite. |
| Reproceso | Leer el raw original y repetir de forma idempotente. |

## Monitoreo

Medir:

- Archivos esperados y recibidos.
- Hora de llegada y retraso.
- Filas leídas, aceptadas y rechazadas.
- Duplicados detectados y confirmados.
- Duración del lote.
- Fallos y reintentos.
- Costo y bytes procesados.

Alertar por archivo tardío/faltante, aumento de rechazos, variación anormal de volumen o valor, errores repetidos y consumo inusual.

## Criterios de aceptación

- Un reenvío no genera facturas duplicadas.
- Toda fila rechazada tiene archivo, lote y motivo.
- No se mezclan monedas sin regla aprobada.
- La tabla final concilia con las filas válidas.
- Un fallo visible no aparece como éxito.

## Sustentación corta

> Primero guardaría el archivo original y registraría el lote. Después validaría esquema y filas. No borraría duplicados basándome solo en cuatro valores porque podría haber facturas legítimas iguales. Usaría un ID de factura o una clave aprobada con el negocio y cargaría con `MERGE`, para que reintentos y reprocesos sean idempotentes.
