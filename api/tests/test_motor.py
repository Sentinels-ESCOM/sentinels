from pathlib import Path

from app.motor import analizar

CORPUS = Path(__file__).parent / "corpus" / "buenas_practicas"


def _leer(nombre):
    p = CORPUS / nombre
    return {"ruta": nombre, "contenido": p.read_text(encoding="utf-8")}


def test_rf07_detecta_nombres_incorrectos():
    hallazgos = analizar([_leer("rf07_nombres.py")])
    assert any(h["rf"] == "RF-07" for h in hallazgos)


def test_limpio_sin_falsos_positivos():
    assert analizar([_leer("limpio.py")]) == []


def test_rf08_detecta_docstrings_faltantes():
    hallazgos = analizar([_leer("rf08_docstrings.py")])
    assert any(h["rf"] == "RF-08" for h in hallazgos)


def test_rf09_detecta_formato():
    hallazgos = analizar([_leer("rf09_formato.py")])
    assert any(h["rf"] == "RF-09" for h in hallazgos)


def test_hallazgo_dice_su_regla_de_origen():
    hallazgos = analizar([_leer("rf07_nombres.py")])
    assert hallazgos
    assert all(h["regla"] and h["instrumento"]["nombre"] for h in hallazgos)


def test_rf10_detecta_complejidad():
    hallazgos = analizar([_leer("rf10_complejidad.py")])
    assert any(h["rf"] == "RF-10" for h in hallazgos)


def test_rf11_detecta_codigo_muerto_o_duplicado():
    hallazgos = analizar([_leer("rf11_codigo_muerto.py")])
    assert any(h["rf"] == "RF-11" for h in hallazgos)


def test_rf12_detecta_manejo_de_errores():
    hallazgos = analizar([_leer("rf12_errores.py")])
    assert any(h["rf"] == "RF-12" for h in hallazgos)


# --- S016: el motor entrega el formato único de Jess (ADR-0004) --------------------------------

import pytest  # noqa: E402

from app.hallazgos import validar_hallazgo  # noqa: E402

ARCHIVOS_CORPUS = sorted(p.name for p in CORPUS.glob("*.py"))


@pytest.mark.parametrize("nombre", ARCHIVOS_CORPUS)
def test_cada_hallazgo_del_motor_cumple_el_esquema(nombre):
    for h in analizar([_leer(nombre)]):
        validar_hallazgo(h)


def test_ids_unicos_en_un_analisis_de_varios_archivos():
    hallazgos = analizar([_leer(n) for n in ARCHIVOS_CORPUS])
    ids = [h["id"] for h in hallazgos]
    assert len(ids) == len(set(ids))


def test_regla_de_ruff_lleva_el_prefijo_de_la_herramienta():
    hallazgos = analizar([_leer("rf07_nombres.py")])
    de_ruff = [h for h in hallazgos if h["instrumento"]["nombre"] == "ruff"]
    assert de_ruff
    assert all(h["regla"].startswith("ruff ") for h in de_ruff)


def test_reglas_evaluadas_y_version_del_motor_se_exponen():
    from app.motor import REGLAS_EVALUADAS, VERSION_MOTOR

    assert VERSION_MOTOR == "0.1.0"
    assert "ruff N802" in REGLAS_EVALUADAS
    assert "regla propia except-sin-tipo" in REGLAS_EVALUADAS


def test_si_ruff_no_esta_el_motor_falla_en_vez_de_dar_cero_hallazgos(monkeypatch):
    import subprocess

    from app.motor import MotorNoDisponible

    def sin_ruff(*_a, **_k):
        raise FileNotFoundError("ruff")

    monkeypatch.setattr(subprocess, "run", sin_ruff)
    with pytest.raises(MotorNoDisponible):
        analizar([_leer("rf07_nombres.py")])


def test_toda_regla_de_un_hallazgo_esta_en_las_reglas_evaluadas():
    """RN-06: el reporte no puede traer un hallazgo de una regla que dice no haber evaluado."""
    from app.motor import REGLAS_EVALUADAS

    raro = (
        '"""Mod."""\n\n\ndef f(a):\n    """docstring sin punto y en\n    dos lineas sin resumen"""\n'
        "    l = 1\n    return a\n\n\nclass myError(Exception):\n    pass\n"
    )
    hallazgos = analizar([{"ruta": "raro.py", "contenido": raro}] + [_leer(n) for n in ARCHIVOS_CORPUS])
    fuera = {h["regla"] for h in hallazgos} - set(REGLAS_EVALUADAS)
    assert fuera == set()


