"""Editor de código del proyecto (SP8-A32.1, S033-P4, ADR-0013).

GET  /proyectos/{id}/archivos/contenido?ruta=  → el texto de un archivo y la versión del código.
PUT  /proyectos/{id}/archivos/contenido         → guarda un archivo .py existente como versión nueva.
GET  /proyectos/{id}/versiones                   → las versiones guardadas (para «Ver versiones»).
GET  /proyectos/{id}/versiones/{version}/contenido?ruta=  → lo que tenía un archivo en esa versión (SP9-A20.2).

Todo con el token del usuario: la RLS decide qué ve (nunca service_role). Un proyecto ajeno da 404
desde `proyecto_propio`, y aunque esa revisión faltara, la función de la base tampoco lo ve.

§5.1 — el código editado es DATO: aquí solo se mide (bytes, líneas) y se valida como texto. Nunca
se importa, evalúa, compila, parsea ni ejecuta; lo vigila tests/test_editor.py con un grep.
«Guardar y analizar» no es una ruta: la web hace PUT y después el POST …/analisis que ya existe.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.auth import Sesion, sesion_actual
from app.deps import proyecto_propio
from app.rutas.carga import LIMITE_PEGADO_BYTES
from app.supabase import (
    ArchivoEditorNoEncontrado,
    ClienteSupabase,
    VersionCodigoCambio,
    get_supabase,
)

router = APIRouter(prefix="/proyectos", tags=["editor"])

MENSAJE_ARCHIVO_NO_ENCONTRADO = "Archivo no encontrado en el proyecto."
MENSAJE_VERSION_NO_ENCONTRADA = "Esa versión del archivo no existe en el proyecto."
MENSAJE_RUTA_NO_PY ="Solo se pueden editar archivos .py."
MENSAJE_RUTA_INEXISTENTE = "La ruta no es un archivo del proyecto."
MENSAJE_MUY_GRANDE = "El archivo pesa más de 200 KB."
MENSAJE_CARACTERES = "El código contiene caracteres no permitidos."
MENSAJE_VERSION_CAMBIO = (
    "Alguien guardó otra versión de este código mientras editabas. "
    "Recarga para ver la última antes de guardar."
)


class ContenidoArchivo(BaseModel):
    ruta: str
    contenido: str
    lineas: int
    analizable: bool
    version: int


class ArchivoEditado(BaseModel):
    ruta: str
    contenido: str
    version: int


class ArchivoGuardado(BaseModel):
    ruta: str
    lineas: int
    version: int


class VersionGuardada(BaseModel):
    version: int
    guardado_en: str
    archivos: list[str]


class ListaVersiones(BaseModel):
    version_actual: int
    versiones: list[VersionGuardada]


class ContenidoVersion(BaseModel):
    version: int
    ruta: str
    contenido: str
    lineas: int
    guardado_en: str


def contar_lineas(contenido: str) -> int:
    """Igual que el pegado (carga.py): líneas del texto, sin interpretarlo."""
    return len(contenido.splitlines())


@router.get("/{id}/archivos/contenido", response_model=ContenidoArchivo)
def leer_contenido(
    ruta: str,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ContenidoArchivo:
    fila = supabase.leer_archivo(sesion.token, proyecto_id, ruta)
    if fila is None:
        raise HTTPException(404, MENSAJE_ARCHIVO_NO_ENCONTRADO)
    version = supabase.version_codigo(sesion.token, proyecto_id)
    if version is None:
        raise HTTPException(404, MENSAJE_ARCHIVO_NO_ENCONTRADO)
    return ContenidoArchivo(
        ruta=fila["ruta"],
        contenido=fila.get("contenido") or "",
        lineas=int(fila.get("lineas") or 0),
        analizable=bool(fila.get("analizable")),
        version=version,
    )


@router.put("/{id}/archivos/contenido", response_model=ArchivoGuardado)
def guardar_contenido(
    datos: ArchivoEditado,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ArchivoGuardado:
    # Mismos límites que el pegado (carga.py): 200 KB, sin bytes nulos, solo .py. Además, solo
    # archivos que ya existen: el editor no crea archivos en este sprint.
    ruta = datos.ruta.strip()
    if not ruta.endswith(".py"):
        raise HTTPException(422, MENSAJE_RUTA_NO_PY)
    if len(datos.contenido.encode("utf-8")) > LIMITE_PEGADO_BYTES:
        raise HTTPException(422, MENSAJE_MUY_GRANDE)
    if "\x00" in datos.contenido:
        raise HTTPException(422, MENSAJE_CARACTERES)
    lineas = contar_lineas(datos.contenido)
    try:
        version = supabase.guardar_archivo_editor(
            sesion.token, proyecto_id, ruta, datos.contenido, lineas, datos.version
        )
    except VersionCodigoCambio as error:
        raise HTTPException(409, MENSAJE_VERSION_CAMBIO) from error
    except ArchivoEditorNoEncontrado as error:
        # proyecto_propio ya confirmó el proyecto: lo que no existe es la ruta.
        raise HTTPException(422, MENSAJE_RUTA_INEXISTENTE) from error
    return ArchivoGuardado(ruta=ruta, lineas=lineas, version=version)


@router.get("/{id}/versiones", response_model=ListaVersiones)
def listar_versiones(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaVersiones:
    filas = supabase.listar_versiones(sesion.token, proyecto_id)
    por_version: dict[int, VersionGuardada] = {}
    for fila in filas:  # vienen de la más nueva a la más vieja
        numero = int(fila["version"])
        guardada = por_version.setdefault(
            numero, VersionGuardada(version=numero, guardado_en=str(fila.get("guardado_en") or ""), archivos=[])
        )
        guardada.archivos.append(fila["ruta"])
    version_actual = supabase.version_codigo(sesion.token, proyecto_id) or 1
    return ListaVersiones(version_actual=version_actual, versiones=list(por_version.values()))


@router.get("/{id}/versiones/{version}/contenido", response_model=ContenidoVersion)
def leer_version(
    version: int,
    ruta: str,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ContenidoVersion:
    """El texto que tenía `ruta` en la `version` (SP9-A20.2). Solo lectura: no restaura nada."""
    fila = supabase.leer_version_archivo(sesion.token, proyecto_id, version, ruta)
    if fila is None:
        # Versión o ruta inexistentes (o proyecto ajeno, que ya dio 404 arriba): mismo mensaje.
        raise HTTPException(404, MENSAJE_VERSION_NO_ENCONTRADA)
    return ContenidoVersion(
        version=int(fila["version"]),
        ruta=fila["ruta"],
        contenido=fila.get("contenido") or "",
        lineas=int(fila.get("lineas") or 0),
        guardado_en=str(fila.get("guardado_en") or ""),
    )
