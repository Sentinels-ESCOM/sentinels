"""GET /inicio (SP8-A31, S033-P3): el resumen de la pantalla de inicio con el token del usuario.

Los esperados están escritos a mano (ids, conteos y orden), no derivados del código. El SupabaseFalso
filtra por dueño como la RLS; numera los análisis 00000000-0000-4000-8000-{n:012d} y les pone
created_at 2026-10-18T06:00:{n:02d}Z, así que un análisis guardado después es más reciente.
"""

import pytest

from app.supabase import ErrorSupabase
from tests.conftest import con_token

ANA = con_token("token-ana")
BETO = con_token("token-beto")

P_ANA = [f"a{i}a{i}a{i}a{i}-0000-4000-8000-00000000000{i}" for i in range(1, 8)]
P_BETO = "b1b1b1b1-0000-4000-8000-000000000001"


def sev(critica=0, alta=0, media=0, baja=0):
    return {"crítica": critica, "alta": alta, "media": media, "baja": baja}


def analizar(falso, token, owner, proyecto, total, por_severidad):
    return falso.guardar_analisis(
        token, owner, proyecto, {"total": total, "por_severidad": por_severidad}, []
    )


@pytest.fixture
def con_datos(falso):
    """Ana: 7 proyectos; analiza P1, P2 (dos veces), P3, P5. Beto: 1 proyecto con 1 análisis."""
    for i, pid in enumerate(P_ANA, 1):
        falso.agregar_proyecto("ana-id", pid)
        falso.filas[-1]["nombre"] = f"Proyecto {i}"
    falso.agregar_proyecto("beto-id", P_BETO)
    falso.filas[-1]["nombre"] = "Secreto de Beto"

    analizar(falso, "token-ana", "ana-id", P_ANA[0], 3, sev(critica=1, alta=2))  # n=1
    analizar(falso, "token-ana", "ana-id", P_ANA[1], 9, sev(media=9))  # n=2, viejo de P2
    analizar(falso, "token-ana", "ana-id", P_ANA[2], 4, sev(baja=4))  # n=3
    analizar(falso, "token-beto", "beto-id", P_BETO, 50, sev(critica=50))  # n=4
    analizar(falso, "token-ana", "ana-id", P_ANA[1], 2, sev(alta=1, baja=1))  # n=5, último de P2
    analizar(falso, "token-ana", "ana-id", P_ANA[4], 0, sev())  # n=6
    return falso


def test_sin_sesion_da_401(cliente):
    assert cliente.get("/inicio").status_code == 401


def test_sin_proyectos_da_el_inicio_vacio(cliente, falso):
    r = cliente.get("/inicio", headers=ANA)

    assert r.status_code == 200
    assert r.json() == {
        "total_proyectos": 0,
        "ultimo_analisis_en": None,
        "hallazgos": {"crítica": 0, "alta": 0, "media": 0, "baja": 0},
        "proyectos": [],
        "actividad": [],
    }


def test_hasta_5_proyectos_por_ultimo_analisis_y_luego_los_sin_analizar(cliente, con_datos):
    datos = cliente.get("/inicio", headers=ANA).json()

    assert datos["total_proyectos"] == 7
    ids = [p["id"] for p in datos["proyectos"]]
    # Analizados del más reciente al más viejo: P5 (n=6), P2 (n=5), P3 (n=3), P1 (n=1); luego uno sin analizar.
    assert ids[:4] == [P_ANA[4], P_ANA[1], P_ANA[2], P_ANA[0]]
    assert len(ids) == 5
    assert ids[4] in {P_ANA[3], P_ANA[5], P_ANA[6]}
    assert datos["proyectos"][4]["ultimo_analisis"] is None


def test_cada_proyecto_trae_su_ultimo_analisis_no_uno_viejo(cliente, con_datos):
    p2 = next(p for p in cliente.get("/inicio", headers=ANA).json()["proyectos"] if p["id"] == P_ANA[1])

    assert p2 == {
        "id": P_ANA[1],
        "nombre": "Proyecto 2",
        "origen": None,
        "ultimo_analisis": {
            "id": "00000000-0000-4000-8000-000000000005",
            "creado_en": "2026-10-18T06:00:05Z",
            "total": 2,
            "por_severidad": {"crítica": 0, "alta": 1, "media": 0, "baja": 1},
        },
    }


def test_la_tira_suma_el_ultimo_analisis_de_cada_proyecto(cliente, con_datos):
    datos = cliente.get("/inicio", headers=ANA).json()

    # P1 (1 crít, 2 altas) + P2 último (1 alta, 1 baja) + P3 (4 bajas) + P5 (0). El viejo de P2 (9 medias) no.
    assert datos["hallazgos"] == {"crítica": 1, "alta": 3, "media": 0, "baja": 5}
    assert datos["ultimo_analisis_en"] == "2026-10-18T06:00:06Z"


