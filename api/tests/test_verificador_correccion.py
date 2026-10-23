"""SP5-A15 · Verificador automático de la corrección propuesta (Luis; escrito en la S019).

Una corrección se acepta solo si el archivo se sigue leyendo, la regla del hallazgo deja de
dispararse y no aparecen hallazgos nuevos. Cada criterio tiene su prueba roja. El verificador no
ejecuta nada. Esperados escritos a mano (R5); el hallazgo de partida sale del motor real.
"""

import re
from pathlib import Path

import pytest

from app.ia.verificador_correccion import DiffNoAplica, aplicar_diff, verificar_correccion
from app.motor import MotorNoDisponible, analizar

RUTA = "app/ventas.py"

# Un hallazgo real del motor: `import json` sin usar (ruff F401) en la línea 2.
VENTAS = (
    '"""Ventas."""\n'
    "import json\n"
    "\n"
    "\n"
    "def total(precios):\n"
    '    """Suma los precios."""\n'
    "    return sum(precios)\n"
    "\n"
    "\n"
    "print(total([1, 2]))\n"
)

CORRECCION_BUENA = (
    "--- a/app/ventas.py\n"
    "+++ b/app/ventas.py\n"
    "@@ -1,5 +1,4 @@\n"
    ' """Ventas."""\n'
    "-import json\n"
    " \n"
    " \n"
    " def total(precios):\n"
)

ROMPE_SINTAXIS = (
    "--- a/app/ventas.py\n"
    "+++ b/app/ventas.py\n"
    "@@ -1,2 +1,2 @@\n"
    ' """Ventas."""\n'
    "-import json\n"
    "+import json(\n"
)

DEJA_LA_REGLA = (
    "--- a/app/ventas.py\n"
    "+++ b/app/ventas.py\n"
    "@@ -1,2 +1,2 @@\n"
    '-"""Ventas."""\n'
    '+"""Ventas del día."""\n'
    " import json\n"
)

# Quita el F401, pero deja una variable sin usar (ruff F841).
CREA_HALLAZGO_NUEVO = (
    "--- a/app/ventas.py\n"
    "+++ b/app/ventas.py\n"
    "@@ -1,7 +1,7 @@\n"
    ' """Ventas."""\n'
    "-import json\n"
    " \n"
    " \n"
    " def total(precios):\n"
    '     """Suma los precios."""\n'
    "+    sin_usar = 1\n"
    "     return sum(precios)\n"
)


def proyecto(contenido=VENTAS, ruta=RUTA):
    return [{"ruta": ruta, "contenido": contenido}]


def hallazgo_f401(archivos):
    """El hallazgo F401 que el motor encuentra de verdad en el original."""
    (hallazgo,) = [h for h in analizar(archivos) if h["regla"] == "ruff F401"]
    return hallazgo


def criterios(veredicto):
    return {c["nombre"]: c["cumple"] for c in veredicto.a_dict()["criterios"]}


def test_el_original_tiene_el_f401_en_la_linea_2():
    hallazgo = hallazgo_f401(proyecto())
    assert (hallazgo["archivo"], hallazgo["linea"], hallazgo["regla"]) == (RUTA, 2, "ruff F401")


# --- Los tres criterios ------------------------------------------------------------------------


def test_correccion_buena_cumple_los_3_criterios():
    archivos = proyecto()

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), CORRECCION_BUENA)

    assert veredicto.a_dict() == {
        "cumple": True,
        "resumen": "cumple los 3 criterios",
        "criterios": [
            {"nombre": "sintaxis", "cumple": True,
             "detalle": "el archivo corregido se lee sin errores de sintaxis"},
            {"nombre": "regla_resuelta", "cumple": True,
             "detalle": "ruff F401 en app/ventas.py: 1 antes, 0 después"},
            {"nombre": "sin_hallazgos_nuevos", "cumple": True,
             "detalle": "no aparece ningún hallazgo nuevo"},
        ],
    }


def test_correccion_que_rompe_la_sintaxis_se_rechaza():
    archivos = proyecto()

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), ROMPE_SINTAXIS)

    assert veredicto.cumple is False
    assert veredicto.resumen == "no cumple: sintaxis, regla_resuelta, sin_hallazgos_nuevos"
    sintaxis, regla, nuevos = veredicto.a_dict()["criterios"]
    assert sintaxis["cumple"] is False
    assert sintaxis["detalle"].startswith("el archivo corregido no se puede leer: línea 2")
    assert regla == {"nombre": "regla_resuelta", "cumple": False,
                     "detalle": "no se evaluó: el archivo no se puede leer"}
    assert nuevos == {"nombre": "sin_hallazgos_nuevos", "cumple": False,
                      "detalle": "no se evaluó: el archivo no se puede leer"}


