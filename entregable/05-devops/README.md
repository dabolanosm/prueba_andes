# Ejercicio 5 — Automatización y DevOps de Datos

## Situación

La organización necesita desplegar pipelines entre desarrollo y producción.

## Actividades

- Explicar cómo gestionar ambientes DEV, QA y PROD.
- Explicar la estrategia de versionamiento.
- Indicar herramientas de CI/CD en GCP.
- Indicar cómo manejar parámetros y secretos.

## Gestión de ambientes

| Ambiente | Propósito | Datos | Control |
|---|---|---|---|
| DEV | Desarrollo y prueba rápida | Sintéticos o enmascarados | Permisos de desarrollo |
| QA | Integración y aceptación | Datos de prueba representativos | Pruebas y aprobación |
| PROD | Operación real | Datos productivos | Aprobación, auditoría y mínimo privilegio |

Usar proyectos GCP separados, si la política lo permite. Cada proyecto tendrá datasets, identidades, cuotas y secretos propios.

No copiar historia clínica identificable a DEV o QA.

## Versionamiento

Versionar en Git:

- SQL.
- Código de jobs.
- Esquemas.
- Pruebas.
- Configuración.
- Infraestructura como código.

Estrategia:

- Ramas de corta duración.
- Pull request con revisión.
- Rama principal protegida.
- Tags o versiones para producción.
- Migraciones compatibles y rollback probado.

## CI/CD en GCP

```text
Pull request
  -> lint y pruebas
  -> validación de esquema
  -> despliegue DEV
  -> validación QA
  -> aprobación
  -> despliegue PROD
  -> observación y rollback
```

Herramientas:

| Herramienta | Uso |
|---|---|
| Cloud Build | Compilar, probar y desplegar en GCP. |
| GitHub Actions | Alternativa si ya es el estándar organizacional. |
| Terraform | Crear y versionar infraestructura. |
| Dataform | Versionar y desplegar transformaciones SQL de BigQuery. |
| Artifact Registry | Guardar artefactos e imágenes versionadas. |

Mantener una sola ruta principal de CI/CD para evitar ejecuciones duplicadas.

## Promoción

- El mismo artefacto se promueve entre ambientes.
- Solo cambian parámetros explícitos por ambiente.
- QA verifica calidad y contrato antes de aprobar.
- PROD requiere aprobación y auditoría.
- Un despliegue fallido permite volver a una versión conocida.

## Parámetros

Definir por ambiente:

- Proyecto y dataset.
- Región.
- Ventana de reproceso.
- Umbral de calidad.
- Rutas de archivos.
- Límites de reintento.

La configuración no sensible se guarda en archivos versionados o parámetros controlados.

## Secretos

- Guardar credenciales y tokens en Secret Manager.
- Preferir Workload Identity Federation.
- Evitar llaves de cuenta de servicio permanentes.
- Asegurar que la identidad solo tenga permisos necesarios.
- No guardar secretos en Git, logs o variables visibles.
- Rotar secretos y registrar auditoría.

## Criterios de aceptación

- DEV, QA y PROD no comparten secretos ni datos sensibles innecesariamente.
- Los cambios pasan por revisión y pruebas.
- Existe aprobación para producción.
- El despliegue se puede auditar y revertir.
- La configuración y los secretos están separados.

## Sustentación corta

> Separaría proyectos y identidades entre DEV, QA y PROD. Versionaría código, SQL e infraestructura en Git. CI construiría y probaría; CD promovería el mismo artefacto con aprobación. Los secretos quedarían en Secret Manager y las identidades usarían permisos mínimos.
