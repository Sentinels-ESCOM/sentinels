"""Funciones de guardado de archivos (SP3-A01). Puras: sin red ni Supabase."""

import pytest

from app.archivos import guardar_archivos, leer_contenidos, texto_seguro
from app.auth import Sesion
from tests.conftest import SupabaseFalso, hacer_zip


def test_leer_contenidos_lee_en_memoria_el_texto_de_cada_ruta():
    datos = hacer_zip({"a.py": "a = 1\n", "docs/b.md": "# b\n"})
    assert leer_contenidos(datos, ["a.py", "docs/b.md"]) == {
        "a.py": "a = 1\n",
        "docs/b.md": "# b\n",
    }


def test_leer_contenidos_rechaza_lo_que_pase_del_tope(monkeypatch):
    monkeypatch.setenv("SENTINELS_MAX_UNCOMPRESSED_BYTES", "10")
    datos = hacer_zip({"a.py": "x = 1\n" * 20})
    with pytest.raises(ValueError):
        leer_contenidos(datos, ["a.py"])


def test_texto_seguro_quita_bytes_nulos_y_tolera_utf8_invalido():
    assert texto_seguro(b"a\x00b") == "ab"
    assert "\ufffd" in texto_seguro(b"caf\xe9")


def test_guardar_archivos_no_repite_rutas_y_no_devuelve_el_contenido():
    falso = SupabaseFalso()
    # S033-P4: guardar_archivos registra la carga en el proyecto (origen y versión); tiene que existir.
    falso.agregar_proyecto("ana-id", "p1")
    sesion = Sesion(usuario_id="ana-id", token="token-ana")
    archivos = [
        {"ruta": "a.py", "lineas": 1, "analizable": True},
        {"ruta": "a.py", "lineas": 2, "analizable": True},
    ]
    resultado = guardar_archivos(falso, sesion, "p1", archivos, {"a.py": "a = 1\nb = 2\n"})
    assert resultado == [{"ruta": "a.py", "lineas": 2, "analizable": True}]
    assert len(falso.archivos["p1"]) == 1
