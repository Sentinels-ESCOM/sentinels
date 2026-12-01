# Pantallas del Sprint 8 — diseño de Luis (SP8-A10.1 y A10.2)

Responden a lo que pidió la profesora el 4-nov (`requerimientos/enunciado-de-la-maestra.md` §12.1): que la persona sepa
**qué está pasando** —cargando, procesando, esperando— y qué pasa **cuando algo falla** («se está intentando conectar… no se
conectó»), y a RF-20 (tiempos antes y después). Están hechas sobre `design/sistema.md` y los tokens de `design/tokens/`
(ADR-0008). **Quien implementa no cambia el diseño:** mismos textos, mismo orden, mismos componentes; lo que no se pueda, se
pregunta a Luis por escrito antes de cambiarlo. En el código se usan **los tokens** (`aviso`, `error`, `exito-suave`…), nunca
el hex, y el modo oscuro sale solo. Los números de las imágenes son **datos de ejemplo** del diseño.

| Qué | Dónde | Para qué |
|---|---|---|
| Una imagen por pantalla a su tamaño real (1366 px; teléfono 390 px) | `imagenes/*.png` | Es lo que se implementa |
| La fuente | `fuentes/estados-y-tiempos.html` | Textos, espacios y colores exactos. **No se importa al código** |

### 1 · Estados (SP8-A08 · Jorge)
![Catálogo de estados](imagenes/estados-catalogo.png)

### 2 · Un código de la API, un texto en la web (SP8-A14 · Jessica · SP8-A08 · Jorge)
![Códigos de error](imagenes/codigos-de-error.png)

### 3 · Los estados en cada pantalla (SP8-A18, A19 · Diego · SP8-A20 · Diego)
![Estados en pantallas](imagenes/estados-en-pantallas.png)

### 4 · Tiempos antes y después (SP8-A15 · Juan José)
![Tiempos](imagenes/tiempos.png)

### 5 · Teléfono
![Teléfono](imagenes/telefono.png)

## Cómo se arma

- **Tres formas.** *Progreso* (ícono que gira, borde neutro, `role="status"`), *aviso* (`aviso`/`aviso-suave`: algo falta pero no falló) y
  *error* (`error`/`error-suave`, `role="alert"`). El esqueleto de carga es **estático**; solo gira el ícono, y con
  `prefers-reduced-motion` ni eso.
- **Etapas** (subir y analizar): *Subiendo → Revisando el archivo → Analizando N archivos → Listo*, con la etapa activa en negrita y
  las hechas con ✓. **Sin porcentaje**: la API no lo sabe. N sale de los archivos reales.
- **El texto lo elige el `codigo`** de la API (lista cerrada del contrato v0.8), no el estado HTTP ni el `mensaje`; el `mensaje`
  es el respaldo si llega un código que la web no conoce. Los textos de `sin_aceptacion`, `sin_cuota` e `ia_no_responde` son los
  del Sprint 6; el de «No se pudo conectar con la API» también.
- **«Reintentar»** repite la misma acción con los mismos datos y solo aparece donde sirve (la tabla de la imagen 2 dice dónde).
- **El mensaje ocupa el lugar del resultado**; nunca un diálogo que tape. Lo que ya detectó el motor **no se esconde** cuando
  falla la IA o el entorno aislado.
- **Tiempos.** Solo en alternativas de optimización: una columna más en la comparación y una tarjeta bajo las pruebas en
  «¿Por qué funciona?». Cuatro casos: mejora, **más lenta** (se muestra igual y en `aviso`), «No medido» sin entrada fija y
  «No medido» sin entorno aislado. «No medido» **no lleva cifras, ni «0 ms», ni «—»**; el motivo viene en `tiempos.motivo`. Sin
  `corridas` no hay `mejora_pct`.

## Decisiones que quedan abiertas (dueño y fecha)

| # | Qué | Propuesta del diseño | Quién la cierra |
|---|---|---|---|
| 1 | Cuántas veces reintenta sola la web antes de «No se conectó» | 3 intentos, 2 s entre uno y otro | Jorge (A08), antes del sábado 14 |
| 2 | Cuánto dice «Servidor despertando» que puede tardar | «hasta un minuto»; se ajusta con lo que se mida en A20 | Diego (A20) |
| 3 | Estado HTTP de `tiempo_agotado` y `error_interno` | lo define el contrato v0.8 | Jessica (A13/A14) |
| 4 | Si «Más lenta» debe impedir la insignia «★ Recomendada» | no: la recomendada sigue la regla de ADR-0011 (revisión + conserva + menos líneas) | Luis |

## Qué no puede faltar

| Pieza | Quién | Actividad | Qué no puede faltar |
|---|---|---|---|
| Componentes de estado | Jorge | SP8-A08.1 | Los tres de progreso y los de aviso/error de la imagen 1, elegidos por `codigo` |
| Texto por código | Jessica + Jorge | SP8-A14, A08 | Los 11 renglones de la imagen 2 y una prueba que falle si llega un código sin texto |
| Subir y analizar | Diego | SP8-A18 | Las cuatro etapas con su nombre; «No se conectó» con Reintentar conservando la etapa donde se cortó |
| Botones | Diego | SP8-A19 | Deshabilitado con el ícono girando, no desaparece |
| Servidor dormido | Diego | SP8-A20 | El aviso de la imagen 3 en la primera carga lenta y su desaparición cuando responde |
| Tiempos | Juan José | SP8-A15 | Los cuatro casos de la imagen 4; ninguna cifra sin `corridas` |

