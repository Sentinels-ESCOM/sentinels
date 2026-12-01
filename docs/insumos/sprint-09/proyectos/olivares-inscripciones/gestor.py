from typing import Dict, List
from modelos import Estudiante, Grupo, Materia
from reglas import (
    validar_carga_creditos,
    validar_cruce_horarios,
    validar_cupo_grupo,
    validar_estatus_estudiante,
    validar_prerrequisitos,
)


class GestorInscripciones:
    def __init__(self) -> None:
        self.estudiantes: Dict[str, Estudiante] = {}
        self.grupos: Dict[str, Grupo] = {}
        self.inscripciones_por_estudiante: Dict[str, List[Grupo]] = {}

    def registrar_estudiante(self, estudiante: Estudiante) -> None:
        self.estudiantes[estudiante.matricula] = estudiante
        self.inscripciones_por_estudiante.setdefault(estudiante.matricula, [])

    def registrar_grupo(self, grupo: Grupo) -> None:
        self.grupos[grupo.id_grupo] = grupo

    def inscribir(self, matricula: str, id_grupo: str) -> str:
        if matricula not in self.estudiantes:
            raise ValueError(f"Estudiante {matricula} no encontrado.")
        if id_grupo not in self.grupos:
            raise ValueError(f"Grupo {id_grupo} no encontrado.")

        estudiante = self.estudiantes[matricula]
        grupo = self.grupos[id_grupo]
        grupos_actuales = self.inscripciones_por_estudiante[matricula]

        validaciones = [
            validar_estatus_estudiante(estudiante),
            validar_cupo_grupo(grupo),
            validar_prerrequisitos(estudiante, grupo),
            validar_cruce_horarios(grupos_actuales, grupo),
            validar_carga_creditos(grupos_actuales, grupo),
        ]

        for es_valido, mensaje in validaciones:
            if not es_valido:
                raise ValueError(mensaje)

        grupo.inscritos.append(matricula)
        grupos_actuales.append(grupo)
        return f"Inscripcion exitosa: {estudiante.nombre} -> {grupo.materia.nombre} ({grupo.id_grupo})"

    def generar_comprobante(self, matricula: str) -> str:
        estudiante = self.estudiantes[matricula]
        grupos = self.inscripciones_por_estudiante.get(matricula, [])
        total_creditos = sum(g.materia.creditos for g in grupos)
        lineas = [
            f"Comprobante de Inscripcion: ",
            f"Estudiante: {estudiante.nombre} ({estudiante.matricula})",
            f"Total de creditos: {total_creditos}",
            "Materias inscritas:",
        ]
        for g in grupos:
            lineas.append(f"  - [{g.id_grupo}] {g.materia.nombre} ({g.dia} {g.hora_inicio}:00-{g.hora_fin}:00)")
        return "\n".join(lineas)


def ejecutar_demostracion() -> None:
    gestor = GestorInscripciones()
    est1 = Estudiante("EST-101", "Ana Sofia Ruiz", activo=True, tiene_adeudo=False, materias_aprobadas={"MAT-101"})
    est2 = Estudiante("EST-102", "Carlos Mendez", activo=True, tiene_adeudo=True, materias_aprobadas=set())

    m_calculo = Materia("MAT-102", "Calculo Vectorial", creditos=10, prerrequisitos=["MAT-101"])
    m_redes = Materia("SIS-201", "Redes de Computadoras", creditos=12, prerrequisitos=[])

    g1 = Grupo("GRP-01", m_calculo, dia="Lunes", hora_inicio=9, hora_fin=11, cupo_maximo=30)
    g2 = Grupo("GRP-02", m_redes, dia="Miercoles", hora_inicio=11, hora_fin=13, cupo_maximo=25)

    gestor.registrar_estudiante(est1)
    gestor.registrar_estudiante(est2)
    gestor.registrar_grupo(g1)
    gestor.registrar_grupo(g2)

    print(gestor.inscribir("EST-101", "GRP-01"))
    print(gestor.inscribir("EST-101", "GRP-02"))
    try:
        gestor.inscribir("EST-102", "GRP-01")
    except ValueError as err:
        print(f"Bloqueo esperado: {err}")

    print("\n" + gestor.generar_comprobante("EST-101"))


if __name__ == "__main__":
    ejecutar_demostracion()