# Entornos — Sentinels

## Correo del equipo

- Correo: `sentinels.escom.2026@gmail.com`

## Supabase

- Proyecto: `Sentinels-pruebas`
- Región: us-east-1
- URL del proyecto (termina en `.supabase.co`): `https://zcgfoisnqtywxdveiexv.supabase.co`

## Vercel

- Nombre de la cuenta: `sentinelsescom2026-9178`
- Proyecto: `sentinels-web` (despliegue desde `web/`)
- URL de producción: https://sentinels-web-phi.vercel.app

## Render

- Servicio: `sentinels` (Python 3, capa gratuita, región Virginia)
- Directorio raíz: `api`
- URL: https://sentinels-gaa7.onrender.com (punto de salud: `/health`)

## Variables de entorno

Esta tabla lista solo los **nombres**. Los valores nunca van en el repositorio (RNF-06).
La plantilla está en `.env.example` (raíz del repositorio). La API (`api/`) lee `.env`; la web (`web/`) lee `web/.env.local`.

| Variable | Qué es | Secreta | Dónde vive |
|---|---|---|---|
| `SUPABASE_URL` | Dirección del proyecto de Supabase | No | `.env` local, Render |
| `SUPABASE_ANON_KEY` | Llave pública de Supabase (sujeta a RLS) | No | `.env` local, Render |
| `SUPABASE_SERVICE_ROLE_KEY` | Llave de servicio de Supabase; salta RLS. La API de este sprint no la usa (consulta con el token del usuario) | **Sí** | Solo el servidor (`api/`). Jamás en `web/`, Vercel ni el navegador |
| `NEXT_PUBLIC_SUPABASE_URL` | Dirección de Supabase para la web | No | `web/.env.local`, Vercel |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Llave pública de Supabase para la web (sujeta a RLS) | No | `web/.env.local`, Vercel |
| `NEXT_PUBLIC_API_URL` | URL de la API que llama `web/src/lib/api.ts` | No | `web/.env.local`, Vercel |
| `LLM_PROVEEDOR` | Proveedor del modelo de lenguaje (`gemini`, `claude` o `simulado`) | No | `.env` local, Render |
| `LLM_MODELO` | Modelo que consulta la capa de IA | No | `.env` local, Render |
| `LLM_API_KEY` | Llave de Gemini (solo Gemini la usa; Claude no, S043-P1) | **Sí** | `.env` local de quien la usa y Render. Jamás en el repositorio, capturas ni mensajes |
| `ANTHROPIC_API_KEY` | Llave de Anthropic; la única que usa Claude | **Sí** | `.env` local de quien la usa y Render. Jamás en el repositorio, capturas ni mensajes |
| `LLM_PROVEEDORES_PERMITIDOS` | Proveedores que la cabecera `X-Modelo-Preferido` puede pedir (`gemini,claude`); la cabecera solo elige uno que esté en la aceptación del proyecto (S043-P1) | No | `.env` local, Render |
| `LLM_PROVEEDOR_RESPALDO` | Proveedor que se intenta una vez si el principal falla (`gemini`, `claude` o `ninguno`); vacía = el otro de `LLM_PROVEEDORES_PERMITIDOS` con llave; nunca `simulado`. Solo se usa en proyectos con aceptación compuesta (`claude+gemini`), ADR-0014 | No | `.env` local, Render |
| `LLM_MAX_TOKENS_POR_ANALISIS` | Tope de tokens por análisis (RNF-05) | No | `.env` local, Render |
| `LLM_PROVIDER_TIMEOUT_SECONDS` | Segundos de espera al proveedor del modelo antes de avisar (RNF-12) | No | `.env` local, Render |
| `REGLA_MAX_TOKENS_ENTRADA` | Tokens de entrada estimados (4 caracteres por token) que «Probar una regla ahora» manda al modelo (SP6-A25); vacía o inválida = 50000 | No | `.env` local, Render |
| `LLM_CUOTA_DIARIA_POR_USUARIO` | Consultas al modelo por usuario y día, hora de México (RN-04, SP3-A08); 0 = ninguna | No | `.env` local, Render |
| `SENTINELS_MAX_ZIP_SIZE_BYTES` | Tamaño máximo del zip (SP3-A04); valor provisional: 5242880 (5 MB) | No | `.env` local, Render |
| `SENTINELS_MAX_FILES` | Máximo de archivos por zip; valor provisional: 200 | No | `.env` local, Render |
| `SENTINELS_MAX_UNCOMPRESSED_BYTES` | Máximo descomprimido; valor provisional: 20971520 (20 MB) | No | `.env` local, Render |
| `SENTINELS_MAX_RATIO` | Razón máxima de compresión (zip bomba); valor provisional: 100 | No | `.env` local, Render |
| `SANDBOX_ENABLED` | `false` = la ejecución de código analizado queda desactivada (ADR-0003) | No | `.env` local, Render |



