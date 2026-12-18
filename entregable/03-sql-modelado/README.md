# Ejercicio 3 — SQL y Modelado Analítico

## Situación

Tablas entregadas:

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

- Construir una consulta para obtener la facturación total por cliente.
- Construir una consulta para identificar el cliente con mayor facturación.
- Proponer un modelo dimensional para análisis comercial y financiero.
- Explicar qué tablas son hechos y cuáles dimensiones.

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

### Resultado esperado

| Cliente | Facturación total |
|---|---:|
| Empresa B | 800.000 |
| Empresa A | 750.000 |

Empresa A suma `500000 + 250000 = 750000`. Empresa B suma `800000`.

## Consulta 2 — Cliente con mayor facturación

La expresión `RANK()` conserva empates en el primer puesto.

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
SELECT ClienteID, Nombre, FacturacionTotal
FROM totales
QUALIFY RANK() OVER (ORDER BY FacturacionTotal DESC) = 1;
```

Resultado esperado: Empresa B, con `800.000`.

## Modelo dimensional propuesto

```mermaid
flowchart LR
    D1[DimCliente] --> F[FactFactura]
    D2[DimFecha] --> F
    D3[DimServicio] --> F
    D4[DimSede] --> F
```

| Tabla | Tipo | Grano y función |
|---|---|---|
| `FactFactura` | Hecho | Una fila por línea de factura. Si la fuente entrega una fila por factura completa, el grano será factura completa. Contiene importe, moneda, estado y claves de dimensiones. |
| `DimCliente` | Dimensión | Descripción del cliente y atributos comerciales autorizados. |
| `DimFecha` | Dimensión | Día, mes, trimestre y año. |
| `DimServicio` | Dimensión | Servicio, categoría y jerarquía. |
| `DimSede` | Dimensión | Sede y ubicación; solo si el origen la entrega. |

## Hechos y dimensiones

- **Hechos:** guardan medidas numéricas y claves para filtrar/agregar. `FactFactura` contiene el importe facturado.
- **Dimensiones:** describen el contexto del hecho. Cliente, fecha, servicio y sede permiten explicar qué, cuándo, dónde y a quién corresponde.
- **Dimensión degenerada:** `FacturaID` puede mantenerse en el hecho si no requiere una tabla propia.
- **SCD tipo 2:** usar solo si se necesita conservar el historial de cambios de cliente o sede.

El esquema entregado no tiene fecha, servicio ni sede. Son recomendaciones para una versión comercial y financiera completa, no datos inventados en el ejercicio.

## Criterios de revisión

- Los totales coinciden con las filas entregadas.
- El cliente mayor es Empresa B.
- El modelo declara un grano único.
- Medidas y atributos quedan en tablas distintas.
- Las dimensiones no contienen la medida principal.
