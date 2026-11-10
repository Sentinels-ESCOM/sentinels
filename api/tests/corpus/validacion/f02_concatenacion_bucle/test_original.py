import importlib.util
from pathlib import Path


def funcion():
    spec = importlib.util.spec_from_file_location("f02_original", Path(__file__).with_name("original.py")); modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo); return modulo.unir_etiquetas


def test_varias_etiquetas(): assert funcion()(["rojo", "azul"]) == "rojo,azul"
def test_omite_vacias(): assert funcion()(["rojo", "", "azul"]) == "rojo,azul"
def test_lista_vacia(): assert funcion()([]) == ""
