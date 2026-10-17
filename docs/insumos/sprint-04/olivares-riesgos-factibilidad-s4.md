# Análisis de Riesgos y Estudio de Factibilidad (SP4-A28)

## 1. Tabla de Riesgos actualizada al 17-oct (A28.1 y A28.2)

| Riesgo | Estado actual | Probabilidad | Impacto | Prevención | Minimización / Contingencia |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Falla o caída del proveedor LLM externo** | Sigue | Media | Alto | Crear una capa de abstracción para intercambiar proveedores fácilmente. | **Contingencia:** El sistema devuelve los hallazgos estáticos con un aviso amigable y sigue operativo (Tolerancia a fallas externas). |
| **Bloqueo del correo de cuentas por spam** | Nuevo | Alta | Crítico | Configurar un servidor SMTP propio o servicios confiables sin llegar a cuotas máximas de envíos por segundo. | **Contingencia:** Intervención manual del administrador para confirmar cuentas desde la base de datos si el correo falla. |
| **Conflictos de integración en GitHub (ramas)** | Nuevo | Alta | Medio | Establecer reglas estrictas de pull requests y revisiones cruzadas constantes. | **Minimización:** Realizar integraciones frecuentes (merge) a la rama de `develop` para que los conflictos sean pequeños y fáciles de resolver. |

*(Nota: Solo se incluyen riesgos ocurridos o en curso con datos de probabilidad, omitiendo riesgos del producto final que aún no ocurren).*

## 2. Factibilidad Actualizada (A28.3)

* **Factibilidad Técnica:** Completamente viable. El uso de herramientas gratuitas de análisis estático (ruff, bandit, semgrep) facilita la integración continua. El servicio de correo propio configurado para las cuentas ha demostrado funcionar correctamente para el registro y recuperación de contraseñas.
* **Factibilidad Económica:** Altamente factible y con **costo actual de $0**. Se están utilizando capas gratuitas de Vercel (Frontend), Render (Backend), Supabase (Base de datos y Auth) y el modelo Gemini 3.5 Flash-Lite (Capa gratuita). El correo propio implementado también tiene un costo de $0, evitando pagar por servicios de terceros como SendGrid en esta fase de desarrollo.
* **Factibilidad Operativa:** Viable. El equipo ha logrado adaptarse al flujo de trabajo asíncrono, manejando la creación de cuentas de forma exitosa y resolviendo los conflictos de integración mediante la comunicación en revisiones.