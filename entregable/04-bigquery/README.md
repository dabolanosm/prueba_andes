# Ejercicio 4 — Optimización en BigQuery

## Situación

Existe una tabla con 500 millones de registros.

Los usuarios reportan:

- Consultas lentas.
- Costos elevados.

## Actividades

- Explicar qué se revisaría inicialmente.
- Explicar cómo optimizar la tabla.
- Indicar estrategias para reducir costos.
- Decidir cuándo usar particionamiento, clustering, vistas materializadas y vistas.

## Qué revisaría inicialmente

1. Consultas más frecuentes y caras.
2. Bytes procesados por consulta.
3. Duración y slot-ms.
4. Concurrencia y patrones de uso.
5. Plan de ejecución.
6. Columnas seleccionadas.
7. Filtros y particiones usadas.
8. Cardinalidad de filtros y agrupar.
9. Tipo de joins y posible skew.
10. Costos por usuario, equipo o producto.

No partiría de los 500 millones como prueba suficiente de que una técnica sirve. Primero mediría consultas reales y establecería una línea base.

## Cómo optimizaría la tabla

| Acción | Cuándo |
|---|---|
| Seleccionar columnas necesarias | Siempre que existan `SELECT *` o columnas no usadas. |
| Filtrar antes de unir | Cuando el filtro disminuye mucho los datos leídos. |
| Particionar | Cuando consultas frecuentes filtran una fecha/tiempo. |
| Clusterizar | Cuando hay filtros o agrupaciones frecuentes sobre otras columnas con cardinalidad útil. |
| Crear tabla agregada | Cuando se repite la misma agregación pesada y su frecuencia/frescura la permiten. |
| Crear vista materializada | Cuando una agregación compatible se reutiliza y conviene precomputarla. |
| Crear vista lógica | Cuando hace falta abstracción o control de acceso; no para cachear. |

## Cuándo usar particionamiento

Usarlo cuando existe una columna temporal usada en filtros frecuentes y las consultas pueden excluir gran parte de la tabla.

Controles:

- Confirmar tamaño y patrón real de las particiones.
- Evitar muchas particiones pequeñas sin beneficio.
- Añadir filtros de partición cuando corresponda.
- Aplicar expiración si existe regla de retención.

## Cuándo usar clustering

Usarlo cuando consultas filtran o agregan por columnas concretas dentro de particiones o tablas.

Ejemplo de decisión:

- Tabla particionada por fecha.
- Consultas frecuentes por `ClienteID` y `Servicio`.
- Clusterizar por esas columnas en ese orden si el análisis lo confirma.

El clustering mejora la colocación de datos según las columnas elegidas, pero no reemplaza un buen filtro ni garantiza reducción sin medir.

## Cuándo usar tablas materializadas

Usarlas para cálculos agregados que se ejecutan con frecuencia, la fuente cambia de forma compatible y la frescura se puede administrar.

Antes de adoptarlas se revisan:

- Limitaciones del motor.
- Actualización/frescura.
- Costo de almacenamiento y mantenimiento.
- Beneficio medido frente a consultas originales.

## Cuándo usar vistas

Usar vistas lógicas para:

- Centralizar una consulta reutilizable.
- Esconder complejidad.
- Exponer solo columnas necesarias.
- Controlar acceso con la vista autorizada.

Una vista no almacena resultados por sí sola. IAM y controles a nivel de fila/columna pueden limitar qué ve un usuario.

## Estrategias para reducir costos

- Evitar `SELECT *`.
- Revisar estimación de bytes con dry run.
- Aplicar límites de bytes en proyectos o usuarios.
- Crear presupuestos y alertas.
- Filtrar antes y reducir duplicaciones.
- Usar agregaciones reutilizables.
- Aplicar retención y expiración.
- Supervisar usuarios y cargas frecuentes.
- Comparar costo, bytes y duración antes/después.

## Criterios de aceptación

- Cada optimización responde a una consulta observada.
- Se demuestra el beneficio con las mismas consultas y rangos.
- Se explica por qué una opción no aplica.
- No se afirma ahorro sin medición.

## Sustentación corta

> Revisaría primero qué consulta hace el usuario y cuánto dato lee. Después usaría particiones para filtros temporales, clustering para filtros o agrupaciones frecuentes y materialización solo para cálculos repetidos. Mediría bytes procesados, duración y costo antes y después. El nombre o tamaño de la tabla no basta para elegir una solución.
