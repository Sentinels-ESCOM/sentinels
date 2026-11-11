"""Punto de entrada de la API de Sentinels.

Regla que no se negocia: el código que el sistema analiza nunca se importa, evalúa ni ejecuta en
el proceso de la API; se trata solo como texto (CLAUDE.md, ADR-0001).
"""

import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.auth import MENSAJE_SERVICIO_EXTERNO
from app.guarda_esquemas import GuardaEsquemasMiddleware
from app.ia.candado import (
    cuota_diaria_desde_entorno,
    proveedor_configurado,
    tope_fallidas_desde_entorno,
)
from app.ia.factory import modelo_de_proveedor
from app.motor import VERSION_MOTOR
from app.rutas.aceptacion_ia import router as aceptacion_ia_router
from app.rutas.alternativas import router as alternativas_router
from app.rutas.analisis import router as analisis_router
from app.rutas.contexto_ia import router as contexto_ia_router
from app.rutas.carga import router as carga_router
from app.rutas.contexto import router as contexto_router
from app.rutas.correccion import router as correccion_router
from app.rutas.cuota import router as cuota_router
from app.rutas.editor import router as editor_router
from app.rutas.explicacion import router as explicacion_router
from app.rutas.github import router as github_router
from app.rutas.github_cuenta import router as github_cuenta_router
from app.rutas.inicio import router as inicio_router
from app.rutas.proyectos import router as proyectos_router
from app.rutas.reglas import router as reglas_router
from app.rutas.resumen import router as resumen_router
from app.supabase import ErrorSupabase

VERSION = "0.2.0"

# Se lee al arrancar: un valor negativo o no numérico detiene la API con un mensaje claro (SP3-A08).
CUOTA_DIARIA_POR_USUARIO = cuota_diaria_desde_entorno()
# Igual para el tope de consultas fallidas por día (S033-P2, CUOTA_TOPE_FALLIDAS; mínimo 1).
TOPE_FALLIDAS_POR_DIA = tope_fallidas_desde_entorno()

# Orígenes de la web que pueden llamar a la API desde el navegador (variable CORS_ORIGENES,
# separados por comas). Sin la variable: el desarrollo local y la web desplegada en Vercel.
ORIGENES_POR_DEFECTO = ["http://localhost:3000", "https://sentinels-web-phi.vercel.app"]


def origenes_permitidos() -> list[str]:
    crudo = os.environ.get("CORS_ORIGENES", "")
    elegidos = [o.strip() for o in crudo.split(",") if o.strip()]
    return elegidos or ORIGENES_POR_DEFECTO


app = FastAPI(title="Sentinels API", version=VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_permitidos(),
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Modelo-Preferido"],
)
app.add_middleware(GuardaEsquemasMiddleware)
app.include_router(proyectos_router)
app.include_router(carga_router)
app.include_router(contexto_router)
app.include_router(aceptacion_ia_router)
app.include_router(contexto_ia_router)
app.include_router(explicacion_router)
app.include_router(correccion_router)
app.include_router(alternativas_router)
app.include_router(analisis_router)
app.include_router(github_router)
app.include_router(github_cuenta_router)
app.include_router(cuota_router)
app.include_router(resumen_router)
app.include_router(reglas_router)
app.include_router(inicio_router)
app.include_router(editor_router)


@app.exception_handler(RequestValidationError)
async def datos_no_validos(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Todos los errores usan {"detail": "texto en español"} (contrato v0.2)."""
    campos = []
    for error in exc.errors():
        nombres = [parte for parte in error.get("loc", ())[1:] if isinstance(parte, str)]
        campos.append(nombres[0] if nombres else "cuerpo")
    unicos = ", ".join(dict.fromkeys(campos))
    return JSONResponse(status_code=422, content={"detail": f"Datos no válidos: {unicos}."})


@app.exception_handler(ErrorSupabase)
async def supabase_no_disponible(request: Request, exc: ErrorSupabase) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": MENSAJE_SERVICIO_EXTERNO})


@app.get("/health")
def health() -> dict:
    """Indica que el servicio está vivo y, para el inicio y el pie de la web (S033-P3), con qué corre.

    No toca Supabase ni el modelo ni Docker, y no devuelve ninguna llave: el proveedor y el modelo
    salen de la configuración (la misma regla que la fábrica) y el entorno aislado de
    SANDBOX_ENABLED (encendido solo con "true", igual que aislado.py). Que esté encendido no prueba
    que Docker responda.
    """
    proveedor = proveedor_configurado()
    return {
        "status": "ok",
        "version": VERSION,
        "motor": VERSION_MOTOR,
        "ia": {"proveedor": proveedor, "modelo": modelo_de_proveedor(proveedor)},
        "entorno_aislado": os.environ.get("SANDBOX_ENABLED", "false").strip().lower() == "true",
    }
