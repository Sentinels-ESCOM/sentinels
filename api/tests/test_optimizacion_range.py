from app.motor.analizar import analizar


def _range_len(c):
    hs = analizar([{"ruta": "x.py", "contenido": c}])
    return [h for h in hs if h.get("eje") == "optimizacion" and "range-len" in h["regla"]]


def test_range_len_que_solo_lee_x_i_se_marca():
    c = "def f(xs):\n    t = 0\n    for i in range(len(xs)):\n        t += xs[i]\n    return t\n"
    assert _range_len(c)


def test_range_len_que_usa_el_indice_como_numero_no_se_marca():
    c = "def f(xs):\n    t = 0\n    for i in range(len(xs)):\n        t += i\n    return t\n"
    assert not _range_len(c)
