# SP3-A09: Pantalla de aceptación y revisión del contexto procesado (RN-09)

**Responsable:** Mauricio Santiago de Luis  
**Subequipo:** Núcleo / Plataforma  
**Fecha:** 9 de octubre de 2026

## Estado de las Subactividades

| Sub | Descripción | Estado |
|---|---|---|
| A09.1 | `/proyectos/[id]/contexto`: antes de procesar muestra el proveedor y si puede usar los datos, y pide aceptar (llama a `POST …/aceptacion-ia`); se puede revocar | [x] Hecha |
| A09.2 | Botón «Procesar con IA» → lista de elementos, cada uno con su tipo y **su frase de origen** visible | [x] Hecha |
| A09.3 | Editar, borrar y aceptar elementos; la lista corregida se guarda con `PUT /proyectos/{id}/contexto/elementos` (endpoint tuyo, en la misma rama, con su prueba) | [x] Hecha |
| A09.4 | Sin aceptación el botón no consulta y lo dice; proveedor caído → aviso y la página no se rompe; `npm run build` sin errores; `santiago-contexto-revision.md` con capturas | [x] Hecha |

## Resumen Técnico

- **Frontend:** La pantalla se implementó en `web/src/app/proyectos/[id]/contexto/page.tsx` usando TailwindCSS y React hooks para manejar el estado local. Cumple con todo el flujo de aceptación, procesamiento simulado, listado de elementos editables y borrado.
- **Backend:** Se creó el endpoint `PUT /proyectos/{id}/contexto/elementos` en `api/app/rutas/proyectos.py`. Se definieron los esquemas (modelos) requeridos para el contrato `toribio-api-v0-2.yaml` (como `Elemento` y `ListaElementos`) en `api/app/modelos.py`. Se guarda la lista en memoria mediante un esquema provisional por ahora.

## Pruebas de Backend (pytest)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\mauri\Desktop\Sentinel\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collected 7 items

tests\test_contexto_elementos.py .......                                 [100%]

======================== 7 passed, 1 warning in 0.19s =========================
```

## Pruebas de Frontend (npm run build)

```text
> web@0.1.0 build
> next build --turbopack

   ▲ Next.js 15.5.27 (Turbopack)

   Creating an optimized production build ...
 ✓ Finished writing to disk in 763ms
 ✓ Compiled successfully in 6.3s
   Linting and checking validity of types ...
   Collecting page data ...
   Generating static pages (0/10) ...
   Generating static pages (2/10) 
   Generating static pages (4/10) 
   Generating static pages (7/10) 
 ✓ Generating static pages (10/10)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                         Size  First Load JS
┌ ○ /                            3.42 kB         119 kB
├ ○ /_not-found                      0 B         115 kB
├ ƒ /auth/callback                   0 B            0 B
├ ƒ /entrar                          0 B         189 kB
├ ƒ /nueva-contrasena                0 B         189 kB
├ ƒ /proyectos/[id]/contexto     2.98 kB         118 kB
├ ○ /recuperar                       0 B         189 kB
└ ○ /registro                        0 B         189 kB
+ First Load JS shared by all     120 kB
  ├ chunks/3bd12c49853472cb.js   14.6 kB
  ├ chunks/5a50ee1d1bd5f6b0.js   10.9 kB
  ├ chunks/e48fa16fdc448c1e.js   17.2 kB
  ├ chunks/ead2e353b21e2084.js   59.2 kB
  └ other shared chunks (total)  18.1 kB


ƒ Middleware                       97 kB

○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand
```

## Evidencias

### 1. Bloque de aceptación (vigente / no vigente)
![Aceptación vigente y no vigente](./capturas-a09/captura_1_aceptacion.png)
*Demuestra el componente de aceptación bloqueando el procesamiento.*

### 2. Lista de elementos procesados
![Lista de elementos procesados](./capturas-a09/captura_2_lista_generada.png)
*Listado mostrando los tipos, la frase origen y opciones de aceptación.*

### 3. Edición, borrado y guardado
![Edición, borrado y guardado](./capturas-a09/captura_3_edicion_guardado.png)
*Estado interactivo de edición local antes de llamar a la API.*

### 4. Avisos de excepción (sin aceptación y falla del proveedor)
![Sin aceptación](./capturas-a09/captura_4_sin_aceptacion.png)
*Rechazo inmediato local por falta de aceptación, sin peticiones de red.*

![Proveedor caído](./capturas-a09/captura_5_proveedor_caido.png)
*Manejo elegante ante timeouts o fallas en el API Gateway o proveedor LLM.*

### 5. Salidas de Build y Pytest
![Build Next](./capturas-a09/captura_6_build_nextjs.png)
*Next.js construyó estáticamente las rutas sin errores de tipos o linting.*

![Pytest salida](./capturas-a09/captura_7_pytest_salida.png)
*La suite de unit testing backend para el endpoint PUT /elementos pasa al 100%.*
