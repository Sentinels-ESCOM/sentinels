from app.rutas.historial import comparar_hallazgos


def test_comparar_por_clave_nuevos_resueltos_persistentes():
    a = [{"clave": "x"}, {"clave": "y"}, {"clave": "z"}]
    b = [{"clave": "y"}, {"clave": "z"}, {"clave": "w"}]
    r = comparar_hallazgos(a, b)
    assert [h["clave"] for h in r["nuevos"]] == ["w"]
    assert [h["clave"] for h in r["resueltos"]] == ["x"]
    assert [h["clave"] for h in r["persistentes"]] == ["y", "z"]
