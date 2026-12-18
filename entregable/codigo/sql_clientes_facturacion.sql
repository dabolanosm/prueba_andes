-- Facturación total por cliente
SELECT
  c.ClienteID,
  c.Nombre,
  COALESCE(SUM(f.Valor), 0) AS FacturacionTotal
FROM `proyecto.dataset.Clientes` AS c
LEFT JOIN `proyecto.dataset.Facturacion` AS f
  ON f.ClienteID = c.ClienteID
GROUP BY c.ClienteID, c.Nombre
ORDER BY FacturacionTotal DESC;

-- Cliente con mayor facturación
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
