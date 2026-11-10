import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f06_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.agregar_evento


def test_agrega_en_lista_entregada(): assert funcion()("alta", []) == ["alta"]
def test_respeta_lista_existente(): assert funcion()("baja", ["alta"]) == ["alta", "baja"]
def test_devuelve_la_misma_lista():
    eventos = []; assert funcion()("alta", eventos) is eventos
