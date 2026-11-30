from __future__ import annotations

import io
import logging
import os
import zipfile
from dataclasses import dataclass
from pathlib import PurePosixPath

registro_log = logging.getLogger(__name__)

MENSAJE_ZIP_ILEGIBLE = "No se pudo leer el archivo ZIP."


@dataclass
class ResultadoValidacion:
    aceptado: bool
    archivos: list[dict]
    motivo: str | None


def validar_zip(datos: bytes) -> ResultadoValidacion:
    SENTINELS_MAX_ZIP_SIZE_BYTES = int(os.getenv("SENTINELS_MAX_ZIP_SIZE_BYTES") or 5 * 1024 * 1024)
    SENTINELS_MAX_FILES = int(os.getenv("SENTINELS_MAX_FILES") or 200)
    SENTINELS_MAX_UNCOMPRESSED_BYTES = int(
        os.getenv("SENTINELS_MAX_UNCOMPRESSED_BYTES") or 20 * 1024 * 1024
    )
    SENTINELS_MAX_RATIO = int(os.getenv("SENTINELS_MAX_RATIO") or 100)

    if len(datos) > SENTINELS_MAX_ZIP_SIZE_BYTES:
        return ResultadoValidacion(
            aceptado=False,
            archivos=[],
            motivo=f"El archivo supera el límite de {SENTINELS_MAX_ZIP_SIZE_BYTES} bytes.",
        )

    archivos = []
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as zf:
            infolist = zf.infolist()

            if len(infolist) > SENTINELS_MAX_FILES:
                return ResultadoValidacion(
                    aceptado=False,
                    archivos=[],
                    motivo=f"Demasiados archivos en el ZIP (máximo {SENTINELS_MAX_FILES}).",
                )

            total_uncompressed = sum(info.file_size for info in infolist)
            if total_uncompressed > SENTINELS_MAX_UNCOMPRESSED_BYTES:
                return ResultadoValidacion(
                    aceptado=False,
                    archivos=[],
                    motivo=f"El tamaño descomprimido supera el límite de {SENTINELS_MAX_UNCOMPRESSED_BYTES} bytes.",
                )

            if len(datos) > 0 and (total_uncompressed / len(datos)) > SENTINELS_MAX_RATIO:
                return ResultadoValidacion(
                    aceptado=False,
                    archivos=[],
                    motivo="El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).",
                )

            for info in infolist:
                if info.is_dir():
                    continue

                partes = PurePosixPath(info.filename.replace("\\", "/")).parts
                if (
                    info.filename.startswith(("/", "\\"))
                    or ":" in info.filename
                    or ".." in partes
                ):
                    return ResultadoValidacion(
                        aceptado=False,
                        archivos=[],
                        motivo="El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).",
                    )

                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    return ResultadoValidacion(
                        aceptado=False,
                        archivos=[],
                        motivo="El ZIP contiene enlaces simbólicos.",
                    )

                if (info.compress_size > 0 and (info.file_size / info.compress_size) > SENTINELS_MAX_RATIO) or (
                    info.compress_size == 0 and info.file_size > 0
                ):
                    return ResultadoValidacion(
                        aceptado=False,
                        archivos=[],
                        motivo="El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).",
                    )

                ext = os.path.splitext(info.filename)[1].lower()
                nombre_base = os.path.basename(info.filename.replace("\\", "/")).lower()
                if ext in {".exe", ".dll", ".so", ".pyc", ".bin"}:
                    return ResultadoValidacion(
                        aceptado=False,
                        archivos=[],
                        motivo=f"Extensión prohibida encontrada: {ext}.",
                    )

                analizable = False
                lineas = 0

                with zf.open(info) as f:
                    chunks = []
                    total_leido = 0
                    tiene_byte_nulo = False

                    while True:
                        chunk = f.read(8192)
                        if not chunk:
                            break
                        if b"\x00" in chunk:
                            tiene_byte_nulo = True
                            break
                        total_leido += len(chunk)
                        if total_leido > info.file_size:
                            return ResultadoValidacion(
                                aceptado=False,
                                archivos=[],
                                motivo="El archivo excede su tamaño declarado.",
                            )
                        chunks.append(chunk)

                    if tiene_byte_nulo:
                        return ResultadoValidacion(
                            aceptado=False,
                            archivos=[],
                            motivo="Se ha detectado contenido binario no permitido.",
                        )

                    contenido = b"".join(chunks)
                    try:
                        texto = contenido.decode("utf-8")
                        lineas = len(texto.splitlines())
                        if ext == ".py" or nombre_base == "requirements.txt":
                            analizable = True
                    except UnicodeDecodeError:
                        if ext == ".py":
                            return ResultadoValidacion(
                                aceptado=False,
                                archivos=[],
                                motivo="El archivo Python no es texto válido (UTF-8).",
                            )
                        lineas = 0
                        analizable = False

                archivos.append({
                    "ruta": info.filename,
                    "lineas": lineas,
                    "analizable": analizable,
                })

        return ResultadoValidacion(aceptado=True, archivos=archivos, motivo=None)
    except zipfile.BadZipFile:
        return ResultadoValidacion(aceptado=False, archivos=[], motivo="El archivo no es un ZIP válido.")
    except Exception as e:  # noqa: BLE001
        # S042-P2.1: el detalle va al registro; al cliente, un texto fijo (antes salía el texto
        # crudo de la excepción, por ejemplo con un zip marcado como cifrado).
        registro_log.warning("No se pudo leer un ZIP: %s: %s", type(e).__name__, e)
        return ResultadoValidacion(aceptado=False, archivos=[], motivo=MENSAJE_ZIP_ILEGIBLE)

