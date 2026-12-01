"""Guardado de archivos de un proyecto (SP3-A01 y A03). Lo comparte la carga por GitHub (A02).

Regla que no se negocia: el código del usuario se trata solo como texto. Aquí nunca se importa,
se evalúa ni se ejecuta, y el zip se lee en memoria sin extraerse al disco.
"""

import io
import os
import zipfile

from app.auth import Sesion
from app.supabase import ClienteSupabase


def limite_zip() -> int:
    """Mismo límite y misma variable que usa validar_zip."""
    return int(os.getenv("SENTINELS_MAX_ZIP_SIZE_BYTES", str(5 * 1024 * 1024)))


def texto_seguro(bruto: bytes) -> str:
    """Bytes a texto: UTF-8 con reemplazo y sin bytes nulos (la base no los admite)."""
    return bruto.decode("utf-8", errors="replace").replace("\x00", "")


def leer_contenidos(datos: bytes, rutas: list[str]) -> dict[str, str]:
    """Lee en memoria el texto de cada ruta de un zip que ya pasó validar_zip."""
    tope = int(os.getenv("SENTINELS_MAX_UNCOMPRESSED_BYTES", str(20 * 1024 * 1024)))
    contenidos: dict[str, str] = {}
    with zipfile.ZipFile(io.BytesIO(datos)) as zf:
        for ruta in rutas:
            with zf.open(ruta) as archivo:
                bruto = archivo.read(tope + 1)
            if len(bruto) > tope:
                raise ValueError(f"{ruta} excede el tamaño permitido")
            contenidos[ruta] = texto_seguro(bruto)
    return contenidos


def guardar_archivos(
    supabase: ClienteSupabase,
    sesion: Sesion,
    proyecto_id: str,
    archivos: list[dict],
    contenidos: dict[str, str],
    origen: str | None = None,
) -> list[dict]:
    """Reemplaza el código del proyecto y devuelve la lista (ruta, lineas, analizable).

    S033-P4: antes de reemplazar registra la carga (registrar_carga_codigo): guarda el `origen`
    (nombre del .zip, owner/repo de GitHub o nombre del archivo pegado) y sube la versión del código
    si ya había archivos, para que un editor abierto con la versión anterior no pise lo cargado (409).
    """
    supabase.registrar_carga_codigo(sesion.token, proyecto_id, origen)
    unicos = {a["ruta"]: a for a in archivos}  # si una ruta se repite, gana la última
    filas = [
        {
            "ruta": ruta,
            "lineas": a["lineas"],
            "analizable": a["analizable"],
            "contenido": contenidos.get(ruta, ""),
        }
        for ruta, a in unicos.items()
    ]
    supabase.reemplazar_archivos(sesion.token, sesion.usuario_id, proyecto_id, filas)
    return [
        {"ruta": f["ruta"], "lineas": f["lineas"], "analizable": f["analizable"]} for f in filas
    ]
