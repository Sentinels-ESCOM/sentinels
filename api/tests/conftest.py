import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.supabase import AceptacionDuplicadaError, ErrorSupabase, get_supabase

collect_ignore_glob = ["corpus*"]


class SupabaseFalso:
    """Simula Supabase en memoria. Filtra por dueño, como lo hace la RLS."""

    def __init__(self):
        self.usuarios = {"token-ana": {"id": "ana-id"}, "token-beto": {"id": "beto-id"}}
        self.filas = []
        self.archivos = {}  # proyecto_id -> filas de archivos (con contenido)
        self.contextos = {}  # proyecto_id -> {"texto", "updated_at"}
        self.caido = False
        self.archivos = []
        self.aceptaciones = []
        self.datos_caidos = False  # la sesión se valida, pero las tablas no responden
        self.consultas = []
        self.texto_crudo = 'PGRST301 {"code":"42501","message":"permission denied for table x"}'

    def usuario_de_token(self, token):
        if self.caido:
            raise ErrorSupabase("caído")
        return self.usuarios.get(token)

    def crear_proyecto(self, token, owner_id, nombre, descripcion):
        if self.caido:
            raise ErrorSupabase("caído")
        n = len(self.filas) + 1
        fila = {
            "id": f"p{n}",
            "owner_id": owner_id,
            "nombre": nombre,
            "descripcion": descripcion,
            "created_at": f"2026-10-08T12:00:0{n}Z",
        }
        self.filas.append(fila)
        return fila

    def listar_proyectos(self, token):
        if self.caido:
            raise ErrorSupabase("caído")
        dueno = self.usuarios[token]["id"]
        mios = [f for f in self.filas if f["owner_id"] == dueno]
        return sorted(mios, key=lambda f: f["created_at"], reverse=True)

    def guardar_archivos(self, token, proyecto_id, archivos):
        if self.caido:
            raise ErrorSupabase("caído")
        self.archivos.extend({"proyecto_id": proyecto_id, **a} for a in archivos)


@pytest.fixture
def falso():
    return SupabaseFalso()


@pytest.fixture
def cliente(falso):
    app.dependency_overrides[get_supabase] = lambda: falso
    yield TestClient(app)
    app.dependency_overrides.clear()


def con_token(token):
    return {"Authorization": f"Bearer {token}"}


def hacer_zip(archivos: dict[str, str | bytes]) -> bytes:
    """Arma un zip en memoria. Las rutas se escriben tal cual (también las peligrosas)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for ruta, contenido in archivos.items():
            zf.writestr(ruta, contenido)
    return buffer.getvalue()


def subir_zip(cliente, proyecto_id, datos, token="token-ana"):
    return cliente.post(
        f"/proyectos/{proyecto_id}/zip",
        files={"archivo": ("proyecto.zip", datos, "application/zip")},
        headers=con_token(token),
    )


def crear_proyecto(cliente, token="token-ana", nombre="Proyecto"):
    r = cliente.post("/proyectos", json={"nombre": nombre}, headers=con_token(token))
    assert r.status_code == 201
    return r.json()["id"]
