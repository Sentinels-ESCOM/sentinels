"""Validadores de esquemas del Sprint 9 para Sentinels (SP9-A02, RF-26).

Valida el reporte consolidado de análisis para exportación en JSON y PDF
contra `api/app/reporte.schema.json` y reglas de integridad de datos.
"""

from pathlib import Path
from typing import Any

from app.esquemas_s7 import _crear_validador

RUTA_ESQUEMA_REPORTE: Path = Path(__file__).resolve().parent / "reporte.schema.json"


class ReporteInvalido(ValueError):
    """El reporte de análisis no cumple el esquema formal o las reglas de integridad (RF-26)."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


_VALIDADOR_REPORTE = _crear_validador(RUTA_ESQUEMA_REPORTE)


def motivos_rechazo_reporte(datos: Any) -> list[str]:
    """Lista de motivos por los que el reporte no cumple el esquema o reglas de negocio."""
    if not isinstance(datos, dict):
        return ["El reporte debe ser un objeto JSON."]

    errores = sorted(_VALIDADOR_REPORTE.iter_errors(datos), key=lambda e: e.path)
    motivos = [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'reporte'}: {e.message}"
        for e in errores
    ]

    # Reglas de integridad (RF-25 / RF-26: conteos siempre coinciden con la lista de hallazgos)
    conteos = datos.get("conteos")
    hallazgos = datos.get("hallazgos")

    if isinstance(conteos, dict) and isinstance(hallazgos, list):
        total = conteos.get("total")
        if isinstance(total, int) and total != len(hallazgos):
            motivos.append(
                f"El total de conteos ({total}) no coincide con el número real de hallazgos ({len(hallazgos)})."
            )

        por_sev = conteos.get("por_severidad")
        if isinstance(por_sev, dict):
            suma_sev = sum(v for v in por_sev.values() if isinstance(v, int))
            if isinstance(total, int) and suma_sev != total:
                motivos.append(
                    f"La suma de severidades ({suma_sev}) no coincide con el total reportado ({total})."
                )

    return motivos


def validar_reporte(datos: Any) -> dict[str, Any]:
    """Valida el reporte contra `reporte.schema.json` y reglas de integridad.
    
    Lanza `ReporteInvalido` si no cumple. Devuelve el diccionario validado.
    """
    motivos = motivos_rechazo_reporte(datos)
    if motivos:
        raise ReporteInvalido(motivos)
    return datos
