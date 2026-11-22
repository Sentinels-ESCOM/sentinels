from typing import List, Tuple
from modelos import Estudiante, Grupo


def validar_estatus_estudiante(estudiante: Estudiante) -> Tuple[bool, str]:
    """RN-05: Solo estudiantes activos y sin adeudos pueden inscribir materias."""
    if not estudiante.activo:
        return False, f"El estudiante {estudiante.matricula} no tiene estatus activo."
    if estudiante.tiene_adeudo:
        return False, f"El estudiante {estudiante.matricula} presenta un adeudo administrativo."
    return True, "OK"


def validar_cupo_grupo(grupo: Grupo) -> Tuple[bool, str]:
    """RN-01: Un grupo no puede exceder su cupo maximo de estudiantes."""
    if grupo.lugares_disponibles <= 0:
        return False, f"El grupo {grupo.id_grupo} ({grupo.materia.nombre}) alcanzo su cupo maximo de {grupo.cupo_maximo}."
    return True, "OK"


def validar_prerrequisitos(estudiante: Estudiante, grupo: Grupo) -> Tuple[bool, str]:
    """RN-02: El estudiante debe haber aprobado todas las materias seriadas previas."""
    faltantes = [
        req for req in grupo.materia.prerrequisitos
        if req not in estudiante.materias_aprobadas
    ]
    if faltantes:
        return False, f"Faltan prerrequisitos para {grupo.materia.clave}: {', '.join(faltantes)}."
    return True, "OK"


def validar_cruce_horarios(grupos_actuales: List[Grupo], nuevo_grupo: Grupo) -> Tuple[bool, str]:
    """RN-03: No se permite inscribir dos grupos cuyo horario se traslape en el mismo dia."""
    for existente in grupos_actuales:
        if existente.se_traslapa_con(nuevo_grupo):
            return (
                False,
                f"Cruce de horario el {nuevo_grupo.dia} entre {existente.id_grupo} y {nuevo_grupo.id_grupo}.",
            )
    return True, "OK"


def validar_carga_creditos(grupos_actuales: List[Grupo], nuevo_grupo: Grupo, limite: int = 45) -> Tuple[bool, str]:
    """RN-04: La carga academica total no puede superar los 45 creditos por periodo."""
    creditos_actuales = sum(g.materia.creditos for g in grupos_actuales)
    if creditos_actuales + nuevo_grupo.materia.creditos > limite:
        return (
            False,
            f"Se excede el limite de {limite} creditos (actual: {creditos_actuales}, nuevo: {nuevo_grupo.materia.creditos}).",
        )
    return True, "OK"