## Modelo de lenguaje (ADR-0005)

- Proveedor: Gemini, en su capa gratuita. Modelo inicial: Gemini 3.5 Flash-Lite.
- Para pruebas automáticas (CI) y desarrollo sin red se usa el proveedor simulado (`LLM_PROVEEDOR=simulado`), que no necesita llave ni gasta consultas. En Render queda en `simulado` mientras el equipo no decida usar Gemini en el servidor.
- Es una decisión provisional de configuración, registrada por quien responde de SP2-A10; los límites por minuto y por día son propios de cada cuenta y se consultan en Google AI Studio.
- Cada integrante que consulta al modelo usa una llave gratuita propia, sin tarjeta y sin activar pago, solo con el código sintético del corpus (RN-09). Nadie activa un plan de pago.
- La llave del servidor se crea con la cuenta del correo del equipo y se carga únicamente en el servicio de Render (Environment → Environment Variables). `LLM_API_KEY` **existe en Render** (SP3-A35.2); Render la muestra enmascarada y la captura de evidencia tiene el valor oculto.

## Respaldo de proveedor y diagnóstico (S043-P1, ADR-0014)

- Si el principal falla (400/401/403/404/429/5xx/529 tras su único reintento, o tiempo agotado), la misma consulta se intenta **una vez** con `LLM_PROVEEDOR_RESPALDO`, dentro de la misma reserva de la cuota.
- Solo pasa si la aceptación del proyecto lo incluye: con respaldo configurado la web ofrece aceptar `claude+gemini` (el texto dice que Gemini, capa gratuita, puede usar el código para mejorar sus modelos). Una aceptación `claude` sola sigue valiendo solo para Claude.
- Cada fallo del proveedor deja **una** línea `Fallo del proveedor de IA: proveedor=… modelo=… http_status=… tipo=… duracion_ms=… intentos=…` en el log de Render; nunca el cuerpo, el prompt ni la llave.
- `GET /health/ia` (solo administradores, caché de 5 min, no consume cuota) dice por proveedor `ok`, `falla` (con `http_status` y `tipo`) o `no_configurado`. `/health` no cambia.

## Reglas

1. `.env` está en `.gitignore`; solo se sube `.env.example`, sin valores.
2. Ninguna llave o contraseña se escribe en un commit, una captura, un mensaje del grupo ni este documento.
3. Una variable que empieza con `NEXT_PUBLIC_` queda visible en el navegador; nunca se usa para secretos.
4. `SUPABASE_SERVICE_ROLE_KEY`, `LLM_API_KEY` y `ANTHROPIC_API_KEY` solo existen en el servidor (`api/`).
5. Si una llave se expone, se revoca en su plataforma, se crea otra y se carga de nuevo en Render.
6. `NEXT_PUBLIC_SUPABASE_URL` y `NEXT_PUBLIC_SUPABASE_ANON_KEY` duplican para `web/` los valores de `SUPABASE_URL` y `SUPABASE_ANON_KEY`; nunca se copia `SUPABASE_SERVICE_ROLE_KEY` a la web.