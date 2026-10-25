# SP5-A28: Análisis de Riesgos y Estudio de Factibilidad (Actualización Sprint 5)

## 1. Análisis de Riesgos (A28.1)
*Los riesgos están ordenados de mayor a menor probabilidad, fundamentados en hechos de Sentinels.*

| Id | Riesgo | Hecho del proyecto (Cita) | Prob. | Impacto | Justificación del impacto | Estado al 24-oct |
|---|---|---|---|---|---|---|
| **RG-08** | La rama `develop` no está protegida en GitHub | Repositorio GitHub de Sentinels actual (configuración actual) | 100% | Crítico | Un push por error sobreescribe la rama principal y retrasa integraciones. | Sigue |
| **RG-12** | Despliegue dependiente de una sola persona | SP4-A38 y ADR-0006 (solo Luis tiene accesos de despliegue) | 100% | Marginal | Retrasa visualizar cambios en producción, pero el código está a salvo en GitHub. | Sigue |
| **RG-14** | Secretos reales subidos en el corpus de prueba | SP5-A04 (El corpus de seguridad v2 exige inventar secretos falsos) | 100% | Catastrófico | Subir llaves reales al repo público expondría cuentas de los desarrolladores. | **Nuevo** |
| **RG-15** | El modelo real agota la cuota gratuita del proveedor | SP5-A14 (Integración del modelo real a Vercel) y SP5-A09 | 80% | Marginal | Se pausarían los análisis con IA hasta el reinicio de cuota diario. | **Nuevo** |
| **RG-06** | Integrantes no entregan a tiempo | 3 de 6 piezas del jueves llegaron tarde en el Sprint 4 (50%) | 50% | Crítico | Retrasa en cadena las piezas dependientes (ej. contrato de la API). | Sigue |
| **RG-16** | Análisis cancelados antes de terminar (audio cortado) | Reporte en clase del 21-oct (Hannia, Francisco, Diego) | 50% | Crítico | El análisis falla a la mitad, interrumpiendo el flujo principal del RF-13. | **Nuevo** |
| **RG-11** | Piezas no cumplen el contrato compartido | Incumplimiento del JSON unificado (SP4-A03 vs API) | 40% | Crítico | El front y el back no pueden comunicarse y la demo falla. | Sigue |
| **RG-02** | Lo desplegado no corresponde a lo integrado | El 17-oct la web desplegada no tenía la pantalla `/proyectos` (dio 404) | 30% | Crítico | La profesora no puede evaluar funciones que sí están en el código. | Sigue |
| **RG-10** | Una pieza tardía bloquea a otras | El motor (Sergio) llegó el sábado a las 21:37 en el Sprint 4 | 30% | Crítico | Evita que Plataforma o Análisis prueben la integración del flujo completo. | Sigue |
| **RG-05** | Instrucciones escondidas desvían al modelo | SP5-A07 (Archivos con instrucciones incrustadas del corpus) | 30% | Crítico | La IA generaría resultados erróneos o maliciosos para el usuario. | Sigue |
| **RG-07** | El documento/demo afirman algo que no corre | Detectado en la auditoría del Sprint 4 (17-oct) | 20% | Marginal | Disminuye la calificación, pero no interrumpe el uso del sistema. | Sigue |
| **RG-13** | El token de GitHub de los usuarios se expone | SP5-A10 (Se conecta la cuenta personal a GitHub) | 10% | Catastrófico | Daría a terceros acceso no autorizado a los repositorios privados del usuario. | **Nuevo** |
| **RG-01** | Una integración a `develop` rompe el servicio | Regla de LEEME v1.2: solo PR con CI en verde | 10% | Crítico | Tira el sistema para todos hasta que se revierta el commit. | Sigue |
| **RG-04** | El código analizado escapa del entorno aislado | SP5-A15 (La validación se hace con ast.parse sin ejecutar) | 5% | Catastrófico | Vulneraría el servidor back-end exponiendo la base de datos completa. | Sigue |
| **RG-03** | Proveedor gratuito cambia límites o usa datos | Términos de uso de Gemini Free, Vercel Hobby, Render | 5% | Catastrófico | Nos dejaría sin infraestructura o violaría la privacidad de Sentinels. | Sigue |
| **RG-09** | Límite de correos del proveedor impide registros | Cierre en SP4-A14 (Uso de servidor propio) | 0% | Despreciable | Ya no dependemos de un tercero restrictivo. | **Cerrado** |


## 2. Prevención, Contingencia y Minimización (A28.2)

* **RG-08 (Rama sin proteger):**
  * *Prevención:* Nadie empuja directo a develop; solo Luis o Jorge integran. (Se cumplió en S4 según commits).
  * *Contingencia:* Luis hace un revert en Git para volver al commit estable.
  * *Minimización:* Tener repositorios clonados localmente actualizados (Todo el equipo).
* **RG-12 (Despliegue de una sola persona):**
  * *Prevención:* Luis documenta el proceso de despliegue en Vercel/Render. (No se ha cumplido formalmente).
  * *Contingencia:* Si Luis no está, Jorge toma el acceso de Supabase/GitHub usando las variables compartidas.
  * *Minimización:* Despliegues automatizados (CI) desde la rama main.
* **RG-14 (Secretos en corpus):**
  * *Prevención:* Mariana (SP5-A04) inventa secretos falsos para el corpus.
  * *Contingencia:* Luis elimina el archivo del historial de GitHub inmediatamente.
  * *Minimización:* Rotar/invalidar la llave expuesta directamente con el proveedor afectado (AWS, GitHub).
* **RG-15 (Modelo real agota cuota):**
  * *Prevención:* Luis implementa límite diario por usuario (SP5-A09).
  * *Contingencia:* Mau cambia la variable de entorno para usar el proveedor simulado temporalmente (SP5-A14).
  * *Minimización:* Mostrar mensaje de "cuota agotada" en el Front-end (Jorge, SP5-A37).
