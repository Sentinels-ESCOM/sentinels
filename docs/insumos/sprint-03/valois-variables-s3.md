# SP3-A35 · Variables nuevas y LLM_API_KEY en Render

**Autor:** Valois · **Sprint 3**

## A35.1 · `.env.example` y `docs/entornos.md`

Ambos archivos con las variables nuevas del sprint, sin valores (los límites `SENTINELS_MAX_*` y `LLM_CUOTA_DIARIA_POR_USUARIO` llevan su valor provisional, que no es secreto).

## A35.2 · `LLM_API_KEY` en Render

`entornos.md` dice que `LLM_API_KEY` existe en Render. Captura de Environment con el valor oculto.

![alt text](variablesrender1.jpg)

## A35.3 · Variables cargadas y `/health`

**Render** (servicio `sentinels`, Environment): variables de Supabase, `LLM_*`, `SENTINELS_MAX_*` y `SANDBOX_ENABLED`.

![alt text](variablesrender2.jpg)

**Vercel** (proyecto `sentinels-web`, Environment Variables): `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` y `NEXT_PUBLIC_API_URL`.

![alt text](variablesvercel.jpg)

**`/health` después del despliegue** (`https://sentinels-gaa7.onrender.com/health` responde 200).

![alt text](healthvariablesnuevas.jpg)

## No incluye

Valores de ninguna llave o contraseña, en el repo ni en las capturas.