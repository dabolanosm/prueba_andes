# Prueba técnica — Diseño de datos en GCP

Entrega organizada para leer, entender y sostener en una entrevista.

## Inicio

Empieza aquí: [START.md](START.md).

Entregable único: [entregable/README.md](entregable/README.md).

## Ejercicios resueltos

### Resumen de todas las respuestas

1. **Arquitectura:** Cloud Storage recibe datos, Eventarc/Workflows detectan y coordinan, Cloud Run o Dataflow transforma según necesidad y BigQuery guarda staging/curated. La seguridad aplica IAM mínimo, Secret Manager, cifrado, auditoría y clasificación.
2. **Pipeline:** el archivo llega a Cloud Storage, se valida esquema y filas, se separan errores en cuarentena, se deduplica con una clave aprobada y se carga con `MERGE` idempotente.
3. **SQL:** Empresa A factura 750.000 y Empresa B factura 800.000; Empresa B tiene la mayor facturación. El modelo usa `FactFactura`, `DimCliente`, `DimFecha`, `DimServicio` y `DimSede` opcional.
4. **BigQuery:** revisar jobs, bytes, duración, plan y patrones. Particionar por fecha con filtros frecuentes; clusterizar por columnas de filtro/agrupación; usar vistas materializadas para agregaciones repetidas y vistas lógicas para abstracción/acceso.
5. **DevOps:** separar proyectos/datasets por DEV, QA y PROD; versionar con Git, ejecutar CI y promoción controlada con Cloud Build/GitHub Actions, Terraform y Dataform; guardar secretos en Secret Manager.
6. **Caso analítico:** una fila por examen realizado en `FactExamenOcupacional`, dimensiones de fecha, cliente y sede. Incluir solo estados realizados, cargar diariamente de forma incremental e idempotente y comparar contra el mes anterior sin dividir por cero.

### Ejercicio 1 — Arquitectura de datos

- [Abrir solución](entregable/01-arquitectura/README.md)
- Diseño GCP, diagrama, flujo, escalabilidad, seguridad, disponibilidad y gobierno.

### Ejercicio 2 — Pipeline de datos

- [Abrir solución](entregable/02-pipeline/README.md)
- Recepción automática, calidad, duplicados, estandarización, almacenamiento, errores y monitoreo.

### Ejercicio 3 — SQL y modelado analítico

- [Abrir solución](entregable/03-sql-modelado/README.md)
- Consultas solicitadas, resultados de ejemplo y modelo dimensional.

### Ejercicio 4 — Optimización en BigQuery

- [Abrir solución](entregable/04-bigquery/README.md)
- Diagnóstico inicial, partición, clustering, vistas, vistas materializadas y costos.

### Ejercicio 5 — Automatización y DevOps

- [Abrir solución](entregable/05-devops/README.md)
- DEV/QA/PROD, versionamiento, CI/CD, parámetros y secretos.

### Ejercicio 6 — Caso analítico

- [Abrir solución](entregable/06-caso-analitico/README.md)
- Modelo de exámenes, reglas, actualización diaria y calidad.

## Preguntas de sustentación

Cada README de ejercicio incluye una explicación breve y defendible. El objetivo no es memorizar nombres de servicios. Es explicar qué problema resuelve cada decisión y qué alternativa se descartó.
