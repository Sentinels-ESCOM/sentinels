# Pantalla de Contexto: Arrastre y Regreso al Proyecto (SP5-A13 / RF-20 / RF-21 / CWE-601)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP5-A13 · Pantalla de contexto: arrastre de SP4-A21.2 y regreso al proyecto
- **Rama:** `feat/plataforma/contexto-regreso`
- **Ruta de Frontend:** `/proyectos/[id]/contexto`
- **Fecha:** 22 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A13.1** | Arrastre: `/proyectos/[id]/contexto` funciona en **Vercel**: aceptar, procesar, editar y guardar (captura de cada paso) | **Listo para Vercel** | La pantalla integra el ciclo completo: consulta de estado inicial, aceptación del consentimiento (`POST /proyectos/{id}/aceptacion-ia`), procesamiento con el modelo (`POST /proyectos/{id}/contexto/procesar`), edición interactiva de elementos y persistencia (`PUT /proyectos/{id}/contexto/elementos`). Los pasos se encuentran listados en la Sección 3 para su captura tras el despliegue de Francisco. |
| **A13.2** | Después de aceptar el envío a la IA, un botón regresa **al proyecto o al hallazgo de donde viniste**; el destino solo puede ser una ruta de la propia web (una dirección externa en el parámetro se ignora, con su prueba) | **Cumplida** | Se implementó el componente de retorno y la función de seguridad `sanitizarRutaRetorno` en `web/src/lib/navegacion.ts`. Se lee el parámetro `?volver=...`; si contiene esquemas externos (`http:`, `https:`), relativos de protocolo (`//`), barras invertidas (`/\`) o protocolos peligrosos (`javascript:`), se rechaza automáticamente retornando la ruta interna del proyecto (`/proyectos/[id]`). El botón `"Volver al proyecto"` / `"Volver al hallazgo"` aparece dinámicamente en la tarjeta de consentimiento y en la cabecera. Cuenta con 11 pruebas unitarias en `src/lib/navegacion.test.ts`. |
| **A13.3** | La ruta de navegación «Proyectos» lleva a `/proyectos` (hoy lleva a la portada) | **Cumplida** | En el componente `<Barra>`, la miga de navegación de nivel superior se corrigió de `href: "/"` a `href: "/proyectos"`, y se vinculó la miga intermedia al detalle del proyecto (`href: "/proyectos/[id]"`). |

---

## 2. Pruebas Automatizadas de Navegación y Sanitización (`vitest`)

Se validó el comportamiento de la función contra ataques de Open Redirect (CWE-601) y la correcta generación de enlaces de retorno:

```text
 RUN  v3.2.7 C:/Users/mauri/Desktop/Sentinel/sentinels/web

 ✓ src/lib/navegacion.test.ts (11 tests) 6ms
 ✓ src/lib/explicaciones.test.ts (11 tests) 13ms
 ✓ src/lib/errores-auth.test.ts (15 tests) 5ms
 ✓ src/lib/api.test.ts (8 tests) 11ms

 Test Files  4 passed (4)
      Tests  45 passed (45)
   Duration  840ms
```

### Detalle de Escenarios de Seguridad Probados (`src/lib/navegacion.test.ts`)
1. **Rutas internas válidas:** `/proyectos/p-1`, `/proyectos/p-1/analisis`, `/proyectos`.
2. **Rutas internas con ancla/hash al hallazgo:** `/proyectos/p-1#H01` (retorna etiqueta `"Volver al hallazgo"`).
3. **Rutas internas con filtros de búsqueda:** `/proyectos/p-1?tab=analisis#H01`.
4. **Rechazo de URLs absolutas externas:** `https://evil.com`, `http://malicioso.org` (ignora y usa fallback).
5. **Rechazo de URLs relativas de protocolo:** `//evil.com`, `///evil.com` (ignora y usa fallback).
6. **Rechazo de bypasses de Windows / backslash:** `/\\evil.com`, `\\evil.com`, `/proyectos\\evil`.
7. **Rechazo de esquemas maliciosos:** `javascript:alert(1)`, `data:text/html,...`.
8. **Manejo seguro de valores nulos o vacíos:** `""`, `null`, `undefined`.

---

## 3. Guía de Verificación y Capturas en Vercel (A13.1)

Una vez que el PR sea fusionado en `develop` y Vercel complete el despliegue automático:

1. **Paso 1 (Aceptación):** Entrar a `https://sentinels-web.vercel.app/proyectos/<id>/contexto`. Si no hay aceptación vigente, pulsar el botón «Aceptar». Se activará la insignia «Aceptación vigente» y se mostrará el botón «Volver al proyecto ➔».
2. **Paso 2 (Procesamiento):** Pulsar el botón «Procesar con IA». El modelo identificará las reglas, requerimientos y casos de uso del texto del proyecto.
3. **Paso 3 (Edición interactiva):** En cualquier elemento propuesto, pulsar «Editar», ajustar la redacción del texto y confirmar con «Listo». Pulsar «Aceptar» sobre los elementos deseados.
4. **Paso 4 (Guardar lista):** Pulsar «Guardar lista». Se mostrará el aviso en verde «Lista guardada».
5. **Paso 5 (Retorno seguro):** Pulsar el botón «Volver al proyecto» (o llegar con `?volver=/proyectos/<id>#H01` y pulsar «Volver al hallazgo»); el navegador regresará fluidamente al proyecto sin saltar a la portada ni permitir redirecciones a dominios externos.
