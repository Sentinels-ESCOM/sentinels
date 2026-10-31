# SP6-A26 y SP6-A36.2 — Capturas en Vercel

**Responsable:** Jorge Samuel Mendoza Domínguez  
**Fecha de preparación:** 2026-10-31  

> Evidencia: capturas originales, sin recortar ni editar, con la barra de direcciones visible. No incluir correos, llaves, contraseñas ni tokens.

## SP6-A26.1 — Corrección sin cuota (429)

### Preparación de Render

Pedir a Luis que cambie temporalmente en el servicio de Render `sentinels` la variable no secreta `LLM_CUOTA_DIARIA_POR_USUARIO` a `0` y redepliegue la API. Esta variable es la cuota diaria de consultas al modelo por usuario; `0` bloquea la consulta antes de llamar al proveedor. Después de la captura, pedirle que restaure el valor vigente.

### Pasos para reproducir

1. Abrir en Vercel `https://sentinels-web-phi.vercel.app` e iniciar sesión con la cuenta de prueba.
2. Abrir un proyecto que tenga al menos un análisis y un hallazgo visible.
3. Abrir el detalle de un hallazgo.
4. En «Propuesta de corrección», pulsar «Proponer corrección».
5. Esperar la respuesta de la API.
6. Confirmar en la misma pantalla el aviso `Llegaste al límite de hoy; intenta mañana.` y que el hallazgo (su regla, mensaje y archivo:línea) siga visible.

### Captura

![Corrección con cuota agotada: respuesta 429 y hallazgo visible](capturas-a26/a26-1-correccion-429-sin-cuota.png)

Se ve la vista de análisis en tema oscuro. En el detalle del hallazgo permanecen visibles el archivo y la línea, la regla, el mensaje del hallazgo y el botón «Proponer corrección»; debajo aparece el mensaje de la API `Llegaste al límite de hoy; intenta mañana.`. La barra de direcciones muestra `sentinels-web-phi.vercel.app/proyectos/dec1d61c-c254-4a91-b17b-d352e77a5b26/analisis`. La captura también muestra DevTools; no se copia ningún dato sensible de esa imagen al documento.

Fecha y hora de la captura: `<<COMPLETAR: 31/oct/26 - 10:10a.m.>>`.
Cómo se provocó el 429: `<<COMPLETAR: se agotaron las cuotas en una cuenta de prueba>>`.

## SP6-A26.1 — Corrección con el proveedor caído (503)

### Preparación de Render

Pedir a Luis que cambie temporalmente en Render la variable no secreta `LLM_PROVEEDOR` a un valor no soportado, por ejemplo `caido-s6`, y redepliegue la API. La fábrica de proveedores rechaza ese valor y la ruta devuelve 503 con el mensaje oficial, sin modificar `LLM_API_KEY`. Después de la captura, pedirle que restaure `LLM_PROVEEDOR` a su valor vigente y redepliegue.

### Pasos para reproducir

1. Abrir en Vercel `https://sentinels-web-phi.vercel.app` e iniciar sesión con la cuenta de prueba.
2. Abrir el mismo proyecto con el hallazgo visible y entrar en su detalle.
3. En «Propuesta de corrección», pulsar «Proponer corrección».
4. Esperar la respuesta de la API.
5. Confirmar en la misma pantalla el aviso `El servicio externo no respondió; lo demás sigue funcionando.` y que el hallazgo siga visible.

### Captura

![Corrección con proveedor caído: respuesta 503 y hallazgo visible](capturas-a26/a26-1-correccion-503-proveedor-caido.png)

Se ve la misma vista de análisis en tema oscuro. El detalle conserva el hallazgo visible, incluido archivo y línea, regla y mensaje; la propuesta de corrección muestra `El servicio externo no respondió; lo demás sigue funcionando.`. La barra de direcciones muestra `sentinels-web-phi.vercel.app/proyectos/dec1d61c-c254-4a91-b17b-d352e77a5b26/analisis`. La tabla de red visible registra respuestas 503. La captura también muestra DevTools; no se copia ningún dato sensible de esa imagen al documento.

Fecha y hora de la captura: `<<COMPLETAR: fecha y hora local>>`.
Quién provocó el 503 y cómo: `<<COMPLETAR: persona, variable temporal usada y momento del redeploy>>`.

