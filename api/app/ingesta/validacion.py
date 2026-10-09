from __future__ import annotations
import io
import os
import zipfile
from dataclasses import dataclass

@dataclass
class ResultadoValidacion:
    aceptado: bool
    archivos: list[dict]
    motivo: str | None

def validar_zip(datos: bytes) -> ResultadoValidacion:
    SENTINELS_MAX_ZIP_SIZE_BYTES = int(os.getenv("SENTINELS_MAX_ZIP_SIZE_BYTES", 5 * 1024 * 1024))
    SENTINELS_MAX_FILES = int(os.getenv("SENTINELS_MAX_FILES", 200))
    SENTINELS_MAX_UNCOMPRESSED_BYTES = int(os.getenv("SENTINELS_MAX_UNCOMPRESSED_BYTES", 20 * 1024 * 1024))
    SENTINELS_MAX_RATIO = int(os.getenv("SENTINELS_MAX_RATIO", 100))

    if len(datos) > SENTINELS_MAX_ZIP_SIZE_BYTES:
        return ResultadoValidacion(aceptado=False, archivos=[], motivo=f"El archivo supera el límite de {SENTINELS_MAX_ZIP_SIZE_BYTES} bytes.")

    archivos = []
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as zf:
            infolist = zf.infolist()
            
            if len(infolist) > SENTINELS_MAX_FILES:
                return ResultadoValidacion(aceptado=False, archivos=[], motivo="Demasiados archivos en el ZIP.")
            
            total_uncompressed = sum(info.file_size for info in infolist)
            if total_uncompressed > SENTINELS_MAX_UNCOMPRESSED_BYTES:
                return ResultadoValidacion(aceptado=False, archivos=[], motivo="El tamaño descomprimido supera el límite permitido.")

            for info in infolist:
                if info.is_dir():
                    continue

                if info.filename.startswith('/') or info.filename.startswith('\\') or ':' in info.filename or '../' in info.filename or '..\\' in info.filename:
                    return ResultadoValidacion(aceptado=False, archivos=[], motivo="El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).")

                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    return ResultadoValidacion(aceptado=False, archivos=[], motivo="El ZIP contiene enlaces simbólicos.")

                if info.compress_size > 0 and (info.file_size / info.compress_size) > SENTINELS_MAX_RATIO:
                    return ResultadoValidacion(aceptado=False, archivos=[], motivo="El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).")

                ext = os.path.splitext(info.filename)[1].lower()
                if ext in {'.exe', '.dll', '.so', '.pyc', '.bin'}:
                    return ResultadoValidacion(aceptado=False, archivos=[], motivo=f"Extensión prohibida encontrada: {ext}.")

                analizable = False
                lineas = 0
                
                with zf.open(info) as f:
                    chunk = f.read(1024)
                    if b'\x00' in chunk:
                        return ResultadoValidacion(aceptado=False, archivos=[], motivo="Se ha detectado contenido binario no permitido.")
                    
                    resto = f.read(info.file_size + 1)
                    if len(resto) > info.file_size:
                        return ResultadoValidacion(aceptado=False, archivos=[], motivo="El archivo excede su tamaño declarado.")

                    contenido = chunk + resto
                    try:
                        texto = contenido.decode('utf-8')
                        lineas = len(texto.splitlines())
                        if ext == '.py':
                            analizable = True
                    except UnicodeDecodeError:
                        if ext == '.py':
                            return ResultadoValidacion(aceptado=False, archivos=[], motivo="El archivo Python no es texto válido (UTF-8).")
                        lineas = 0
                        analizable = False

                archivos.append({
                    "ruta": info.filename,
                    "lineas": lineas,
                    "analizable": analizable
                })
                
        return ResultadoValidacion(aceptado=True, archivos=archivos, motivo=None)
    except zipfile.BadZipFile:
         return ResultadoValidacion(aceptado=False, archivos=[], motivo="El archivo no es un ZIP válido.")
    except Exception as e:
        return ResultadoValidacion(aceptado=False, archivos=[], motivo=f"Error al procesar zip: {str(e)}")
