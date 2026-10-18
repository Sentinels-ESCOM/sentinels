# SP4-A12 · Evidencia de pantallas de proyectos y carga integradas

- **Responsable:** González Hernández Diego
- **Subequipo:** Plataforma
- **Actividades cubiertas:** SP4-A12.2, SP4-A12.3 y SP4-A12.4
- **Rama integrada en `develop`:** `feat/plataforma/pantallas-carga` (PR #109, merge commit `157244f`)
- **Fecha:** 17 de octubre de 2026

---

## 1. Pantalla de lista de proyectos (`/proyectos`) — SP4-A12.2

### Evidencia visual
![Lista de proyectos en /proyectos](./gonzalez-proyectos-lista.png)

### Cumplimiento técnico y de diseño
- **Consumo real de la API:** La vista consulta el endpoint `GET /proyectos` mediante el cliente centralizado `apiFetch` (`web/src/app/proyectos/page.tsx:32-49`), enviando automáticamente las credenciales de sesión gestionadas por cookies de Supabase.
- **Datos desplegados:** Cada tarjeta de proyecto presenta el nombre, la descripción registrada, la fecha de creación formateada en español (`es-MX`) y el acceso directo al detalle del proyecto, además de integrar el componente de eliminación en cascada (`boton-borrar-proyecto.tsx`).
- **Apego al Sistema de Diseño (ADR-0008):** Se utilizan exclusivamente tokens semánticos (`bg-fondo-base`, `bg-superficie-1`, `text-texto-principal`, `text-texto-secundario`, `border-borde`, `bg-marca`) y componentes de `src/components/ui/` (`Button`, `Card`, `Input`, `Label`, `Alert`), con cero colores hexadecimales o paletas crudas de Tailwind y cero uso del prefijo `dark:`.

---

## 2. Detalle del proyecto y lectura de contexto (`/proyectos/[id]`) — SP4-A12.3

### Evidencia visual
![Detalle del proyecto, tabla de archivos y contexto](./gonzalez-proyecto-detalle.png)

### Cumplimiento técnico y de diseño
- **Inventario de archivos cargados:** La pantalla consulta `GET /proyectos/{id}/archivos` (`web/src/app/proyectos/[id]/page.tsx:55-61`) y renderiza la tabla con las columnas requeridas: **Ruta del archivo** (`font-mono`), **Líneas** y estado **Analizable** mediante etiquetas semánticas (`bg-exito-suave text-exito` para archivos Python analizables).
- **Persistencia y lectura de contexto:** Al cargar la vista, el sistema consulta `GET /proyectos/{id}/contexto` (`web/src/app/proyectos/[id]/page.tsx:64-78`) y precarga el texto recuperado (`contexto_crudo`) dentro del área de edición de Contexto de Negocio, permitiendo al usuario visualizar y actualizar el contexto guardado en base de datos mediante `PUT /proyectos/{id}/contexto`.
- **Métodos de ingesta integrados:** Se proveen las tres vías de carga hacia el backend: archivo `.zip` (`POST /proyectos/{id}/carga/zip`), pegado directo de código (`POST /proyectos/{id}/carga/pegado`) e importación desde repositorio público de GitHub (`POST /proyectos/{id}/carga/github`).

---

## 3. Manejo honesto de errores y validación de rechazo (`422`) — SP4-A12.4

### Evidencia visual
![Rechazo de archivo ZIP inválido con alerta en español](./gonzalez-proyecto-error-zip.png)

### Cumplimiento técnico y de diseño
- **Rechazo real de archivo ZIP (HTTP 422):** Al intentar subir un archivo `.zip` sin archivos `.py` válidos o con estructura no permitida, el manejador `subirZip` (`web/src/app/proyectos/[id]/page.tsx:100-124`) procesa la respuesta `422 Unprocessable Entity` devuelta por la API y despliega el motivo exacto en español dentro de un componente `<Alert className="bg-error-suave border-error text-error">`, evitando mensajes crudos en inglés como `Failed to fetch`.
- **Honestidad ante fallos de red (sin mocks):** En cumplimiento de la regla de honestidad del sistema, se eliminó cualquier arreglo de datos simulados (*mocks*). Si la API no responde al listar o cargar un proyecto, la interfaz captura el error (`web/src/app/proyectos/page.tsx:44-47`) y muestra la alerta semántica de error con el botón interactivo **«Reintentar»** (`web/src/app/proyectos/page.tsx:88-102`).

---

## Nota sobre el entorno de captura
El código fuente de las vistas `/proyectos` y `/proyectos/[id]` fue validado por el pipeline de Integración Continua (`lint`, `build` y `test` en verde) e integrado formalmente en `develop` mediante el **PR #109** (`157244f`). Las capturas documentan el funcionamiento de la rama integrada mientras se actualiza la sincronización del dominio de producción en Vercel con la rama `develop`.