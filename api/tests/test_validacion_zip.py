from __future__ import annotations
import io
import zipfile
from app.ingesta.validacion import validar_zip

def crear_zip_valido() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("main.py", "print('hello')\n")
        zf.writestr("leeme.txt", "texto de prueba\n")
    return buf.getvalue()

def crear_zip_slip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../escape.py", "print('escape')")
    return buf.getvalue()

def crear_zip_ejecutable() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("malicioso.exe", "MZ...")
    return buf.getvalue()

def crear_zip_binario_nulo() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("archivo.txt", b"inicio\x00fin")
    return buf.getvalue()

def crear_zip_symlink() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        info = zipfile.ZipInfo("enlace")
        info.external_attr = 0o120000 << 16
        zf.writestr(info, "destino.txt")
    return buf.getvalue()

def crear_zip_exceso_archivos() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for i in range(201):
            zf.writestr(f"archivo_{i}.txt", "datos")
    return buf.getvalue()


def test_zip_valido_aceptado():
    datos = crear_zip_valido()
    resultado = validar_zip(datos)
    assert resultado.aceptado is True
    assert resultado.motivo is None
    archivos = {a["ruta"]: a for a in resultado.archivos}
    assert archivos["main.py"]["analizable"] is True
    assert archivos["leeme.txt"]["analizable"] is False

def test_zip_slip_rechazado():
    datos = crear_zip_slip()
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert "Slip" in resultado.motivo

def test_extension_prohibida_rechazada():
    datos = crear_zip_ejecutable()
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert ".exe" in resultado.motivo.lower() or "prohibida" in resultado.motivo.lower()

def test_binario_rechazado():
    datos = crear_zip_binario_nulo()
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert "binario" in resultado.motivo.lower()

def test_symlink_rechazado():
    datos = crear_zip_symlink()
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert "simbólico" in resultado.motivo.lower() or "simbólicos" in resultado.motivo.lower()

def test_exceso_archivos_rechazado():
    datos = crear_zip_exceso_archivos()
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert "demasiados archivos" in resultado.motivo.lower()
