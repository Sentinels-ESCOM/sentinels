# SP6-A16 · Arrastre de SP5-A10.5: la lista de GitHub en Render

Autor: Juan José Valois Domínguez (Plataforma) · Fecha: 31-oct-2026

## Estado de las subactividades

| Sub | Estado | Evidencia |
|---|---|---|
| SP6-A16.1 | Hecha | `valois-github-s6-2.png`: `/docs` en Render, `GET /github/repos` responde 200 con el repositorio privado de prueba, sin tokens |
| SP6-A16.2 | Hecha | Este archivo |

## Qué se probó

- **Servicio:** API desplegada en Render, `https://sentinels-gaa7.onrender.com/docs`.
- **Ruta:** `GET /github/repos`, que devuelve solo los repositorios que el usuario eligió para la GitHub App
  «Sentinels ESCOM» (ADR-0010, SP5-A10).
- **Sesión:** token de Supabase de la cuenta con la que se hizo la prueba, puesto en «Authorize» del `/docs`. El token no
  aparece en este archivo ni en las capturas.
- **Conexión:** la app se instaló desde la web en Vercel («Conectar GitHub», pestaña «Repositorio GitHub (RF-04)»),
  con el repositorio de prueba `Acerina014/pruebasparasentinels` elegido. Ya se puede instalar desde una cuenta ajena a
  la dueña de la app, que era el hallazgo H-A10.5 del Sprint 5.

## Corridas

### Corrida 1 · 31-oct-2026, 14:22 (hora del centro de México; 20:22:25 GMT según la cabecera `date`)

Respuesta 200. La conexión funciona, pero el repositorio de prueba todavía era público, así que esta corrida no cubre
A16.1.

```json
[
  { "nombre": "Acerina014/Acerina014", "privado": false, "actualizado": "2026-10-09T03:56:10Z" },
  { "nombre": "Acerina014/dream-football-team", "privado": false, "actualizado": "2026-01-07T08:12:46Z" },
  { "nombre": "Acerina014/pruebasparasentinels", "privado": false, "actualizado": "2026-10-11T00:40:05Z" }
]
```

![Corrida 1: GET /github/repos con repositorios públicos](valois-github-s6-1.png)

### Corrida 2 · 31-oct-2026, 14:28 (hora del centro de México; 20:28:18 GMT según la cabecera `date`)

`Acerina014/pruebasparasentinels` se cambió a privado en GitHub y la ruta se volvió a ejecutar. Respuesta 200; el
repositorio aparece con `"privado": true`. Esta corrida es la evidencia de SP6-A16.1.

```json
[
  { "nombre": "Acerina014/Acerina014", "privado": false, "actualizado": "2026-10-09T03:56:10Z" },
  { "nombre": "Acerina014/dream-football-team", "privado": false, "actualizado": "2026-01-07T08:12:46Z" },
  { "nombre": "Acerina014/pruebasparasentinels", "privado": true, "actualizado": "2026-10-31T20:27:36Z" }
]
```

![Corrida 2: GET /github/repos con el repositorio privado de prueba](valois-github-s6-2.png)

## Notas

- Las capturas muestran la barra de direcciones y no están editadas. El cuadro «Curl» del `/docs`, que lleva el token,
  quedó fuera de la vista.
- Hay que dar de baja la sesión usada en la prueba («Salir» en la web) para que su token no se pueda renovar.
- Cambios a la API: ninguno, como pide la actividad.
