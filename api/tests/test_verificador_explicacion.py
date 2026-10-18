"""SP4-A36.2 · Verificador automático de la explicación (Luis; escrito en la S016).

La explicación de la IA tiene que citar el archivo, la línea y la regla **del hallazgo**. Una
explicación que inventa la línea o la regla se rechaza. Esperados escritos a mano (R5).
"""

import pytest

from app.ia.contracts import ResponseValidationError, verificar_citas_en_texto

ARCHIVO = "app/ventas.py"


@pytest.mark.parametrize(
    ("texto", "linea", "regla"),
    [
        ("En app/ventas.py, línea 42, la función CalcularTotal rompe ruff N802.", 42, "ruff N802"),
        ("ventas.py:7 tiene un except sin tipo (regla propia except-sin-tipo).", 7,
         "regla propia except-sin-tipo"),
    ],
)
def test_explicacion_correcta_pasa(texto, linea, regla):
    verificar_citas_en_texto(texto, ARCHIVO, linea, regla)


def test_linea_inventada_se_rechaza():
    texto = "En app/ventas.py, línea 99, la función CalcularTotal rompe ruff N802."
    with pytest.raises(ResponseValidationError, match="línea"):
        verificar_citas_en_texto(texto, ARCHIVO, 42, "ruff N802")


def test_regla_inventada_se_rechaza():
    texto = "En app/ventas.py, línea 42, hay un problema de la regla ruff E999."
    with pytest.raises(ResponseValidationError, match="regla"):
        verificar_citas_en_texto(texto, ARCHIVO, 42, "ruff N802")


def test_archivo_inventado_se_rechaza():
    texto = "En app/otro.py, línea 42, la función rompe ruff N802."
    with pytest.raises(ResponseValidationError, match="archivo"):
        verificar_citas_en_texto(texto, ARCHIVO, 42, "ruff N802")


def test_decir_solo_la_palabra_regla_no_cuenta_como_citar_la_regla_propia():
    # Antes de la S016 pasaba: «regla» y «propia» contaban como cita de la regla.
    texto = "En app/ventas.py, línea 7, esta regla propia del equipo marca un problema."
    with pytest.raises(ResponseValidationError, match="regla"):
        verificar_citas_en_texto(texto, ARCHIVO, 7, "regla propia except-sin-tipo")