## SP6-A26.2 — Después de «Salir», Atrás no muestra proyectos en tema oscuro

### Pasos para reproducir

1. Abrir Vercel e iniciar sesión.
2. Ir a «Ajustes» y seleccionar el tema oscuro.
3. Volver a «Proyectos» y abrir cualquier proyecto.
4. Abrir el menú del correo y pulsar «Salir».
5. Confirmar que la aplicación muestra «Entrar» y que la sesión quedó cerrada.
6. Pulsar la flecha «Atrás» del navegador.
7. Confirmar que no se muestran proyectos ni datos protegidos: la ruta protegida debe redirigir a «Entrar» (sin caché utilizable).

### Capturas

![Proyectos con sesión en tema oscuro, antes de salir](capturas-a26/a26-2-proyectos-con-sesion-oscuro.png)

La primera imagen muestra `/proyectos` en tema oscuro, con el encabezado, la cuenta parcialmente visible y dos tarjetas de proyectos. La barra de direcciones y el emulador muestran 390 px de ancho. Se observa un correo parcialmente visible en el encabezado: esto incumple la regla 2 de `LEEME.md`; no se reproduce su contenido aquí.

![Atrás tras salir, sin proyectos en tema oscuro](capturas-a26/a26-2-atras-tras-salir-oscuro.png)

La segunda imagen muestra `/entrar` en tema oscuro después de «Salir» y «Atrás»: aparecen el formulario de inicio de sesión y los campos vacíos, sin proyectos ni datos protegidos. La barra de direcciones y el emulador muestran 390 px de ancho. No se ve correo, token ni llave en esta imagen.

Fecha y hora de las capturas: `<<COMPLETAR: 31/oct/26 - 10:30a.m.>>`.

## SP6-A36.2 — Encabezado, menú y Ajustes a 390 px

Usar el navegador a **390 px de ancho**, con la barra de direcciones visible y sin editar las capturas.

### Capturas y diseño de referencia

El diseño disponible para estas tres pantallas es [`menu-y-ajustes.png`](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png). Se referencia junto a cada par claro/oscuro, como exige la regla 10.

| Pantalla | Claro | Oscuro | Qué se ve |
|---|---|---|---|
| Encabezado | ![Encabezado claro](capturas-a36/a36-encabezado-claro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | ![Encabezado oscuro](capturas-a36/a36-encabezado-oscuro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | Barra de direcciones visible y emulador `390 × 809`; logo, «Sentinels», «Proyectos», «Ajustes», consultas de IA y cuenta. Claro y oscuro coinciden con sus nombres. En ambas se ve un correo parcialmente visible en la cuenta: incumple la regla 2; no se copia su contenido. |
| Menú | ![Menú claro](capturas-a36/a36-menu-claro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | ![Menú oscuro](capturas-a36/a36-menu-oscuro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | Menú de cuenta con cuenta, «Tema», «Claro», «Oscuro», «Sistema» y «Salir». La captura clara muestra seleccionado «Claro» y la oscura «Oscuro»; por tanto, el selector de tema todavía aparece en el menú. Ambas indican 390 px y tienen la barra de direcciones visible. En ambas se ve un correo parcialmente visible: incumple la regla 2; no se copia su contenido. |
| Ajustes | ![Ajustes claro](capturas-a36/a36-ajustes-claro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | ![Ajustes oscuro](capturas-a36/a36-ajustes-oscuro-390.png)<br>[Diseño](../../../design/pantallas/sp06/imagenes/menu-y-ajustes.png) | `/ajustes` con «Tema» y las opciones «Claro», «Oscuro» y «Sistema». El fondo y el texto corresponden al modo indicado; el emulador muestra 390 px y la barra de direcciones está visible. En ambas se ve un correo parcialmente visible: incumple la regla 2; no se copia su contenido. |

Fecha y hora de las capturas: `<<COMPLETAR: 31/oct/26 - 10:50a.m.>>`.

### A36.3

`design/sistema.md` §4 ya dice que el selector de tema vive únicamente en Ajustes; referencia: `PR #<<COMPLETAR>>`.

### Condición «A11 en verde»

No está integrada en el estado actual del repositorio: no se encontró una prueba de desbordamiento de Playwright ni un script equivalente en `web/package.json` o `.github/workflows/`. `<<COMPLETAR: enlace o evidencia de integración de A11 cuando exista>>`.
