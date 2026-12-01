import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f07_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.descuento


def test_porcentaje_valido(): assert funcion()("25") == 25
def test_texto_invalido(): assert funcion()("mucho") == 0
def test_limita_porcentaje(): assert funcion()("150") == 100
