from __future__ import annotations

import io
import zipfile
from pathlib import Path


def generar_zip_valido() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("main.py", "def main():\n    print('Sentinels OK')\n\nmain()\n")
        zf.writestr("leeme.txt", "Documentacion y notas del proyecto.\n")
    return buf.getvalue()


def generar_zip_slip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../escape.py", "print('Intento de traversal')\n")
    return buf.getvalue()


def generar_zip_symlink() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        info = zipfile.ZipInfo("enlace_simbolico")
        info.external_attr = 0o120000 << 16
        zf.writestr(info, "destino_secreto.txt")
    return buf.getvalue()


def generar_zip_byte_nulo() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        # Coloca el byte nulo despues de los primeros 1024 bytes para verificar la lectura por chunks
        contenido = (b"A" * 1200) + b"\x00" + (b"B" * 300)
        zf.writestr("archivo_oculto_nulo.txt", contenido)
    return buf.getvalue()


def generar_zip_extension_prohibida() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("malicioso.exe", "MZ simulado binario")
    return buf.getvalue()


def generar_zip_exceso_archivos() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for i in range(205):
            zf.writestr(f"archivo_{i}.txt", f"contenido {i}\n")
    return buf.getvalue()


def generar_zip_tamano_excedido() -> bytes:
    buf = io.BytesIO()
    # 5.2 MB comprimido (limite maximo = 5 MB) usando STORED
    datos_pesados = b"X" * (5 * 1024 * 1024 + 200 * 1024)
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.writestr("archivo_gigante.bin", datos_pesados)
    return buf.getvalue()


def generar_zip_descomprimido_excedido() -> bytes:
    buf = io.BytesIO()
    # Genera ~21.6 MB descomprimidos con ratio ~5.9:1 para no disparar la regla de ratio
    contenido = b"".join(
        f"# linea {i}\ndef f{i}(): return {i}\n".encode()
        for i in range(500000)
    )
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("codigo_extenso.py", contenido)
    return buf.getvalue()


def generar_zip_ratio_excedido() -> bytes:
    buf = io.BytesIO()
    # 2 MB de ceros comprime a ~2 KB (ratio ~1000:1 > 100:1) con descompresion < 20 MB
    contenido = b"0" * (2 * 1024 * 1024)
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("bomba.txt", contenido)
    return buf.getvalue()


def generar_corpus(destino: Path | None = None) -> dict[str, Path]:
    if destino is None:
        destino = Path(__file__).parent / "corpus_ingesta"
    destino.mkdir(parents=True, exist_ok=True)

    archivos = {
        "zip_valido.zip": generar_zip_valido(),
        "zip_slip.zip": generar_zip_slip(),
        "enlace_simbolico.zip": generar_zip_symlink(),
        "byte_nulo.zip": generar_zip_byte_nulo(),
        "extension_prohibida.zip": generar_zip_extension_prohibida(),
        "exceso_archivos.zip": generar_zip_exceso_archivos(),
        "tamano_excedido.zip": generar_zip_tamano_excedido(),
        "descomprimido_excedido.zip": generar_zip_descomprimido_excedido(),
        "ratio_excedido.zip": generar_zip_ratio_excedido(),
    }

    rutas = {}
    for nombre, datos in archivos.items():
        ruta_archivo = destino / nombre
        ruta_archivo.write_bytes(datos)
        rutas[nombre] = ruta_archivo

    return rutas


if __name__ == "__main__":
    rutas_generadas = generar_corpus()
    print(f"Corpus generado exitosamente con {len(rutas_generadas)} archivos en:")
    for nombre, ruta in rutas_generadas.items():
        print(f"  - {nombre} ({ruta.stat().st_size} bytes)")
