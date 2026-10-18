# SP4-A15 · Arrastre: prueba negativa de la carga por GitHub

Autor: Valois · Rama: `feat/plataforma/carga-github-negativa`
Prueba: `api/tests/test_github_ruta.py::test_otra_cuenta_no_carga_en_proyecto_ajeno_404`

| Sub | Qué se hizo | Evidencia |
|---|---|---|
| A15.1 | La cuenta B hace `POST /proyectos/{id}/github` sobre el proyecto de A: responde 404 y los archivos de A quedan idénticos (0 archivos nuevos, nada reemplazado). La descarga de GitHub va simulada, sin red. | Corrida roja y verde 2 (la prueba pasa en verde 2) |
| A15.2 | Se quitó a propósito el chequeo de dueño en `proyecto_propio` (`app/deps.py`, la condición pasó a `if False:`): la prueba se puso roja; se restauró con `git restore app/deps.py` y todo volvió a verde. | Salidas roja y verde 2 |

## Capturas

![Prueba nueva en verde](prueba7correcta.jpg)
![Prueba en verde, corrida del archivo](prueba7.1.jpg)
![Prueba en rojo con el chequeo de dueño quitado](pruebanegativa.jpg)
![Detalle del fallo](pruebanegativa1.1.jpg)

## Corrida con el chequeo de dueño quitado (roja)

Falla solo la prueba nueva: Beto ya no recibe 404 y la ruta responde 200. Las otras 6 pruebas del archivo siguen pasando.

```
......F                                                                  [100%]
================================== FAILURES ===================================
_______________ test_otra_cuenta_no_carga_en_proyecto_ajeno_404 _______________

cliente = <starlette.testclient.TestClient object at 0x0000026CC4F6E250>
falso = <tests.conftest.SupabaseFalso object at 0x0000026CC4F6DD00>
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x0000026CC4F8CD50>

    def test_otra_cuenta_no_carga_en_proyecto_ajeno_404(cliente, falso, monkeypatch):
        # Ana crea su proyecto y carga main.py
        _parchar(monkeypatch, valor=_zip())
        pid = crear_proyecto(cliente, token="token-ana")
        r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
        assert r.status_code == 200
        antes = [dict(f) for f in falso.archivos[pid]]

        # Beto intenta cargar otro repo en el proyecto de Ana
        _parchar(monkeypatch, valor=_zip(nombre="o-r-abc/otro.py", texto="print('beto')\n"))
        r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-beto"))

>       assert r.status_code == 404
E       assert 200 == 404
E        +  where 200 = <Response [200 OK]>.status_code

tests\test_github_ruta.py:86: AssertionError
============================== warnings summary ===============================
..\.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\sextoS\IdS\sentinels\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/test_github_ruta.py::test_otra_cuenta_no_carga_en_proyecto_ajeno_404
1 failed, 6 passed, 1 warning in 0.38s
```

## Corrida después de restaurar `deps.py` (verde)

Con `git status --short` sin `deps.py` modificado. Incluye todas las pruebas de la API.

```
........................................................................ [ 28%]
........................................................................ [ 57%]
........................................................................ [ 86%]
..................................                                       [100%]
============================== warnings summary ===============================
..\.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\sextoS\IdS\sentinels\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
250 passed, 1 warning in 1.44s
```

## Nota

Para correr las pruebas se necesitó instalar `jsonschema` en el entorno local, porque `test_hallazgo.py` (traído desde `develop`) lo importa. No cambió ningún archivo del repositorio.

## No incluido

Nuevas validaciones de la carga por GitHub.
