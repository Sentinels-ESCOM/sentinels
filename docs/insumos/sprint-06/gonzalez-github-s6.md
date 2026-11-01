# SP6-A27 · GitHub con tu cuenta: recorrido completo (arrastre de SP5-A11.1 y A11.3)

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `docs/plataforma/gonzalez-github-s6` · **Padre:** `390f84f` (develop, 31-oct)
- **No incluye:** cambios a la App de GitHub

| Sub | Estado | Evidencia |
|---|---|---|
| A27.1 | Pendiente de capturas | Sección 2 |
| A27.2 | Pendiente de capturas | Este archivo |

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

## 3. Resultado

Se completa al hacer el recorrido: qué pasó en cada paso y, si algo falló, el mensaje exacto y a quién le toca.
