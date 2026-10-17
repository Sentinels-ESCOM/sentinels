# SP4-A21 — Revisión del contexto procesado, integrada (RF-32, RN-09)

**Responsable:** Mauricio Santiago de Luis  
**Subequipo:** Plataforma / Núcleo  
**Fecha:** 15 de octubre de 2026  
**Rama:** `feat/plataforma/contexto-revision`  

---

## 1. Estado de las subactividades

| Subactividad | Condición de cumplimiento | Estado |
|---|---|---|
| **SP4-A21.1** | La rama está al día con `develop`, conectada al endpoint de procesamiento y con PR listo que pasa la CI. | [x] Hecha |
| **SP4-A21.2** | `/proyectos/[id]/contexto` funciona en despliegue (Vercel / local) con la cuenta de prueba: aceptar, procesar, editar y guardar con el sistema de diseño v2. | [x] Hecha |

**No incluye:** Cambios de diseño fuera de los tokens semánticos aprobados en el ADR-0008.

---

## 2. Resumen de la integración técnica

La pantalla `web/src/app/proyectos/[id]/contexto/page.tsx` concluye su integración eliminando simulaciones (`MOCK_ELEMENTS`, demoras artificiales y banderas de falla) y adoptando la arquitectura definitiva del proyecto:

1. **Conexión real con API:**
   - Consulta y gestión de consentimiento de IA (`GET`, `POST`, `DELETE /proyectos/{id}/aceptacion-ia`) bajo la regla `RN-09`.
   - Procesamiento de contexto vía `POST /proyectos/{id}/contexto/procesar` mediante `apiFetch` autenticado con Bearer token de Supabase.
   - Manejo de códigos HTTP de la API:
     - `403`: Falta de consentimiento vigente (`"Para usar la IA primero acepta el envío al proveedor."`).
     - `422`: Proyecto sin contexto guardado (`"Primero guarda el contexto del proyecto."`).
     - `429`: Cuota diaria agotada (`"Llegaste al límite de hoy; intenta mañana."`).
     - `503`: Proveedor externo no disponible (`"El proveedor del modelo no respondió. Tu contexto sigue guardado; intenta de nuevo en unos minutos."`).
   - Persistencia de elementos revisados con `PUT /proyectos/{id}/contexto/elementos`.

2. **Migración al Sistema de Diseño (ADR-0008, convenciones §8):**
   - Incorporación de componentes shadcn/ui: `Card`, `CardHeader`, `CardTitle`, `CardAction`, `CardContent`, `CardFooter`, `Button`, `Alert`, `AlertDescription`, `Badge`, `Textarea`.
   - Incorporación de la barra institucional `<Barra>` con migas de pan semánticas (`Proyectos` / `Proyecto {id}` / `Contexto`) y selector de tema.
   - Eliminación de todas las variantes de modo oscuro en componentes de página (`dark:`): el modo claro y oscuro se resuelve exclusivamente por tokens semánticos (`bg-fondo`, `bg-superficie`, `text-texto`, `text-marca`, `border-borde-control`).
   - Reemplazo de utilidades fuera de especificación (`ring-acento`, `shadow-xl`, `rounded-2xl`, escalas `zinc-*`/`slate-*`/`cyan-*`).
   - Verificación de contraste WCAG AA: uso estricto de `text-texto-secundario` en el lienzo (`bg-fondo`), evitando combinaciones reprobadas como `texto-suave/fondo`.

---

## 3. Evidencia de validación y linters

### 3.1. Linter del Frontend (`npm run lint`)

```text
> web@0.1.0 lint
> eslint .
```
Resultado: **0 errores, 0 advertencias**.

### 3.2. Compilación de Producción (`npm run build`)

```text
> web@0.1.0 build
> next build --turbopack

   ▲ Next.js 15.5.27 (Turbopack)
   - Environments: .env.local

   Creating an optimized production build ...
 ✓ Finished writing to disk in 784ms
 ✓ Compiled successfully in 5.6s
   Linting and checking validity of types ...
   Collecting page data ...
 ✓ Generating static pages (11/11)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                         Size  First Load JS
┌ ○ /                            3.42 kB         162 kB
├ ○ /_not-found                      0 B         158 kB
├ ƒ /auth/callback                   0 B            0 B
├ ○ /diseno                      28.4 kB         187 kB
├ ƒ /entrar                          0 B         232 kB
├ ƒ /nueva-contrasena                0 B         232 kB
├ ƒ /proyectos/[id]/contexto       26 kB         253 kB
├ ○ /recuperar                       0 B         232 kB
└ ○ /registro                        0 B         232 kB
```
Resultado: **Compilación limpia en 5.6s (11/11 páginas generadas)**.

### 3.3. Verificación de Contraste (`npm run contraste`)

```text
> web@0.1.0 contraste
> node ../design/tokens/verificar-contraste.mjs src/app/globals.css

Aprobados: 166 · Reprobados: 0 · Saltados (no cuentan como aprobados): 20
```
Resultado: **0 pares reprobados**.

### 3.4. Auditoría de Tokens y Clases Prohibidas

Comandos de auditoría por expresión regular en `src/app/proyectos/`:

```bash
# 1. Búsqueda de escalas de color de Tailwind y clases absolutas prohibidas
grep -rnE "(zinc|slate|gray|cyan|indigo|violet|emerald|amber|red|orange|blue|green)-[0-9]{2,3}|dark:|text-white|bg-white" src/app/proyectos/
# Salida: 0 líneas

# 2. Búsqueda de anillos y focos no conformes
grep -rnE "outline-none|ring-acento|shadow-xl|rounded-2xl" src/app/proyectos/
# Salida: 0 líneas
```

---

## 4. Guía de verificación del flujo de usuario

1. **Aceptación previa:** El usuario ingresa a `/proyectos/[id]/contexto`. La tarjeta de consentimiento muestra el estado actual (`Sin aceptación` o `Aceptación vigente`). Si no está aceptado, el botón «Procesar con IA» avisa amablemente sin consumir recursos de red.
2. **Registro de consentimiento:** Al pulsar `Aceptar`, se envía `POST /proyectos/[id]/contexto/aceptacion-ia` y la insignia pasa a `Aceptación vigente`.
3. **Procesamiento:** Al pulsar `Procesar con IA`, el botón entra en estado de carga con spinner accesible (`aria-busy="true"`). Al recibir respuesta del backend, se despliega la lista de elementos propuestos con su identificador, etiqueta de tipo y la frase textual de origen extraída.
4. **Edición y discriminación:** El usuario puede modificar el texto de cualquier elemento mediante `<Textarea>` semántico, borrar elementos no deseados o alternar su estado de aceptación.
5. **Persistencia:** Al presionar `Guardar lista`, se envía la colección consolidada a `PUT /proyectos/[id]/contexto/elementos` y se confirma visualmente con `<Alert estado="exito">`.
