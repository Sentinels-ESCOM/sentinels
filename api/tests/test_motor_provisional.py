"""Motor provisional (SP4-A19): reglas mínimas con ast, sin ejecutar nada del usuario."""

import pytest

from app import motor_provisional
from app.hallazgos import validar_hallazgo
from app.motor_provisional import analizar, reglas_evaluadas


def archivo(contenido, ruta="a.py"):
    return [{"ruta": ruta, "contenido": contenido}]


def reglas_de(hallazgos):
    return sorted((h["regla"], h["linea"]) for h in hallazgos)


def test_un_nombre_que_no_es_snake_case_se_marca_en_su_linea():
    hallazgos = analizar(archivo('def CalcularTotal():\n    """Doc."""\n'))
    assert reglas_de(hallazgos) == [("nombres-snake-case", 1)]
    assert hallazgos[0]["rf"] == "RF-07" and hallazgos[0]["severidad"] == "baja"


def test_una_funcion_publica_sin_docstring_se_marca():
    hallazgos = analizar(archivo("def calcular():\n    return 1\n"))
    assert reglas_de(hallazgos) == [("docstring-funcion", 1)]
    assert hallazgos[0]["rf"] == "RF-08"


def test_except_sin_tipo_se_marca_como_media():
    codigo = 'def f():\n    """Doc."""\n    try:\n        pass\n    except:\n        pass\n'
    hallazgos = analizar(archivo(codigo))
    assert reglas_de(hallazgos) == [("except-sin-tipo", 5)]
    assert hallazgos[0]["rf"] == "RF-12" and hallazgos[0]["severidad"] == "media"


def test_los_casos_frontera_no_se_marcan():
    codigo = (
        "class C:\n"
        "    def __init__(self):\n"
        "        pass\n"
        "    def _privada(self):\n"
        "        pass\n"
        "\n"
        "def con_doc():\n"
        '    """Una línea."""\n'
        "    try:\n"
        "        pass\n"
        "    except ValueError:\n"
        "        pass\n"
    )
    assert analizar(archivo(codigo)) == []


def test_un_archivo_con_error_de_sintaxis_se_omite_y_los_demas_se_analizan():
    archivos = archivo("def (:\n", "roto.py") + archivo("def MalNombre():\n    pass\n", "b.py")
    hallazgos = analizar(archivos)
    assert {h["archivo"] for h in hallazgos} == {"b.py"}


def test_cada_hallazgo_cumple_el_formato_unico():
    hallazgos = analizar(archivo("def MalNombre():\n    pass\n"))
    assert hallazgos
    for hallazgo in hallazgos:
        assert validar_hallazgo(hallazgo)
        assert hallazgo["mensaje"].startswith("[motor provisional]")


def test_las_reglas_evaluadas_son_las_que_el_motor_sabe_revisar():
    assert reglas_evaluadas() == sorted(motor_provisional.REGLAS)
    for regla in reglas_evaluadas():
        assert regla in motor_provisional.REGLAS


@pytest.mark.parametrize("nombre", ["calcular", "calcular_total", "_privada", "__init__", "f2"])
def test_los_nombres_en_snake_case_pasan(nombre):
    assert analizar(archivo(f'def {nombre}():\n    """Doc."""\n')) == []


def test_el_codigo_analizado_nunca_se_ejecuta(tmp_path):
    marca = tmp_path / "ejecutado.txt"
    malicioso = f"open({str(marca)!r}, 'w').write('x')\n"
    analizar(archivo(malicioso))
    assert not marca.exists()
