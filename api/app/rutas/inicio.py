"""GET /inicio (SP8-A31, S033-P3): el resumen de la pantalla de inicio del usuario de la sesión.

Lee con el token del usuario (la RLS decide qué filas ve; nunca service_role) y hace UNA consulta
por tipo de dato, no una por proyecto: los proyectos (`listar_proyectos`) y los análisis
(`analisis_recientes`). Con los análisis saca:
  * el último análisis de cada proyecto y hasta 5 proyectos ordenados por él (los que no tienen
    análisis van después, del más nuevo al más viejo);
  * la suma por severidad del último análisis de cada proyecto (la tira del inicio);
  * la actividad reciente: los últimos 6 análisis.

Lo que NO trae y por qué (dicho en el reporte S033-P3):
  * `origen` sale de proyectos.origen (S033-P4, migración 20261111200000: lo llenan las tres
    cargas); los proyectos cargados antes de esa migración lo tienen en null.
  * La actividad solo trae análisis: `consultas_llm` no distingue si una consulta fue resumen,
    explicación, corrección o alternativas, y las versiones guardadas desde el editor no existen
    todavía (SP8-A32).
"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth import Sesion, sesion_actual
from app.hallazgos import SEVERIDADES
from app.supabase import ClienteSupabase, get_supabase

router = APIRouter(tags=["inicio"])

MAX_PROYECTOS_INICIO = 5
MAX_ACTIVIDAD_INICIO = 6


class UltimoAnalisisInicio(BaseModel):
    id: str
    creado_en: str
    total: int
    por_severidad: dict[str, int]


class ProyectoInicio(BaseModel):
    id: str
    nombre: str
    origen: str | None = None
    ultimo_analisis: UltimoAnalisisInicio | None = None


class ActividadInicio(BaseModel):
    tipo: Literal["analisis"]
    proyecto_id: str
    proyecto: str
    creado_en: str
    total: int


class Inicio(BaseModel):
    total_proyectos: int
    ultimo_analisis_en: str | None
    hallazgos: dict[str, int]
    proyectos: list[ProyectoInicio]
    actividad: list[ActividadInicio]


def _por_severidad(crudo: object) -> dict[str, int]:
    """Las cuatro severidades siempre, en enteros >= 0; lo que no sea número cuenta 0."""
    datos = crudo if isinstance(crudo, dict) else {}
    salida = {}
    for severidad in SEVERIDADES:
        valor = datos.get(severidad, 0)
        salida[severidad] = valor if isinstance(valor, int) and valor >= 0 else 0
    return salida


@router.get("/inicio", response_model=Inicio)
def inicio(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Inicio:
    # Un ErrorSupabase de cualquiera de las dos llega al manejador de main.py: 503 sin texto crudo.
    proyectos = supabase.listar_proyectos(sesion.token)
    analisis = supabase.analisis_recientes(sesion.token)

    nombres = {str(p["id"]): p.get("nombre") or "" for p in proyectos}
    origenes = {str(p["id"]): p.get("origen") for p in proyectos}

    # Los análisis vienen del más reciente al más viejo: el primero que aparece de cada proyecto es
    # su último. Un análisis de un proyecto que no está en la lista (no debería pasar con la RLS y el
    # borrado en cascada) se ignora.
    ultimo: dict[str, UltimoAnalisisInicio] = {}
    actividad: list[ActividadInicio] = []
    for fila in analisis:
        pid = str(fila.get("proyecto_id"))
        if pid not in nombres:
            continue
        resumen = UltimoAnalisisInicio(
            id=str(fila["id"]),
            creado_en=str(fila.get("created_at") or ""),
            total=int(fila.get("total") or 0),
            por_severidad=_por_severidad(fila.get("por_severidad")),
        )
        ultimo.setdefault(pid, resumen)
        if len(actividad) < MAX_ACTIVIDAD_INICIO:
            actividad.append(
                ActividadInicio(
                    tipo="analisis",
                    proyecto_id=pid,
                    proyecto=nombres[pid],
                    creado_en=resumen.creado_en,
                    total=resumen.total,
                )
            )

    hallazgos = {severidad: 0 for severidad in SEVERIDADES}
    for resumen in ultimo.values():
        for severidad, valor in resumen.por_severidad.items():
            hallazgos[severidad] += valor

    # listar_proyectos ya viene del más nuevo al más viejo; el orden de `ultimo` es el de los análisis.
    analizados = [pid for pid in ultimo]
    sin_analizar = [str(p["id"]) for p in proyectos if str(p["id"]) not in ultimo]
    elegidos = (analizados + sin_analizar)[:MAX_PROYECTOS_INICIO]

    return Inicio(
        total_proyectos=len(proyectos),
        ultimo_analisis_en=next(iter(ultimo.values())).creado_en if ultimo else None,
        hallazgos=hallazgos,
        proyectos=[
            ProyectoInicio(
                id=pid, nombre=nombres[pid], origen=origenes.get(pid), ultimo_analisis=ultimo.get(pid)
            )
            for pid in elegidos
        ],
        actividad=actividad,
    )
