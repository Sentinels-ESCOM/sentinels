import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f03_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.con_indices


def test_dos_productos(): assert funcion()(["pan", "leche"]) == ["1: pan", "2: leche"]
def test_un_producto(): assert funcion()(["cafe"]) == ["1: cafe"]
def test_sin_productos(): assert funcion()([]) == []
