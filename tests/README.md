# Pruebas de la entrega

Las pruebas verifican estructura y consistencia. No hacen una aprobación automática por revisar que exista texto.

## Qué valida

- Los seis ejercicios tienen una carpeta propia.
- Cada README conserva situación, actividades y criterios de entrega.
- Los enlaces locales existentes pueden resolverse.
- Los totales de ejemplo coinciden con las facturas dadas.
- La comparación mensual no divide por cero y conserva conteos nulos o cero.
- El repositorio no incluye archivos locales de contexto, configuración MCP, checkpoints o script de apagado.
- No hay patrones visibles de token privado ni credenciales.
- Existe un ZIP descargable que contiene únicamente el índice y las seis soluciones.
- El ZIP no contiene PDF, scripts, contexto ni patrones de token.
- Cada anexo solicitado tiene una imagen PNG real y legible.

## Ejecutar

Desde la raíz:

```powershell
python -m unittest discover -s tests -v
```

Una prueba falla si falta una sección o si el contenido no cumple el resultado esperado. No se incluye un mecanismo para ignorar fallos.
