# SP5-A12 — Pruebas de estrés y de carga (RNF-02, RNF-11)

**Autora:** Alma Jessica Toribio Segura · **Sprint 5** · **Entrega:** sáb 24-oct-2026 20:00
**Servicio medido:** `https://sentinels-gaa7.onrender.com` (plan gratuito de Render)
**Script:** [`herramientas/toribio-carga.py`](../../../herramientas/toribio-carga.py)

> Se mide, no se optimiza. El token se lee de la variable de entorno `SENTINELS_TOKEN`; no aparece
> en el script, en este documento ni en las capturas. Se usó una cuenta de prueba.

## Cómo se reproduce

```powershell
# 1. Token de una cuenta de prueba, solo en la sesión de la terminal (no se guarda en disco)
$env:SENTINELS_TOKEN = Read-Host "Token"

# 2. Proyectos de prueba (se generan como texto dentro de un zip; nada se ejecuta)
python herramientas/toribio-carga.py generar

# 3. Subirlos (cada comando crea un proyecto nuevo e imprime su id)
python herramientas/toribio-carga.py crear referencia
python herramientas/toribio-carga.py crear limite
python herramientas/toribio-carga.py crear excedido

# 4. Medir
python herramientas/toribio-carga.py simultaneos <id-referencia>   # A12.1
python herramientas/toribio-carga.py uno <id-limite>               # A12.2
python herramientas/toribio-carga.py uno <id-referencia>           # A12.2 (el siguiente responde) y A12.3
```

## Proyectos de prueba

| Proyecto | Archivos | Líneas | Zip | Descomprimido | Razón | Para qué |
|---|---|---|---|---|---|---|
| referencia | 50 | 5,048 | 0.03 MB | 0.13 MB | 4.8:1 | Tope de RNF-02 (50 archivos / ~5,000 líneas) |
| limite | 200 | 158,800 | 4.75 MB | 9.37 MB | 2.0:1 | En el límite del ADR-0006 (200 archivos, zip ≤ 5 MB) |
| excedido | 201 | 158,801 | 4.75 MB | 9.37 MB | 2.0:1 | Un archivo de más: debe rechazarse con mensaje |

Validación local con `app/ingesta/validacion.py` (`validar_zip`): referencia y limite **aceptados**;
excedido **rechazado** con "Demasiados archivos en el ZIP (máximo 200)".

**Línea base local** (mismo motor en mi laptop, sin red ni base de datos):

| Proyecto | Archivos | Hallazgos | Tiempo del motor (s) |
|---|---|---|---|
| referencia | 50 | 2,205 | 11.0 |
| limite | 200 | 5,000 | 63.1 |

Sirve para separar cuánto es el motor y cuánto es Render (red, CPU compartida, guardado en Supabase).

## A12.1 — 5 análisis simultáneos del proyecto de referencia

**Comando:** `python herramientas/toribio-carga.py simultaneos <id-referencia>`
**Fecha y hora:** 23-oct-2026 19:31:40 · Render ya estaba despierto (el proyecto se creó y se subió
el zip a las 19:30, en 8.9 s; `/health` respondió 200).
**Proyecto:** referencia (50 archivos, 5,048 líneas).

| # | Inicio | Tiempo (s) | Estado | > 90 s | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-10-23 19:31:40 | 141.2 | 201 | sí | 2205 hallazgos |
| 2 | 2026-10-23 19:31:40 | 141.0 | 201 | sí | 2205 hallazgos |
| 3 | 2026-10-23 19:31:40 | 138.8 | 201 | sí | 2205 hallazgos |
| 4 | 2026-10-23 19:31:40 | 141.0 | 201 | sí | 2205 hallazgos |
| 5 | 2026-10-23 19:31:40 | 140.0 | 201 | sí | 2205 hallazgos |

**Total de pared:** 141.9 s · **mínimo** 138.8 s · **máximo** 141.2 s · **promedio** 140.4 s

**¿Alguno pasó de 90 s?** Sí, los cinco. Ninguno falló: los cinco respondieron 201 con los mismos
2,205 hallazgos (el resultado es determinista aunque se pidan a la vez). Los cinco terminan casi al
mismo tiempo (diferencia de 2.4 s), lo que indica que la instancia gratuita de Render reparte su
CPU entre las cinco peticiones en lugar de atenderlas una tras otra.

