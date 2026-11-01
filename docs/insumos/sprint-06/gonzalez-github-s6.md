# SP6-A27 · GitHub con tu cuenta: recorrido completo (arrastre de SP5-A11.1 y A11.3)

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `docs/plataforma/gonzalez-github-s6` · **Padre:** `390f84f` (develop, 31-oct)
- **No incluye:** cambios a la App de GitHub

| Sub | Estado | Evidencia |
|---|---|---|
| A27.1 | Hecha (31-oct): conectar, lista con el repositorio privado, «Cargar» y la URL pública | Secciones 2 y 3 |
| A27.2 | Hecha: 6 capturas sin editar en `capturas-a27/` | Sección 3 |

## 1. Qué ya está integrado (comprobado el 31-oct)

| Pieza | Dónde | Cómo se comprobó |
|---|---|---|
| Pantalla: pestaña GitHub con «Conectar GitHub», lista y «Cargar» | PR #215 (`feat/plataforma/github-pantalla`), `web/src/components/sentinels/panel-github.tsx` | `git grep PanelGithub origin/develop`: se monta en `web/src/app/proyectos/[id]/page.tsx:415` |
| Regreso desde GitHub | `web/src/app/github/callback/page.tsx` | Está en `origin/develop` |
| API de la GitHub App | PR #218 (Luis Fernando, SP5-A10.2 a A10.4), `api/app/rutas/github_cuenta.py` | `/openapi.json` de Render (`sentinels-gaa7.onrender.com`) lista `/github/instalar`, `/github/conexion`, `/github/repos` y `/proyectos/{id}/github` |
| Las rutas piden sesión | La misma API | `GET /github/instalar` sin token responde **401** |
| App instalable desde otra cuenta (hallazgo H-A10.5 de Juan José) | `github.com/apps/sentinels-escom` | Sin sesión, la página ya no muestra «is a private GitHub App». **Falta confirmarlo con sesión**: que aparezca el botón «Install» |

Por esto A27 ya no requiere programar nada: solo falta hacer el recorrido en Vercel y documentarlo con capturas.

## 2. Recorrido en Vercel (A27.1)

Reglas para las capturas:

- Cada captura muestra la **barra de direcciones** y va **sin editar**. Por eso cada paso se hace en una pantalla donde
  no aparezca nada sensible.
- No deben verse correos, tokens ni la dirección de `/github/callback` con `code`. El paso 5 se captura ya de regreso
  en el proyecto, no en el callback.
- El repositorio es **`Diegod1234/sentinels-privado-prueba`**: privado, creado solo para esta prueba, con dos archivos
  Python de ejemplo (`inventario.py` y `descuentos.py`) sin datos personales, correos ni llaves. Ver la sección 2.1.

| Paso | Qué se hace | Captura |
|---|---|---|
| 1 | Abrir un proyecto en Vercel → pestaña GitHub: aparece «GitHub no está conectado» y «Conectar GitHub» | `capturas-a27/a27-1-conectar.png` |
| 2 | Clic en «Conectar GitHub»: GitHub muestra la instalación de Sentinels ESCOM | `capturas-a27/a27-2-instalar.png` |
| 3 | Elegir «Only select repositories» y marcar solo `Diegod1234/sentinels-privado-prueba` | `capturas-a27/a27-3-elegir-repo.png` |
| 4 | De regreso en el proyecto: la lista muestra `Diegod1234/sentinels-privado-prueba` con «Privado» | `capturas-a27/a27-4-lista-privado.png` |
| 5 | «Cargar» sobre el repositorio: «Repositorio … descargado y procesado» y sus archivos en la tabla | `capturas-a27/a27-5-cargado.png` |
| 6 | La URL pública sigue funcionando: «Descargar desde GitHub» con un repositorio público | `capturas-a27/a27-6-url-publica.png` |

### 2.1 Por qué no es el repositorio del equipo

El repositorio de prueba del ADR-0010 (`sentinels-privado-prueba`) está en la cuenta de GitHub de Luis Fernando
(`luisfernandomtzg`). La App solo se instala en una cuenta desde esa misma cuenta, así que desde la de Diego no se puede
autorizar. Por eso se usa un repositorio privado de prueba en la cuenta de Diego, con el mismo criterio del equipo:
privado, solo código de ejemplo y nada personal.