def test_la_actividad_son_los_analisis_mas_recientes_hasta_6(cliente, con_datos):
    actividad = cliente.get("/inicio", headers=ANA).json()["actividad"]

    assert actividad == [
        {"tipo": "analisis", "proyecto_id": P_ANA[4], "proyecto": "Proyecto 5",
         "creado_en": "2026-10-18T06:00:06Z", "total": 0},
        {"tipo": "analisis", "proyecto_id": P_ANA[1], "proyecto": "Proyecto 2",
         "creado_en": "2026-10-18T06:00:05Z", "total": 2},
        {"tipo": "analisis", "proyecto_id": P_ANA[2], "proyecto": "Proyecto 3",
         "creado_en": "2026-10-18T06:00:03Z", "total": 4},
        {"tipo": "analisis", "proyecto_id": P_ANA[1], "proyecto": "Proyecto 2",
         "creado_en": "2026-10-18T06:00:02Z", "total": 9},
        {"tipo": "analisis", "proyecto_id": P_ANA[0], "proyecto": "Proyecto 1",
         "creado_en": "2026-10-18T06:00:01Z", "total": 3},
    ]


def test_la_actividad_se_corta_en_6(cliente, con_datos):
    for _ in range(4):
        analizar(con_datos, "token-ana", "ana-id", P_ANA[6], 1, sev(baja=1))

    assert len(cliente.get("/inicio", headers=ANA).json()["actividad"]) == 6


def test_negativa_ana_no_ve_nada_de_beto_y_beto_nada_de_ana(cliente, con_datos):
    ana = cliente.get("/inicio", headers=ANA).json()
    beto = cliente.get("/inicio", headers=BETO).json()

    # Ana: sus 7 proyectos, ninguna de las 50 críticas de Beto, ninguna actividad de Beto.
    assert ana["total_proyectos"] == 7
    assert ana["hallazgos"]["crítica"] == 1
    assert P_BETO not in [p["id"] for p in ana["proyectos"]]
    assert all(a["proyecto_id"] != P_BETO for a in ana["actividad"])
    assert "Secreto de Beto" not in str(ana)
    assert len(ana["actividad"]) == 5
    # Beto: solo lo suyo.
    assert beto["total_proyectos"] == 1
    assert beto["hallazgos"] == {"crítica": 50, "alta": 0, "media": 0, "baja": 0}
    assert [p["id"] for p in beto["proyectos"]] == [P_BETO]
    assert [a["proyecto_id"] for a in beto["actividad"]] == [P_BETO]
    assert "Proyecto 1" not in str(beto)


def test_una_consulta_por_tipo_de_dato_no_una_por_proyecto(cliente, con_datos, monkeypatch):
    llamadas = {"listar_proyectos": 0, "analisis_recientes": 0, "ultimo_analisis": 0}
    for nombre in llamadas:
        original = getattr(con_datos, nombre)

        def espia(*args, _original=original, _nombre=nombre, **kwargs):
            llamadas[_nombre] += 1
            return _original(*args, **kwargs)

        monkeypatch.setattr(con_datos, nombre, espia)

    assert cliente.get("/inicio", headers=ANA).status_code == 200
    assert llamadas == {"listar_proyectos": 1, "analisis_recientes": 1, "ultimo_analisis": 0}


def test_supabase_caido_da_503_sin_texto_crudo(cliente, falso):
    falso.agregar_proyecto("ana-id", P_ANA[0])

    def caido(token):
        raise ErrorSupabase(falso.texto_crudo)

    falso.listar_proyectos = caido

    r = cliente.get("/inicio", headers=ANA)

    assert r.status_code == 503
    assert "PGRST301" not in r.text


def test_el_cliente_lee_los_analisis_en_una_peticion_con_el_token_del_usuario():
    """La consulta real: GET a analisis con el token de la sesión (RLS), ordenada y acotada."""
    from urllib.parse import parse_qsl

    import httpx

    from app.supabase import ClienteSupabase

    vistas = []

    def responder(peticion):
        vistas.append(peticion)
        return httpx.Response(200, json=[])

    c = ClienteSupabase("https://ejemplo.supabase.co", "llave-anon", transporte=httpx.MockTransport(responder))

    assert c.analisis_recientes("tok-ana") == []
    assert len(vistas) == 1
    p = vistas[0]
    assert (p.method, p.url.path) == ("GET", "/rest/v1/analisis")
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert p.headers["apikey"] == "llave-anon"
    assert dict(parse_qsl(p.url.query.decode())) == {
        "select": "id,proyecto_id,total,por_severidad,created_at",
        "order": "created_at.desc",
        "limit": "1000",
    }
