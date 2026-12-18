# Prueba técnica — Ingeniería y arquitectura de datos en GCP

## Cómo usar esta entrega

Primero revisa este README para tener una visión completa. Después entra a la carpeta de cada ejercicio y estudia su solución completa en el mismo orden que el PDF.

| Punto | Tema | Puntos | Entregable |
|---:|---|---:|---|
| 1 | Diseño de arquitectura de datos | 20 | [entregable/01-arquitectura/README.md](entregable/01-arquitectura/README.md) |
| 2 | Diseño de pipeline de datos | 25 | [entregable/02-pipeline/README.md](entregable/02-pipeline/README.md) |
| 3 | SQL y modelado analítico | 20 | [entregable/03-sql-modelado/README.md](entregable/03-sql-modelado/README.md) |
| 4 | Optimización en BigQuery | 15 | [entregable/04-bigquery/README.md](entregable/04-bigquery/README.md) |
| 5 | Automatización y DevOps de datos | 10 | [entregable/05-devops/README.md](entregable/05-devops/README.md) |
| 6 | Caso analítico | 10 | [entregable/06-caso-analitico/README.md](entregable/06-caso-analitico/README.md) |

La carpeta completa y lista para descargar estará en [entregable/README.md](entregable/README.md).

Los anexos visuales están reunidos en [entregable/anexos/README.md](entregable/anexos/README.md). Incluyen la arquitectura GCP, el pipeline de facturación, el modelo dimensional, la estrategia de BigQuery, el flujo CI/CD y el modelo del indicador ocupacional.

## Respuestas completas

### Ejercicio 1 — Diseño de Arquitectura de Datos

La arquitectura propuesta separa tres responsabilidades: recepción, transformación y consumo. Cloud Storage conserva el dato original en `landing/raw`; Eventarc y Workflows detectan y coordinan cada lote; Cloud Run Job procesa los volúmenes descritos y Dataflow entra como opción para streaming o procesamiento distribuido. BigQuery organiza staging, datos conformados y capas analíticas; Looker consume los marts. Pub/Sub, Datastream y Cloud Composer solo se incorporan si el flujo real lo exige.

La escalabilidad viene de mantener almacenamiento y cómputo separados y de permitir que los jobs crezcan por lote. La seguridad aplica IAM mínimo, identidades separadas, cifrado, Secret Manager, clasificación, auditoría y restricciones adicionales para datos clínicos. La disponibilidad se garantiza guardando el original, haciendo reprocesos idempotentes, aplicando reintentos limitados y definiendo RPO/RTO. El gobierno se logra con propietarios, catálogo, linaje, glosario, retención y controles de acceso.

### Ejercicio 2 — Diseño de Pipeline de Datos

El archivo diario llegará a Cloud Storage y Eventarc activará Workflows. El job validará el esquema y las cuatro columnas esperadas, estandarizará fecha, cliente, servicio y valor, separará filas inválidas en cuarentena y registrará cada lote. Las filas válidas pasarán a staging y un `MERGE` las incorporará a la tabla curated.

No existe `FacturaID` en el archivo, así que no se puede deduplicar correctamente con solo fecha, cliente, servicio y valor: esas combinaciones pueden repetirse en facturas legítimas. Primero se requiere una clave acordada con la fuente. Los errores se clasificarán por regla, los reintentos serán transitorios y limitados, y el reproceso leerá el archivo original para mantener la carga idempotente.

### Ejercicio 3 — SQL y Modelado Analítico

La facturación total queda así:

| Cliente | Facturación total |
|---|---:|
| Empresa B | 800.000 |
| Empresa A | 750.000 |

Empresa A suma `500.000 + 250.000 = 750.000`; Empresa B suma `800.000`. El modelo dimensional propone `FactFactura` como tabla de hechos y `DimCliente`, `DimFecha`, `DimServicio` y `DimSede` como dimensiones. Cada fila de hecho representa el grano acordado —línea o factura completa— y contiene las medidas y claves.

### Ejercicio 4 — Optimización en BigQuery

Primero mediría consulta, bytes procesados, duración, slot-ms, plan de ejecución y patrones de acceso. Después optimizaría la selección de columnas y los filtros antes de unir. Para una tabla de 500 millones de registros, partiría por una columna de fecha si las consultas frecuentes excluyen periodos. Añadiría clustering por filtros o agrupaciones frecuentes y crearía agregados o vistas materializadas solo para cálculos repetidos y medibles.

Las vistas lógicas sirven para centralizar lógica y controlar acceso; no son caché por sí mismas. El diseño se valida midiendo bytes, duración y costo antes y después.

### Ejercicio 5 — Automatización y DevOps de Datos

Separaría DEV, QA y PROD en proyectos o datasets diferentes, con datos sintéticos o enmascarados en ambientes inferiores. Versionaría SQL, código, esquemas, pruebas e infraestructura en Git. Las ramas cortas pasarían por revisión, CI y despliegue DEV; QA validaría integración y contrato; PROD recibiría una promoción aprobada del mismo artefacto.

Cloud Build o GitHub Actions ejecutarían CI/CD, Terraform administraría infraestructura, Dataform manejaría SQL en BigQuery y Artifact Registry conservaría artefactos. Los parámetros irían en configuración por ambiente y los secretos en Secret Manager, preferiblemente mediante identidades administradas.

### Ejercicio 6 — Caso Analítico

El indicador usa `FactExamenOcupacional` con una fila por examen realizado. Las dimensiones necesarias son fecha, cliente y sede; el tipo de examen puede añadirse si el negocio lo necesita. Se cuenta solo estado `REALIZADO`, se usa una clave única de examen y se toma la fecha efectiva.

La actualización será diaria e incremental, idempotente y con reproceso de una ventana para correcciones tardías. La calidad verificará IDs, estados, fechas, llaves y reconciliación con la fuente. El crecimiento se calcula contra el mes anterior por cliente y sede; si el mes anterior falta o vale cero, el resultado será `NULL`, no una división indefinida.

## Contenido privado excluido

No se publica el PDF original, el historial de contexto, archivos MCP, configuraciones locales, scripts de apagado ni información personal. Los archivos de contexto quedan fuera del repositorio gracias a `.gitignore`.
