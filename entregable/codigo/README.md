# Ejecución demostrativa del pipeline

Esta carpeta contiene una implementación local mínima del tratamiento descrito para facturación. No reemplaza Dataflow, Cloud Storage o BigQuery, pero demuestra cómo deberían comportarse validación, estandarización, duplicados y carga idempotente.

## Ejecutar

```powershell
python entregable/codigo/pipeline_facturacion.py
```

La salida separa:

- Archivo recibido.
- Filas válidas.
- Filas rechazadas.
- Duplicados detectados.
- Resultado final idempotente.

## SQL incluido

`sql_clientes_facturacion.sql` contiene las dos consultas del ejercicio 3.

## Política monetaria explícita

La demostración utiliza coma como separador decimal. Para representar separadores de miles se utiliza texto sin puntos, por ejemplo `500000`. Los formatos mixtos o puntos ambiguos se rechazan para evitar corrupción.
