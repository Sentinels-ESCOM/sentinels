"""Carga de código: zip, pegado y lista de archivos (SP3-A01.4 y SP3-A03.1).

El código se guarda como texto. Nunca se importa, se evalúa ni se ejecuta.
"""

import re
import zipfile
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.archivos import guardar_archivos, leer_contenidos, limite_zip, texto_seguro
from app.auth import Sesion, sesion_actual
from app.deps import proyecto_propio
from app.ingesta.validacion import validar_zip
from app.modelos import ListaArchivos, ListaArchivosConVersion, PegadoNuevo
from app.supabase import ClienteSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["carga"])

LIMITE_PEGADO_BYTES = 200 * 1024
NOMBRE_PEGADO = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.\-]{0,98}\.py$")


@router.post("/{id}/zip", response_model=ListaArchivos)
def subir_zip(
    archivo: UploadFile,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaArchivos:
    """Valida el zip (Mau) y, si pasa, reemplaza el código del proyecto con sus archivos."""
    # Se lee como máximo el límite + 1 byte; validar_zip rechaza lo que se pase.
    datos = archivo.file.read(limite_zip() + 1)
    resultado = validar_zip(datos)
    if not resultado.aceptado:
        raise HTTPException(422, resultado.motivo or "El zip no es válido.")
    try:
        contenidos = leer_contenidos(datos, [a["ruta"] for a in resultado.archivos])
    except (ValueError, zipfile.BadZipFile) as error:
        raise HTTPException(422, "No se pudo leer el contenido del zip.") from error
    # El origen es el nombre del .zip, sin carpetas (S033-P4). Solo se guarda como texto.
    origen = (archivo.filename or "").replace("\\", "/").rsplit("/", 1)[-1] or None
    guardados = guardar_archivos(
        supabase, sesion, proyecto_id, resultado.archivos, contenidos, origen=origen
    )
    return ListaArchivos(archivos=guardados)


@router.post("/{id}/pegado", response_model=ListaArchivos)
def pegar_codigo(
    datos: PegadoNuevo,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaArchivos:
    """Guarda un archivo .py pegado como texto y reemplaza el código del proyecto."""
    nombre = datos.nombre_archivo.strip()
    if not NOMBRE_PEGADO.match(nombre):
        raise HTTPException(422, "El nombre debe terminar en .py y no llevar carpetas.")
    if not datos.codigo.strip():
        raise HTTPException(422, "El código está vacío.")
    if len(datos.codigo.encode("utf-8")) > LIMITE_PEGADO_BYTES:
        raise HTTPException(422, "El archivo pesa más de 200 KB.")
    if "\x00" in datos.codigo:
        raise HTTPException(422, "El código contiene caracteres no permitidos.")
    archivo = {"ruta": nombre, "lineas": len(datos.codigo.splitlines()), "analizable": True}
    contenidos = {nombre: texto_seguro(datos.codigo.encode("utf-8"))}
    guardados = guardar_archivos(supabase, sesion, proyecto_id, [archivo], contenidos, origen=nombre)
    return ListaArchivos(archivos=guardados)


@router.get("/{id}/archivos", response_model=ListaArchivosConVersion)
def listar_archivos(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaArchivosConVersion:
    # S033-P4: `version` es un campo nuevo (la versión del código, para el editor); lo demás igual.
    # proyecto_propio ya vio el proyecto; si la versión no llega (no debería), es la 1 por omisión.
    return ListaArchivosConVersion(
        archivos=supabase.listar_archivos(sesion.token, proyecto_id),
        version=supabase.version_codigo(sesion.token, proyecto_id) or 1,
    )
