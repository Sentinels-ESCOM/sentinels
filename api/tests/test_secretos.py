import json

from app.motor.analizar import analizar

AWS = "AKIAIOSFODNN7EXAMPLE"
GH = "ghp_" + "abcdefghijklmnopqrstuvwxyz0123456789"
ALEATORIO = "Xk9pQ2vL7mN4bR8tY1wZ5sD3"


def _sec(contenido):
    return [h for h in analizar([{"ruta": "x.py", "contenido": contenido}])
            if h.get("eje") == "seguridad" and h["rf"] == "RF-15"]


def test_detecta_llave_aws_y_token_github_por_patron():
    assert _sec(f'k = "{AWS}"\n')
    assert _sec(f'g = "{GH}"\n')


def test_el_secreto_completo_no_aparece_en_ningun_campo():
    for contenido in (f'k = "{AWS}"\n', f'g = "{GH}"\n',
                      'password = "hunter2hunter2"\n', f'token_api = "{ALEATORIO}"\n'):
        hallazgos = _sec(contenido)
        assert hallazgos
        texto = json.dumps(hallazgos)
        for valor in (AWS, GH, "hunter2hunter2", ALEATORIO):
            assert valor not in texto
        assert "****" in texto


def test_detecta_contrasena_y_cadena_de_alta_entropia():
    assert _sec('password = "hunter2hunter2"\n')
    assert _sec(f'token_api = "{ALEATORIO}"\n')


def test_frontera_no_se_marca():
    assert not _sec('password = os.environ["PASS"]\n')
    assert not _sec('texto = "Este es un texto largo sin ningún secreto dentro"\n')
    assert not _sec('clave = "aaaaaaaaaaaaaaaaaaaaaaaa"\n')
    assert not _sec('url_api = "https://sentinels-gaa7.onrender.com/health"\n')


def test_umbral_de_entropia_sale_de_variable_de_entorno(monkeypatch):
    assert _sec(f'token_api = "{ALEATORIO}"\n')
    monkeypatch.setenv("UMBRAL_ENTROPIA", "5.0")
    assert not _sec(f'token_api = "{ALEATORIO}"\n')
