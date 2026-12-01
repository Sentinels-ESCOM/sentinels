# Riesgos y factibilidad del Sprint 5 (A28)

## A28.1 y A28.2 · Matriz de Riesgos

| ID | Riesgo | Estado | Probabilidad | Dato del % | Prevención | Contingencia | Minimización |
|---|---|---|---|---|---|---|---|
| **RG-16** | Sobrecarga de peticiones y Timeouts | Nuevo | Alta | 5 análisis = 140s c/u, cold start = 81s, 200 archivos = 504 en Render (SP5-A12). | Límite de tamaño en los repositorios analizados. | Ninguna aplicable en el entorno gratuito. | Explicación en pantalla de los límites de Render. |
| **RG-06** | Piezas entregadas fuera de tiempo | Ocurrió (sigue) | 50% | 3 de 6 piezas se entregaron tarde en el Sprint 4. | Revisiones tempranas de código y de subactividades. | Reasignación de tickets estancados. | Ajuste del alcance del sprint. |
| **RG-08** | Integraciones a develop sin revisión de líderes | Ocurrió (sigue) | Media | 1 PR integrado en el Sprint 5 sin pasar por Luis o Jorge. API arroja error 403 "Upgrade to Pro" limitando controles. | Restricción manual por regla de honor del equipo. | Reversión de merge directos. | Auditorías de commits tras las entregas. |
| **RG-11** | Dependencias bloqueadas por API incompleta | Ocurrió (cerrado) | Media | El contrato v0.4 omitió 3 rutas de GitHub hasta el PR #227 el 24-oct, 19:56. | Acordar contratos de datos (OpenAPI) provisionales antes de escribir código. | Integrar usando el contrato provisional. | Creación rápida de mocks. |
| **RG-10** | Retraso crítico en motor de análisis | Ocurrió (cerrado) | Media | El motor llegó en el Sprint 4 hasta el sábado a las 21:37. | Pair programming en el núcleo de seguridad. | Reducir el número de reglas cubiertas. | Las pruebas de UI se hacen con datos falsos. |
| **RG-02** | Pantallas sin funcionalidad básica | Ocurrió (cerrado) | Media | El 17-oct la interfaz no tenía disponible la ruta `/proyectos`. | Desarrollo UI-First para asegurar navegación. | Entrega de versiones en fallback estático. | - |
| **RG-12** | Falla del despliegue en producción (ADR-0002) | Sigue | Baja | El despliegue de la API se hizo a mano en Render a las 20:00 hoy. | Mantener configuración exacta en la rama de despliegue. | Luis agrega a Jorge como miembro de Render, Vercel y Supabase. | Los logs de Render muestran el error en tiempo real. |
| **RG-15** | Modelo de IA real no responde en producción | Nuevo | Baja | La explicación desplegada usa el modelo real en la API de Render (SP5-A14). | Pruebas de integración locales con archivo `.env` antes del push. | Luis cambia la variable de entorno en el panel de Render. | El sistema avisa que la IA no está disponible sin crashear. |
| **RG-04** | Código analizado tira el proceso de la API | Sigue | Baja | Límites de pila; la app usa RLS y SANDBOX_ENABLED=false. | Validar longitud máxima de caracteres antes de pasar a `ast.parse`. | Reinicio automático del servicio por parte del host (Render). | La base de datos no queda expuesta; no hay escape a nivel sistema. |
| **RG-05** | Instrucciones IA maliciosas escondidas (Prompt Injection) | Sigue | Baja | 1 corpus de seguridad etiquetado usado para pruebas (A04). | El código viaja delimitado como dato (RNF-16) y los secretos se enmascaran (PR #226). | Filtrar la salida antes de enviarla a la UI. | Ninguna sugerencia de la IA se aplica sola (RN-03). |
| **RG-13** | Vulneración de cuentas externas | Nuevo | Baja | Se usa GitHub App de solo lectura, guardando solo el ID de instalación (ADR-0010). | No se almacena ningún token de autorización directa de usuario. | Revocar el ID de instalación o eliminar la App de la organización. | El acceso concedido es exclusivamente de lectura. |
| **RG-14** | Extracción del código fuente privado | Sigue | Baja | El repositorio en GitHub es privado; el corpus de prueba tiene secretos inventados. | Mantener la privacidad de la rama `develop` y repositorios. | Cambio de tokens o IDs expuestos por accidente. | No existen datos reales o sensibles para vulnerar. |

## A28.3 · Estudio de Factibilidad

**Factibilidad Operativa y de Entorno**
* **Infraestructura Cloud:** Basada en servicios gratuitos documentados: Vercel para frontend (https://vercel.com/docs), Supabase para base de datos (https://supabase.com/docs) y Render para API.
* **Disponibilidad:** El panel de control de Render advierte que la instancia gratuita entra en modo de hibernación tras inactividad. Esto provoca que el sistema tarde 50 segundos o más en responder tras un arranque en frío, lo que limita la factibilidad de tiempos de respuesta instantáneos.

**Factibilidad Técnica**
* **Límites de Seguridad (Python):** La documentación oficial de `ast.parse` advierte que cadenas de texto de gran complejidad pueden tirar el intérprete al exceder los límites de la pila de llamadas (docs.python.org/3/library/ast.html, consultado el 24 de octubre de 2026).
* **Interacción Externa (GitHub):** El acceso a repositorios cumple el ADR-0010 utilizando el modelo "GitHub Apps" (documentación de GitHub), lo que asegura que no se recabarán los tokens privados ni contraseñas del usuario.
* **Modelo IA:** La capacidad de procesamiento conversacional es factible gracias a las cuotas documentadas en la capa gratuita del proveedor de IA Gemini 3.5 Flash-Lite (según ADR-0005).