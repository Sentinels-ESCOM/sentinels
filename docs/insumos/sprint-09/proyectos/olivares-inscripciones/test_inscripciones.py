import pytest
from gestor import GestorInscripciones
from modelos import Estudiante, Grupo, Materia


@pytest.fixture
def sistema_base():
    gestor = GestorInscripciones()
    est_ok = Estudiante("EST-001", "Valeria Torres", activo=True, tiene_adeudo=False, materias_aprobadas={"ALG-01"})
    est_adeudo = Estudiante("EST-002", "Diego Herrera", activo=True, tiene_adeudo=True, materias_aprobadas={"ALG-01"})

    mat_bd = Materia("BDD-01", "Bases de Datos", creditos=15, prerrequisitos=["ALG-01"])
    mat_ia = Materia("IA-01", "Inteligencia Artificial", creditos=20, prerrequisitos=["MAT-99"])
    mat_so = Materia("SO-01", "Sistemas Operativos", creditos=15, prerrequisitos=[])
    mat_web = Materia("WEB-01", "Desarrollo Web", creditos=20, prerrequisitos=[])

    g_bd = Grupo("G1", mat_bd, "Lunes", 8, 10, cupo_maximo=2)
    g_ia = Grupo("G2", mat_ia, "Martes", 10, 12, cupo_maximo=2)
    g_so_traslape = Grupo("G3", mat_so, "Lunes", 9, 11, cupo_maximo=2)
    g_web = Grupo("G4", mat_web, "Jueves", 12, 14, cupo_maximo=2)

    gestor.registrar_estudiante(est_ok)
    gestor.registrar_estudiante(est_adeudo)
    for g in (g_bd, g_ia, g_so_traslape, g_web):
        gestor.registrar_grupo(g)
    return gestor


def test_inscripcion_valida(sistema_base):
    res = sistema_base.inscribir("EST-001", "G1")
    assert "Inscripcion exitosa" in res
    assert sistema_base.grupos["G1"].lugares_disponibles == 1


def test_rn01_cupo_maximo(sistema_base):
    sistema_base.grupos["G1"].inscritos = ["EST-900", "EST-901"]
    with pytest.raises(ValueError, match="cupo maximo"):
        sistema_base.inscribir("EST-001", "G1")


def test_rn02_prerrequisitos_faltantes(sistema_base):
    with pytest.raises(ValueError, match="prerrequisitos"):
        sistema_base.inscribir("EST-001", "G2")


def test_rn03_cruce_de_horarios(sistema_base):
    sistema_base.inscribir("EST-001", "G1")
    with pytest.raises(ValueError, match="Cruce de horario"):
        sistema_base.inscribir("EST-001", "G3")


def test_rn04_limite_creditos(sistema_base):
    sistema_base.inscribir("EST-001", "G1")  # 15 créditos
    sistema_base.inscribir("EST-001", "G4")  # +20 = 35 créditos
    mat_extra = Materia("EXT-01", "Compiladores", creditos=15, prerrequisitos=[])
    g_extra = Grupo("G5", mat_extra, "Viernes", 8, 10)
    sistema_base.registrar_grupo(g_extra)
    with pytest.raises(ValueError, match="limite de 45 creditos"):
        sistema_base.inscribir("EST-001", "G5")


def test_rn05_estudiante_con_adeudo(sistema_base):
    with pytest.raises(ValueError, match="adeudo administrativo"):
        sistema_base.inscribir("EST-002", "G1")