* **RG-06 (Integrante no entrega):**
  * *Prevención:* Fechas tempranas (jueves 20:00) para piezas críticas. (Se cumplió en S4 parcialmente, hubo demoras).
  * *Contingencia:* El líder reasigna la tarea de urgencia a un voluntario (ej. Mau).
  * *Minimización:* Usar mockups o respuestas estáticas en API para no detener a Front-end.
* **RG-16 (Audio cortado / Análisis cancelados):**
  * *Prevención:* Validar la integridad del buffer de carga en el frontend (Jorge/Diego).
  * *Contingencia:* Permitir reanudar la solicitud cancelada si falla.
  * *Minimización:* Mostrar error descriptivo en la interfaz para que el usuario intente de nuevo.
* **RG-11 (No cumplen contrato):**
  * *Prevención:* Jessica lanza el contrato v0.4 (SP5-A36) el viernes para basar todo en él. (En S4 se previno redactando esquemas en JSON, pero falló la implementación).
  * *Contingencia:* Modificar los mapeos en el front (Juan José/Jorge) para adaptarse a la API.
  * *Minimización:* Correr pruebas locales integradas antes del PR.
* **RG-02 (Despliegue no coincide):**
  * *Prevención:* Revisar la URL de producción (Vercel) inmediatamente después de cada integración. (En S4 no se revisó a tiempo el 404).
  * *Contingencia:* Jorge o Luis detectan la falla de compilación en Vercel y suben un fix rápido.
  * *Minimización:* Mostrar página de "Mantenimiento" en lugar de 404 roto.
* **RG-10 (Pieza bloquea a otras):**
  * *Prevención:* Monitoreo en el grupo de WhatsApp por parte del líder 24 hrs antes. (En S4 se hizo, pero no evitó el retraso).
  * *Contingencia:* Se trabaja con el contrato simulado de Jessica (SP5-A36).
  * *Minimización:* Aplazar pruebas de aceptación (Francisco, SP5-A29) hasta el lunes.
* **RG-05 (Instrucciones incrustadas):**
  * *Prevención:* Luis (SP5-A07) delimita fuertemente los prompts enviados al modelo. (Prevención activa este sprint).
  * *Contingencia:* Desactivar temporalmente la ruta de IA (Mau) devolviendo un 503 controlado.
  * *Minimización:* Usar `ast.parse` para asegurar que todo sea string y no código vivo.
* **RG-07 (Documento/demo afirman algo que no corre):**
  * *Prevención:* Francisco (SP5-A29) ejecuta pruebas de aceptación sobre lo desplegado, no local. (En S4 no alcanzó el tiempo).
  * *Contingencia:* María Fernanda documenta la funcionalidad como "En proceso" o "No demostrable".
  * *Minimización:* Auditoría estricta de Luis el domingo (SP5-A24).
* **RG-13 (Token de GitHub expuesto):**
  * *Prevención:* El token nunca se guarda en texto claro en la base de datos (Juan José, SP5-A10).
  * *Contingencia:* Revocar el OAuth App desde la cuenta de administración de GitHub.
  * *Minimización:* Exigir que los repositorios sean leídos estrictamente en memoria temporal.
* **RG-01 (Integración rompe servicio):**
  * *Prevención:* Exigir testeo local (CI en verde) para aceptar PRs (Regla 3 LEEME). (Se cumplió exitosamente en S4).
  * *Contingencia:* Luis Fernando revierte el PR en `develop`.
  * *Minimización:* Arquitectura desacoplada, si cae IA, el análisis estático sigue vivo.
* **RG-04 (Escape del entorno aislado):**
  * *Prevención:* Jamás usar `exec` o `eval` sobre código del usuario en backend. Solo usar `ast.parse` (Sergio, SP5-A01). (Se cumplió en S4).
  * *Contingencia:* Apagar el servicio de análisis de backend (Render).
  * *Minimización:* Mantener el backend corriendo en contenedores aislados sin permisos root.
* **RG-03 (Proveedor cambia límites):**
  * *Prevención:* Depender de abstracciones (ADR-0005) para poder cambiar de proveedor fácilmente (Luis). (Se cumplió).
  * *Contingencia:* Migrar la base a Firebase o backend a Railway si Vercel/Render fallan.
  * *Minimización:* Respaldos locales semanales de la base de datos de Supabase.


## 3. Estudio de Factibilidad (A28.3)

* **Factibilidad Técnica:** Factible. Sentinels utiliza tecnologías estandarizadas. El análisis en Python se basa en la librería `ast`, la cual es madura y segura para leer sintaxis sin ejecutar (`ast.parse`) [Fuente consultada: Documentación oficial de Python 3 `ast` - Abstract Syntax Trees, 24-oct-2026]. La arquitectura desacoplada permite aislar el frontend (Next.js) del modelo de IA (Gemini).
* **Factibilidad Económica:** Factible. El proyecto requiere una inversión actual de $0 USD gracias al uso de capas gratuitas en todos los servicios de infraestructura: Render Free, Supabase Free Tier, Vercel Hobby y Google Gemini API Free Tier [Fuente consultada: Render Pricing / Supabase Pricing / Vercel Pricing, 24-oct-2026].
* **Factibilidad Operativa:** Factible. El producto no exige instalación local por parte del cliente, siendo accesible desde cualquier navegador moderno. La inclusión de "GitHub con tu cuenta" (SP5-A10) y manejo de repositorios privados mejora la utilidad del flujo de trabajo habitual del desarrollador [Fuente consultada: GitHub Docs - Authorizing OAuth Apps, 24-oct-2026].