# Ejercicio 3 — SQL y Modelado Analítico

**Puntaje:** 20 puntos

## Situación

Se entregaron las tablas `Clientes` y `Facturación`.

**Clientes**

| ClienteID | Nombre |
|---:|---|
| 1 | Empresa A |
| 2 | Empresa B |

**Facturación**

| FacturaID | ClienteID | Valor |
|---:|---:|---:|
| 100 | 1 | 500000 |
| 101 | 1 | 250000 |
| 102 | 2 | 800000 |

## Actividades

1. Construir una consulta de facturación total por cliente.
2. Construir una consulta para identificar el cliente con mayor facturación.
3. Proponer un modelo dimensional comercial y financiero.
4. Explicar qué tablas serían hechos y cuáles serían dimensiones.

**Anexo gráfico:** [Modelo dimensional](../anexos/03-modelo-dimensional.png)

## Qué se hizo

Se realizaron las consultas sobre las tablas proporcionadas, se calcularon los totales y se amplió el modelo a un esquema dimensional compatible con análisis comercial y financiero. Las dimensiones adicionales no se presentaron como datos reales: se identificaron como elementos necesarios para una implementación posterior.

## Consulta 1 — Facturación total por cliente

```sql
SELECT
  c.ClienteID,
  c.Nombre,
  COALESCE(SUM(f.Valor), 0) AS FacturacionTotal
FROM `proyecto.dataset.Clientes` AS c
LEFT JOIN `proyecto.dataset.Facturacion` AS f
  ON f.ClienteID = c.ClienteID
GROUP BY c.ClienteID, c.Nombre
ORDER BY FacturacionTotal DESC;
```

### Resultado

| Cliente | Facturación total |
|---|---:|
| Empresa B | 800.000 |
| Empresa A | 750.000 |

La suma de Empresa A es `500.000 + 250.000 = 750.000`. La suma de Empresa B es `800.000`.

El `LEFT JOIN` conserva clientes sin facturas y `COALESCE` devuelve cero para su total.

## Consulta 2 — Cliente con mayor facturación

Se utilizó `RANK()` para conservar empates en el primer puesto.

```sql
WITH totales AS (
  SELECT
    c.ClienteID,
    c.Nombre,
    COALESCE(SUM(f.Valor), 0) AS FacturacionTotal
  FROM `proyecto.dataset.Clientes` AS c
  LEFT JOIN `proyecto.dataset.Facturacion` AS f
    ON f.ClienteID = c.ClienteID
  GROUP BY c.ClienteID, c.Nombre
)
SELECT
  ClienteID,
  Nombre,
  FacturacionTotal
FROM totales
QUALIFY RANK() OVER (ORDER BY FacturacionTotal DESC) = 1;
```

**Resultado:** Empresa B, con `800.000`.

## Modelo dimensional propuesto

```mermaid
flowchart LR
    DC[DimCliente] --> FF[FactFactura]
    DF[DimFecha] --> FF
    DS[DimServicio] --> FF
    DSE[DimSede] --> FF
```

## Tablas hechas y dimensiones

| Tabla | Tipo | Diseño y grano |
|---|---|---|
| `FactFactura` | Hecho | Una fila por línea de factura o por factura completa, según el grano acordado. Contiene Valor, moneda, estado y llaves. |
| `DimCliente` | Dimensión | Describe al cliente: ClienteID, nombre, segmento y atributos comerciales autorizados. |
| `DimFecha` | Dimensión | Permite analizar por día, mes, trimestre y año. |
| `DimServicio` | Dimensión | Describe el servicio, categoría y jerarquía comercial. |
| `DimSede` | Dimensión | Describe ubicación o sede si la fuente la contiene. |

Las tablas de hechos contienen las medidas y las claves de dimensiones. Las dimensiones contienen atributos descriptivos utilizados para filtrar y agrupar.

## ¿Qué representa cada elemento?

- **Medida:** `Valor` de facturación.
- **Dimensión degenerada:** `FacturaID` puede mantenerse en `FactFactura` si no requiere atributos propios.
- **SCD tipo 2:** se utilizaría si las dimensiones cliente o sede cambian y es necesario conservar el estado vigente en cada fecha.
- **Fecha, servicio y sede:** no están presentes en el ejercicio. Se incluyen en el modelo recomendado sin inventar valores reales.

