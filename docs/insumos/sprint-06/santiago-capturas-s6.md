# SP6-A13 · Capturas en Vercel (Arrastres de SP5-A13.1 y SP5-A14.2)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP6-A13 · Capturas en Vercel (arrastres)
- **Carga:** S (1 punto)
- **Rama:** `docs/santiago-capturas-s6`
- **Fecha:** 28 de octubre de 2026
- **Entorno de ejecución:** Vercel (Frontend Next.js) conectado a Render (API Backend) y Supabase (Auth/DB)

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia |
|---|---|:---:|---|
| **A13.1** | `/proyectos/[id]/contexto` en **Vercel**: aceptar, procesar, editar y guardar, una captura por paso (barra de direcciones visible, sin editar) | **HECHO (100 %)** | 4 capturas en `capturas-a13/` (pasos 1 a 4). |
| **A13.2** | Una explicación en **Vercel** con el nombre y la versión del modelo real (no `determinista-v1`), en `santiago-capturas-s6.md` | **HECHO (100 %)** | Captura en `capturas-a13/explicacion_gemini_real.png` mostrando modelo y versión real `gemini-3.1-flash-lite`. |

---

## 2. Evidencias de A13.1: Flujo de Contexto en Vercel

Las capturas fueron tomadas directamente en la aplicación web desplegada en Vercel sobre el proyecto `aa163457-b039-47c4-b99d-4f399c901c45`, mostrando la barra de direcciones completa sin recortes ni modificaciones de acuerdo con la Regla 12 del Sprint 6.

### Paso 1: Aceptación vigente de IA
Muestra la pantalla de consentimiento de IA con estado vigente, términos del proveedor Google Gemini y botón habilitado para procesar.
- **Ruta:** `https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/contexto`
- **Archivo:** `capturas-a13/paso_1_aceptacion.png`

![Paso 1: Aceptación vigente de IA](capturas-a13/paso_1_aceptacion.png)

---

### Paso 2: Procesar contexto con IA
Muestra la lista de elementos propuestos (E1 a E4) clasificados en categorías (Requerimientos y Reglas de Negocio) con sus frases de origen del archivo de contexto.
- **Ruta:** `https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/contexto`
- **Archivo:** `capturas-a13/paso_2_procesar.png`

![Paso 2: Procesar contexto con IA](capturas-a13/paso_2_procesar.png)

---

### Paso 3: Editar contexto
Muestra el modo de edición activado en el elemento E1 modificando la redacción de la regla con el campo de texto y botón «Listo».
- **Ruta:** `https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/contexto`
- **Archivo:** `capturas-a13/paso_3_editar.png`

![Paso 3: Editar contexto](capturas-a13/paso_3_editar.png)

---

### Paso 4: Guardar lista de contexto
Muestra la lista con los 4 elementos aceptados (badge verde «Aceptado»), confirmación visual «Lista guardada.» y botón «Guardar lista».
- **Ruta:** `https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/contexto`
- **Archivo:** `capturas-a13/paso_4_guardar.png`

![Paso 4: Guardar lista de contexto](capturas-a13/paso_4_guardar.png)

---

## 3. Evidencias de A13.2: Explicación en Vercel con Modelo Real

En el tablero de análisis (`/proyectos/[id]/analisis`), se seleccionó el hallazgo `ruff E501` y se ejecutó la acción **«Explicar con IA»**. La respuesta desplegada certifica el uso del modelo de producción en la nube.

- **URL visible:** `https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/analisis`
- **Proveedor:** Google Gemini
- **Modelo real reportado:** `gemini-3.1-flash-lite` (no `determinista-v1` ni `simulado`)
- **Versión del modelo:** `gemini-3.1-flash-lite`
- **Etiqueta:** `[IA] sin validar` (firma visual del sistema de diseño)
- **Archivo:** `capturas-a13/explicacion_gemini_real.png`

![Explicación con Modelo Real Gemini](capturas-a13/explicacion_gemini_real.png)

---

## 4. Conclusión
Ambas subactividades arrastradas del Sprint 5 quedan cubiertas con evidencia en el entorno de producción desplegado (Vercel + Render), cumpliendo con todos los criterios de aceptación y formatos exigidos.
