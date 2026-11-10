import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f08_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.puede_publicar


def test_ambas_condiciones(): assert funcion()(True, True) == "publicar"
def test_sin_autoria(): assert funcion()(False, True) == "esperar"
def test_sin_borrador(): assert funcion()(True, False) == "esperar"