def test_firma_seguridad_devuelve_eje_rf13_y_linea():
    archivo = {"ruta": "x.py", "contenido": "entrada = input()\neval(entrada)\n"}
    hallazgos = analizar([archivo])
    sec = [h for h in hallazgos if h.get("eje") == "seguridad"]
    assert len(sec) == 1
    assert sec[0]["rf"] == "RF-13"
    assert sec[0]["severidad"] == "crítica"
    assert sec[0]["linea"] == 2


def test_eval_sobre_constante_se_marca_con_severidad_baja():
    """T06.8 / RF-13: eval() sobre un valor literal fijo se distingue con severidad baja."""
    archivo = {"ruta": "x.py", "contenido": 'resultado = eval("1+1")\n'}
    hallazgos = analizar([archivo])
    sec = [h for h in hallazgos if h.get("eje") == "seguridad"]
    assert len(sec) == 1
    assert sec[0]["rf"] == "RF-13"
    assert sec[0]["regla"] == "regla propia eval-valor-fijo"
    assert sec[0]["severidad"] == "baja"
    assert sec[0]["linea"] == 1


def test_rf17_detecta_dependencia_vulnerable_en_requirements():
    """T06.10 / RF-17: requirements.txt con versión vulnerable conocida reporta CVE/GHSA."""
    from app.motor import REGLAS_EVALUADAS

    assert "regla propia dependencia-vulnerable" in REGLAS_EVALUADAS
    vuln = {"ruta": "requirements.txt", "contenido": "PyYAML==5.3\n"}
    hallazgos = analizar([vuln])
    assert len(hallazgos) == 1
    h = hallazgos[0]
    assert h["rf"] == "RF-17"
    assert h["regla"] == "regla propia dependencia-vulnerable"
    assert h["eje"] == "seguridad"
    assert h["linea"] == 1
    assert "CVE-2020-14343" in h["mensaje"]
    assert "GHSA-" in h["mensaje"]

    # Control limpio: versión corregida no genera hallazgo
    limpio = {"ruta": "requirements.txt", "contenido": "PyYAML==6.0.1\n"}
    assert analizar([limpio]) == []


def _seg(contenido):
    return [h for h in analizar([{"ruta": "x.py", "contenido": contenido}]) if h.get("eje") == "seguridad"]


def test_rf13_marca_exec_os_system_y_shell_con_dato_externo():
    assert _seg("import os\nx = input()\nos.system(x)\n")
    assert _seg("import subprocess\nc = input()\nsubprocess.run(c, shell=True)\n")
    assert _seg("c = input()\nexec(c)\n")
    assert _seg("c = input()\ncodigo = compile(c, 'x', 'exec')\nexec(codigo)\n")


def test_rf13_no_marca_constantes():
    assert not _seg('import os\nos.system("ls")\n')
    assert not _seg('import subprocess\nsubprocess.run(["ls"], shell=False)\n')
    assert not _seg('exec("x = 1")\n')


def test_rf14_marca_sql_armado_y_no_los_parametros():
    assert _seg('cur.execute(f"SELECT * FROM t WHERE id = {x}")\n')
    assert _seg('cur.execute("SELECT * FROM t WHERE id = " + x)\n')
    assert _seg('cur.execute("SELECT * FROM t WHERE id = %s" % x)\n')
    assert not _seg('cur.execute("SELECT * FROM t WHERE id = ?", (x,))\n')


def test_rf16_pickle_yaml_md5_random_token():
    assert _seg("import pickle\ndato = input()\npickle.loads(dato)\n")
    assert _seg("import yaml\nyaml.load(open('a'))\n")
    assert not _seg("import yaml\nyaml.load(open('a'), Loader=yaml.SafeLoader)\n")
    assert _seg("import hashlib\nhashlib.md5(password.encode())\n")
    assert not _seg("import hashlib\nhashlib.md5(b'archivo').hexdigest()\n")
    assert _seg("import random\ntoken = random.randint(0, 9)\n")


