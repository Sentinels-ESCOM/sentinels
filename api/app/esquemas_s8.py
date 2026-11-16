"""Validadores de esquemas del contrato v0.8 para el Sprint 8 (SP8-A13.2, RF-20, RF-35).

Los esquemas JSON viven únicamente en `api/app/ia/` (acuerdo v0.6, PR #241/#242).
"""

from pathlib import Path
from typing import Any

from app.esquemas_s7 import DIR_IA, DIR_MOTOR, _crear_validador, motivos_reglas_recomendacion

RUTA_ESQUEMA_ERROR: Path = DIR_IA / "error.schema.json"
RUTA_ESQUEMA_ALTERNATIVAS_V08: Path = DIR_IA / "alternativas-v08.schema.json"

CODIGOS_ERROR_API: tuple[str, ...] = (
    "sin_sesion",
    "sin_permiso",
    "no_encontrado",
    "entrada_invalida",
    "sin_aceptacion",
    "sin_cuota",
    "ia_intentos_agotados",
    "ia_no_responde",
    "entorno_no_disponible",
    "tiempo_agotado",
    "error_interno",
)


class ErrorApiInvalido(ValueError):
    """El cuerpo de error de la API no cumple el esquema {codigo, mensaje} del contrato v0.8."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


class AlternativasV08Invalida(ValueError):
    """La respuesta de alternativas v0.8 (con tiempos y descartadas) no cumple el contrato."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def verificar_sin_copias_en_motor_s8() -> None:
    """Verifica que los esquemas v0.8 vivan únicamente en `api/app/ia/` y nunca en `api/app/motor/`."""
    duplicados = [
        nombre
        for nombre in ("error.schema.json", "alternativas-v08.schema.json")
        if (DIR_MOTOR / nombre).exists()
    ]
    if duplicados:
        raise RuntimeError(
            "Los esquemas de IA deben vivir únicamente en api/app/ia/. "
            f"Se encontraron copias duplicadas en api/app/motor/: {', '.join(duplicados)}"
        )


_VALIDADOR_ERROR = _crear_validador(RUTA_ESQUEMA_ERROR)
_VALIDADOR_ALTERNATIVAS_V08 = _crear_validador(RUTA_ESQUEMA_ALTERNATIVAS_V08)


def _es_numero(valor: Any) -> bool:
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _es_entero_positivo(valor: Any) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= 1


def motivos_rechazo_error(datos: Any) -> list[str]:
    """Lista de motivos por los que un cuerpo de error no cumple {codigo, mensaje}."""
    if not isinstance(datos, dict):
        return ["El error de la API debe ser un objeto JSON con {codigo, mensaje}."]

    errores = sorted(
        _VALIDADOR_ERROR.iter_errors(datos),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    motivos = [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'error'}: {e.message}"
        for e in errores
    ]
    mensaje = datos.get("mensaje")
    if isinstance(mensaje, str) and not mensaje.strip():
        motivos.append("error.mensaje: el mensaje no puede estar vacío ni contener solo espacios.")
    return motivos


def validar_error(datos: Any) -> dict[str, Any]:
    """Valida que un error de la API cumpla {codigo, mensaje} con la lista cerrada de códigos."""
    motivos = motivos_rechazo_error(datos)
    if motivos:
        raise ErrorApiInvalido(motivos)
    return datos


def motivos_rechazo_tiempos(tiempos: Any, prefijo: str = "tiempos") -> list[str]:
    """Valida las reglas de negocio de `tiempos` (medido vs no medido, corridas vs mejora_pct)."""
    if tiempos is None:
        return []
    if not isinstance(tiempos, dict):
        return [f"{prefijo}: debe ser un objeto JSON o null."]

    motivos: list[str] = []
    estado = tiempos.get("estado")
    corridas = tiempos.get("corridas")
    mejora_pct = tiempos.get("mejora_pct")

    if mejora_pct is not None and not _es_entero_positivo(corridas):
        motivos.append(
            f"{prefijo}: sin corridas válidas (>= 1) no puede reportarse mejora_pct."
        )

    if estado == "medido":
        for campo in ("original_ms", "optimizada_ms"):
            val = tiempos.get(campo)
            if not _es_numero(val) or val < 0:
                motivos.append(f"{prefijo}.{campo}: cuando estado='medido' debe ser número >= 0.")
        if not _es_numero(mejora_pct):
            motivos.append(f"{prefijo}.mejora_pct: cuando estado='medido' debe ser número.")
        if not _es_entero_positivo(corridas):
            motivos.append(f"{prefijo}.corridas: cuando estado='medido' debe ser entero >= 1.")
    elif estado == "no medido":
        for campo in ("original_ms", "optimizada_ms", "mejora_pct", "corridas"):
            if tiempos.get(campo) is not None:
                motivos.append(
                    f"{prefijo}.{campo}: cuando estado='no medido' debe ser null (no se permiten cifras)."
                )
        motivo = tiempos.get("motivo")
        if not isinstance(motivo, str) or not motivo.strip():
            motivos.append(
                f"{prefijo}.motivo: cuando estado='no medido' el motivo es obligatorio y no vacío."
            )

    return motivos


def motivos_rechazo_alternativas_v08(datos: Any) -> list[str]:
    """Lista de motivos por los que la respuesta v0.8 de alternativas no cumple esquema o reglas."""
    if not isinstance(datos, dict):
        return ["La respuesta de alternativas v0.8 debe ser un objeto JSON."]

    errores = sorted(
        _VALIDADOR_ALTERNATIVAS_V08.iter_errors(datos),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    motivos = [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'alternativas_v08'}: {e.message}"
        for e in errores
    ]
    motivos.extend(motivos_reglas_recomendacion(datos))

    alternativas = datos.get("alternativas")
    if isinstance(alternativas, list):
        for idx, alt in enumerate(alternativas):
            if isinstance(alt, dict) and "tiempos" in alt:
                motivos.extend(motivos_rechazo_tiempos(alt.get("tiempos"), f"alternativas[{idx}].tiempos"))

    descartadas = datos.get("descartadas")
    if isinstance(descartadas, list):
        for idx, desc in enumerate(descartadas):
            if isinstance(desc, dict):
                motivo_desc = desc.get("motivo")
                if isinstance(motivo_desc, str) and not motivo_desc.strip():
                    motivos.append(f"descartadas[{idx}].motivo: no puede estar vacío.")

    return motivos


def validar_alternativas_v08(datos: Any) -> dict[str, Any]:
    """Valida que los datos cumplan el contrato v0.8 completo (tiempos, descartadas y reglas)."""
    motivos = motivos_rechazo_alternativas_v08(datos)
    if motivos:
        raise AlternativasV08Invalida(motivos)
    return datos
