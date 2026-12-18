# Ejercicio 6 — Caso Analítico

## Situación

La gerencia solicita:

> "Número de exámenes ocupacionales realizados por cliente, sede y mes, incluyendo crecimiento respecto al periodo anterior."

## Actividades

- Diseñar el modelo de datos requerido.
- Identificar las tablas necesarias.
- Definir reglas de negocio.
- Explicar cómo automatizar la actualización diaria.
- Indicar cómo garantizar la calidad del indicador.

## Modelo de datos

```mermaid
flowchart LR
    DF[DimFecha] --> FX[FactExamenOcupacional]
    DC[DimCliente] --> FX
    DS[DimSede] --> FX
    DT[DimTipoExamen - opcional] --> FX
```

### Hecho

| Tabla | Grano | Contenido |
|---|---|---|
| `FactExamenOcupacional` | Una fila por examen efectivamente realizado | `ExamenID`, clave de fecha, cliente, sede y tipo de examen, estado y metadatos mínimos. |

### Dimensiones

| Tabla | Uso |
|---|---|
| `DimFecha` | Mes, trimestre, año y fecha efectiva. |
| `DimCliente` | Identificador y atributos comerciales autorizados. |
| `DimSede` | Sede y atributos organizativos o geográficos. |
| `DimTipoExamen` | Clasificación opcional si el análisis necesita tipos. |

## Reglas de negocio

1. Contar solo exámenes realizados/completados.
2. Excluir cancelados, anulados, no asistidos y duplicados.
3. Contar un solo registro por `ExamenID`.
4. Si no existe `ExamenID`, acordar una clave estable con el sistema clínico.
5. Usar la fecha efectiva de realización, no la fecha de creación de la cita.
6. Definir una zona horaria única para agrupar por mes.
7. Asignar cliente y sede vigentes en la fecha del examen.
8. Comparar con el mes calendario anterior del mismo cliente y sede.

## Cálculo del indicador

Conteo mensual:

```sql
SELECT
  ClienteID,
  SedeID,
  FORMAT_DATE('%Y-%m', FechaEfectiva) AS Mes,
  COUNT(DISTINCT ExamenID) AS ExamenesRealizados
FROM `proyecto.dataset.FactExamenOcupacional`
WHERE Estado = 'REALIZADO'
GROUP BY ClienteID, SedeID, Mes;
```

Crecimiento respecto al periodo anterior:

```sql
WITH mensual AS (
  SELECT
    ClienteID,
    SedeID,
    FORMAT_DATE('%Y-%m', FechaEfectiva) AS Mes,
    COUNT(DISTINCT ExamenID) AS ExamenesRealizados
  FROM `proyecto.dataset.FactExamenOcupacional`
  WHERE Estado = 'REALIZADO'
  GROUP BY ClienteID, SedeID, Mes
),
comparado AS (
  SELECT
    *,
    LAG(ExamenesRealizados) OVER (
      PARTITION BY ClienteID, SedeID
      ORDER BY Mes
    ) AS ExamenesMesAnterior
  FROM mensual
)
SELECT
  ClienteID,
  SedeID,
  Mes,
  ExamenesRealizados,
  ExamenesMesAnterior,
  CASE
    WHEN ExamenesMesAnterior IS NULL OR ExamenesMesAnterior = 0 THEN NULL
    ELSE 100 * (ExamenesRealizados - ExamenesMesAnterior) / ExamenesMesAnterior
  END AS CrecimientoPorcentual
FROM comparado;
```

Si el mes anterior no existe o tiene cero exámenes, el porcentaje es `NULL` o “no aplica”. Se muestran ambos conteos para no ocultar el dato. No se divide por cero.

## Automatización diaria

1. Capturar cambios o lotes diarios de exámenes.
2. Validar estado, ID, fecha, cliente y sede.
3. Cargar de forma incremental e idempotente.
4. Reprocesar una ventana acordada para eventos tardíos y correcciones.
5. Recalcular los meses afectados.
6. Ejecutar pruebas de calidad.
7. Publicar los agregados a gerencia.

## Calidad del indicador

- Comprobación de ID único.
- Comprobación de estados permitidos.
- Comprobación de fechas.
- Comprobación de llaves de cliente y sede.
- Reconciliación con el sistema fuente.
- Conteos por lote.
- Cálculo explícito del mes anterior.
- Validación de datos faltantes.

## Privacidad

El indicador administrativo no necesita diagnósticos, notas clínicas ni identificadores personales. Mantener el detalle clínico separado y limitar a roles autorizados. El tablero gerencial debe mostrar conteos agregados.

## Criterios de aceptación

- El conteo incluye solo exámenes realizados.
- Una fila duplicada no cuenta dos veces.
- Mes y zona horaria están definidos.
- Crecimiento compara meses y dimensiones correctas.
- Mes anterior cero o ausente no produce división por cero.
- Correcciones tardías actualizan los meses afectados.

## Sustentación corta

> Definiría el hecho como un examen realizado, no como una cita. Contaría por `ExamenID`, separaría cliente y sede por dimensiones y usaría la fecha efectiva. Compararía con el mes anterior por cliente y sede. Si el mes anterior no existe o vale cero, mostraría `NULL` y los conteos, no un porcentaje falso.
