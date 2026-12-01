from __future__ import annotations

from pathlib import Path

from app.ingesta.validacion import validar_zip

CORPUS_DIR = Path(__file__).parent / "corpus_ingesta"


def leer_zip(nombre_archivo: str) -> bytes:
    ruta = CORPUS_DIR / nombre_archivo
    if not ruta.exists():
        from tests.generar_corpus import generar_corpus

        generar_corpus(CORPUS_DIR)
    return ruta.read_bytes()


def test_zip_valido_aceptado():
    datos = leer_zip("zip_valido.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is True
    assert resultado.motivo is None
    archivos = {a["ruta"]: a for a in resultado.archivos}
    assert "main.py" in archivos
    assert archivos["main.py"]["analizable"] is True
    assert archivos["main.py"]["lineas"] > 0
    assert "leeme.txt" in archivos
    assert archivos["leeme.txt"]["analizable"] is False


def test_zip_slip_rechazado():
    datos = leer_zip("zip_slip.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "Slip" in resultado.motivo


def test_symlink_rechazado():
    datos = leer_zip("enlace_simbolico.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "simbólico" in resultado.motivo.lower() or "simbólicos" in resultado.motivo.lower()


def test_binario_rechazado():
    datos = leer_zip("byte_nulo.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "binario" in resultado.motivo.lower()


def test_extension_prohibida_rechazada():
    datos = leer_zip("extension_prohibida.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert ".exe" in resultado.motivo.lower() or "prohibida" in resultado.motivo.lower()


def test_exceso_archivos_rechazado():
    datos = leer_zip("exceso_archivos.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "demasiados archivos" in resultado.motivo.lower()


def test_tamano_zip_excedido_rechazado():
    datos = leer_zip("tamano_excedido.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "supera el límite" in resultado.motivo.lower()


def test_descomprimido_excedido_rechazado():
    datos = leer_zip("descomprimido_excedido.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "descomprimido" in resultado.motivo.lower()


def test_ratio_compresion_excedido_rechazado():
    datos = leer_zip("ratio_excedido.zip")
    resultado = validar_zip(datos)
    assert resultado.aceptado is False
    assert resultado.motivo is not None
    assert "bomba" in resultado.motivo.lower() or "compresión" in resultado.motivo.lower()


# --- S042-P2.1: el texto crudo de una excepción no sale al cliente ---

def test_zip_marcado_como_cifrado_da_un_mensaje_fijo_sin_detalle_interno():
    import io
    import zipfile

    from app.ingesta.validacion import validar_zip

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("main.py", "x = 1\n")
    datos = bytearray(buf.getvalue())
    # El bit 0 de las banderas marca «cifrado»: cabecera local (byte 6) y directorio central (byte 8).
    datos[6] |= 1
    central = datos.find(b"PK\x01\x02")
    datos[central + 8] |= 1

    resultado = validar_zip(bytes(datos))

    assert resultado.aceptado is False
    assert resultado.motivo == "No se pudo leer el archivo ZIP."
    assert "ZipInfo" not in resultado.motivo
    assert "password" not in resultado.motivo
