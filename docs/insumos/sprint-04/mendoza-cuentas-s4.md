# SP4-A16 · Pantallas de cuentas · Jorge Samuel Mendoza Domínguez (Yorch)

Rama: `feat/plataforma/cuentas-web-s4` · PR: #[número del PR de A16] (integrado en `develop`)
Evidencias: despliegue de Vercel de `develop`, https://sentinels-web-phi.vercel.app
Cuenta de prueba usada en las capturas: `[cuenta de prueba]` (correos tapados en las imágenes).

## Resumen de estado
| Subactividad | Estado |
|---|---|
| A16.1 Borrar proyecto | **PARCIAL**, causa documentada abajo |
| A16.2 Módulo `errores-auth.ts` | CUMPLIDA |
| A16.3 Pruebas con `npm test` | CUMPLIDA |
| A16.4 Pantallas con tokens y componentes de A23 | CUMPLIDA |
| A16.5 Lint, build y este documento | CUMPLIDA |

## A16.1 · "Borrar proyecto" desde la lista de Diego
- Cambio: `web/src/app/proyectos/page.tsx` y `web/src/components/boton-borrar-proyecto.tsx`, con confirmación y llamada a `DELETE /proyectos/{id}`. Commit `17615f2` en la rama [hash en `develop`: verificar con `git log`].
- Estado: **PARCIAL**.
- Causa: la pantalla de creación de proyectos no permite crear proyectos desde la cuenta de prueba. Al enviar el formulario, la API responde `422 "Datos no válidos: cuerpo."` (verificado el 17-oct con la API local y la desplegada). Sin proyectos creados no hay nada que borrar desde la interfaz, así que las evidencias de borrado no se pueden tomar. La creación de proyectos pertenece a otra actividad aún no integrada.
- Pendientes de A16.1 (requieren proyectos creados):
  - Captura de proyecto en la lista → confirmación → lista sin el proyecto: [pendiente].
  - Prueba de dos cuentas (la cuenta B no puede borrar un proyecto de la cuenta A): [pendiente].
  - Prueba con la API apagada (mensaje claro en español, sin datos falsos): [pendiente].
- [OPCIONAL, si se usa]: proyecto de prueba creado con `POST /proyectos` desde `/docs` de la API desplegada, con la cuenta de prueba. La captura de borrado se toma sobre ese proyecto.

## A16.2 · Módulo `errores-auth.ts` compartido
- Cambio: `web/src/lib/errores-auth.ts`, usado por registro, entrada, recuperación y contraseña nueva. Commit `3833271` [hash en `develop`: verificar].
- Estado: **CUMPLIDA**.
- Evidencia (Vercel de `develop`, `/entrar`): la alerta muestra *"Correo o contraseña incorrectos, intenta de nuevo."*, sin código del proveedor.
  - Captura: [`docs/insumos/sprint-04/capturas-a16/entrar-error.png`].

## A16.3 · Pruebas con `npm test`
- Cambio: Vitest y script `npm test` en `web/`; pruebas en `web/src/lib/errores-auth.test.ts`. Commits `cbd7e5a` y `38b880c` [hashes en `develop`: verificar].
- Estado: **CUMPLIDA**.
- Resultado: `15 passed (15)`. Un caso por código, el genérico, y casos que demuestran que el código crudo del proveedor nunca se muestra.

## A16.4 · Pantallas de cuentas con componentes y tokens de A23
- Cambio: `web/src/components/auth-form.tsx` y `web/src/components/password-recovery-form.tsx`. Commit `c99e46b` [hash en `develop`: verificar].
- Estado: **CUMPLIDA**.
- Verificación: grep de `zinc-|slate-|cyan-|indigo-|text-white|bg-white|#|rgb\(|dark:` sin coincidencias en las cuatro pantallas. `npm run contraste`: 166 aprobados, 0 reprobados.
- Capturas en Vercel (modo oscuro, correos tapados):
  - `/registro`: [`capturas-a16/registro.png`]
  - `/entrar`: [`capturas-a16/entrar.png`]
  - `/recuperar`: [`capturas-a16/recuperar.png`]
  - `/nueva-contrasena`: [`capturas-a16/nueva-contrasena.png`]

## A16.5 · Lint, build y este documento
- Validación en el PR #[número]: `npm run lint` sin errores, `npm run build` con las 12 rutas generadas, `npm test` con 15 pruebas en verde.
- Estado: **CUMPLIDA**.

## Nota para la revisión
A16.1 queda con la causa documentada, según el LEEME, porque depende de la creación de proyectos, que no está integrada. Cuando esa parte se integre, la prueba de borrado de dos cuentas y la de API apagada se completan en un commit posterior a este documento.