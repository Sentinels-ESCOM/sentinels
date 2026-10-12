# SP2-A04 · Despliegue de la web y la API con HTTPS

Responsable: Juan José Valois Domínguez · Sprint 2 · RNF-10, RNF-13

## Resultado

| Componente | Plataforma | URL pública | Resultado |
|---|---|---|---|
| Web (`web/`, Next.js) | Vercel | https://sentinels-web-phi.vercel.app | Responde por HTTPS; HTTP se redirige a HTTPS |
| Servicio de análisis (`api/`, FastAPI) | Render (capa gratuita) | https://sentinels-gaa7.onrender.com | `GET /health` responde 200 por HTTPS; HTTP se redirige con 301 |

## Cuenta de Vercel

La cuenta se creó con el correo Gmail del equipo (completa lo pendiente de SP1-A14). La contraseña se entregó solo a Fer y no aparece en este documento ni en el repositorio.

## Procedimiento

### Web en Vercel

1. Desde `web/`: `npm i -g vercel`, `vercel login`, `vercel link` (proyecto nuevo `sentinels-web`; sin conectar Git, porque el repositorio es privado y pertenece a otro usuario).
2. `vercel --prod`. El despliegue quedó en estado Ready en 31 s.
3. En Settings → Deployment Protection se desactivó Vercel Authentication para que la producción sea pública y los revisores no reciban 401.

### API en Render

1. Web Service conectado al repositorio, con Root Directory `api`, runtime Python 3 y plan Free.
2. Build Command: `pip install -r requirements.txt`.
3. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
4. Health Check Path: `/health`. Variable `PYTHON_VERSION` con el valor `3.12.7`.
5. Despliegue inicial (First Deploy) del commit `0a9b31e`: estado Live, duración 43.7 s, 3-oct-2026 20:55:32 (hora de Ciudad de México).

## Verificación de HTTPS (RNF-13)

### API

```
curl.exe -i https://sentinels-gaa7.onrender.com/health
```
Resultado: `HTTP/1.1 200 OK`, `Content-Type: application/json`, cuerpo `{"status":"ok","version":"0.1.0"}`.

```
curl.exe -I http://sentinels-gaa7.onrender.com/health
```
Resultado: `HTTP/1.1 301 Moved Permanently` con `Location: https://sentinels-gaa7.onrender.com/health`.

### Web

```
curl.exe -I http://sentinels-web-phi.vercel.app
HTTP/1.0 308 Permanent Redirect
Location: https://sentinels-web-phi.vercel.app/
server: Vercel

curl.exe -I https://sentinels-web-phi.vercel.app
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
Server: Vercel
```
Resultado: la primera responde 308 con Location: https://sentinels-web-phi.vercel.app/; la segunda responde 200 con Strict-Transport-Security activo


## Capturas (Sólo reporte de evidencia)

1. Vercel: despliegue en estado Ready con la URL de producción.
![alt text](evidencia2vercel.jpg)
2. Vercel: Settings → Domains, dominio con certificado válido.
![alt text](image.png)
3. Vercel: Deployment Protection con Vercel Authentication desactivado.
![alt text](image-1.png)
4. Terminal: `curl.exe` de la web (HTTP → redirección y HTTPS → 200).
![alt text](evidencia1powrshell.jpg)
5. Navegador: la web con el candado y la URL `https://sentinels-web-phi.vercel.app`.
![alt text](image-2.png)
6. Render: servicio en estado Live con los registros de `GET /health` 200 OK.
![alt text](evidencia4renderdespliegue.jpg)
7. Terminal: `curl.exe` de la API (HTTPS → 200 y HTTP → 301).
![alt text](evidencia5rendercurl.jpg)
## Observaciones

- Render en capa gratuita suspende el servicio tras 15 minutos sin uso; la primera petición después de ese tiempo tarda de 30 a 50 s. Las verificaciones se hicieron con el servicio activo.
- Los registros de Render muestran `404` para `GET /` y `GET /favicon.ico`: es el comportamiento esperado, porque la API solo define `/health`.