def test_rf16_cada_hallazgo_dice_su_regla_de_origen():
    casos = {
        "pickle-dato-externo": "import pickle\ndato = input()\npickle.loads(dato)\n",
        "yaml-load-sin-loader": "import yaml\nyaml.load(open('a'))\n",
        "hash-debil-contrasena": "import hashlib\nhashlib.md5(password.encode())\n",
        "random-para-token": "import random\ntoken = random.randint(0, 9)\n",
    }
    for regla_esperada, contenido in casos.items():
        hallazgos = [
            h for h in analizar([{"ruta": "x.py", "contenido": contenido}])
            if h.get("eje") == "seguridad" and h["rf"] == "RF-16"
        ]
        assert hallazgos, regla_esperada
        for h in hallazgos:
            assert regla_esperada in h["regla"]
            assert h["instrumento"]["nombre"] == "regla propia"
            assert h["version_motor"]


def test_rf16_random_para_token_dentro_de_una_funcion():
    contenido = (
        "import random\n"
        "\n"
        "def generar_token():\n"
        "    return \"\".join(random.choices(\"abcdef0123456789\", k=32))\n"
    )
    hallazgos = [
        h for h in analizar([{"ruta": "x.py", "contenido": contenido}])
        if h.get("eje") == "seguridad" and h["rf"] == "RF-16"
    ]
    assert hallazgos, "random dentro de generar_token debe marcarse como RF-16"


def test_rf13_parametro_y_concatenacion_se_marcan():
    casos = [
        "def ejecutar(c):\n    return eval(c)\n",
        "import os\n\ndef limpiar(carpeta):\n    os.system(\"ls \" + carpeta)\n",
        "import os\n\ndef correr(cmd):\n    os.system(cmd)\n",
    ]
    for contenido in casos:
        hallazgos = [
            h for h in analizar([{"ruta": "x.py", "contenido": contenido}])
            if h.get("eje") == "seguridad" and h["rf"] == "RF-13"
        ]
        assert hallazgos, contenido


def test_e501_se_reporta_desde_100_caracteres():
    linea_99 = "x = '" + "a" * 93 + "'"   # 99 caracteres
    linea_100 = "x = '" + "a" * 94 + "'"  # 100 caracteres
    assert len(linea_99) == 99 and len(linea_100) == 100
    e501_99 = [h for h in analizar([{"ruta": "x.py", "contenido": linea_99 + "\n"}])
               if h["regla"].endswith("E501")]
    e501_100 = [h for h in analizar([{"ruta": "x.py", "contenido": linea_100 + "\n"}])
                if h["regla"].endswith("E501")]
    assert not e501_99, "una línea de 99 caracteres no debe marcarse"
    assert e501_100, "una línea de 100 caracteres sí debe marcarse"


def test_funciones_de_prueba_no_se_reportan_como_codigo_muerto():
    """PA-036.5 / SP10-A01.1: El motor no marca como código muerto las funciones de prueba."""
    archivos = [
        {
            "ruta": "tests/test_operaciones.py",
            "contenido": "def test_suma():\n    assert 1 + 1 == 2\n",
        },
        {
            "ruta": "test_calculadora.py",
            "contenido": "def test_resta():\n    assert 2 - 1 == 1\n",
        },
        {
            "ruta": "modulo.py",
            "contenido": "def test_auxiliar():\n    assert True\n\ndef funcion_sin_uso():\n    pass\n",
        },
    ]
    hallazgos = analizar(archivos)
    muertos = [h for h in hallazgos if "codigo-muerto" in h["regla"]]
    
    # Solo funcion_sin_uso en modulo.py debe marcarse
    assert len(muertos) == 1
    assert muertos[0]["archivo"] == "modulo.py"
    assert "funcion_sin_uso" in muertos[0]["mensaje"]
    assert not any("test_suma" in h["mensaje"] for h in muertos)
    assert not any("test_resta" in h["mensaje"] for h in muertos)
    assert not any("test_auxiliar" in h["mensaje"] for h in muertos)


# --- S042-P2 (H7): código patológico no tumba el análisis ---