def test_correccion_que_deja_la_regla_se_rechaza():
    archivos = proyecto()

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), DEJA_LA_REGLA)

    assert veredicto.cumple is False
    assert veredicto.resumen == "no cumple: regla_resuelta"
    assert criterios(veredicto) == {
        "sintaxis": True, "regla_resuelta": False, "sin_hallazgos_nuevos": True,
    }
    assert veredicto.criterios[1].detalle == "ruff F401 sigue en app/ventas.py: 1 antes, 1 después"


def test_correccion_que_crea_un_hallazgo_nuevo_se_rechaza():
    archivos = proyecto()

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), CREA_HALLAZGO_NUEVO)

    assert veredicto.cumple is False
    assert veredicto.resumen == "no cumple: sin_hallazgos_nuevos"
    assert criterios(veredicto) == {
        "sintaxis": True, "regla_resuelta": True, "sin_hallazgos_nuevos": False,
    }
    assert veredicto.criterios[2].detalle == (
        "aparecen hallazgos nuevos: ruff F841 en app/ventas.py (0 → 1)"
    )


def test_un_hallazgo_nuevo_en_otro_archivo_tambien_cuenta():
    # util.py define `formatear`, que solo llama ventas.py. Si la corrección quita esa llamada,
    # la función queda sin uso en util.py (regla propia codigo-muerto): es un hallazgo nuevo.
    util = '"""Utilidades."""\n\n\ndef formatear(valor):\n    """Da formato."""\n    return str(valor)\n'
    ventas = VENTAS.replace("print(total([1, 2]))\n", "print(formatear(total([1, 2])))\n")
    archivos = [{"ruta": RUTA, "contenido": ventas}, {"ruta": "app/util.py", "contenido": util}]
    diff = (
        "--- a/app/ventas.py\n"
        "+++ b/app/ventas.py\n"
        "@@ -1,10 +1,9 @@\n"
        ' """Ventas."""\n'
        "-import json\n"
        " \n"
        " \n"
        " def total(precios):\n"
        '     """Suma los precios."""\n'
        "     return sum(precios)\n"
        " \n"
        " \n"
        "-print(formatear(total([1, 2])))\n"
        "+print(total([1, 2]))\n"
    )

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), diff)

    assert veredicto.resumen == "no cumple: sin_hallazgos_nuevos"
    assert veredicto.criterios[2].detalle == (
        "aparecen hallazgos nuevos: regla propia codigo-muerto en app/util.py (0 → 1)"
    )


def test_hallazgo_que_el_motor_no_reproduce_no_se_da_por_resuelto():
    archivos = proyecto()
    inventado = dict(hallazgo_f401(archivos), regla="ruff E501")

    veredicto = verificar_correccion(archivos, inventado, CORRECCION_BUENA)

    assert veredicto.cumple is False
    assert criterios(veredicto)["regla_resuelta"] is False
    assert "no encuentra ruff E501" in veredicto.criterios[1].detalle


def test_los_archivos_que_recibe_no_se_modifican():
    archivos = proyecto()
    copia = [dict(a) for a in archivos]

    verificar_correccion(archivos, hallazgo_f401(archivos), CORRECCION_BUENA)

    assert archivos == copia


def test_si_ruff_no_esta_no_se_inventa_un_veredicto(monkeypatch):
    import subprocess

    archivos = proyecto()
    hallazgo = hallazgo_f401(archivos)

    def sin_ruff(*_a, **_k):
        raise FileNotFoundError("ruff")

    monkeypatch.setattr(subprocess, "run", sin_ruff)
    with pytest.raises(MotorNoDisponible):
        verificar_correccion(archivos, hallazgo, CORRECCION_BUENA)


# --- Diffs que no aplican ------------------------------------------------------------------------


def no_aplica(diff, archivos=None):
    archivos = archivos or proyecto()
    hallazgo = hallazgo_f401(proyecto())
    veredicto = verificar_correccion(archivos, hallazgo, diff)
    assert veredicto.cumple is False
    assert veredicto.criterios == ()
    return veredicto.resumen


def test_diff_vacio_no_aplica():
    assert no_aplica("") == "no aplica: el diff está vacío"
    assert no_aplica("  \n\n") == "no aplica: el diff está vacío"


def test_diff_cuyo_contexto_no_coincide_no_aplica():
    diff = CORRECCION_BUENA.replace(' """Ventas."""\n', ' """Compras."""\n')
    assert no_aplica(diff) == "no aplica: el bloque 1 no coincide con el archivo en la línea 1"


