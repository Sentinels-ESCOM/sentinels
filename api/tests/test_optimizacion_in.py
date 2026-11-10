from app.motor.analizar import analizar


def _in_lista(contenido):
    hs = analizar([{"ruta": "x.py", "contenido": contenido}])
    return [h for h in hs if h.get("eje") == "optimizacion" and "in-lista-en-bucle" in h["regla"]]


def test_in_sobre_lista_creada_en_el_archivo_se_marca():
    c = ("def f(xs):\n    lista = [1, 2, 3]\n    n = 0\n    for x in xs:\n"
         "        if x in lista:\n            n += 1\n    return n\n")
    assert _in_lista(c)


def test_in_sobre_set_no_se_marca():
    c = ("def f(xs):\n    s = {1, 2, 3}\n    n = 0\n    for x in xs:\n"
         "        if x in s:\n            n += 1\n    return n\n")
    assert not _in_lista(c)


def test_limpio_con_set_en_bucle_no_da_hallazgos():
    # SP7-A01.3: el parámetro va anotado como set; sin anotación ahora sí se marca.
    c = ("def f(xs, permitidos: set[int]):\n    s = {1, 2, 3}\n    n = 0\n    for x in xs:\n"
         "        if x in s:\n            n += 1\n        if x in permitidos:\n            n += 1\n"
         "    return n\n")
    hs = analizar([{"ruta": "x.py", "contenido": c}])
    assert not [h for h in hs if h.get("eje") == "optimizacion"]


def test_in_sobre_parametro_sin_anotar_se_marca():
    c = ("def f(candidatos, permitidos):\n    n = 0\n    for c in candidatos:\n"
         "        if c in permitidos:\n            n += 1\n    return n\n")
    hs = _in_lista(c)
    assert [h["linea"] for h in hs] == [4]
    assert "set" in hs[0]["mensaje"]


def test_in_sobre_literal_de_set_no_se_marca():
    c = "def f(xs):\n    n = 0\n    for x in xs:\n        if x in {1, 2}:\n            n += 1\n    return n\n"
    assert _in_lista(c) == []


def test_in_sobre_parametro_anotado_como_set_no_se_marca():
    c = ("def f(xs, parametro: set[int]):\n    n = 0\n    for x in xs:\n"
         "        if x in parametro:\n            n += 1\n    return n\n")
    assert _in_lista(c) == []


def test_in_sobre_parametro_convertido_a_set_antes_del_bucle_no_se_marca():
    c = ("def f(xs, permitidos):\n    permitidos = set(permitidos)\n    n = 0\n    for x in xs:\n"
         "        if x in permitidos:\n            n += 1\n    return n\n")
    assert _in_lista(c) == []