ARCHIVO_NORMAL = {"ruta": "normal.py", "contenido": "def MiFuncion():\n    return eval(input())\n"}


def _reglas_por_archivo(hallazgos, archivo):
    return sorted({h["regla"] for h in hallazgos if h["archivo"] == archivo})


def test_expresion_de_3000_terminos_no_tumba_el_analisis():
    """`ast.parse` lanza RecursionError con 3000 términos: el archivo se trata como ilegible."""
    patologico = {"ruta": "enorme.py", "contenido": "x = " + " + ".join(["a"] * 3000) + "\n"}
    hallazgos = analizar([patologico, ARCHIVO_NORMAL])
    # El archivo de al lado conserva sus hallazgos: el de seguridad y el de nombre.
    reglas = _reglas_por_archivo(hallazgos, "normal.py")
    assert "regla propia eval-dato-externo" in reglas
    assert "ruff N802" in reglas
    # Del patológico no sale ninguna regla propia (no hay árbol que recorrer).
    assert not [r for r in _reglas_por_archivo(hallazgos, "enorme.py") if r.startswith("regla propia")]


def test_expresion_de_1200_terminos_no_tumba_el_analisis():
    """Con 1200 términos `ast.parse` sí lee el archivo, pero las reglas que recorren el árbol
    desbordan la pila: tampoco debe tumbar el análisis ni llevarse los hallazgos del vecino."""
    patologico = {"ruta": "larga.py", "contenido": "x = " + " + ".join(["a"] * 1200) + "\n"}
    hallazgos = analizar([patologico, ARCHIVO_NORMAL])
    reglas = _reglas_por_archivo(hallazgos, "normal.py")
    assert "regla propia eval-dato-externo" in reglas
    assert "ruff N802" in reglas
    assert not [r for r in _reglas_por_archivo(hallazgos, "larga.py") if r.startswith("regla propia")]


# --- S042-P2 (H4): el código muerto no recorre todo el proyecto una vez por archivo ---

def test_codigo_muerto_no_recorre_cada_arbol_una_vez_por_archivo(monkeypatch):
    """Con 20 archivos, antes cada árbol se recorría completo 20 veces solo para saber qué
    nombres se usan. Ahora ese recorrido se hace una vez por análisis: ningún árbol se recorre
    desde la raíz 20 veces o más, y el resultado es el mismo (la función sin uso sigue saliendo)."""
    import ast as ast_real
    import sys
    import types

    modulo = sys.modules["app.motor.analizar"]  # `app.motor.analizar` como atributo es la función
    recorridos_desde_la_raiz: dict[int, int] = {}

    def walk_contado(nodo):
        if isinstance(nodo, ast_real.Module):
            recorridos_desde_la_raiz[id(nodo)] = recorridos_desde_la_raiz.get(id(nodo), 0) + 1
        return ast_real.walk(nodo)

    ast_espia = types.SimpleNamespace(**{n: getattr(ast_real, n) for n in dir(ast_real)})
    ast_espia.walk = walk_contado
    monkeypatch.setattr(modulo, "ast", ast_espia)

    archivos = [
        {"ruta": f"modulo_{n}.py", "contenido": f"def usada_{n}():\n    return {n}\n\n\nusada_{n}()\n"}
        for n in range(19)
    ]
    archivos.append({"ruta": "suelto.py", "contenido": "def nadie_me_llama():\n    return 0\n"})

    hallazgos = analizar(archivos)

    muertos = [h for h in hallazgos if h["regla"] == "regla propia codigo-muerto"]
    assert [(h["archivo"], h["linea"]) for h in muertos] == [("suelto.py", 1)]
    assert len(recorridos_desde_la_raiz) == 20
    assert max(recorridos_desde_la_raiz.values()) < 20


# --- S042-P2.1: el id de cada hallazgo es único en su análisis y estable entre corridas ---

CARPETAS_PROFUNDAS = "dueno-repositorio-0123456789abcdef0123456789abcdef01234567/src/paquete/subpaquete/modulo/interno/"
CODIGO_CON_CINCO = (
    "import os\n"
    "import sys\n"
    "\n"
    "\n"
    "def MiFuncion():\n"
    "    return eval(input())\n"
    "\n"
    "\n"
    "def OtraFuncion():\n"
    "    return exec(input())\n"
)


