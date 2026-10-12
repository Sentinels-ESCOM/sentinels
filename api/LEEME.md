# api/ — servicio de análisis (Python 3.12 + FastAPI)

Esqueleto de SP2-A12. Hoy expone un solo punto, `GET /health`. El contrato con los puntos de la capa
de IA está en `docs/insumos/sprint-02/toribio-api-v0-1.yaml` (OpenAPI v0.1; solo `/health` está
implementado).

Regla que no se negocia desde el primer archivo: el código que el sistema analiza **nunca** se
importa, evalúa ni ejecuta en el proceso de la API (ver `CLAUDE.md` y ADR-0001).

## Requisitos

- Python 3.12

## Preparar el entorno (una sola vez)

Desde la carpeta `api/`.

PowerShell (Windows):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Bash (macOS / Linux):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Comandos (desde `api/`, con el entorno activado)

| Qué | Comando |
|---|---|
| Levantar el servicio en local | `uvicorn app.main:app --reload --port 8000` |
| Probar que vive | `curl http://localhost:8000/health` → `{"status":"ok","version":"0.1.0"}` |
| Documentación interactiva | abrir `http://localhost:8000/docs` |
| Pruebas | `pytest` |
| Lint | `ruff check .` |

## Archivos

| Ruta | Para qué |
|---|---|
| `app/main.py` | aplicación FastAPI y `GET /health` |
| `tests/test_health.py` | pruebas de `/health` |
| `requirements.txt` | dependencias (ejecución y pruebas) |
| `pyproject.toml` | configuración de pytest y ruff |

## El corpus no se recoge

`api/tests/corpus/` (cuando exista) contiene código peligroso a propósito. `pyproject.toml` lo excluye
de pytest y de ruff. En CI se agrega además `--ignore=tests/corpus` (SP2-A13).