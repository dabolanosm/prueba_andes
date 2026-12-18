# Ejercicio 6 — Caso Analítico

**Puntaje:** 10 puntos

## Situación

La Gerencia solicita el siguiente indicador:

> "Número de exámenes ocupacionales realizados por cliente, sede y mes, incluyendo crecimiento respecto al periodo anterior."

## Actividades

1. Diseñar el modelo de datos requerido.
2. Identificar las tablas necesarias.
3. Definir reglas de negocio.
4. Explicar cómo automatizar la actualización diaria.
5. Indicar cómo garantizar la calidad del indicador.

**Anexo gráfico:** [Modelo del indicador ocupacional](../anexos/06-modelo-indicador.png)

## Qué se hizo

Se diseñó un hecho administrativo para exámenes realizados y tres dimensiones principales: fecha, cliente y sede. El modelo excluye diagnósticos y datos clínicos del indicador gerencial, separando el detalle sensible de las agregaciones.

## Modelo de datos requerido

![Modelo del indicador ocupacional](../anexos/06-modelo-indicador.png)

### Tabla de hechos

| Tabla | Grano | Campos mínimos |
|---|---|---|
| `FactExamenOcupacional` | Una fila por examen efectivamente realizado | `ExamenID`, fecha efectiva, ClienteID, SedeID, TipoExamenID, estado |

### Tablas de dimensiones

| Tabla | Uso |
|---|---|
| `DimFecha` | Mes, trimestre, año y fecha efectiva. |
| `DimCliente` | Cliente autorizado y atributos comerciales. |
| `DimSede` | Sede y atributos organizativos. |
| `DimTipoExamen` | Clasificación opcional del examen. |

El análisis gerencial no requiere nombres personales, diagnósticos ni resultados clínicos.

## Reglas de negocio

1. Contar únicamente exámenes con estado `REALIZADO`.
2. Excluir cancelados, anulados, no asistidos y registros repetidos.
3. Contar una sola vez cada `ExamenID`.
4. Si el sistema fuente no entrega `ExamenID`, acordar una clave estable antes de implementar.
5. Agrupar por la fecha efectiva de realización, no por la fecha de creación de la cita.
6. Utilizar una zona horaria única.
7. Utilizar el cliente y la sede vigentes para la fecha del examen.
8. Comparar el mes calendario actual con el mes inmediato anterior dentro de la misma combinación de cliente y sede.
9. Mostrar `NULL` o “no aplica” si el mes anterior no existe o tiene cero exámenes.

## Consulta de conteo mensual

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

Corrección de nombre del ejemplo: el nombre real del dataset debe validarse con la tabla implementada.

## Consulta de crecimiento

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
    actual.*,
    anterior.ExamenesRealizados AS ExamenesMesAnterior
  FROM mensual AS actual
  LEFT JOIN mensual AS anterior
    ON anterior.ClienteID = actual.ClienteID
   AND anterior.SedeID = actual.SedeID
   AND anterior.Mes = FORMAT_DATE(
      '%Y-%m',
      DATE_SUB(PARSE_DATE('%Y-%m', actual.Mes), INTERVAL 1 MONTH)
   )
)
SELECT
  ClienteID,
  SedeID,
  Mes,
  ExamenesRealizados,
  ExamenesMesAnterior,
  CASE
    WHEN ExamenesMesAnterior IS NULL OR ExamenesMesAnterior = 0
      THEN NULL
    ELSE
      100 * (ExamenesRealizados - ExamenesMesAnterior)
        / ExamenesMesAnterior
  END AS CrecimientoPorcentual
FROM comparado;
```

## Automatización diaria

1. Cloud Storage o API recibe el lote diario de exámenes.
2. Eventarc o Scheduler inicia el proceso.
3. Se valida estado, `ExamenID`, fecha, cliente y sede.
4. Se carga incrementalmente por una clave idempotente.
5. Se conserva una ventana de reproceso para cambios tardíos.
6. Los registros corregidos recalculan los meses afectados.
7. Se ejecutan controles de calidad.
8. Los agregados se actualizan y quedan disponibles para BI.

## Calidad del indicador

- Comprobar unicidad de `ExamenID`.
- Comprobar estados permitidos.
- Comprobar fechas válidas.
- Comprobar existencia de cliente y sede.
- Conciliar conteos diarios con el sistema fuente.
- Comprobar variaciones anormales contra periodos históricos.
- Verificar que el mes anterior corresponda a la misma dimensión.
- Impedir división por cero.
- Registrar origen y hora de actualización.
