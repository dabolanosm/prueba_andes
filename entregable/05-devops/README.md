# Ejercicio 5 — Automatización y DevOps de Datos

**Puntaje:** 10 puntos

## Situación

La organización necesita desplegar pipelines entre desarrollo y producción.

## Actividades

1. Explicar cómo gestionar ambientes DEV, QA y PROD.
2. Indicar la estrategia de versionamiento.
3. Indicar las herramientas de CI/CD en GCP.
4. Explicar el manejo de parámetros y secretos.

**Anexo gráfico:** [CI/CD de datos](../anexos/05-cicd-datos.png)

## Qué se hizo

Se diseñó un proceso de promoción controlada que separa código, infraestructura, datos, parámetros y permisos por ambiente. Cada despliegue conserva trazabilidad y evita mover secretos o datos clínicos innecesarios.

## Gestión de ambientes DEV, QA y PROD

| Ambiente | Propósito | Datos | Control |
|---|---|---|---|
| DEV | Desarrollo y pruebas rápidas | Sintéticos o enmascarados | Identidad y permisos de desarrollo |
| QA | Integración y aceptación | Datos representativos sin información innecesaria | Pruebas automatizadas y aprobación |
| PROD | Operación real | Datos productivos autorizados | Cambio aprobado, auditoría y mínimo privilegio |

Cuando la organización lo permita, se usarían proyectos GCP separados para impedir que una identidad o una carga de DEV acceda a PROD. Se separan también datasets, cuotas, secretos y destinos de ejecución.

Los datos clínicos identificables no se copiarían a DEV o QA.

## Estrategia de versionamiento

Se versionaría en Git:

- Código de los jobs.
- SQL y transformaciones.
- Esquemas y contratos.
- Pruebas unitarias e integración.
- Infraestructura como código.
- Configuración no sensible.

La estrategia incluiría ramas de corta duración, pull requests obligatorios, revisión técnica, rama principal protegida, tags para versiones publicadas y migraciones compatibles.

El despliegue conservaría una ruta de rollback probada con artefactos versionados y migraciones reversibles.

## Herramientas de CI/CD en GCP

```text
Pull request
  -> validación de formato y lint
  -> pruebas y validación de esquema
  -> despliegue en DEV
  -> pruebas de integración y aceptación
  -> aprobación
  -> despliegue en PROD
  -> observación y rollback
```

| Herramienta | Uso |
|---|---|
| Cloud Build | Ejecuta construcción, pruebas y despliegues en GCP. |
| GitHub Actions | Alternativa si GitHub es el estándar organizacional. |
| Terraform | Despliega proyectos, IAM, datasets y recursos de forma reproducible. |
| Dataform | Versiona y ejecuta transformaciones SQL de BigQuery. |
| Artifact Registry | Conserva imágenes y artefactos versionados. |

Se utilizaría una sola ruta CI/CD aprobada para no duplicar despliegues desde máquinas locales.

## Manejo de parámetros

Los parámetros de ambiente se separarían de los secretos:

- Proyecto y dataset.
- Región.
- Rutas de archivos.
- Ventana de reproceso.
- Umbral de calidad.
- Intentos y esperas.
- Identidades de servicio.

Los valores no sensibles se versionarían o se administrarían como parámetros por ambiente. Cambiarían únicamente los parámetros necesarios al promover el mismo artefacto.

## Manejo de secretos

- Los secretos se almacenan en Secret Manager.
- Las cargas utilizan identidades administradas y Workload Identity Federation.
- No se usan llaves permanentes de cuenta de servicio.
- Cada identidad recibe únicamente permisos necesarios.
- Los secretos no aparecen en Git, logs, variables visibles o artefactos.
- Las claves se rotan y las acciones se registran en auditoría.

