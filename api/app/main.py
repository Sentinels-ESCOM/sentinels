"""Punto de entrada de la API de Sentinels (SP2-A12)."""

from fastapi import FastAPI

from app.ia.candado import cuota_diaria_desde_entorno

# Se lee al arrancar: un valor negativo o no numérico detiene la API con un mensaje claro.
CUOTA_DIARIA_POR_USUARIO = cuota_diaria_desde_entorno()

app = FastAPI(title="Sentinels API", version="0.1.0")


@app.get("/health")
def health() -> dict:
    """Indica que el servicio está vivo."""
    return {"status": "ok", "version": "0.1.0"}