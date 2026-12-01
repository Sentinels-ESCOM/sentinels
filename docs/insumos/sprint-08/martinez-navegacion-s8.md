# SP8-A31 · Navegación, inicio con resumen, portada y página «no encontrada» — Luis Fernando Martínez González

Sprint 8 · v1.1 del LEEME · diseño en `design/pantallas/sp08/` §6–§9 · código: PR #312 (`9ede64c`), integrado en `develop` el 11-nov (CI verde).

## Subactividades

| Id | Se da por hecha cuando… | Evidencia |
|---|---|---|
| A31.1 | «Sentinels» lleva a `/inicio` con sesión y a `/` sin sesión; navegación «Inicio · Proyectos · Ajustes» con la activa marcada; con su prueba | `web/src/components/sentinels/navegacion-sesion.test.tsx`, `barra.test.tsx`; capturas 1 y 6 |
| A31.2 | `/inicio` como en el diseño con datos reales, estado vacío, y al entrar se llega ahí; con su prueba | `GET /inicio` (`api/app/rutas/inicio.py`) y `inicio-contenido.test.tsx`; capturas 1–3 |
| A31.3 | Portada en `/`, página «no encontrada» y pie con versión de web y motor | capturas 4, 5 y 7 |
| A31.4 | Desplegado y este documento con capturas en claro y oscuro junto al diseño | despliegue del 11-nov (Render y Vercel); este documento |

## Capturas en la web desplegada (https://sentinels-web-phi.vercel.app), 11-nov

**1 · Inicio con datos (1366 px)** — diseño: `../../../design/pantallas/sp08/imagenes/inicio.png`

| Claro | Oscuro |
|---|---|
| ![inicio claro](evidencias-martinez/a31-inicio-claro.png) | ![inicio oscuro](evidencias-martinez/a31-inicio-oscuro.png) |

**2 · Inicio vacío (cuenta sin proyectos)**

![inicio vacío](evidencias-martinez/a31-inicio-vacio.png)

**3 · Teléfono (390 px), menú abierto** — diseño: `../../../design/pantallas/sp08/imagenes/inicio-telefono.png`

![teléfono](evidencias-martinez/a31-telefono-menu.png)

Tomadas por el coordinador el 16-nov en Vercel: la 3 con la cuenta del equipo (correo difuminado) y la 4 sin sesión, en claro y oscuro.

**4 · Portada sin sesión** — diseño: `../../../design/pantallas/sp08/imagenes/portada.png`

| Claro | Oscuro |
|---|---|
| ![portada claro](evidencias-martinez/a31-portada-claro.png) | ![portada oscuro](evidencias-martinez/a31-portada-oscuro.png) |

**5 · Página que no existe** — diseño: `../../../design/pantallas/sp08/imagenes/no-encontrado.png`

| Claro | Oscuro |
|---|---|
| ![no encontrada claro](evidencias-martinez/a31-no-encontrado-claro.png) | ![no encontrada oscuro](evidencias-martinez/a31-no-encontrado-oscuro.png) |

**6 · Logo desde otra pantalla** (clic en «Sentinels» desde Ajustes → Inicio): ver captura 1.

**7 · Pie con sesión** (`web 0.1.0 · motor 0.1.0`, el motor leído de la API)

![pie](evidencias-martinez/a31-pie-sesion.png)

**Quién tomó cada captura:** 1, 5 y 7 las tomó el coordinador en el Chrome de Luis con la cuenta del equipo, 11-nov 17:41–17:47, a 1366 px; el tema se cambió con el selector guardado en el navegador. 2, 3 y 4 las toma Luis: piden una cuenta sin proyectos, el modo teléfono de las herramientas de desarrollo y una ventana sin sesión.

**Observado al capturar:**
- Con sesión, `/` lleva a `/inicio` (comprobado).
- La primera carga después del despliegue tardó 20 s en responder; la siguiente, 0.07 s. Es el arranque en frío de Vercel.
- Una vez, el editor de un proyecto dijo «No se pudo conectar con la API» mientras la API despertaba; al recargar abrió bien.
- En la página «no encontrada», el pie no queda pegado al fondo de la ventana (estético).

## Pruebas
API: 1062 pasan, 3 saltadas (sin Docker), medido por el coordinador en Python 3.12.3 sobre `e0bab60` (11-nov). Web: 303 pruebas al cerrar P3 (reportado por Code).

## Lo que no incluye
Los textos y estados de las pantallas de los compañeros (A14, A18–A20); «Qué revisa» con sesión queda «Próximamente».