- **Precedente:** en la prueba de aceptación AC-S5-07, Francisco instaló la App en su cuenta (`paquito123santiago-prog`)
  con un repositorio de prueba suyo y «Only select repositories»
  (`docs/insumos/sprint-05/capturas-aceptacion-s5/AC-S5-07-c.jpeg`).
- **Aviso a Luis Fernando:** 31-oct. Su respuesta se anota aquí.

Con esos archivos, el tablero debería marcar dos docstrings faltantes (RF-08: `agotados` y `precio_con_iva`) y código
muerto (RF-11: el `print` después del `return` en `precio_con_iva`).

## 3. Resultado (31-oct, Vercel, Edge InPrivate)

| Paso | Resultado | Captura |
|---|---|---|
| 1 | Proyecto nuevo, pestaña «Repositorio GitHub»: «GitHub no está conectado» con «Conectar GitHub»; la URL pública aparece abajo | ![paso 1](capturas-a27/a27-1-conectar.png) |
| 2 | GitHub muestra «Install & Authorize Sentinels ESCOM» en la cuenta `Diegod1234`, con permiso de solo lectura («Read access to code and metadata») y regreso a `sentinels-web-phi.vercel.app/github/callback` | ![paso 2](capturas-a27/a27-2-instalar.png) |
| 3 | «Only select repositories» con «Selected 1 repository»: `Diegod1234/sentinels-privado-prueba` (candado de privado) | ![paso 3](capturas-a27/a27-3-elegir-repo.png) |
| 4 | De regreso en el proyecto, la lista muestra solo `Diegod1234/sentinels-privado-prueba` con «Privado», «Actualizado: 31 oct 2026» y «Cargar»; aparecen «Elegir repositorios en GitHub» y «Desconectar GitHub» | ![paso 4](capturas-a27/a27-4-lista-privado.png) |
| 5 | «Cargar»: «Repositorio Diegod1234/sentinels-privado-prueba descargado y procesado correctamente» y «Archivos del proyecto (2)», los dos analizables (14 y 21 líneas) | ![paso 5](capturas-a27/a27-5-cargado.png) |
| 6 | Por la URL pública, `Diegod1234/sentinels-publico-prueba` (un repositorio público de prueba con los mismos dos archivos): «Repositorio descargado y procesado correctamente», con los 2 archivos | ![paso 6](capturas-a27/a27-6-url-publica.png) |

En ninguna captura aparece un token ni la dirección de `/github/callback` con `code`. El `state` que se ve en la
dirección de GitHub (pasos 2 y 3) no es un secreto: está firmado por la API, va ligado a la sesión y caduca en 10
minutos (ADR-0010).

### 3.1 Lo que pasó en el camino

- **Una instalación anterior.** Al primer intento GitHub no ofreció «Install», sino la página de configuración, porque
  la App ya estaba instalada en la cuenta desde un intento previo. Se desinstaló desde GitHub («Uninstall») y el
  recorrido se repitió desde el paso 1 para que las capturas mostraran el flujo completo.
- **Hallazgo: «GitHub limitó las consultas» en la URL pública.** En el primer intento del paso 6 se pegó por error la
  URL del repositorio **privado**. La API respondió «GitHub limitó las consultas. Intenta de nuevo más tarde.» en vez
  de «El repositorio no existe o no es público.».
  - **Causa:** la carga por URL pública (`api/app/ingesta/github.py`) consulta `api.github.com` sin autenticarse.
    GitHub permite 60 consultas por hora por IP, y la IP de salida de Render es compartida, así que el 403 de límite
    llega antes que el 404 del repositorio privado.
  - **Lo que sí funcionó:** la pantalla mostró el mensaje en español y la lista autorizada siguió visible (A11.2). Con
    un repositorio público y después de esperar, el paso 6 funcionó.
  - **Propuesta:** autenticar también la carga pública, con un token de instalación o de la App, para usar el límite
    de 5000 por hora.
  - **A quién le toca:** la API, Luis Fernando (SP5-A10) o Juan José. No es de este sprint.

### 3.2 Entrega

Las capturas se tomaron entre las 20:07 y las 20:23 del 31-oct: el recorrido terminó después del corte de las 20:00.