Comprobación al implementar: `npm run build`, la prueba de desbordamiento en verde en 390/768/1366/1600 px con los mensajes
más largos (SP8-A16.3), cero colores crudos y cero `dark:`, y una captura en Vercel **en claro y en oscuro** junto a la imagen.

---

## Agregado el 11-nov (S033) · navegación, inicio, portada y editor (SP8-A31 y SP8-A32 · Luis)

Pedido de Luis (11-nov): que la plataforma se vea profesional y completa. Diseño hecho en Claude Design y revisado por Luis
(12:57). Fuente: `fuentes/navegacion-inicio-editor.html` (no se importa al código). Mismas reglas de arriba: tokens, nunca el
hex; los números son de ejemplo.

### 6 · Inicio con sesión (`/inicio`) — SP8-A31
![Inicio](imagenes/inicio.png) ![Inicio en teléfono](imagenes/inicio-telefono.png)

- **Barra en todas las pantallas:** «Sentinels» es un **enlace** (`aria-label="Sentinels, ir al inicio"`): con sesión va a
  `/inicio`, sin sesión a `/`. Navegación «Inicio · Proyectos · Ajustes» con `aria-current="page"` en la activa.
- **Al entrar** (y tras el callback de auth) se llega a `/inicio`, no a `/proyectos`.
- **Tira de hallazgos** (40 px, como la del tablero): conteos por severidad del **último análisis de cada proyecto**; cada
  conteo lleva a `/proyectos`. No se usan cuatro tarjetas de métrica (sistema.md §1).
- **Proyectos recientes** (máx. 5, por último análisis): nombre + origen en mono, último análisis, estado, «lo más grave»
  (críticas y altas) y dos enlaces: «Ver hallazgos» (o «Analizar» si no tiene) y «Código» (editor).
- **Columna derecha:** consultas de IA de hoy (el mismo dato de `cuota-sesion`), estado del servicio (analizador, asistente de
  IA con su modelo, entorno aislado con el aviso de A08 si no está), accesos (Reglas de negocio, Cómo se usa, Historial).
  «Cómo se usa» e «Historial» pueden quedar como enlace deshabilitado con «Próximamente» si no existen; **no se inventan**.
- **Actividad reciente:** los últimos 4–6 eventos que la API ya guarda (análisis terminados, resúmenes, alternativas,
  versiones guardadas). Lo producido por IA lleva `[IA]` con trazo discontinuo.
- **Vacío:** sin proyectos, el Empty del sistema con «Crea tu primer proyecto» y el botón primario.
- **Teléfono (390):** la navegación pasa a un menú de 44 px; tira y lista en una columna.

### 7 · Portada pública (`/`) — SP8-A31
![Portada](imagenes/portada.png)

Qué hace, «Cómo funciona» en 3 pasos, «Qué revisa» (tabla de tres ejes) y un hallazgo de ejemplo con la firma de procedencia.
Con sesión iniciada, `/` redirige a `/inicio`. Sin cifras inventadas.

### 8 · Página no encontrada — SP8-A31
![No encontrada](imagenes/no-encontrado.png)

`web/src/app/not-found.tsx` con la barra, «No encontramos esta página», «Ir al inicio» y «Ver proyectos». Un proyecto que
no existe o no es tuyo sigue mostrando `proyecto-no-disponible` (no se cambia).

### 9 · Pie
En las pantallas con sesión y en la portada: equipo, versión de la web y del motor (de la API, no tecleada) y enlaces.

### 10 · Editor de código del proyecto (`/proyectos/[id]/codigo`) — SP8-A32
![Editor](imagenes/editor.png)

- **Árbol de archivos** (solo `.py` y carpetas) con críticas y altas por archivo del último análisis; el archivo abierto
  marcado y un punto turquesa si tiene cambios sin guardar.
- **Editor**: fondo `codigo-fondo`, números de línea `codigo-numero`, resaltado de Python, marcas de hallazgo en el margen
  con el color de su severidad, barra turquesa (`codigo-agregado`) en las líneas cambiadas sin guardar, pestañas de archivos
  abiertos, barra de estado (lenguaje, codificación, línea y columna, cambios sin guardar, hallazgos del archivo).
- **Acciones:** «Descartar cambios» · «Guardar versión N» · «Guardar y analizar» (primario). Guardar crea una **versión
  nueva**; la anterior se conserva. Salir con cambios sin guardar pregunta antes.
- **Aviso fijo:** «Editar aquí no ejecuta tu código…». El código editado es dato: **nunca** se importa ni ejecuta en la API
  (instrucciones §5.1) y pasa por los mismos límites de entrada que un archivo subido (ADR-0006).
- **Hallazgos en este archivo** a la derecha, por severidad; clic = ir a la línea. Son los de la versión analizada.
  *(S033-P5: la nota dice «Del último análisis (fecha)» y no «de la versión N»: `analisis` no guarda qué versión del código
  analizó; para decir el número hace falta guardar `version_codigo` en cada análisis.)*
- Acceso: desde «Código» en el inicio y en la página del proyecto.
