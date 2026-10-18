# SP4-A17 · Evidencias de CI · Jorge Samuel Mendoza Domínguez (Yorch)

Rama: `feat/plataforma/ci-sprint4` · PR: #130 (hacia `develop`)

## A17.1 · CI corre `npm ci`, lint, build y test en `web/`
- Cambio: `.github/workflows/ci.yml`, job **Web (lint, build y test)**, con `working-directory: web` y los pasos `npm ci`, `npm run lint`, `npm run build` y `npm test`.
- Evidencia: corrida verde del PR #130.
  - Liga: https://github.com/luisfernandomtzg/sentinels/actions/runs/39074013458/job/117517306512\?pr\=130

## A17.2 · `pytest -q` sin rojos por red en Windows
- Estado: **CUMPLIDA** (pendiente de revisión de Jess sobre `pyproject.toml`).
- Equipo: laptop con Windows, clone de `feat/plataforma/ci-sprint4`.
- Comando: `cd api` · `pytest -q`.
- Resultado: `249 passed, 1 warning`, 0 fallas. El warning es de deprecación de Starlette (httpx), no de red.
- Cambio necesario: `api/pyproject.toml`, `addopts` pasó de `--disable-socket --allow-unix-socket` a `--allow-unix-socket --allow-hosts=127.0.0.1,::1`. El bloqueo total impedía el canal interno de asyncio (ProactorEventLoop) en Windows. La red externa sigue bloqueada, verificado con una prueba temporal que no se commiteó.
- Commit: `9d07e97` 
- Captura: `docs/insumos/sprint-04/capturas-a17/pytest-windows.png`

## A17.3 · Reglas en `docs/convenciones.md`
- Cambio: sección "Regla de integración" (conflictos en la rama del autor y en su computadora, nunca en el editor web de GitHub; integración solo con CI verde; integradores Luis Fernando Martínez González o Jorge (Yorch)).
- Nota: se quitó la cláusula "o la persona designada por el coordinador del momento", porque el LEEME fija a Luis o Yorch. Pendiente de confirmación de Luis.

## A17.4 · Corrida verde y corrida roja a propósito de `web/`
- Verde (PR #130, checks pasando): https://github.com/luisfernandomtzg/sentinels/actions/runs/39074013458/job/117517306512\?pr\=130
- Roja (PR #131, draft, prueba `web/src/lib/prueba-roja.test.ts`; falla en el paso **Run npm test**, con `1 failed | 15 passed`): https://github.com/luisfernandomtzg/sentinels/actions/runs/39074856582/job/117519773300\?pr\=131
- El PR #131 se cerró sin integrar y su rama se borró.

## A17.5 · CI también en `push` a `develop`
- Estado: **CUMPLIDA**, se completa al integrar el PR #130.
- Liga de la corrida disparada por el merge: https://github.com/luisfernandomtzg/sentinels/actions/runs/39079843012
- Commit: `24758a0`
- Resultado: evento `push`, rama `develop`, terminada en verde, no cancelada.

