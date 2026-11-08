import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f05_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.cuadrados


def test_positivos(): assert funcion()([1, 2, 3]) == [1, 4, 9]
def test_omite_negativos(): assert funcion()([-2, 0, 2]) == [0, 4]
def test_vacio(): assert funcion()([]) == []
