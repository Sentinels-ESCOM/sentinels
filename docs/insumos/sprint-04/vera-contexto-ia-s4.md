# Procesamiento del contexto con IA en Render (SP4-A20.3)

Fecha: 18 de octubre de 2026, alrededor de las 20:11 hora de México (02:11 GMT del 19 de octubre).

Proyecto de prueba: 07803848-3cf4-4930-95a4-b9d88b60e7fc
URL: https://sentinels-gaa7.onrender.com/proyectos/07803848-3cf4-4930-95a4-b9d88b60e7fc/contexto/procesar

## Resultado

Código: 200.
Elementos devueltos: 1 (E1, regla_negocio).
Advertencias: 1 ("Resultado de proveedor simulado.").

El elemento E1 conserva la frase de origen de forma literal: "Cada socio puede tener como máximo tres préstamos activos."

## Secuencia de respuestas

1. 401 "Inicia sesión para continuar.": la autorización inicial no llegó a la API.
2. 403 "Para usar la IA primero acepta el envío al proveedor.": la API ya reconocía la sesión, pero faltaba la aceptación del proveedor (RN-09).
3. 201 en POST /proyectos/{id}/aceptacion-ia: aceptación registrada (proveedor simulado, vigente).
4. 200 en POST /proyectos/{id}/contexto/procesar: procesamiento correcto tras la aceptación.

## Evidencia

Captura: vera-a20-3-procesar-contexto.png (sección Server response con código 200 y JSON), guardada en docs/insumos/sprint-04/.