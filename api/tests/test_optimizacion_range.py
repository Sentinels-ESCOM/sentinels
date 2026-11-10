from app.motor.analizar import analizar


def _range_len(c):
    hs = analizar([{"ruta": "x.py", "contenido": c}])
    return [h for h in hs if h.get("eje") == "optimizacion" and "range-len" in h["regla"]]


def test_range_len_que_solo_lee_x_i_se_marca():
    c = "def f(xs):\n    t = 0\n    for i in range(len(xs)):\n        t += xs[i]\n    return t\n"
    assert _range_len(c)


def test_range_len_que_usa_el_indice_como_numero_tambien_se_marca():
    # SP7-A01.3 (decisión del 9-nov): el corpus de Mariana marca range(len(...)) aunque no lea xs[i].
    c = "def f(xs):\n    t = 0\n    for i in range(len(xs)):\n        t += i\n    return t\n"
    hs = _range_len(c)
    assert [h["linea"] for h in hs] == [3]
    assert "enumerate" in hs[0]["mensaje"]


def test_range_len_con_x_i_da_un_solo_hallazgo_en_la_linea():
    c = "def f(xs):\n    t = 0\n    for i in range(len(xs)):\n        t += xs[i] + i\n    return t\n"
    assert [h["linea"] for h in _range_len(c)] == [3]


def test_range_con_numero_fijo_no_se_marca():
    c = "def f():\n    t = 0\n    for i in range(5):\n        t += i\n    return t\n"
    assert _range_len(c) == []
