from dataclasses import dataclass, field
from typing import List, Set


@dataclass
class Estudiante:
    matricula: str
    nombre: str
    activo: bool
    tiene_adeudo: bool
    materias_aprobadas: Set[str] = field(default_factory=set)


@dataclass
class Materia:
    clave: str
    nombre: str
    creditos: int
    prerrequisitos: List[str] = field(default_factory=list)


@dataclass
class Grupo:
    id_grupo: str
    materia: Materia
    dia: str
    hora_inicio: int
    hora_fin: int
    cupo_maximo: int = 30
    inscritos: List[str] = field(default_factory=list)

    @property
    def lugares_disponibles(self) -> int:
        return self.cupo_maximo - len(self.inscritos)

    def se_traslapa_con(self, otro: "Grupo") -> bool:
        if self.dia.lower() != otro.dia.lower():
            return False
        return self.hora_inicio < otro.hora_fin and otro.hora_inicio < self.hora_fin


@dataclass
class SolicitudInscripcion:
    matricula: str
    grupos_solicitados: List[Grupo]