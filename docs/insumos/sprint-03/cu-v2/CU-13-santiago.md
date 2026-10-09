# CU-13: Explicar un hallazgo

**Autor del caso de uso:** Mauricio Santiago de Luis
**Objetivo del caso de uso:** Permitir que el usuario solicite a la IA una explicación detallada de un hallazgo (defecto) detectado por el motor estático para entender su causa y cómo solucionarlo.

## Campos de la Ficha
| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El usuario ha iniciado sesión, ha lanzado un análisis sobre su código y el motor ha detectado al menos un hallazgo. |
| **Flujos alternos** | **[A1] Reintentar consulta:** Si la explicación falla, el usuario puede intentar generar la explicación nuevamente con el mismo contexto.<br>**[A2] Cancelar solicitud:** El usuario cierra el detalle del hallazgo antes de que termine de generarse la explicación, abortando la visualización en la interfaz. |
| **Excepciones** | **[E1] Falla de conexión al proveedor LLM:** El sistema no logra contactar al proveedor de IA. Se muestra el mensaje: *"Error al conectar con el proveedor de IA. Inténtalo más tarde."*<br>**[E2] Cuota agotada:** El usuario ha superado su límite diario de consultas. Se muestra el mensaje: *"Has agotado tu cuota de consultas de IA por hoy. Vuelve mañana."*<br>**[E3] Sin aceptación de términos:** El usuario no ha aceptado el uso de IA. Se muestra el mensaje: *"Debes aceptar los términos de IA para usar esta función."* |
| **Postcondición** | El sistema muestra al usuario la explicación detallada del defecto junto con el contexto del código afectado. |
| **RF/RN que cubre** | RF-32 (Explicación con IA), RN-04 (Cuota), RN-09 (Aceptación), RNF-12 (Tolerancia a fallos de red). |
| **Pantalla o mockup** | Pantalla 3: Tablero de hallazgos y detalle del hallazgo. |

### Flujo Principal
1. El Desarrollador selecciona un hallazgo de la lista de defectos detectados en su código.
2. El Sistema despliega el panel lateral con los detalles técnicos del hallazgo y muestra el botón "Explicar con IA".
3. El Desarrollador hace clic en el botón "Explicar con IA".
4. El Sistema verifica internamente que el usuario tenga saldo en su cuota de uso (RN-04) y que haya aceptado los términos de privacidad (RN-09).
5. El Sistema envía el contexto de la línea de código y la regla infringida al proveedor LLM de forma segura.
6. El Sistema recibe la respuesta y muestra la explicación de la IA en formato legible dentro del panel de detalle.

### Qué implementa el Sprint 3
nada este sprint. La capa de proveedor de IA (creada en el Sprint 2) ya existe y se cuenta con el registro/candado de consultas, pero la explicación de hallazgos reales detectados por el motor estático se programará hasta el Sprint 4.

### Cambios respecto a la v1
La v1 se conserva. La lógica central del caso de uso se mantiene intacta, pero se han formalizado y precisado las excepciones de conectividad y cuotas que fueron definidas recientemente en los ADRs.
