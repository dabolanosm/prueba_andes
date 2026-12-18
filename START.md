# START — Prueba técnica de ingeniería de datos

Aquí se explica dónde está cada respuesta y cómo seguirla sin perderse.

## Leer antes de enviar

1. Abre [entregable/README.md](entregable/README.md).
2. Lee el caso general y luego revisa los ejercicios en el mismo orden del PDF.
3. Usa las carpetas de `entregable/` para estudiar o entregar cada punto por separado.
4. Revisa [tests/README.md](tests/README.md) si necesitas comprobar que no falte ningún requisito.

## Índice completo

| Punto | Tema | Puntos | Respuesta |
|---|---|---:|---|
| 1 | Diseño de arquitectura de datos en GCP | 20 | [entregable/01-arquitectura/README.md](entregable/01-arquitectura/README.md) |
| 2 | Diseño de pipeline de datos | 25 | [entregable/02-pipeline/README.md](entregable/02-pipeline/README.md) |
| 3 | SQL y modelado analítico | 20 | [entregable/03-sql-modelado/README.md](entregable/03-sql-modelado/README.md) |
| 4 | Optimización en BigQuery | 15 | [entregable/04-bigquery/README.md](entregable/04-bigquery/README.md) |
| 5 | Automatización y DevOps de datos | 10 | [entregable/05-devops/README.md](entregable/05-devops/README.md) |
| 6 | Caso analítico | 10 | [entregable/06-caso-analitico/README.md](entregable/06-caso-analitico/README.md) |

## Resumen corto

- Centralizaría los datos batch en Cloud Storage y BigQuery.
- Usaría un flujo automatizado para recibir, validar, separar errores y cargar facturas.
- Eliminaría duplicados solo con una clave de negocio aprobada y cargas idempotentes.
- Mediría el costo y rendimiento de BigQuery antes de elegir particiones o clustering.
- Separaría DEV, QA y PROD, con Git, CI/CD, mínimo privilegio y secretos administrados.
- El indicador ocuparía una fact `examen realizado` y dimensiones de cliente, sede y fecha.

## Supuestos

No asumimos formatos reales, moneda, identificadores de fuente, región GCP, SLA, regulación ni presupuesto. Estos puntos deben confirmarse antes de implementar. Para la prueba conceptual, solo se responden con claridad las decisiones que sí están definidas por el enunciado.
