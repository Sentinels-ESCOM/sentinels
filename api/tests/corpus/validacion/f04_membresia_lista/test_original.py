import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f04_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.filtrar_permitidos


def test_conserva_orden(): assert funcion()([3, 1, 2], [1, 3]) == [3, 1]
def test_conserva_repetidos(): assert funcion()([1, 1, 2], [1]) == [1, 1]
def test_sin_coincidencias(): assert funcion()([4], [1, 2]) == []
