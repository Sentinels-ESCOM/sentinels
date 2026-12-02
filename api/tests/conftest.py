import io
import uuid
import zipfile
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app import configuracion
from app.main import app
from app.supabase import (
    AceptacionDuplicadaError,
    ArchivoEditorNoEncontrado,
    ErrorSupabase,
    ReservaNegadaPorFallidas,
    VersionCodigoCambio,
    get_supabase,
)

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
        self.reservas = {}  # id de la reserva -> índice en consultas
        self.conexiones_github = {}  # owner_id -> fila de github_conexiones (SP5-A10)
        self.elementos = []  # filas de elementos_contexto (SP6-A21), con owner_id
        self.archivos_versiones = []  # S033-P4: copias de lo que había antes de cada guardado
        self.administradores = set()  # SP9-A04: ids de usuario administradores
        self.configuracion = None  # SP9-A04: la única fila de configuracion, o None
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

    def listar_proyectos_con_ultimo(self, token):
        """S043-P5: como la consulta incrustada de ClienteSupabase: UNA llamada, RLS por dueño."""
        self.consultas_lista_con_ultimo = getattr(self, "consultas_lista_con_ultimo", 0) + 1
        filas = []
        for fila in self.listar_proyectos(token):
            dueno = self.usuarios[token]["id"]
            analisis = [
                a for a in getattr(self, "analisis", [])
                if a["proyecto_id"] == fila["id"] and a["owner_id"] == dueno
            ]
            analisis.sort(key=lambda a: a["created_at"], reverse=True)
            ultimo = (
                {"total": analisis[0]["total"], "creado_en": analisis[0]["created_at"]} if analisis else None
            )
            filas.append(dict(fila, ultimo_analisis=ultimo))
        return filas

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

    def _del_dia(self, token, desde, hasta):
        dueno = self._dueno(token)
        return [c for c in self.consultas if c.owner_id == dueno and desde <= c.creada_en < hasta]

    def contar_consultas(self, token, desde, hasta):
        # S033-P2: igual que el filtro `resultado=not.like.error:*` de ClienteSupabase.
        return sum(1 for c in self._del_dia(token, desde, hasta) if not c.resultado.startswith("error:"))

    def contar_fallidas(self, token, desde, hasta):
        return sum(1 for c in self._del_dia(token, desde, hasta) if c.resultado.startswith("error:"))

    def registrar_consulta(self, token, registro):
        dueno = self._dueno(token)
        if registro.owner_id != dueno or not self.proyecto_visible(token, registro.proyecto_id):
            raise ErrorSupabase("new row violates row-level security policy")
        self.consultas.append(registro)

    # --- SP5-A09: reservar_consulta_ia y cerrar_consulta_ia (migración sp5_a09) --------------

    def reservar_consulta(self, token, reserva, limite, desde, hasta, tope_fallidas=None):
        dueno = self._dueno(token)
        if self.contar_consultas(token, desde, hasta) >= limite:
            return None
        # Como la función de la base: sqlstate PT429 → ReservaNegadaPorFallidas, sin insertar.
        if tope_fallidas is not None and self.contar_fallidas(token, desde, hasta) >= tope_fallidas:
            raise ReservaNegadaPorFallidas()
        # La función inserta con owner_id = auth.uid() y la política de insert exige proyecto propio.
        if not self.proyecto_visible(token, reserva.proyecto_id):
            raise ErrorSupabase("new row violates row-level security policy")
        reserva_id = str(uuid.uuid4())
        self.reservas[reserva_id] = len(self.consultas)
        self.consultas.append(replace(reserva, owner_id=dueno, resultado="en_curso"))
        return reserva_id

    def cerrar_consulta(self, token, reserva_id, *, tokens_entrada, tokens_salida,
                        costo_estimado, duracion_ms, resultado):
        dueno = self._dueno(token)
        if resultado == "en_curso":
            raise ErrorSupabase('{"code":"22023","message":"p_resultado no puede ser en_curso"}')
        indice = self.reservas.get(reserva_id)
        if indice is None:
            return False
        fila = self.consultas[indice]
        if fila.owner_id != dueno or fila.resultado != "en_curso":
            return False
        self.consultas[indice] = replace(
            fila, tokens_entrada=tokens_entrada, tokens_salida=tokens_salida,
            costo_estimado=costo_estimado, duracion_ms=duracion_ms, resultado=resultado,
        )
        return True

    # --- SP3-A01 y SP3-A03: archivos y contexto ----------------------------------------------

    def obtener_proyecto(self, token, proyecto_id):
        dueno = self._dueno(token)
        return next(
            (f for f in self.filas if f["id"] == proyecto_id and f["owner_id"] == dueno), None
        )

    def leer_proyecto(self, token, proyecto_id):
        return self.obtener_proyecto(token, proyecto_id)

    def borrar_proyecto(self, token, proyecto_id):
        proyecto = self.obtener_proyecto(token, proyecto_id)
        if proyecto is None:
            return False
        self.filas.remove(proyecto)
        self.archivos.pop(proyecto_id, None)  # la base real borra en cascada
        self.contextos.pop(proyecto_id, None)
        self.elementos = [e for e in self.elementos if e["proyecto_id"] != proyecto_id]
        self.analisis = [a for a in getattr(self, "analisis", []) if a["proyecto_id"] != proyecto_id]
        return True

    def reemplazar_archivos(self, token, owner_id, proyecto_id, filas):
        self._dueno(token)
        self.archivos[proyecto_id] = [
            dict(f, owner_id=owner_id, proyecto_id=proyecto_id) for f in filas
        ]

    # --- S033-P4: editor con versiones (migración 20261111200000), con la RLS del dueño ---------

    def _proyecto_propio(self, token, proyecto_id):
        dueno = self._dueno(token)
        return next((f for f in self.filas if f["id"] == proyecto_id and f["owner_id"] == dueno), None)

    def version_codigo(self, token, proyecto_id):
        proyecto = self._proyecto_propio(token, proyecto_id)
        return proyecto.get("version_codigo", 1) if proyecto else None

    def guardar_archivo_editor(self, token, proyecto_id, ruta, contenido, lineas, version_esperada):
        dueno = self._dueno(token)
        proyecto = self._proyecto_propio(token, proyecto_id)
        if proyecto is None:
            raise ArchivoEditorNoEncontrado()  # PT404: la RLS oculta el proyecto ajeno
        version = proyecto.get("version_codigo", 1)
        if version != version_esperada:
            raise VersionCodigoCambio()  # PT409
        fila = next((f for f in self.archivos.get(proyecto_id, []) if f["ruta"] == ruta), None)
        if fila is None:
            raise ArchivoEditorNoEncontrado()  # PT404
        if not any(v["version"] == version and v["ruta"] == ruta and v["proyecto_id"] == proyecto_id
                   for v in self.archivos_versiones):
            self.archivos_versiones.append({
                "proyecto_id": proyecto_id, "owner_id": dueno, "version": version, "ruta": ruta,
                "contenido": fila["contenido"], "lineas": fila["lineas"],
                "guardado_en": f"2026-11-11T20:{len(self.archivos_versiones):02d}:00Z",
            })
        fila["contenido"] = contenido
        fila["lineas"] = lineas
        proyecto["version_codigo"] = version + 1
        return version + 1

    def registrar_carga_codigo(self, token, proyecto_id, origen):
        proyecto = self._proyecto_propio(token, proyecto_id)
        if proyecto is None:
            raise ErrorSupabase("PT404")
        proyecto["origen"] = (origen or "").strip()[:300] or None
        if self.archivos.get(proyecto_id):
            proyecto["version_codigo"] = proyecto.get("version_codigo", 1) + 1
        else:
            proyecto.setdefault("version_codigo", 1)
        return proyecto["version_codigo"]

    def listar_versiones(self, token, proyecto_id):
        dueno = self._dueno(token)
        mias = [v for v in self.archivos_versiones if v["proyecto_id"] == proyecto_id and v["owner_id"] == dueno]
        mias.sort(key=lambda v: (-v["version"], v["ruta"]))
        return [{"version": v["version"], "ruta": v["ruta"], "guardado_en": v["guardado_en"]} for v in mias]

    def leer_version_archivo(self, token, proyecto_id, version, ruta):
        dueno = self._dueno(token)  # como la RLS de archivos_versiones: solo filas del dueño
        return next(
            (
                {k: v[k] for k in ("version", "ruta", "contenido", "lineas", "guardado_en")}
                for v in self.archivos_versiones
                if v["proyecto_id"] == proyecto_id and v["owner_id"] == dueno
                and v["version"] == version and v["ruta"] == ruta
            ),
            None,
        )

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

    # --- SP6-A21: elementos_contexto y reemplazar_elementos_contexto, con su RLS --------------

    def leer_elementos(self, token, proyecto_id):
        dueno = self._dueno(token)
        mias = [
            e for e in self.elementos if e["proyecto_id"] == proyecto_id and e["owner_id"] == dueno
        ]
        return sorted(mias, key=lambda e: e["orden"])

    def reemplazar_elementos(self, token, proyecto_id, elementos):
        dueno = self._dueno(token)
        # La función falla con 42501 si el proyecto no es de quien llama, sin tocar nada.
        if not self.proyecto_visible(token, proyecto_id):
            raise ErrorSupabase("42501 proyecto no encontrado")
        self.elementos = [e for e in self.elementos if e["proyecto_id"] != proyecto_id]
        for orden, e in enumerate(elementos):
            self.elementos.append(
                {
                    **e,
                    "proyecto_id": proyecto_id,
                    "owner_id": dueno,
                    "orden": orden,
                    "creado_en": "2026-10-31T20:00:00+00:00",
                }
            )
        return len(elementos)

    # --- SP4-A19 (S016): análisis y hallazgos, con la RLS de la migración de A19 ----------------

    def archivos_analizables(self, token, proyecto_id):
        dueno = self._dueno(token)
        filas = self.archivos.get(proyecto_id, [])
        return [
            {"ruta": f["ruta"], "contenido": f["contenido"]}
            for f in sorted(filas, key=lambda f: f["ruta"])
            if f["analizable"] and f.get("owner_id", dueno) == dueno
        ]

    def guardar_analisis(self, token, owner_id, proyecto_id, resumen, hallazgos):
        dueno = self._dueno(token)
        if owner_id != dueno or not self.proyecto_visible(token, proyecto_id):
            raise ErrorSupabase("403")
        if not hasattr(self, "analisis"):
            self.analisis = []
        n = len(self.analisis) + 1
        fila = dict(resumen, id=f"00000000-0000-4000-8000-{n:012d}", owner_id=dueno,
                    proyecto_id=proyecto_id, created_at=f"2026-10-18T06:00:{n:02d}Z")
        fila["hallazgos"] = [
            dict({k: v for k, v in h.items() if k != "id"},
                 id=f"10000000-0000-4000-8000-{n:04d}{i:08d}", clave=h["id"])
            for i, h in enumerate(hallazgos, 1)
        ]
        self.analisis.append(fila)
        return {k: v for k, v in fila.items() if k != "hallazgos"}

    def analisis_recientes(self, token, limite=1000):
        """S033-P3: como la consulta de ClienteSupabase; la RLS filtra por dueño."""
        dueno = self._dueno(token)
        mios = [a for a in getattr(self, "analisis", []) if a["owner_id"] == dueno]
        mios.sort(key=lambda a: a["created_at"], reverse=True)
        campos = ("id", "proyecto_id", "total", "por_severidad", "created_at")
        return [{k: a.get(k) for k in campos} for a in mios[:limite]]

    def ultimo_analisis(self, token, proyecto_id):
        dueno = self._dueno(token)
        mios = [a for a in getattr(self, "analisis", [])
                if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id]
        if not mios:
            return None
        ultimo = dict(mios[-1])
        ultimo["hallazgos"] = [{k: v for k, v in h.items() if k != "clave"}
                               for h in ultimo["hallazgos"]]
        return ultimo

    def obtener_hallazgo(self, token, proyecto_id, hallazgo_id):
        dueno = self._dueno(token)
        for a in getattr(self, "analisis", []):
            if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id:
                for h in a["hallazgos"]:
                    if h["id"] == hallazgo_id:
                        return dict(h)
        return None

    def hallazgos_de_analisis(self, token, proyecto_id, analisis_id):
        """SP6-A06: filtra por dueño (RLS), proyecto e id del análisis a la vez; None si no hay."""
        dueno = self._dueno(token)
        for a in getattr(self, "analisis", []):
            if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id and a["id"] == analisis_id:
                return [{k: v for k, v in h.items() if k != "clave"} for h in a["hallazgos"]]
        return None

    def obtener_analisis_reporte(self, token, proyecto_id, analisis_id):
        dueno = self._dueno(token)
        proyecto = self._proyecto_propio(token, proyecto_id)
        if proyecto is None:
            return None
        analisis = next(
            (
                a for a in getattr(self, "analisis", [])
                if a["owner_id"] == dueno and a["proyecto_id"] == proyecto_id and str(a["id"]) == str(analisis_id)
            ),
            None,
        )
        if analisis is None:
            return None
        hallazgos = [{k: v for k, v in h.items() if k != "clave"} for h in analisis.get("hallazgos", [])]
        por_severidad = analisis.get("por_severidad") or {}
        return {
            "analisis_id": str(analisis["id"]),
            "proyecto": {
                "id": str(proyecto["id"]),
                "nombre": str(proyecto.get("nombre") or "Proyecto"),
                "descripcion": proyecto.get("descripcion"),
            },
            "fecha": str(analisis.get("created_at") or "2026-11-17T12:00:00Z"),
            "version_motor": str(analisis.get("version_motor") or "0.1.0"),
            "reglas_evaluadas": list(analisis.get("reglas_evaluadas") or []),
            "conteos": {
                "total": int(analisis.get("total", len(hallazgos))),
                "por_severidad": {
                    "crítica": int(por_severidad.get("crítica", 0)),
                    "alta": int(por_severidad.get("alta", 0)),
                    "media": int(por_severidad.get("media", 0)),
                    "baja": int(por_severidad.get("baja", 0)),
                },
                "por_regla": analisis.get("por_regla") or {},
            },
            "hallazgos": [
                {
                    "id": str(h["id"]),
                    "archivo": str(h["archivo"]),
                    "linea": int(h["linea"]),
                    "regla": str(h["regla"]),
                    "rf": str(h.get("rf") or "RF-07"),
                    "severidad": str(h["severidad"]),
                    "mensaje": str(h["mensaje"]),
                    "instrumento": h.get("instrumento") or {"nombre": "ruff"},
                    "estado": h.get("estado") or "detectado por regla",
                    "version_motor": str(h.get("version_motor") or "0.1.0"),
                }
                for h in hallazgos
            ],
        }

    # --- SP5-A10: github_conexiones, con la RLS por dueño de la migración sp5_a10 -------------

    def leer_conexion_github(self, token, owner_id):
        dueno = self._dueno(token)
        fila = self.conexiones_github.get(dueno)  # la RLS solo deja ver la fila del token
        if fila is None or owner_id != dueno:
            return None
        return {k: fila[k] for k in ("installation_id", "github_login", "firma")}

    def guardar_conexion_github(self, token, owner_id, installation_id, github_login, firma):
        dueno = self._dueno(token)
        if owner_id != dueno:
            raise ErrorSupabase("new row violates row-level security policy")
        self.conexiones_github[dueno] = {
            "owner_id": dueno, "installation_id": installation_id,
            "github_login": github_login, "firma": firma, "creado_en": "2026-10-24T12:00:00Z",
        }

    def borrar_conexion_github(self, token, owner_id):
        dueno = self._dueno(token)
        if owner_id != dueno:
            return 0
        return 1 if self.conexiones_github.pop(dueno, None) is not None else 0

    # --- SP9-A04: administradores y configuracion, con la RLS de la migración 20261121120000 ---
    # Cada quien solo ve su propia fila de administradores; la fila de configuracion solo la lee y
    # la escribe un administrador; configuracion_vigente() da los tres valores a cualquier sesión.

    def configuracion_vigente(self, token):
        self._dueno(token)
        if self.configuracion is None:
            return None
        return {k: self.configuracion[k] for k in ("consultas_ia_por_dia", "reglas_apagadas", "proveedor")}

    def es_administrador(self, token, usuario_id):
        dueno = self._dueno(token)
        return dueno == usuario_id and dueno in self.administradores

    def leer_configuracion(self, token):
        dueno = self._dueno(token)
        if dueno not in self.administradores or self.configuracion is None:
            return None  # RLS: 0 filas para quien no es administrador
        return dict(self.configuracion)

    def guardar_configuracion(self, token, datos):
        dueno = self._dueno(token)
        if dueno not in self.administradores:
            return None  # RLS: el upsert no pasa
        self.configuracion = {
            "consultas_ia_por_dia": datos["consultas_ia_por_dia"],
            "reglas_apagadas": list(datos["reglas_apagadas"]),
            "proveedor": datos["proveedor"],
            "actualizado_en": "2026-11-21T12:00:00Z",
        }
        return dict(self.configuracion)

    def agregar_proyecto(self, owner_id, proyecto_id):
        """Proyecto con id uuid, como en la base real (crear_proyecto usa p1, p2…)."""
        self.filas.append(
            {"id": proyecto_id, "owner_id": owner_id, "nombre": "P", "descripcion": None,
             "created_at": "2026-10-10T12:00:00Z"}
        )


@pytest.fixture(autouse=True)
def tope_fallidas_por_defecto(monkeypatch):
    """S033-P2: ninguna prueba hereda CUOTA_TOPE_FALLIDAS del entorno de quien la corre (20)."""
    monkeypatch.delenv("CUOTA_TOPE_FALLIDAS", raising=False)


@pytest.fixture(autouse=True)
def configuracion_vacia():
    """SP9-A04: ninguna prueba hereda la configuración en caché que dejó otra."""
    configuracion.olvidar()
    yield
    configuracion.olvidar()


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
