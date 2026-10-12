# Entornos — Sentinels

**La lista oficial de variables es `.env.example` (raíz del repositorio).** Este documento solo describe para qué sirve cada una; si hay diferencias, manda `.env.example`.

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
La plantilla y lista oficial está en `.env.example` (raíz del repositorio).

| Variable | Qué es | Secreta | Dónde vive |
|---|---|---|---|
| `SUPABASE_URL` | Dirección del proyecto de Supabase | No | `.env` local, Vercel y Render |
| `SUPABASE_ANON_KEY` | Llave pública de Supabase (sujeta a RLS) | No | `.env` local, Vercel y Render |
| `NEXT_PUBLIC_SUPABASE_URL` | Dirección del proyecto de Supabase para el cliente web | No | `.env` local de `web/` y Vercel |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Llave pública de Supabase para el cliente web (sujeta a RLS) | No | `.env` local de `web/` y Vercel |
| `NEXT_PUBLIC_API_URL` | URL base de la API consumida por la web | No | `.env` local de `web/` y Vercel |
| `SUPABASE_SERVICE_ROLE_KEY` | Llave de servicio de Supabase; salta RLS | **Sí** | `.env` local de `api/` y Render. Jamás en `web/`, Vercel ni el navegador |
| `LLM_PROVEEDOR` | Proveedor del modelo de lenguaje (`gemini` o `simulado`) | No | `.env` local y Render |
| `LLM_MODELO` | Modelo que consulta la capa de IA | No | `.env` local y Render |
| `LLM_API_KEY` | Llave del proveedor del modelo | **Sí** | `.env` local de quien la usa y Render. Jamás en el repositorio, capturas ni mensajes |
| `LLM_MAX_TOKENS_POR_ANALISIS` | Tope de tokens por análisis (RNF-05) | No | `.env` local y Render |
| `LLM_PROVIDER_TIMEOUT_SECONDS` | Segundos máximos de espera al proveedor antes de devolver el aviso de IA no disponible (RNF-12) | No | `.env` local y Render |
| `LLM_CUOTA_DIARIA_POR_USUARIO` | Consultas al modelo por usuario y día, contado en hora de la Ciudad de México (RN-04). Default 20; `0` = ninguna consulta; negativo o no numérico impide arrancar la API | No | `.env` local y Render |
| `SANDBOX_ENABLED` | `false` = la ejecución de código analizado queda desactivada (ADR-0003) | No | `.env` local y Render |

Valores actuales en Render: `LLM_PROVEEDOR=simulado`, `LLM_MODELO=gemini-3.5-flash-lite`, `LLM_MAX_TOKENS_POR_ANALISIS=5120`, `LLM_PROVIDER_TIMEOUT_SECONDS=30`. `LLM_API_KEY` queda sin crear hasta que se decida la llave del servidor con Fer.

## Modelo de lenguaje (ADR-0005)

- Proveedor: Gemini, en su capa gratuita. Modelo inicial: Gemini 3.5 Flash-Lite.
- Para pruebas automáticas (CI) y desarrollo sin red se usa el proveedor simulado (`LLM_PROVEEDOR=simulado`), que no necesita llave ni gasta consultas.
- Es una decisión provisional de configuración, registrada por quien responde de SP2-A10; los límites por minuto y por día son propios de cada cuenta y se consultan en Google AI Studio.
- Cada integrante que consulta al modelo usa una llave gratuita propia, sin tarjeta y sin activar pago, solo con el código sintético del corpus (RN-09). Nadie activa un plan de pago.
- La llave del servidor se crea con la cuenta del correo del equipo y se carga únicamente en el servicio de Render (Environment → Environment Variables). Render la muestra enmascarada.

## Reglas

1. `.env` está en `.gitignore`; solo se sube `.env.example`, sin valores.
2. Ninguna llave o contraseña se escribe en un commit, una captura, un mensaje del grupo ni este documento.
3. Una variable que empieza con `NEXT_PUBLIC_` queda visible en el navegador; nunca se usa para secretos.
4. `SUPABASE_SERVICE_ROLE_KEY` y `LLM_API_KEY` solo existen en el servidor (`api/`).
5. Si una llave se expone, se revoca en su plataforma, se crea otra y se carga de nuevo en Render.
6. `NEXT_PUBLIC_SUPABASE_URL` y `NEXT_PUBLIC_SUPABASE_ANON_KEY` duplican para `web/` los valores de `SUPABASE_URL` y `SUPABASE_ANON_KEY`; nunca se copia `SUPABASE_SERVICE_ROLE_KEY` a la web.