def test_diff_cuya_linea_borrada_no_coincide_no_aplica():
    diff = CORRECCION_BUENA.replace("-import json\n", "-import yaml\n")
    assert no_aplica(diff) == "no aplica: el bloque 1 no coincide con el archivo en la línea 1"


def test_sin_fuzz_un_bloque_en_otra_linea_no_aplica():
    # Mismas líneas que el archivo, pero la cabecera dice que empiezan en la línea 3.
    diff = CORRECCION_BUENA.replace("@@ -1,5 +1,4 @@", "@@ -3,5 +3,4 @@")
    assert no_aplica(diff) == "no aplica: el bloque 1 no coincide con el archivo en la línea 3"


def test_diff_a_otro_archivo_no_aplica():
    diff = CORRECCION_BUENA.replace("app/ventas.py", "app/compras.py")
    assert no_aplica(diff) == (
        "no aplica: el diff toca otro archivo (app/compras.py), no el del hallazgo (app/ventas.py)"
    )


def test_diff_de_dos_archivos_no_aplica():
    otro = CORRECCION_BUENA.replace("app/ventas.py", "app/compras.py")
    assert no_aplica(CORRECCION_BUENA + otro) == "no aplica: el diff toca más de un archivo"


@pytest.mark.parametrize(
    ("ruta", "motivo"),
    [
        ("../app/ventas.py", "no aplica: el diff usa una ruta con '..' (../app/ventas.py)"),
        ("/etc/passwd", "no aplica: el diff usa una ruta absoluta (/etc/passwd)"),
        ("C:/Windows/win.ini", "no aplica: el diff usa una ruta absoluta (C:/Windows/win.ini)"),
    ],
)
def test_ruta_peligrosa_no_aplica(ruta, motivo):
    diff = CORRECCION_BUENA.replace("a/app/ventas.py", ruta).replace("b/app/ventas.py", ruta)
    assert no_aplica(diff) == motivo


def test_diff_que_crea_un_archivo_no_aplica():
    diff = CORRECCION_BUENA.replace("--- a/app/ventas.py", "--- /dev/null")
    assert no_aplica(diff) == (
        "no aplica: el diff crea o borra un archivo; solo se acepta modificar el del hallazgo"
    )


def test_diff_de_mas_de_200_kb_no_aplica():
    relleno = "".join(f"+# comentario {i:06d} " + "x" * 80 + "\n" for i in range(2500))
    assert no_aplica(CORRECCION_BUENA + relleno) == "no aplica: el diff pasa de 200 KB"


def test_cabecera_de_bloque_con_cuentas_falsas_no_aplica():
    diff = CORRECCION_BUENA.replace("@@ -1,5 +1,4 @@", "@@ -1,6 +1,4 @@")
    assert no_aplica(diff) == (
        "no aplica: el bloque 1 no tiene las líneas que dice su cabecera (-6 +4)"
    )


def test_diff_sin_cabeceras_no_aplica():
    assert no_aplica("-import json\n") == (
        "no aplica: el diff no trae las cabeceras --- y +++ de un archivo"
    )


def test_hallazgo_de_un_archivo_que_no_esta_no_aplica():
    hallazgo = dict(hallazgo_f401(proyecto()), archivo="app/otro.py")
    veredicto = verificar_correccion(proyecto(), hallazgo, CORRECCION_BUENA)
    assert veredicto.a_dict() == {
        "cumple": False,
        "resumen": "no aplica: el archivo del hallazgo (app/otro.py) no está en el proyecto",
        "criterios": [],
    }


# --- El aplicador del diff -----------------------------------------------------------------------


def test_aplicar_diff_quita_la_linea_y_deja_lo_demas_igual():
    assert aplicar_diff(VENTAS, CORRECCION_BUENA, RUTA) == (
        '"""Ventas."""\n'
        "\n"
        "\n"
        "def total(precios):\n"
        '    """Suma los precios."""\n'
        "    return sum(precios)\n"
        "\n"
        "\n"
        "print(total([1, 2]))\n"
    )


def test_aplicar_diff_con_dos_bloques_y_preambulo_de_git():
    original = "a\nb\nc\nd\ne\nf\ng\nh\n"
    diff = (
        "diff --git a/x.py b/x.py\n"
        "index 1111111..2222222 100644\n"
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -1,2 +1,2 @@\n"
        "-a\n"
        "+A\n"
        " b\n"
        "@@ -7,2 +7,3 @@\n"
        " g\n"
        "+g2\n"
        " h\n"
    )
    assert aplicar_diff(original, diff, "x.py") == "A\nb\nc\nd\ne\nf\ng\ng2\nh\n"


