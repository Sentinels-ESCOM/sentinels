import io
import zipfile
from dataclasses import dataclass

@dataclass
class ResultadoValidacion:
    aceptado: bool
    archivos: list[dict]
    motivo: str | None

def validar_zip(datos: bytes) -> ResultadoValidacion:
    archivos = []
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                
                analizable = False
                lineas = 0
                
                if info.filename.endswith('.py'):
                    analizable = True
                    with zf.open(info) as f:
                        lineas = sum(1 for _ in f)
                
                archivos.append({
                    "ruta": info.filename,
                    "lineas": lineas,
                    "analizable": analizable
                })
        return ResultadoValidacion(aceptado=True, archivos=archivos, motivo=None)
    except Exception as e:
        return ResultadoValidacion(aceptado=False, archivos=[], motivo=f"Error al procesar zip: {str(e)}")
