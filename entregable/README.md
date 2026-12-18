# Entregable de la prueba técnica

Este documento contiene el índice literal de los seis puntos pedidos y las respuestas completas en carpetas separadas.

## Estructura

```text
entregable/
├── 01-arquitectura/
│   └── README.md
├── 02-pipeline/
│   └── README.md
├── 03-sql-modelado/
│   └── README.md
├── 04-bigquery/
│   └── README.md
├── 05-devops/
│   └── README.md
└── 06-caso-analitico/
    └── README.md
```

## Ejercicio 1 — Diseño de Arquitectura de Datos (20 puntos)

**Situación:** cinco fuentes generan entre 5.000 y 100.000 registros diarios.

**Actividades:**

- Diseñar una arquitectura de datos en GCP.
- Indicar los servicios utilizados.
- Explicar el flujo desde la captura hasta la analítica.
- Garantizar escalabilidad, seguridad, disponibilidad y gobierno.

**Respuesta completa:** [01-arquitectura/README.md](01-arquitectura/README.md)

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

## Ejercicio 3 — SQL y Modelado Analítico (20 puntos)

**Situación:** se entregan las tablas `Clientes` y `Facturación`.

**Actividades:**

- Obtener facturación total por cliente.
- Identificar el cliente con mayor facturación.
- Proponer un modelo dimensional comercial y financiero.
- Explicar hechos y dimensiones.

**Respuesta completa:** [03-sql-modelado/README.md](03-sql-modelado/README.md)

## Ejercicio 4 — Optimización en BigQuery (15 puntos)

**Situación:** una tabla tiene 500 millones de registros y presenta consultas lentas/caras.

**Actividades:**

- Explicar qué se revisaría inicialmente.
- Explicar cómo optimizarla.
- Indicar estrategias de reducción de costos.
- Definir cuándo usar particionamiento, clustering, vistas materializadas y vistas.

**Respuesta completa:** [04-bigquery/README.md](04-bigquery/README.md)

## Ejercicio 5 — Automatización y DevOps de Datos (10 puntos)

**Situación:** los pipelines deben pasar entre desarrollo y producción.

**Actividades:**

- Gestionar DEV, QA y PROD.
- Implementar versionamiento.
- Elegir herramientas CI/CD en GCP.
- Manejar parámetros y secretos.

**Respuesta completa:** [05-devops/README.md](05-devops/README.md)

## Ejercicio 6 — Caso Analítico (10 puntos)

**Situación:** la gerencia pide exámenes ocupacionales por cliente, sede y mes con crecimiento.

**Actividades:**

- Diseñar el modelo.
- Identificar tablas.
- Definir reglas de negocio.
- Automatizar actualización diaria.
- Garantizar calidad.

**Respuesta completa:** [06-caso-analitico/README.md](06-caso-analitico/README.md)
