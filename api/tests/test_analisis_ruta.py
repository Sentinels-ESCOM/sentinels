"""POST /proyectos/{id}/analisis y GET …/analisis/ultimo (SP4-A19.3, A19.4; escrito en la S016).

Sin red ni llaves: Supabase simulado en memoria con la RLS de la migración de A19. Los esperados
se escriben a mano (R5).
"""

from pathlib import Path

from app.hallazgos import validar_hallazgo
from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

CORPUS = Path(__file__).parent / "corpus" / "buenas_practicas"

# Un archivo con dos defectos que el motor tiene que encontrar, escrito a mano:
# línea 1: falta docstring del módulo (ruff D100); línea 4: except sin tipo (regla propia).
CON_DEFECTOS = (
    "def leer():\n"
    "    try:\n"
    "        return 1\n"
    "    except:\n"
    "        return 0\n"
)


def _analizar(cliente, pid, token="token-ana"):
    return cliente.post(f"/proyectos/{pid}/analisis", headers=con_token(token))


def _ultimo(cliente, pid, token="token-ana"):
    return cliente.get(f"/proyectos/{pid}/analisis/ultimo", headers=con_token(token))


def test_analizar_el_corpus_guarda_y_devuelve_los_conteos(cliente):
    pid = crear_proyecto(cliente)
    archivos = {p.name: p.read_text(encoding="utf-8") for p in CORPUS.glob("*.py")}
    assert subir_zip(cliente, pid, hacer_zip(archivos)).status_code == 200

    r = _analizar(cliente, pid)
    assert r.status_code == 201
    resumen = r.json()
    assert resumen["total"] > 0
    assert resumen["version_motor"] == "0.1.0"

    u = _ultimo(cliente, pid)
    assert u.status_code == 200
    datos = u.json()
    # RF-25: los conteos coinciden con la lista, por severidad y por regla
    assert datos["total"] == len(datos["hallazgos"]) == resumen["total"]
    assert sum(datos["por_severidad"].values()) == datos["total"]
    assert sum(datos["por_regla"].values()) == datos["total"]
    for regla, n in datos["por_regla"].items():
        assert n == sum(1 for h in datos["hallazgos"] if h["regla"] == regla)
    # RN-06: dice qué reglas evaluó
    assert "regla propia except-sin-tipo" in datos["reglas_evaluadas"]
    # El limpio no aparece en la lista
    assert not [h for h in datos["hallazgos"] if h["archivo"] == "limpio.py"]
    # Cada hallazgo cumple el formato único (ADR-0004)
    for h in datos["hallazgos"]:
        validar_hallazgo(dict(h, id="x"))


def test_el_defecto_sembrado_sale_con_archivo_linea_y_regla(cliente):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"app/datos.py": CON_DEFECTOS}))
    assert _analizar(cliente, pid).status_code == 201
    hallazgos = _ultimo(cliente, pid).json()["hallazgos"]
    assert {"archivo": "app/datos.py", "linea": 4, "regla": "regla propia except-sin-tipo"} in [
        {k: h[k] for k in ("archivo", "linea", "regla")} for h in hallazgos
    ]


def test_los_archivos_de_otro_lenguaje_no_se_analizan(cliente):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS, "notas.js": "var x = 1\n"}))
    _analizar(cliente, pid)
    archivos = {h["archivo"] for h in _ultimo(cliente, pid).json()["hallazgos"]}
    assert archivos == {"app.py"}


def test_sin_archivos_de_python_da_422(cliente):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"LEEME.md": "# hola\n"}))
    r = _analizar(cliente, pid)
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert r.json()["mensaje"] == "El proyecto no tiene archivos de Python para analizar."


def test_sin_analisis_da_404_con_su_mensaje(cliente):
    pid = crear_proyecto(cliente)
    r = _ultimo(cliente, pid)
    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"
    assert r.json()["mensaje"] == "Este proyecto todavía no se ha analizado."


def test_la_cuenta_b_no_puede_analizar_ni_ver_el_analisis_de_a(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    assert _analizar(cliente, pid).status_code == 201
    antes = len(falso.analisis)

    assert _analizar(cliente, pid, token="token-beto").status_code == 404
    assert _ultimo(cliente, pid, token="token-beto").status_code == 404
    assert len(falso.analisis) == antes  # B no creó ningún análisis


def test_borrar_el_proyecto_borra_sus_analisis(cliente, falso):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    _analizar(cliente, pid)
    assert cliente.delete(f"/proyectos/{pid}", headers=con_token("token-ana")).status_code == 204
    assert [a for a in falso.analisis if a["proyecto_id"] == pid] == []


def test_el_codigo_analizado_nunca_se_ejecuta(cliente, tmp_path):
    testigo = tmp_path / "ejecutado.txt"
    malicioso = f"open({str(testigo)!r}, 'w').write('si')\nimport os\nos.system('echo hola')\n"
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"malo.py": malicioso}))
    assert _analizar(cliente, pid).status_code == 201
    assert not testigo.exists()


def test_sin_token_da_401(cliente):
    assert cliente.post("/proyectos/x/analisis").status_code == 401
    assert cliente.get("/proyectos/x/analisis/ultimo").status_code == 401
