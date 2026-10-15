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

    # --- SP3-A08.3: aceptaciones_ia y consultas_llm, con la RLS de la migración de A08 ---------

    def _dueno(self, token):
        if self.caido or self.datos_caidos:
            raise ErrorSupabase(self.texto_crudo)
        return self.usuarios[token]["id"]

    def proyecto_visible(self, token, proyecto_id):
        dueno = self._dueno(token)
        return any(f["id"] == proyecto_id and f["owner_id"] == dueno for f in self.filas)

    def aceptacion_vigente(self, token, proyecto_id):
        dueno = self._dueno(token)
        for a in self.aceptaciones:
            if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id and a["revocada_en"] is None:
                return dict(a)
        return None

    def otorgar_aceptacion(self, token, owner_id, proyecto_id, proveedor, uso_de_datos):
        dueno = self._dueno(token)
        # Política de insert: owner_id = auth.uid() y el proyecto es suyo. Si no, 403 → None.
        if owner_id != dueno or not self.proyecto_visible(token, proyecto_id):
            return None
        # Índice único parcial: una vigente por proyecto (de cualquier dueño).
        if any(a["proyecto_id"] == proyecto_id and a["revocada_en"] is None for a in self.aceptaciones):
            raise AceptacionDuplicadaError("23505")
        fila = {
            "id": f"a{len(self.aceptaciones) + 1}",
            "proyecto_id": proyecto_id,
            "owner_id": owner_id,
            "proveedor": proveedor,
            "uso_de_datos": uso_de_datos,
            "otorgada_en": f"2026-10-10T18:00:{len(self.aceptaciones):02d}+00:00",
            "revocada_en": None,
        }
        self.aceptaciones.append(fila)
        return dict(fila)

    def revocar_aceptacion(self, token, proyecto_id):
        dueno = self._dueno(token)
        cambiadas = 0
        for a in self.aceptaciones:
            if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id and a["revocada_en"] is None:
                a["revocada_en"] = "2026-10-10T19:00:00+00:00"
                cambiadas += 1
        return cambiadas

    def contar_consultas(self, token, desde, hasta):
        dueno = self._dueno(token)
        return sum(1 for c in self.consultas if c.owner_id == dueno and desde <= c.creada_en < hasta)

    def registrar_consulta(self, token, registro):
        dueno = self._dueno(token)
        if registro.owner_id != dueno or not self.proyecto_visible(token, registro.proyecto_id):
            raise ErrorSupabase("new row violates row-level security policy")
        self.consultas.append(registro)

    # --- SP3-A01 y SP3-A03: archivos y contexto ----------------------------------------------

    def obtener_proyecto(self, token, proyecto_id):
        dueno = self._dueno(token)
        return next(
            (f for f in self.filas if f["id"] == proyecto_id and f["owner_id"] == dueno), None
        )

    def borrar_proyecto(self, token, proyecto_id):
        proyecto = self.obtener_proyecto(token, proyecto_id)
        if proyecto is None:
            return False
        self.filas.remove(proyecto)
        self.archivos.pop(proyecto_id, None)  # la base real borra en cascada
        self.contextos.pop(proyecto_id, None)
        return True

    def reemplazar_archivos(self, token, owner_id, proyecto_id, filas):
        self._dueno(token)
        self.archivos[proyecto_id] = [
            dict(f, owner_id=owner_id, proyecto_id=proyecto_id) for f in filas
        ]

    def listar_archivos(self, token, proyecto_id):
        self._dueno(token)
        filas = self.archivos.get(proyecto_id, [])
        resumen = [{k: f[k] for k in ("ruta", "lineas", "analizable")} for f in filas]
        return sorted(resumen, key=lambda f: f["ruta"])

    def leer_contexto(self, token, proyecto_id):
        self._dueno(token)
        return self.contextos.get(proyecto_id)

    def leer_archivo(self, token, proyecto_id, ruta):
        self._dueno(token)
        filas = self.archivos.get(proyecto_id, [])
        return next((f for f in filas if f["ruta"] == ruta), None)

    def guardar_contexto(self, token, owner_id, proyecto_id, texto, actualizado_en):
        self._dueno(token)
        fila = {"texto": texto, "updated_at": actualizado_en}
        self.contextos[proyecto_id] = fila
        return fila

    def agregar_proyecto(self, owner_id, proyecto_id):
        """Proyecto con id uuid, como en la base real (crear_proyecto usa p1, p2…)."""
        self.filas.append(
            {"id": proyecto_id, "owner_id": owner_id, "nombre": "P", "descripcion": None,
             "created_at": "2026-10-10T12:00:00Z"}
        )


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
