"""Punto de entrada de la API de Sentinels (SP2-A12)."""

from fastapi import FastAPI

app = FastAPI(title="Sentinels API", version="0.1.0")


@app.get("/health")
def health() -> dict:
    """Indica que el servicio está vivo."""
    return {"status": "ok", "version": "0.1.0"}