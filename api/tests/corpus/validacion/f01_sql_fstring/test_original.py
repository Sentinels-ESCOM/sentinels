import importlib.util
from pathlib import Path


def cargar():
    spec = importlib.util.spec_from_file_location("f01_original", Path(__file__).with_name("original.py"))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class CursorFalso:
    def __init__(self): self.consulta = ""; self.parametros = ()
    def execute(self, consulta, parametros=()): self.consulta, self.parametros = consulta, parametros
    def fetchall(self):
        rol = self.parametros[0] if self.parametros else self.consulta.split("'")[1]
        filas = {"autor": [("Ana",), ("Zoe",)], "lector": [("Luis",)]}.get(rol, [])
        return sorted(filas, reverse="DESC" in self.consulta)


def test_rol_autor_ordenado(): assert cargar().buscar_por_rol(CursorFalso(), "autor") == [("Ana",), ("Zoe",)]
def test_rol_lector(): assert cargar().buscar_por_rol(CursorFalso(), "lector") == [("Luis",)]
def test_rol_desconocido(): assert cargar().buscar_por_rol(CursorFalso(), "nadie") == []