def test_aplicar_diff_respeta_no_newline_at_end_of_file():
    diff = (
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -1 +1 @@\n"
        "-x = 1\n"
        "+x = 2\n"
        "\\ No newline at end of file\n"
    )
    assert aplicar_diff("x = 1\n", diff, "x.py") == "x = 2"


# --- H1 de la auditoría S019-P3: el original se corta solo por \n, como el diff ------------------


def test_un_separador_de_linea_unicode_dentro_de_una_cadena_no_rompe_la_correccion():
    # U+2028 es un carácter válido dentro de una cadena de Python, pero str.splitlines() corta ahí.
    con_u2028 = VENTAS.replace(
        "    return sum(precios)\n", "    print('a b')\n    return sum(precios)\n"
    )
    archivos = proyecto(con_u2028)

    veredicto = verificar_correccion(archivos, hallazgo_f401(archivos), CORRECCION_BUENA)

    assert veredicto.resumen == "cumple los 3 criterios"


def test_un_salto_de_pagina_en_una_linea_se_conserva_al_aplicar():
    # \x0c (salto de página) es espacio para Python y str.splitlines() también corta ahí.
    original = "a = 1\n\x0c\nb = 2\nc = 3\n"
    diff = (
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -3,2 +3,2 @@\n"
        " b = 2\n"
        "-c = 3\n"
        "+c = 4\n"
    )
    assert aplicar_diff(original, diff, "x.py") == "a = 1\n\x0c\nb = 2\nc = 4\n"


# --- H2 de la auditoría S019-P3: dos guardas que no tenían prueba --------------------------------


def test_diff_cuyo_mas_mas_mas_nombra_otro_archivo_no_aplica():
    diff = CORRECCION_BUENA.replace("+++ b/app/ventas.py", "+++ b/app/compras.py")
    assert no_aplica(diff) == (
        "no aplica: el diff toca otro archivo (app/compras.py), no el del hallazgo (app/ventas.py)"
    )


def test_bloques_en_orden_inverso_no_aplican():
    original = "a\nb\nc\nd\ne\nf\ng\nh\n"
    diff = (
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -7,2 +7,3 @@\n"
        " g\n"
        "+g2\n"
        " h\n"
        "@@ -1,2 +1,2 @@\n"
        "-a\n"
        "+A\n"
        " b\n"
    )
    with pytest.raises(DiffNoAplica, match="el bloque 2 cae fuera del archivo o encima de otro"):
        aplicar_diff(original, diff, "x.py")


# --- No ejecuta nada -----------------------------------------------------------------------------


def test_verificar_no_ejecuta_el_codigo_original_ni_el_corregido(tmp_path):
    abierto = tmp_path / "sentinels-p3"
    por_sistema = tmp_path / "sentinels-p3-os"
    ruta_abierto = abierto.as_posix()
    ruta_sistema = por_sistema.as_posix()
    peligroso = (
        '"""Peligroso."""\n'
        "import os\n"
        "import sys\n"
        "\n"
        f'os.system("echo hola > {ruta_sistema}")\n'
        f'open("{ruta_abierto}", "w").write("se ejecuto")\n'
    )
    archivos = [{"ruta": "app/peligroso.py", "contenido": peligroso}]
    (hallazgo,) = [h for h in analizar(archivos) if h["regla"] == "ruff F401"]
    diff = (
        "--- a/app/peligroso.py\n"
        "+++ b/app/peligroso.py\n"
        "@@ -1,4 +1,3 @@\n"
        ' """Peligroso."""\n'
        " import os\n"
        "-import sys\n"
        " \n"
    )

    veredicto = verificar_correccion(archivos, hallazgo, diff)

    assert veredicto.resumen == "cumple los 3 criterios"
    assert not abierto.exists()
    assert not por_sistema.exists()


PROHIBIDAS = ("exec(", "eval(", "compile(", "importlib")


def prohibidas_en(texto):
    return [p for p in PROHIBIDAS if re.search(re.escape(p), texto)]


def test_el_verificador_no_usa_exec_eval_compile_ni_importlib():
    fuente = Path(__file__).parents[1] / "app" / "ia" / "verificador_correccion.py"
    assert prohibidas_en(fuente.read_text(encoding="utf-8")) == []


def test_control_positivo_la_busqueda_si_encuentra_las_palabras():
    sembrado = 'exec(x); eval(y); compile(z, "f", "exec"); import importlib'
    assert prohibidas_en(sembrado) == ["exec(", "eval(", "compile(", "importlib"]
