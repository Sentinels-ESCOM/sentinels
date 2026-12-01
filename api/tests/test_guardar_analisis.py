"""S042-P2.1: `ClienteSupabase.guardar_analisis` no deja un análisis sin sus hallazgos.

El análisis se inserta primero y los hallazgos después, por lotes. Si un lote falla, el análisis
recién creado se borra (la base borra en cascada lo que sí entró) y el error es el de siempre.
Sin red: un `httpx.MockTransport` hace de Supabase y guarda en memoria lo que queda.
"""

import httpx
import pytest

from app.supabase import ClienteSupabase, ErrorSupabase

PID = "11111111-1111-4111-8111-111111111111"
AID = "00000000-0000-4000-8000-000000000001"
RESUMEN = {"total": 2, "por_severidad": {"alta": 0, "media": 0, "baja": 2}, "por_regla": {},
           "reglas_evaluadas": [], "version_motor": "x"}


def _hallazgo(n: int) -> dict:
    return {
        "id": f"h-{n}", "archivo": "a.py", "linea": n, "regla": "ruff F401", "rf": "RF-09",
        "severidad": "baja", "mensaje": "m", "instrumento": {"nombre": "ruff", "version": "1"},
        "estado": "detectado por regla", "version_motor": "x",
    }


class SupabaseDeMentira:
    """Guarda en memoria análisis y hallazgos; `estado_hallazgos` es lo que responde a su POST."""

    def __init__(self, estado_hallazgos: int = 201, estado_borrado: int = 204):
        self.estado_hallazgos = estado_hallazgos
        self.estado_borrado = estado_borrado
        self.analisis: list[str] = []
        self.hallazgos = 0
        self.peticiones: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.peticiones.append(request)
        if request.url.path == "/rest/v1/analisis" and request.method == "POST":
            self.analisis.append(AID)
            return httpx.Response(201, json=[{"id": AID, "created_at": "2026-11-30T00:00:00Z"}])
        if request.url.path == "/rest/v1/hallazgos" and request.method == "POST":
            if self.estado_hallazgos == 201:
                self.hallazgos += 2
                return httpx.Response(201)
            return httpx.Response(self.estado_hallazgos, json={"message": "duplicate key value"})
        if request.url.path == "/rest/v1/analisis" and request.method == "DELETE":
            if self.estado_borrado == 204:
                self.analisis.remove(request.url.params["id"].removeprefix("eq."))
            return httpx.Response(self.estado_borrado)
        raise AssertionError(f"petición inesperada: {request.method} {request.url}")


def _guardar(base: SupabaseDeMentira):
    cliente = ClienteSupabase("https://x.supabase.co", "anon", transporte=httpx.MockTransport(base))
    return cliente.guardar_analisis("tok-ana", "ana-id", PID, dict(RESUMEN), [_hallazgo(1), _hallazgo(2)])


def test_guardado_normal_no_borra_nada():
    base = SupabaseDeMentira()

    fila = _guardar(base)

    assert fila["id"] == AID
    assert base.analisis == [AID]
    assert base.hallazgos == 2
    assert [p.method for p in base.peticiones] == ["POST", "POST"]


def test_si_fallan_los_hallazgos_no_queda_el_analisis():
    base = SupabaseDeMentira(estado_hallazgos=409)

    with pytest.raises(ErrorSupabase) as atrapado:
        _guardar(base)

    assert str(atrapado.value) == "No se pudo guardar los hallazgos"
    assert base.analisis == []  # sin análisis nuevo
    borrado = base.peticiones[-1]
    assert borrado.method == "DELETE"
    assert borrado.url.params["id"] == f"eq.{AID}"
    assert borrado.headers["Authorization"] == "Bearer tok-ana"  # con el token del usuario


def test_si_tampoco_se_puede_borrar_el_error_sigue_siendo_el_de_los_hallazgos():
    base = SupabaseDeMentira(estado_hallazgos=409, estado_borrado=500)

    with pytest.raises(ErrorSupabase) as atrapado:
        _guardar(base)

    assert str(atrapado.value) == "No se pudo guardar los hallazgos"
    assert [p.method for p in base.peticiones] == ["POST", "POST", "DELETE"]


# --- En la ruta ---

def test_la_ruta_responde_el_503_de_siempre_si_no_se_pudo_guardar(cliente, falso, monkeypatch):
    from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

    pid = crear_proyecto(cliente)
    assert subir_zip(cliente, pid, hacer_zip({"a.py": "import os\n"})).status_code == 200

    def no_se_pudo(*args, **kwargs):
        raise ErrorSupabase("No se pudo guardar los hallazgos")

    monkeypatch.setattr(falso, "guardar_analisis", no_se_pudo)

    r = cliente.post(f"/proyectos/{pid}/analisis", headers=con_token("token-ana"))

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }


def test_un_proyecto_con_carpetas_profundas_guarda_claves_distintas(cliente, falso):
    """Lo que se demuestra: una ruta de 115 caracteres ya no repite la clave que la base exige única."""
    from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

    ruta = (
        "dueno-repositorio-0123456789abcdef0123456789abcdef01234567/src/paquete/subpaquete/"
        "modulo/interno/servicio_cobros.py"
    )
    assert len(ruta) == 115
    pid = crear_proyecto(cliente)
    codigo = "import os\nimport sys\n\n\ndef MiFuncion():\n    return 1\n"
    assert subir_zip(cliente, pid, hacer_zip({ruta: codigo})).status_code == 200

    r = cliente.post(f"/proyectos/{pid}/analisis", headers=con_token("token-ana"))

    assert r.status_code == 201
    claves = [h["clave"] for h in falso.analisis[-1]["hallazgos"]]
    assert len(claves) >= 4
    assert len(set(claves)) == len(claves)
