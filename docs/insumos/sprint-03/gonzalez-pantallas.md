# Entrega SP3-A16 · Pantallas web de proyectos y carga

- **Responsable:** González Hernández Diego
- **Subequipo:** Plataforma
- **Fecha:** 10 de octubre de 2026
- **Rama:** feat/plataforma/pantallas-carga
- **Estado de compilación:** Aprobado (`npm run build` con 0 errores)

---

### Cumplimiento de subactividades

| Id | Subactividad | Estado | Evidencia |
|---|---|:---:|---|
| **A16.1** | `/proyectos`: lista con nombre y fecha; «Nuevo proyecto» con formulario modal | ✓ | `web/src/app/proyectos/page.tsx` |
| **A16.2** | `/proyectos/[id]`: pestañas ZIP, GitHub y pegar con visualización de motivo en rechazo (422) | ✓ | `web/src/app/proyectos/[id]/page.tsx` |
| **A16.3** | Tabla de archivos con estado (analizable / no analizado) y guardado de contexto con `PUT .../contexto` | ✓ | `web/src/app/proyectos/[id]/page.tsx` |
| **A16.4** | Cumplimiento del ADR-0007 (modo claro, tokens Tailwind), build exitoso y capturas de evidencia | ✓ | `npm run build` exitoso y capturas adjuntas |

---

### Decisiones de implementación y diseño (ADR-0007)

1. **Tokens semánticos de Tailwind (modo claro):** Se configuraron los colores definidos en los mockups (`fondo`, `superficie`, `marca`, `acento`, `texto`, `borde`) mediante el bloque `@theme` en `globals.css`, descartando estilos oscuros (`dark:`).
2. **Cliente HTTP desacoplado (`web/src/lib/api.ts`):** Centraliza las llamadas al backend enviando el token de sesión y traduciendo los errores (`401`, `403`, `404`, `422`, `429`, `503`) a mensajes legibles en español según el contrato del Sprint 3.
3. **Manejo de estados sin conexión:** Ambas vistas implementan datos de respaldo alineados al contrato OpenAPI v0.2 para permitir pruebas visuales y demostraciones funcionales.
![Rechazo de zip](gonzalez-zip-rechazado.png)
