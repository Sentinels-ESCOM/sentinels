# SP5-A10 · GitHub con tu cuenta: API y decisión

Autor: Juan José Valois Domínguez · Fecha: 25-oct-2026

## Estado de las subactividades

| Sub | Estado | Evidencia |
|---|---|---|
| A10.1 | Hecha a tiempo (jueves 22-oct) | `docs/decisiones/ADR-0010-github-con-cuenta.md`, integrado en `develop` en el PR #216 |
| A10.2 a A10.4 | Reasignadas a Luis Fernando Martínez González (decisión del líder, 24-oct) | Su PR #218 |
| A10.5 | **No hecha**: se reporta como hallazgo del sistema (abajo) | Captura `valois-github-app-privada-s5.png` |

## Hallazgo H-A10.5 · La GitHub App es privada y no se puede instalar desde otra cuenta

- **Qué se intentó (25-oct):** conectar GitHub para listar el repositorio privado de prueba con
  `GET /github/repos` en el `/docs` de Render (SP5-A10.5).
- **Qué se vio:** al abrir `github.com/apps/sentinels-escom` GitHub muestra «Sentinels ESCOM is a private GitHub
  App» y no ofrece el botón «Install». Una app privada solo la puede instalar la cuenta dueña (la del equipo con la
  que se registró), así que desde otra cuenta no se puede autorizar ningún repositorio y `GET /github/repos` no
  tiene nada que listar.
- **Captura:** ![GitHub App privada](valois-github-app-privada-s5.png)
- **Impacto:** lo que pidió la profesora el 20-oct («que yo me pueda loguear con mi usuario y vea mis proyectos»)
  no funciona para una cuenta ajena al equipo; tampoco se puede hacer la prueba de aceptación AC-S5-07 (SP5-A29)
  desde otra cuenta.
- **Propuesta:** hacer pública la app (GitHub → Settings → Developer settings → GitHub Apps → Sentinels ESCOM →
  «Make public»). No expone nada: cada cuenta sigue eligiendo qué repositorios autoriza al instalarla (ADR-0010).
  La otra opción es hacer la prueba con la cuenta del equipo dueña de la app.
- **A quién le toca:** Luis Fernando Martínez González (registró la app y administra sus ajustes).
- **Cuándo se cierra A10.5:** cuando la app se pueda instalar, con la captura de `GET /github/repos` respondiendo
  200 en Render con el repositorio privado de prueba y sin tokens.
