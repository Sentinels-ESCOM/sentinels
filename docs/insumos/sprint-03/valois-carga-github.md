# SP3-A02 · Carga por URL de repositorio público de GitHub (RF-04)

**Autor:** Valois · **Rama:** `feat/plataforma/carga-github` · **Sprint 3**

## Resumen

`POST /proyectos/{id}/github` recibe `{url}`, descarga el zip de la rama por defecto con la API pública de GitHub (sin `git clone` y sin ejecutar nada), lo pasa por `validar_zip` (A04) con los mismos límites y guarda lo aceptado con `guardar_archivos` en la tabla `archivos` de Supabase con el token del usuario, para que aplique RLS.

Archivos del cambio:

- `api/app/ingesta/github.py`: valida la URL y descarga el zip (tope de tamaño, 15 s de espera).
- `api/app/rutas/github.py`: el endpoint.
- `api/app/main.py`: registro del router.
- `api/app/supabase.py`: método `guardar_archivos`.
- `api/tests/test_github.py`, `api/tests/test_github_ruta.py`, `api/tests/conftest.py`: pruebas con GitHub y Supabase simulados.

## Subactividades

| Sub | Estado | Evidencia |
|---|---|---|
| A02.1 | Hecha | Captura 1 (caso válido) y `api/app/ingesta/github.py`: solo acepta `https://github.com/Acerina014/pruebasparasentinels.git` y usa dos GET a la API pública |
| A02.2 | Hecha | Captura 1 (archivos guardados) y captura 4 (zip rechazado por `validar_zip`) |
| A02.3 | Hecha | Capturas 2 y 3 (422 con mensaje); el 503 por GitHub caído se prueba en `test_github_caido_503` |
| A02.4 | Hecha | Salida de `pytest` y capturas 1 a 4 |

## A02.4 · Pruebas automáticas (sin red)

Comando, desde `api/`:

```
python -m pytest -v
```

Resultado de las pruebas de esta actividad:

![alt text](evidenciapytestcompleto1.jpg)
![alt text](evidenciapytestcompleto2.jpg)
![alt text](evidenciapytestcompleto3.jpg)


Suite completa: **95 passed, 1 warning**. El aviso es de `httpx` en `starlette.testclient` y no afecta.

Estas pruebas no usan red: la respuesta de GitHub se simula con `httpx.MockTransport` y, en el endpoint, con un reemplazo de `descargar_zip_github`.

## Prueba manual real (API local contra Supabase PRUEBAS)

Preparación: API local con `uvicorn app.main:app --port 8000`, sesión de una cuenta de pruebas y un proyecto nuevo por cada caso (la tabla `archivos` tiene `unique (proyecto_id, ruta)`). Las capturas no muestran correos, llaves ni tokens.

Comando usado:

```
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/proyectos/$($p.id)/github" -Headers $h -ContentType "application/json" -Body '{"url":"<url>"}' | ConvertTo-Json -Depth 5
```

### Captura 1 · Caso válido
URL: `https://github.com/<dueño>/<repo>` (repo público pequeño con un `.py` y un `README.md`).
Resultado esperado: 200 con la lista de archivos; el `.py` sale con `analizable: true` y su conteo de líneas, y el README con `analizable: false`.

![alt text](evidenciasp3contenidovalido.jpg)

![alt text](evidenciasp3urlrepo.jpg)

### Captura 2 y 3 · URL inválida/Repo inexistente
URL: `https://gitlab.com/o/r` → 422 con `motivo` («La URL debe tener la forma https://github.com/<dueño>/<repo>.»).
URL: `https://github.com/<dueño>/repo-que-no-existe-123` → 422 con `motivo` («El repositorio no existe o no es público.»).

![alt text](evidenciasp3urlinvalida.jpg)


### Captura 4 · Zip rechazado por la validación
URL: `https://github.com/Acerina014/dream-football-team.git` → 422:

```
{"detail":{"motivo":"Se ha detectado contenido binario no permitido."}}
```

Muestra que la carga por GitHub aplica las mismas reglas que la carga por zip.

![alt text](evidenciasp3contenidonovalido.jpg)

## Observaciones para el equipo

- **Binarios:** un repo con cualquier archivo binario (por ejemplo imágenes) se rechaza completo, porque así lo hace `validar_zip`. A04.3 dice que los archivos que no son de texto se listan como «no analizado» sin rechazar el zip. Se avisa a Mau; este endpoint no necesita cambios si lo ajustan.
- **Prefijo de rutas:** las rutas guardadas llevan el prefijo que pone GitHub en su zip (`<dueño>-<repo>-<sha>/`).
- **Repetir la carga:** cargar el mismo repo dos veces en el mismo proyecto falla en el segundo intento por `unique (proyecto_id, ruta)` y la API responde 503 genérico.
- **Límite de GitHub:** sin token, GitHub limita a 60 consultas por hora por IP; si se agota, la API responde 503 con el mensaje «GitHub limitó las consultas».

## No incluye

- Repositorios privados.
- Ramas distintas de la principal (se descarga la rama por defecto).
- El análisis del código (Sprint 4) ni la pantalla de carga (A16).