def test_ruta_de_115_caracteres_da_un_id_distinto_por_hallazgo():
    """Antes el id se recortaba a 100 caracteres y con una ruta así todos quedaban iguales: la
    base rechazaba el lote y el análisis se guardaba sin hallazgos."""
    ruta = CARPETAS_PROFUNDAS + "servicio_cobros.py"
    assert len(ruta) == 115
    hallazgos = analizar([{"ruta": ruta, "contenido": CODIGO_CON_CINCO}])
    ids = [h["id"] for h in hallazgos]
    assert len(ids) >= 5
    assert len(set(ids)) == len(ids)
    assert all(len(i) <= 100 for i in ids)


def test_dos_archivos_con_el_mismo_prefijo_de_100_caracteres_no_comparten_ids():
    base = CARPETAS_PROFUNDAS + "x" * 10
    assert len(base) >= 100
    archivos = [
        {"ruta": base + "_uno.py", "contenido": CODIGO_CON_CINCO},
        {"ruta": base + "_dos.py", "contenido": CODIGO_CON_CINCO},
    ]
    hallazgos = analizar(archivos)
    ids = [h["id"] for h in hallazgos]
    assert len(ids) >= 10
    assert len(set(ids)) == len(ids)


def test_dos_hallazgos_iguales_en_la_misma_linea_llevan_ids_distintos_y_fijos():
    """Mismo archivo, línea y regla: los separa el ordinal. Los dos ids están escritos a mano
    (sha1 de «archivo NUL línea NUL regla NUL ordinal», 20 dígitos): si cambian, «comparar
    análisis» deja de reconocer los hallazgos de una corrida anterior."""
    hallazgos = analizar([{"ruta": "a.py", "contenido": "import os, sys\n"}])
    ids = [h["id"] for h in hallazgos if h["regla"] == "ruff F401"]
    assert ids == ["h-5880f0c0dc25d4110c86", "h-93ff9662a0be2b03aa78"]


def test_el_mismo_proyecto_da_los_mismos_ids_en_dos_corridas():
    archivos = [{"ruta": CARPETAS_PROFUNDAS + "servicio_cobros.py", "contenido": CODIGO_CON_CINCO}]
    primera = [(h["id"], h["linea"], h["regla"]) for h in analizar(archivos)]
    segunda = [(h["id"], h["linea"], h["regla"]) for h in analizar(archivos)]
    assert primera == segunda
    assert len(primera) >= 5


# --- S042-P2.1: ruff con un nombre que empieza con «-» y con código de salida de error ---

def test_un_archivo_cuyo_nombre_empieza_con_guion_si_se_analiza():
    """`-x.py` se leía como una opción de ruff: salía con error y el archivo daba 0 hallazgos."""
    hallazgos = analizar([{"ruta": "-x.py", "contenido": "import os\n"}])
    assert [(h["archivo"], h["linea"]) for h in hallazgos if h["regla"] == "ruff F401"] == [("-x.py", 1)]


def test_ruff_con_codigo_de_salida_de_error_no_se_toma_como_sin_hallazgos(monkeypatch):
    import subprocess
    import sys

    from app.motor import MotorNoDisponible

    modulo = sys.modules["app.motor.analizar"]

    def ruff_que_falla(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 2, stdout=b"", stderr=b"error: algo interno")

    monkeypatch.setattr(modulo.subprocess, "run", ruff_que_falla)
    with pytest.raises(MotorNoDisponible):
        modulo._analizar_ruff("a.py", "import os\n", "0.0.0")


def test_si_ruff_se_cae_con_un_archivo_el_resto_del_proyecto_se_analiza(monkeypatch):
    """Una caída del proceso (ni 0, ni 1, ni 2) deja ese archivo sin hallazgos de ruff, no más."""
    import subprocess
    import sys

    modulo = sys.modules["app.motor.analizar"]

    def ruff_que_se_cae(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], -11, stdout=b"", stderr=b"")

    monkeypatch.setattr(modulo.subprocess, "run", ruff_que_se_cae)
    assert modulo._analizar_ruff("a.py", "import os\n", "0.0.0") == []
