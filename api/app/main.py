"""Punto de entrada de la API de Sentinels.

Regla que no se negocia: el código que el sistema analiza nunca se importa, evalúa ni ejecuta en
el proceso de la API; se trata solo como texto (CLAUDE.md, ADR-0001).
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.ia.candado import cuota_diaria_desde_entorno
from app.rutas.aceptacion_ia import router as aceptacion_ia_router
from app.rutas.contexto_ia import router as contexto_ia_router
from app.rutas.proyectos import router as proyectos_router

VERSION = "0.2.0"

# Se lee al arrancar: un valor negativo o no numérico detiene la API con un mensaje claro (SP3-A08).
CUOTA_DIARIA_POR_USUARIO = cuota_diaria_desde_entorno()

app = FastAPI(title="Sentinels API", version=VERSION)
app.include_router(proyectos_router)
app.include_router(aceptacion_ia_router)
app.include_router(contexto_ia_router)


@app.exception_handler(RequestValidationError)
async def datos_no_validos(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Todos los errores usan {"detail": "texto en español"} (contrato v0.2)."""
    campos = []
    for error in exc.errors():
        nombres = [parte for parte in error.get("loc", ())[1:] if isinstance(parte, str)]
        campos.append(nombres[0] if nombres else "cuerpo")
    unicos = ", ".join(dict.fromkeys(campos))
    return JSONResponse(status_code=422, content={"detail": f"Datos no válidos: {unicos}."})


@app.get("/health")
def health() -> dict:
    """Indica que el servicio está vivo."""
    return {"status": "ok", "version": VERSION}
