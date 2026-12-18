# Agentes de revisión

Este directorio contiene tres procesos independientes y un evaluador coordinador. Ningún agente aprueba el cambio por sí solo.

## Auditor Git

`auditor_git.py` revisa el estado de Git, archivos agregados, enlaces locales, secretos visibles, imágenes PNG y contenido privado. Utiliza el diff confirmado o el diff pendiente si se ejecuta antes del commit.

## Auditor del PDF

`auditor_pdf.py` conserva el PDF fuera del repositorio y lo utiliza como referencia oficial. Comprueba objetivos generales y bloques de los seis ejercicios contra el texto original.

## Evaluador

`evaluador.py` recibe ambos resultados, asigna una decisión global y exige una corrección cuando existe un hallazgo crítico o una actividad no cubierta.

## Ciclo completo

```powershell
python agentes/ciclo_auditoria.py --pdf "C:\Users\Eider\Downloads\Pruebatécnica ID.pdf"
```

El ciclo genera reportes JSON en `reportes-auditoria/`, que no se publican en Git.
