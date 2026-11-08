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
    c = ("def f(xs, permitidos):\n    s = {1, 2, 3}\n    n = 0\n    for x in xs:\n"
         "        if x in s:\n            n += 1\n        if x in permitidos:\n            n += 1\n"
         "    return n\n")
    hs = analizar([{"ruta": "x.py", "contenido": c}])
    assert not [h for h in hs if h.get("eje") == "optimizacion"]
