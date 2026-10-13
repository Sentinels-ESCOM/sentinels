# CU-13: Explicar un hallazgo

**Autor del caso de uso:** Mauricio Santiago de Luis  
**Objetivo del caso de uso:** Permitir que el usuario solicite a la IA una explicación detallada de un hallazgo (defecto) detectado por el motor estático para entender su causa y cómo solucionarlo.

## Campos de la Ficha
| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador (principal), Motor estático (apoyo), Proveedor LLM (apoyo). |
| **Precondiciones** | El usuario ha iniciado sesión, ha lanzado un análisis sobre su código y el motor ha detectado al menos un hallazgo. |
| **Flujos alternos** | **[A1] Reintentar consulta:** Si la explicación falla o se descarta, el usuario puede intentar generar la explicación nuevamente con el mismo contexto.<br>**[A2] Cancelar solicitud:** El usuario cierra el detalle del hallazgo antes de que termine de generarse la explicación; se aborta la visualización en la interfaz, sin cancelar la petición ya enviada al proveedor ni restituir la cuota consumida. |
| **Excepciones** | **[E1] Falla de conexión al proveedor LLM:** El sistema no logra contactar al proveedor de IA. Se muestra el mensaje: *"Error al conectar con el proveedor de IA. Inténtalo más tarde."* (el hallazgo estático permanece visible).<br>**[E2] Cuota agotada:** El usuario ha superado su límite diario de consultas. Se muestra el mensaje: *"Has agotado tu cuota de consultas de IA por hoy. Vuelve mañana."*<br>**[E3] Sin aceptación de términos:** El usuario no ha aceptado el uso de IA. Se muestra el mensaje: *"Debes aceptar los términos de IA para usar esta función."*<br>**[E4] Respuesta de IA inválida o fuera de esquema:** La respuesta del modelo no cumple con el esquema JSON o excede 120 palabras; se descarta y el sistema muestra: *"No se pudo generar una explicación válida para este hallazgo. Inténtalo de nuevo."* |
| **Postcondición** | El sistema muestra al usuario la explicación detallada del defecto junto con el contexto del código afectado dentro del detalle del hallazgo. |
| **RF/RN que cubre** | RF-21 (Explicación con IA), RF-24 (Origen y estado del análisis), RN-04 (Cuota diaria), RN-08 (Contexto de negocio opcional), RN-09 (Aceptación de IA), RNF-05 (Consumo y aislamiento), RNF-12 (Tolerancia a fallos de red). |
| **Pantalla o mockup** | Pantalla 3: Tablero de hallazgos y detalle del hallazgo. |

### Flujo Principal
1. El Desarrollador selecciona un hallazgo de la lista de defectos detectados dentro de la **Pantalla 3: Tablero de hallazgos**.
2. El Sistema despliega el panel lateral de **Detalle del hallazgo** con la información técnica del defecto y muestra el botón "Explicar con IA".
3. El Desarrollador hace clic en el botón "Explicar con IA" en la vista de **Detalle del hallazgo**. [A2]
4. El Sistema verifica internamente que el usuario cuente con cuota diaria disponible (RN-04) y que haya otorgado la aceptación de términos de IA vigente para el proyecto (RN-09). [E2] [E3]
5. El Sistema envía al Proveedor LLM la línea de código afectada, la regla infringida y el contexto de negocio relevante si existe (RN-08). [E1]
6. El Sistema valida que la respuesta del Proveedor LLM cumpla con el esquema requerido, la longitud máxima permitida y la correspondencia con el hallazgo. [E4]
7. El Sistema muestra la explicación de la IA en formato legible dentro del panel lateral de **Detalle del hallazgo** en la **Pantalla 3: Tablero de hallazgos**, manteniendo visible el hallazgo estático original. [A1]

---

**Nota de implementación: El caso de uso CU-13 se implementará técnicamente en el Sprint 4.**

