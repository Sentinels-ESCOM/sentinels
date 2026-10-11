# SP3-A34 — CI con lo nuevo y ligas de las dos corridas (cierra SP2-A13)

**Responsable:** Jorge Samuel Mendoza Domínguez (Plataforma)
**Rama:** `feat/plataforma/ci-sprint3`
**Solicitud de integración (PR):** https://github.com/luisfernandomtzg/sentinels/pull/111

---

## SP3-A34.1 — Pruebas de la API sin corpus y sin red

El CI ejecuta `pytest` desde `api/` con dos condiciones:

- **No recoge ninguna ruta `api/tests/corpus*`.** El workflow usa `--ignore-glob='*/tests/corpus*'` y `api/tests/conftest.py` declara `collect_ignore_glob = ["corpus*"]`, de modo que la exclusión se comporta igual en local y en CI. El código del corpus no se ejecuta ni se importa.
- **Sin acceso a red.** Se agrega `pytest-socket==0.7.0` a `api/requirements.txt` (el manifiesto que instala el CI) y `api/pyproject.toml` activa `--disable-socket`. Se permiten únicamente sockets Unix locales (`--allow-unix-socket`), que asyncio y el `TestClient` de Starlette necesitan; ninguna conexión de red real queda permitida.

**Validación local (desde `api/`):**

- `pytest --collect-only`: 122 pruebas recogidas, sin rutas `corpus*`.
- `pytest`: 122 passed, 1 warning (deprecación de `httpx` en `starlette.testclient`).

---

## SP3-A34.2 — Ligas de las dos corridas

| Corrida | Qué demuestra | Liga |
|---|---|---|
| Verde | El CI pasa con la exclusión de `corpus*` y el bloqueo de red activos | https://github.com/luisfernandomtzg/sentinels/actions/runs/38095708400/job/114341043338?pr=111 |
| Roja, a propósito | El job de pytest marca el CI como fallido cuando una prueba falla | https://github.com/luisfernandomtzg/sentinels/actions/runs/38096050751/job/114342057781?pr=112 |

La corrida roja proviene del PR en borrador `[NO INTEGRAR] corrida roja SP3-A34`, que contiene una prueba mínima que falla intencionalmente (`api/tests/test_ci_roja.py`). Ese PR se cierra sin integrar y su prueba no entra a `develop`.

---

## Notas

- Quien ejecute las pruebas en local debe reinstalar las dependencias (`pip install -r api/requirements.txt`); sin `pytest-socket`, `pytest` rechaza la opción `--disable-socket`.
- Si en el futuro una prueba necesita red, debe resolverse con un doble de prueba (por ejemplo, `httpx.MockTransport`), no relajando el bloqueo.
