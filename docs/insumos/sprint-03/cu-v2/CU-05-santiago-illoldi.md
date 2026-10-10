# Plantilla de Fichas de Casos de Uso v2

**Autor del caso de uso:** Santiago Illoldi Francisco Javier
**Objetivo del caso de uso:** Iniciar el proceso de análisis de código de un proyecto mediante herramientas estáticas y de IA, garantizando que el usuario tenga cuota disponible y mostrando el avance en tiempo real hasta presentar el reporte final de hallazgos.

## Campos de la Ficha
| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Motor de análisis. |
| **Precondiciones** | El Desarrollador ha cargado código en un proyecto y no ha excedido su cuota diaria. |
| **Flujos alternos** | No se identifican flujos alternos adicionales para el éxito en este escenario. |
| **Excepciones** | **[E1] Cuota excedida:** El sistema verifica que el límite fue superado y no inicia el análisis. Se detiene el proceso y muestra el mensaje: *"Has excedido tu cuota diaria para análisis. Por favor, intenta de nuevo mañana o actualiza tu plan."* |
| **Postcondición** | Se genera un reporte con los hallazgos y recomendaciones del análisis. |
| **RF/RN que cubre** | RF-07 al RF-18. |
| **Pantalla o mockup** | Pantalla de detalles del proyecto y Vista de progreso de análisis. |

### Flujo Principal
1. El Desarrollador selecciona la opción para iniciar el análisis desde la **Pantalla de detalles del proyecto**.
2. El sistema verifica internamente la cuota del usuario.
3. El sistema envía el código (y el contexto, si existe) al Motor de análisis.
4. El Motor de análisis procesa el código (ejecuta herramientas estáticas, interactúa con IA).
5. El sistema actualiza la **Vista de progreso de análisis** para mostrar el avance al Desarrollador.
6. Al finalizar, el sistema genera y muestra el reporte con los hallazgos y recomendaciones.