# Ejercicio 4 — Optimización en BigQuery

**Puntaje:** 15 puntos

## Situación

Existe una tabla de 500 millones de registros. Los usuarios reportan consultas lentas y costos elevados.

## Actividades

1. Explicar qué se revisaría inicialmente.
2. Explicar cómo se optimizaría la tabla.
3. Indicar estrategias para reducir costos.
4. Definir cuándo utilizar particionamiento, clustering, tablas materializadas y vistas.

**Anexo gráfico:** [Método de optimización](../anexos/04-estrategia-bigquery.png)

## Qué se hizo

Se estableció un método que comienza midiendo consultas reales y termina comparando bytes, duración y costo. Esto evita aplicar partición o clustering únicamente por el número de registros.

## Qué se revisaría inicialmente

1. Consultas más frecuentes y más costosas.
2. Bytes procesados por consulta.
3. Duración y slot-ms.
4. Plan de ejecución.
5. Concurrencia y usuarios que ejecutan la carga.
6. Uso de `SELECT *`.
7. Columnas filtradas, seleccionadas y agrupadas.
8. Orden de joins y posible skew.
9. Uso real de las particiones.
10. Cardinalidad de las columnas candidatas a clustering.

La línea base se obtiene con consultas representativas y rangos temporales iguales antes y después de cada cambio.

## Cómo se optimizaría la tabla

| Acción | Aplicación |
|---|---|
| Seleccionar solo columnas necesarias | Elimina lecturas causadas por `SELECT *` o columnas no utilizadas. |
| Aplicar filtros tempranos | Reduce datos antes de joins y agregaciones. |
| Usar particionamiento | Se activa cuando consultas reales filtran una columna temporal. |
| Usar clustering | Se activa cuando los filtros o agrupaciones usan columnas con cardinalidad útil. |
| Crear agregados | Se usa si una misma agregación pesada se consulta con frecuencia. |
| Crear vista materializada | Precalcula resultados compatibles con una frecuencia y frescura acordadas. |
| Crear vista lógica | Centraliza lógica, columnas y acceso sin cachear datos. |

## Cuándo usar particionamiento

Se usa cuando existe una columna temporal utilizada repetidamente en filtros y las consultas excluyen periodos amplios.

Se aplican filtros sobre la partición, se valida el tamaño real de las particiones y se configura retención si existe una política de eliminación. No conviene crear demasiadas particiones pequeñas sin beneficio medible.

## Cuándo usar clustering

Se usa dentro de tablas o particiones cuando filtros y agrupaciones se repiten sobre columnas adicionales.

Por ejemplo, una tabla particionada por fecha podría usar clustering por `ClienteID, ServicioID` si esas columnas aparecen frecuentemente en las consultas. Las columnas deben elegirse por patrón real y no por hipótesis.

## Cuándo usar tablas materializadas

Se usan para agregaciones repetidas donde el costo de recalcular es alto y el periodo de frescura puede administrarse.

Antes de implementarlas se revisan actualización automática, compatibilidad del SQL, almacenamiento, mantenimiento y beneficio frente a la consulta original.

## Cuándo usar vistas

Se usan vistas lógicas para abstraer consultas, reutilizar lógica y controlar exposición de columnas. Una vista no almacena resultados ni reemplaza el cache o precomputación.

Las vistas pueden combinarse con políticas de acceso a filas o columnas. Se utilizarían para evitar repetir SQL complejo, no para afirmar que una consulta es más rápida sin evidencia.

## Estrategias para reducir costos

- Evitar `SELECT *`.
- Revisar bytes estimados con la ejecución seca.
- Crear presupuestos y alertas por proyecto o usuario.
- Aplicar límites de bytes cuando la organización lo permita.
- Filtrar por partición antes de unir.
- Usar agregados reutilizables.
- Eliminar datos según una política de retención.
- Identificar consultas ejecutadas repetidamente por dashboards.
- Comparar bytes, duración y costo antes y después de cada modificación.