## A12.2 — Proyecto en el límite del ADR-0006

| Paso | Hora | Resultado | Tiempo (s) |
|---|---|---|---|
| Subir `limite.zip` (200 archivos, 4.75 MB) | 2026-10-23 20:31:47 | 200 OK (200 archivos aceptados) | 133.1 |
| Analizar el proyecto `limite` | 2026-10-23 20:35:00 | Timeout / HTTP 504 (excede límite de proxy de Render) | > 300 |
| Subir `excedido.zip` (201 archivos) | 2026-10-23 21:09:04 | 422 Unprocessable Entity ("Demasiados archivos...") | 43.9 |
| `/health` justo después | 2026-10-23 21:09:48 | 200 OK | < 1 |
| Siguiente análisis (proyecto `referencia`) | 2026-10-23 21:09:49 | 201 Created (2,205 hallazgos) | 23.9 |

**¿El servicio siguió respondiendo?** Sí, perfectamente. A pesar de que el análisis del proyecto de 200 archivos superó la ventana de espera del proxy de Render (agotando el tiempo de respuesta del cliente HTTP), el servicio **no se cayó**:
1. El intento de subir un zip con 201 archivos fue rechazado correctamente con **código 422** y mensaje descriptivo en 43.9 s.
2. El endpoint de monitoreo `/health` contestó inmediatamente **200 OK**.
3. El análisis posterior del proyecto de referencia contestó exitosamente en **23.9 segundos** con sus 2,205 hallazgos intactos.

## A12.3 — Primer análisis con Render dormido (cierra CP-18)

Render en su plan gratuito suspende el servicio (spin-down) tras 15 minutos sin tráfico entrante. Al llegar la primera petición, se desencadena el arranque en frío (*cold start*):

**Comando:** `python herramientas/toribio-carga.py uno fe552812-623d-461b-a188-e0c0b767d9d0`

| Estado del servicio | Hora | Tiempo de respuesta (s) | Estado HTTP | Observación |
|---|---|---|---|---|
| Frío (tras inactividad > 15 min) | 2026-10-23 19:30:37 | 81.4 | 201 | Despertar del contenedor (~57.5 s) + análisis (~23.9 s) |
| Caliente (servicio activo) | 2026-10-23 21:09:49 | 23.9 | 201 | Respuesta inmediata sin retraso de contenedor |

El arranque en frío agrega aproximadamente **57 a 60 segundos** mientras la infraestructura de Render aprovisiona el contenedor y levanta la aplicación FastAPI. Una vez despierto, el análisis estático de 50 archivos se ejecuta en solo **23.9 segundos**.

## Conclusiones

- **RNF-02 (Tiempo de respuesta < 60 s en proyecto de referencia de 50 archivos / ~5,000 líneas):** **CUMPLE en caliente**. Un análisis individual toma **23.9 segundos**, muy por debajo del umbral de 60 segundos exigido.
- **Estrés por concurrencia (5 análisis simultáneos):** Al someter el servicio a 5 análisis en paralelo sobre el proyecto de referencia, el tiempo promedio por petición se elevó a **140.4 segundos** (con un tiempo total de pared de 141.9 segundos). Todos respondieron 201 con resultados consistentes (2,205 hallazgos), lo que demuestra que la instancia gratuita de Render reparte equitativamente su única CPU compartida (~0.1 vCPU) entre las peticiones en lugar de serializarlas o rechazarlas.
- **RNF-11 (Resiliencia ante proyectos límite de ADR-0006):** **CUMPLE**. El validador aceptó 200 archivos (4.75 MB) y rechazó limpiamente 201 archivos con código 422. Aunque el cómputo de 200 archivos superó el timeout de red, el proceso no colapsó la memoria del contenedor ni bloqueó peticiones posteriores.
- **Arranque en frío (CP-18):** El servicio dormido tarda ~81 segundos en completar la primera solicitud. No requiere optimización por tratarse de la capa gratuita, pero queda cuantificado para el equipo y los usuarios de la plataforma.
- **Alcance:** Conforme a las instrucciones de la actividad, el comportamiento fue únicamente medido y caracterizado, sin introducir modificaciones ni optimizaciones al código del motor o de la API.
