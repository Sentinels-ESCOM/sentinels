"""Punto de entrada de la API de Sentinels.

Regla que no se negocia: el código que el sistema analiza nunca se importa, evalúa ni ejecuta en
el proceso de la API; se trata solo como texto (CLAUDE.md, ADR-0001).
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.errores import registrar_manejadores_error
from app.guarda_esquemas import GuardaEsquemasMiddleware
from app.ia.candado import (
    cuota_diaria_desde_entorno,
    proveedor_configurado,
    tope_fallidas_desde_entorno,
)
from app.ia.factory import modelo_de_proveedor
from app.motor import VERSION_MOTOR
from app.rutas.aceptacion_ia import router as aceptacion_ia_router
from app.rutas.admin import router as admin_router
from app.rutas.alternativas import router as alternativas_router
from app.rutas.analisis import router as analisis_router
from app.rutas.contexto_ia import router as contexto_ia_router
from app.rutas.carga import router as carga_router
from app.rutas.contexto import router as contexto_router
from app.rutas.correccion import router as correccion_router
from app.rutas.cuota import router as cuota_router
from app.rutas.editor import router as editor_router
from app.rutas.explicacion import router as explicacion_router
from app.rutas.historial import router as historial_router
from app.rutas.github import router as github_router
from app.rutas.github_cuenta import router as github_cuenta_router
from app.rutas.inicio import router as inicio_router
from app.rutas.proyectos import router as proyectos_router
from app.rutas.reglas import router as reglas_router
from app.rutas.resumen import router as resumen_router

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


# Se leen al importar, igual que antes (cambiar CORS_ORIGENES pide reiniciar la API).
ORIGENES_CORS = origenes_permitidos()


class AplicacionSentinels(FastAPI):
    """FastAPI con CORS como la capa MÁS externa de todas (S042-P2, H2).

    `add_middleware` deja cualquier middleware por dentro del `ServerErrorMiddleware` de Starlette,
    que es quien responde el 500 de una excepción no prevista; y la guarda de esquemas responde su
    propio 500. Esas dos respuestas salían sin `Access-Control-Allow-Origin` y el navegador las
    mostraba como «No se pudo conectar con la API». Envolviendo la pila completa, toda respuesta
    (también esos 500) lleva las cabeceras de CORS.
    """

    def build_middleware_stack(self):
        return CORSMiddleware(
            super().build_middleware_stack(),
            allow_origins=ORIGENES_CORS,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "X-Modelo-Preferido"],
        )


app = AplicacionSentinels(title="Sentinels API", version=VERSION)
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
app.include_router(historial_router)
app.include_router(reglas_router)
app.include_router(inicio_router)
app.include_router(editor_router)
app.include_router(admin_router)
registrar_manejadores_error(app)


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
