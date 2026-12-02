"""Cliente mínimo de Supabase (SP3-A01.2).

Habla con Supabase por HTTP usando la llave anon y el token del usuario, de modo que la RLS de la
base decide qué ve cada quien. Nunca se usa la service_role aquí.
"""

import logging
import os
import uuid
from datetime import datetime, timezone

import httpx
from fastapi import HTTPException

registro = logging.getLogger(__name__)

TABLA_CONTEXTO = "contextos"
COLUMNA_TEXTO_CONTEXTO = "texto"
LOTE_ARCHIVOS = 50
# Cuántos análisis lee GET /inicio en su única consulta. Si un usuario tuviera más, los proyectos
# cuyo último análisis quede fuera se verían «sin analizar» en el inicio (no en su página).
LIMITE_ANALISIS_INICIO = 1000


class ErrorSupabase(Exception):
    """Supabase no respondió, respondió con error o falta configuración."""


# sqlstate que levanta reservar_consulta_ia al llegar al tope de fallidas del día (S033-P2).
# PostgREST lo devuelve en "code" y, por el prefijo PT, como HTTP 429.
CODIGO_TOPE_FALLIDAS = "PT429"


class ReservaNegadaPorFallidas(Exception):
    """La base no reservó: el usuario ya tiene el tope de consultas fallidas del día.

    No hereda de ErrorSupabase a propósito: no es una falla de Supabase (no debe dar 503), es una
    negación del candado (429).
    """


# sqlstate de guardar_archivo_editor (migración 20261111200000, S033-P4). PostgREST los devuelve en
# "code" y, por el prefijo PT, con ese estado HTTP.
CODIGO_VERSION_CAMBIO = "PT409"
CODIGO_NO_ENCONTRADO = "PT404"


class VersionCodigoCambio(Exception):
    """Otra pestaña (o una carga) guardó el código después de que el editor lo abrió (409)."""


class ArchivoEditorNoEncontrado(Exception):
    """El proyecto o el archivo no existe o no es del usuario (la RLS lo oculta)."""


def _uuid_o_none(valor: str) -> str | None:
    """Devuelve el uuid normalizado, o None si el texto no es un uuid (no es de nadie)."""
    try:
        return str(uuid.UUID(str(valor)))
    except ValueError:
        return None


class ClienteSupabase:
    def __init__(
        self,
        url: str,
        anon_key: str,
        transporte: httpx.BaseTransport | None = None,
        timeout: float = 10.0,
    ):
        self._url = url.rstrip("/")
        self._anon_key = anon_key
        self._transporte = transporte
        self._timeout = timeout

    def _peticion(
        self, metodo: str, ruta: str, token: str, *, params=None, json=None, extra=None
    ) -> httpx.Response:
        cabeceras = {"apikey": self._anon_key, "Authorization": f"Bearer {token}"}
        if extra:
            cabeceras.update(extra)
        try:
            with httpx.Client(
                base_url=self._url, transport=self._transporte, timeout=self._timeout
            ) as cliente:
                return cliente.request(metodo, ruta, headers=cabeceras, params=params, json=json)
        except httpx.HTTPError as error:
            registro.warning("Supabase no respondió: %s", type(error).__name__)
            raise ErrorSupabase("Supabase no respondió") from error

    @staticmethod
    def _fallo(accion: str, r: httpx.Response) -> ErrorSupabase:
        registro.warning("Supabase: %s respondió %s: %s", accion, r.status_code, r.text[:200])
        return ErrorSupabase(f"No se pudo {accion}")

    def usuario_de_token(self, token: str) -> dict | None:
        """Devuelve el usuario dueño del token, o None si el token no es válido."""
        r = self._peticion("GET", "/auth/v1/user", token)
        if r.status_code == 200:
            return r.json()
        if 400 <= r.status_code < 500:
            return None
        registro.warning("Supabase /auth/v1/user respondió %s", r.status_code)
        raise ErrorSupabase("Supabase respondió con error")

    def crear_proyecto(
        self, token: str, owner_id: str, nombre: str, descripcion: str | None
    ) -> dict:
        r = self._peticion(
            "POST",
            "/rest/v1/proyectos",
            token,
            json={"owner_id": owner_id, "nombre": nombre, "descripcion": descripcion},
            extra={"Prefer": "return=representation"},
        )
        if r.status_code == 201:
            return r.json()[0]
        registro.warning("Supabase crear proyecto respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo crear el proyecto")

    def listar_proyectos(self, token: str) -> list[dict]:
        r = self._peticion("GET", "/rest/v1/proyectos", token, params={"select": "*"})
        if r.status_code == 200:
            filas = r.json()
            return sorted(filas, key=lambda f: f.get("created_at") or "", reverse=True)
        registro.warning("Supabase listar proyectos respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo listar los proyectos")

    def listar_proyectos_con_ultimo(self, token: str) -> list[dict]:
        """S043-P5: los proyectos del usuario con su último análisis, en UNA consulta.

        Pide a PostgREST los proyectos con el análisis incrustado (`analisis(total,created_at)`,
        el más reciente de CADA proyecto: el límite de un recurso incrustado cuenta por fila padre).
        Corre con el token del usuario, así que la RLS filtra proyectos y análisis a su dueño.
        Cada fila trae `ultimo_analisis`: `{"total", "creado_en"}` o None si nunca se analizó.

        Si PostgREST rechaza el incrustado (400/404/406: la relación no está disponible), cae a
        `listar_proyectos` y las filas NO llevan la clave `ultimo_analisis`: quien las lee sabe que
        no se pudo saber (distinto de «sin análisis», que es None).
        """
        r = self._peticion(
            "GET",
            "/rest/v1/proyectos",
            token,
            params={
                "select": "*,analisis(total,created_at)",
                "analisis.order": "created_at.desc",
                "analisis.limit": "1",
            },
        )
        if r.status_code in (400, 404, 406):
            registro.warning(
                "Supabase no dio el análisis incrustado (%s); la lista sale sin ultimo_analisis", r.status_code
            )
            return self.listar_proyectos(token)
        if r.status_code != 200:
            registro.warning("Supabase listar proyectos respondió %s: %s", r.status_code, r.text[:200])
            raise ErrorSupabase("No se pudo listar los proyectos")
        filas = []
        for fila in r.json():
            fila = dict(fila)
            incrustado = fila.pop("analisis", None)
            if isinstance(incrustado, list):
                primero = incrustado[0] if incrustado else None
                fila["ultimo_analisis"] = (
                    {"total": primero.get("total"), "creado_en": primero.get("created_at")} if primero else None
                )
            filas.append(fila)
        return sorted(filas, key=lambda f: f.get("created_at") or "", reverse=True)

    # --- Proyectos, archivos y contexto (SP3-A01 y SP3-A03) ---------------------------------

    def obtener_proyecto(self, token: str, proyecto_id: str) -> dict | None:
        """El proyecto, o None si no existe o no es del usuario (la RLS lo oculta)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET", "/rest/v1/proyectos", token, params={"id": f"eq.{pid}", "select": "id"}
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        raise self._fallo("consultar el proyecto", r)

    def leer_proyecto(self, token: str, proyecto_id: str) -> dict | None:
        """El proyecto con nombre y descripción, o None si no existe o no es del usuario (RLS)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/proyectos",
            token,
            params={"id": f"eq.{pid}", "select": "id,nombre,descripcion,created_at"},
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        raise self._fallo("consultar el proyecto", r)

    def borrar_proyecto(self, token: str, proyecto_id: str) -> bool:
        """Borra el proyecto; la base borra en cascada sus archivos y su contexto (RN-07)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return False
        r = self._peticion(
            "DELETE",
            "/rest/v1/proyectos",
            token,
            params={"id": f"eq.{pid}", "select": "id"},
            extra={"Prefer": "return=representation"},
        )
        if r.status_code == 200:
            return bool(r.json())
        raise self._fallo("borrar el proyecto", r)

    def reemplazar_archivos(
        self, token: str, owner_id: str, proyecto_id: str, filas: list[dict]
    ) -> None:
        """Deja en el proyecto exactamente estos archivos (borra los anteriores)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "DELETE",
            "/rest/v1/archivos",
            token,
            params={"proyecto_id": f"eq.{pid}"},
            extra={"Prefer": "return=minimal"},
        )
        if r.status_code not in (200, 204):
            raise self._fallo("limpiar los archivos anteriores", r)
        completas = [dict(f, owner_id=owner_id, proyecto_id=pid) for f in filas]
        for i in range(0, len(completas), LOTE_ARCHIVOS):
            r = self._peticion(
                "POST",
                "/rest/v1/archivos",
                token,
                json=completas[i : i + LOTE_ARCHIVOS],
                extra={"Prefer": "return=minimal"},
            )
            if r.status_code != 201:
                raise self._fallo("guardar los archivos", r)

    # --- Editor de código con versiones (SP8-A32.1, S033-P4) -----------------------------------
    # El contenido viaja como texto en el cuerpo JSON; aquí nunca se interpreta (§5.1).

    def version_codigo(self, token: str, proyecto_id: str) -> int | None:
        """La versión vigente del código del proyecto, o None si no se ve (RLS)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET", "/rest/v1/proyectos", token, params={"id": f"eq.{pid}", "select": "version_codigo"}
        )
        if r.status_code != 200:
            raise self._fallo("leer la versión del código", r)
        filas = r.json()
        if not filas:
            return None
        version = filas[0].get("version_codigo")
        return version if isinstance(version, int) else None

    def guardar_archivo_editor(
        self,
        token: str,
        proyecto_id: str,
        ruta: str,
        contenido: str,
        lineas: int,
        version_esperada: int,
    ) -> int:
        """Guarda un archivo existente y devuelve la versión nueva del código.

        VersionCodigoCambio si la versión ya no es `version_esperada`; ArchivoEditorNoEncontrado si
        el proyecto o la ruta no se ven. La copia de lo anterior la hace la función de la base.
        """
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ArchivoEditorNoEncontrado()
        r = self._peticion(
            "POST",
            "/rest/v1/rpc/guardar_archivo_editor",
            token,
            json={
                "p_proyecto_id": pid,
                "p_ruta": ruta,
                "p_contenido": contenido,
                "p_lineas": lineas,
                "p_version_esperada": version_esperada,
            },
        )
        if r.status_code != 200:
            codigo = _codigo_postgres(r)
            if codigo == CODIGO_VERSION_CAMBIO:
                raise VersionCodigoCambio()
            if codigo == CODIGO_NO_ENCONTRADO:
                raise ArchivoEditorNoEncontrado()
            raise self._fallo("guardar el archivo", r)
        version = r.json()
        if not isinstance(version, int):
            raise self._fallo("guardar el archivo", r)
        return version

    def registrar_carga_codigo(self, token: str, proyecto_id: str, origen: str | None) -> int:
        """Antes de reemplazar el código: guarda el origen y sube la versión si ya había archivos."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/rpc/registrar_carga_codigo",
            token,
            json={"p_proyecto_id": pid, "p_origen": origen},
        )
        if r.status_code != 200:
            raise self._fallo("registrar la carga", r)
        version = r.json()
        if not isinstance(version, int):
            raise self._fallo("registrar la carga", r)
        return version

    def listar_versiones(self, token: str, proyecto_id: str) -> list[dict]:
        """Las copias guardadas (versión, ruta, cuándo), de la más nueva a la más vieja. Sin contenido."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return []
        r = self._peticion(
            "GET",
            "/rest/v1/archivos_versiones",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "select": "version,ruta,guardado_en",
                "order": "version.desc,ruta.asc",
            },
        )
        if r.status_code != 200:
            raise self._fallo("listar las versiones", r)
        return r.json()

    def leer_version_archivo(self, token: str, proyecto_id: str, version: int, ruta: str) -> dict | None:
        """El contenido que tenía `ruta` en la `version` del código (SP9-A20.2), o None si no se ve (RLS).

        Con el token del usuario: la RLS de `archivos_versiones` deja pasar solo al dueño.
        """
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/archivos_versiones",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "version": f"eq.{version}",
                "ruta": f"eq.{ruta}",
                "select": "version,ruta,contenido,lineas,guardado_en",
                "limit": "1",
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer la versión del archivo", r)
        filas = r.json()
        return filas[0] if filas else None

    def listar_archivos(self, token: str, proyecto_id: str) -> list[dict]:
        """Ruta, líneas y si es analizable. No trae el contenido."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return []
        r = self._peticion(
            "GET",
            "/rest/v1/archivos",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "select": "ruta,lineas,analizable",
                "order": "ruta.asc",
            },
        )
        if r.status_code == 200:
            return r.json()
        raise self._fallo("listar los archivos", r)

    def leer_archivo(self, token: str, proyecto_id: str, ruta: str) -> dict | None:
        """Contenido y metadatos de un archivo específico del proyecto."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/archivos",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "ruta": f"eq.{ruta}",
                "select": "ruta,lineas,contenido,analizable",
                "limit": "1",
            },
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        raise self._fallo("leer el archivo", r)

    def obtener_hallazgo(self, token: str, proyecto_id: str, hallazgo_id: str) -> dict | None:
        """Obtiene un hallazgo por id para el proyecto; None si no existe o la tabla aún no está migrada."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        try:
            r = self._peticion(
                "GET",
                "/rest/v1/hallazgos",
                token,
                params={
                    "proyecto_id": f"eq.{pid}",
                    "id": f"eq.{hallazgo_id}",
                    "select": "id,archivo,linea,regla,rf,severidad,mensaje",
                    "limit": "1",
                },
            )
            if r.status_code == 200:
                filas = r.json()
                return filas[0] if filas else None
        except (ErrorSupabase, ValueError):
            return None
        return None

    def leer_contexto(self, token: str, proyecto_id: str) -> dict | None:
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/contextos",
            token,
            params={"proyecto_id": f"eq.{pid}", "select": "texto,updated_at"},
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        raise self._fallo("leer el contexto", r)

    def guardar_contexto(
        self, token: str, owner_id: str, proyecto_id: str, texto: str, actualizado_en: str
    ) -> dict:
        """Crea o reemplaza el contexto del proyecto (un contexto por proyecto)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/contextos",
            token,
            params={"on_conflict": "proyecto_id"},
            json={
                "proyecto_id": pid,
                "owner_id": owner_id,
                "texto": texto,
                "updated_at": actualizado_en,
            },
            extra={"Prefer": "resolution=merge-duplicates,return=representation"},
        )
        if r.status_code in (200, 201):
            return r.json()[0]
        raise self._fallo("guardar el contexto", r)

    # --- Elementos revisados del contexto (SP6-A21) ------------------------------------------
    # Tabla y función de supabase/migrations/20261031200000_sp6_a21_elementos_contexto.sql.

    def leer_elementos(self, token: str, proyecto_id: str) -> list[dict]:
        """Las reglas guardadas del proyecto en su orden; [] si no hay o el proyecto es ajeno."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return []
        r = self._peticion(
            "GET",
            "/rest/v1/elementos_contexto",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "select": "clave,tipo,texto,frase_origen,orden,creado_en",
                "order": "orden.asc",
            },
        )
        if r.status_code == 200:
            return r.json()
        raise self._fallo("leer las reglas del contexto", r)

    def reemplazar_elementos(self, token: str, proyecto_id: str, elementos: list[dict]) -> int:
        """Borra la lista anterior e inserta `elementos` en una transacción; cuántos guardó."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/rpc/reemplazar_elementos_contexto",
            token,
            json={"p_proyecto_id": pid, "p_elementos": elementos},
        )
        if r.status_code != 200:
            raise self._fallo("guardar las reglas del contexto", r)
        try:
            return int(r.json())
        except (TypeError, ValueError):
            raise self._fallo("guardar las reglas del contexto", r) from None

    # --- Aceptación del envío al modelo y registro de consultas (SP3-A08.3) ----------------
    # Tablas de supabase/migrations/20261007183000_sp3_a08_aceptaciones_consultas.sql. Las fechas
    # (otorgada_en, creada_en) y los id los pone la base: el JSON no los manda, y los privilegios
    # por columna de la migración rechazarían el insert si los mandara.

    def proyecto_visible(self, token: str, proyecto_id: str) -> bool:
        """True si el proyecto existe y es del dueño del token (la RLS oculta los ajenos)."""
        r = self._peticion(
            "GET",
            "/rest/v1/proyectos",
            token,
            params={"select": "id", "id": f"eq.{proyecto_id}", "limit": "1"},
        )
        if r.status_code == 200:
            return len(r.json()) > 0
        registro.warning("Supabase ver proyecto respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo consultar el proyecto")

    def aceptacion_vigente(self, token: str, proyecto_id: str) -> dict | None:
        """La aceptación sin revocar del proyecto, tal como está en la base (sin validar proveedor)."""
        r = self._peticion(
            "GET",
            "/rest/v1/aceptaciones_ia",
            token,
            params={
                "select": "proyecto_id,owner_id,proveedor,uso_de_datos,otorgada_en,revocada_en",
                "proyecto_id": f"eq.{proyecto_id}",
                "revocada_en": "is.null",
                "limit": "1",
            },
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        registro.warning("Supabase ver aceptación respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo consultar la aceptación")

    def otorgar_aceptacion(
        self, token: str, owner_id: str, proyecto_id: str, proveedor: str, uso_de_datos: str
    ) -> dict | None:
        """Crea la aceptación. None si la RLS la rechaza (proyecto ajeno o inexistente)."""
        r = self._peticion(
            "POST",
            "/rest/v1/aceptaciones_ia",
            token,
            json={
                "proyecto_id": proyecto_id,
                "owner_id": owner_id,
                "proveedor": proveedor,
                "uso_de_datos": uso_de_datos,
            },
            extra={"Prefer": "return=representation"},
        )
        if r.status_code == 201:
            return r.json()[0]
        if r.status_code in (401, 403):
            return None
        if r.status_code == 409 and _codigo_postgres(r) == "23505":
            raise AceptacionDuplicadaError("Ya hay una aceptación vigente para el proyecto")
        registro.warning("Supabase otorgar aceptación respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo registrar la aceptación")

    def revocar_aceptacion(self, token: str, proyecto_id: str) -> int:
        """Revoca la aceptación vigente; devuelve cuántas filas cambió (0 si no había o es ajena)."""
        r = self._peticion(
            "PATCH",
            "/rest/v1/aceptaciones_ia",
            token,
            params={"proyecto_id": f"eq.{proyecto_id}", "revocada_en": "is.null"},
            json={"revocada_en": datetime.now(timezone.utc).isoformat()},
            extra={"Prefer": "return=representation"},
        )
        if r.status_code == 200:
            return len(r.json())
        if r.status_code == 204:
            return 0
        registro.warning("Supabase revocar aceptación respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo revocar la aceptación")

    def contar_consultas(self, token: str, desde: datetime, hasta: datetime) -> int:
        """Consultas del dueño del token que cuentan contra la cuota, con desde <= creada_en < hasta.

        S033-P2 (ADR-0012): no cuentan las cerradas como «error: …». Misma regla que
        consulta_ia_cuenta en la base y que app.ia.candado.consulta_cuenta.
        """
        return self._contar_consultas_con(token, desde, hasta, "not.like.error:*")

    def contar_fallidas(self, token: str, desde: datetime, hasta: datetime) -> int:
        """Consultas del dueño del token cerradas como «error: …», con desde <= creada_en < hasta."""
        return self._contar_consultas_con(token, desde, hasta, "like.error:*")

    def _contar_consultas_con(
        self, token: str, desde: datetime, hasta: datetime, filtro_resultado: str
    ) -> int:
        r = self._peticion(
            "HEAD",
            "/rest/v1/consultas_llm",
            token,
            params=[
                ("select", "id"),
                ("creada_en", f"gte.{desde.isoformat()}"),
                ("creada_en", f"lt.{hasta.isoformat()}"),
                ("resultado", filtro_resultado),
            ],
            extra={"Prefer": "count=exact"},
        )
        rango = r.headers.get("Content-Range", "")
        if r.status_code in (200, 206) and "/" in rango:
            total = rango.rsplit("/", 1)[1]
            if total.isdigit():
                return int(total)
        registro.warning("Supabase contar consultas respondió %s (%r)", r.status_code, rango)
        raise ErrorSupabase("No se pudo contar las consultas")

    def registrar_consulta(self, token: str, registro_consulta) -> None:
        """Inserta una fila en consultas_llm; creada_en la pone la base (default now())."""
        r = self._peticion(
            "POST",
            "/rest/v1/consultas_llm",
            token,
            json={
                "owner_id": registro_consulta.owner_id,
                "proyecto_id": registro_consulta.proyecto_id,
                "proveedor": registro_consulta.proveedor,
                "modelo": registro_consulta.modelo,
                "tokens_entrada": registro_consulta.tokens_entrada,
                "tokens_salida": registro_consulta.tokens_salida,
                "costo_estimado": registro_consulta.costo_estimado,
                "duracion_ms": registro_consulta.duracion_ms,
                "resultado": registro_consulta.resultado,
            },
            extra={"Prefer": "return=minimal"},
        )
        if r.status_code == 201:
            return
        registro.warning("Supabase registrar consulta respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo registrar la consulta")

    # --- Reserva atómica de la cuota (SP5-A09.1) ----------------------------------------------
    # Funciones de supabase/migrations/20261021150000_sp5_a09_cuota_atomica.sql, llamadas por RPC
    # con el token del usuario (security invoker: la RLS de consultas_llm sigue aplicando).

    def reservar_consulta(
        self,
        token: str,
        reserva,
        limite: int,
        desde: datetime,
        hasta: datetime,
        tope_fallidas: int | None = None,
    ) -> str | None:
        """Cuenta y registra en un paso; el id de la fila reservada, o None si no queda cuota.

        Con `tope_fallidas` (S033-P2, migración 20261111190000) la función de la base niega la
        reserva si el usuario ya tiene ese número de fallidas en la ventana: levanta sqlstate
        PT429 y aquí se convierte en ReservaNegadaPorFallidas.
        """
        cuerpo = {
            "p_proyecto_id": reserva.proyecto_id,
            "p_proveedor": reserva.proveedor,
            "p_modelo": reserva.modelo,
            "p_limite": limite,
            "p_desde": desde.isoformat(),
            "p_hasta": hasta.isoformat(),
        }
        if tope_fallidas is not None:
            cuerpo["p_tope_fallidas"] = tope_fallidas
        r = self._peticion("POST", "/rest/v1/rpc/reservar_consulta_ia", token, json=cuerpo)
        if r.status_code != 200:
            if _codigo_postgres(r) == CODIGO_TOPE_FALLIDAS:
                raise ReservaNegadaPorFallidas()
            raise self._fallo("reservar la consulta", r)
        try:
            reserva_id = r.json()
        except ValueError:
            raise self._fallo("reservar la consulta", r) from None
        if reserva_id is None:
            return None
        if not isinstance(reserva_id, str) or _uuid_o_none(reserva_id) is None:
            raise self._fallo("reservar la consulta", r)
        return reserva_id

    def cerrar_consulta(
        self,
        token: str,
        reserva_id: str,
        *,
        tokens_entrada: int | None,
        tokens_salida: int | None,
        costo_estimado: float | None,
        duracion_ms: int,
        resultado: str,
    ) -> bool:
        """Anota el consumo de una reserva propia en curso; False si no había cuál cerrar."""
        r = self._peticion(
            "POST",
            "/rest/v1/rpc/cerrar_consulta_ia",
            token,
            json={
                "p_id": reserva_id,
                "p_tokens_entrada": tokens_entrada,
                "p_tokens_salida": tokens_salida,
                "p_costo_estimado": costo_estimado,
                "p_duracion_ms": duracion_ms,
                "p_resultado": resultado,
            },
        )
        if r.status_code != 200:
            raise self._fallo("cerrar la consulta", r)
        try:
            cerrada = r.json()
        except ValueError:
            raise self._fallo("cerrar la consulta", r) from None
        if not isinstance(cerrada, bool):
            raise self._fallo("cerrar la consulta", r)
        return cerrada


    # --- Contexto guardado por el usuario (SP3-A03 de Jessica; lo lee SP3-A07) ---------------------

    def contexto_guardado(self, token: str, proyecto_id: str) -> str | None:
        """El texto del contexto del proyecto, o None si todavía no hay uno guardado.

        SUPUESTO A CONFIRMAR CON JESSICA: tabla `contextos` con columnas `proyecto_id` y `texto`
        (ver TABLA_CONTEXTO y COLUMNA_TEXTO_CONTEXTO). Si su migración usa otros nombres, solo hay
        que cambiar esas dos constantes.
        """
        r = self._peticion(
            "GET",
            f"/rest/v1/{TABLA_CONTEXTO}",
            token,
            params={
                "select": COLUMNA_TEXTO_CONTEXTO,
                "proyecto_id": f"eq.{proyecto_id}",
                "limit": "1",
            },
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0].get(COLUMNA_TEXTO_CONTEXTO) if filas else None
        registro.warning("Supabase leer contexto respondió %s: %s", r.status_code, r.text[:200])
        raise ErrorSupabase("No se pudo leer el contexto")


    # --- Análisis y hallazgos (SP4-A19, escrito en la S016) ------------------------------------

    def archivos_analizables(self, token: str, proyecto_id: str) -> list[dict]:
        """Ruta y contenido (texto) de los archivos analizables del proyecto. Nunca se ejecutan."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return []
        r = self._peticion(
            "GET",
            "/rest/v1/archivos",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "analizable": "eq.true",
                "select": "ruta,contenido",
                "order": "ruta.asc",
            },
        )
        if r.status_code == 200:
            return r.json()
        raise self._fallo("leer los archivos analizables", r)

    def guardar_analisis(
        self, token: str, owner_id: str, proyecto_id: str, resumen: dict, hallazgos: list[dict]
    ) -> dict:
        """Guarda el análisis y sus hallazgos; devuelve la fila del análisis (id, created_at)."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/analisis",
            token,
            json={"owner_id": owner_id, "proyecto_id": pid, **resumen},
            extra={"Prefer": "return=representation"},
        )
        if r.status_code != 201:
            raise self._fallo("guardar el análisis", r)
        analisis = r.json()[0]
        filas = [
            {
                "analisis_id": analisis["id"],
                "proyecto_id": pid,
                "owner_id": owner_id,
                "clave": h["id"],
                **{k: h[k] for k in ("archivo", "linea", "regla", "rf", "severidad",
                                     "mensaje", "instrumento", "estado", "version_motor")},
            }
            for h in hallazgos
        ]
        try:
            for i in range(0, len(filas), LOTE_ARCHIVOS * 4):
                r = self._peticion(
                    "POST",
                    "/rest/v1/hallazgos",
                    token,
                    json=filas[i : i + LOTE_ARCHIVOS * 4],
                    extra={"Prefer": "return=minimal"},
                )
                if r.status_code != 201:
                    raise self._fallo("guardar los hallazgos", r)
        except ErrorSupabase:
            # S042-P2.1: sin esto quedaba un análisis con total N y cero hallazgos. Se borra el
            # análisis recién creado (la base borra en cascada los lotes que sí entraron) con el
            # token del usuario, y el error original sigue su camino.
            self._descartar_analisis(token, analisis["id"])
            raise
        return analisis

    def _descartar_analisis(self, token: str, analisis_id: str) -> None:
        """Borra un análisis que no se pudo guardar completo. Si tampoco se puede borrar, se anota."""
        try:
            r = self._peticion(
                "DELETE", "/rest/v1/analisis", token, params={"id": f"eq.{analisis_id}"}
            )
        except ErrorSupabase:
            registro.error("Supabase: quedó un análisis incompleto sin borrar (%s)", analisis_id)
            return
        if r.status_code not in (200, 204):
            registro.error(
                "Supabase: quedó un análisis incompleto sin borrar (%s): respondió %s",
                analisis_id, r.status_code,
            )

    def analisis_recientes(self, token: str, limite: int = LIMITE_ANALISIS_INICIO) -> list[dict]:
        """Los análisis del dueño del token, del más reciente al más viejo, sin hallazgos (S033-P3).

        UNA consulta para todos sus proyectos (la RLS filtra por dueño); con ella GET /inicio saca el
        último análisis de cada proyecto, la suma por severidad y la actividad reciente.
        """
        r = self._peticion(
            "GET",
            "/rest/v1/analisis",
            token,
            params={
                "select": "id,proyecto_id,total,por_severidad,created_at",
                "order": "created_at.desc",
                "limit": str(limite),
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer los análisis recientes", r)
        return r.json()

    def ultimo_analisis(self, token: str, proyecto_id: str) -> dict | None:
        """El análisis más reciente del proyecto con sus hallazgos, o None si no hay."""
        pid = _uuid_o_none(proyecto_id)
        if pid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/analisis",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "select": "*",
                "order": "created_at.desc",
                "limit": "1",
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer el análisis", r)
        filas = r.json()
        if not filas:
            return None
        analisis = filas[0]
        r = self._peticion(
            "GET",
            "/rest/v1/hallazgos",
            token,
            params={
                "analisis_id": f"eq.{analisis['id']}",
                "select": "id,archivo,linea,regla,rf,severidad,mensaje,instrumento,estado,version_motor",
                "order": "archivo.asc,linea.asc",
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer los hallazgos", r)
        analisis["hallazgos"] = r.json()
        return analisis

    def hallazgos_de_analisis(
        self, token: str, proyecto_id: str, analisis_id: str
    ) -> list[dict] | None:
        """Hallazgos del análisis `analisis_id` del proyecto `proyecto_id` (SP6-A06), o None.

        Filtra por proyecto Y por id del análisis a la vez, con el token del usuario (la RLS
        aplica): un análisis de otro proyecto, aunque sea del mismo usuario, da None (R12).
        """
        pid = _uuid_o_none(proyecto_id)
        aid = _uuid_o_none(analisis_id)
        if pid is None or aid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/analisis",
            token,
            params={"id": f"eq.{aid}", "proyecto_id": f"eq.{pid}", "select": "id", "limit": "1"},
        )
        if r.status_code != 200:
            raise self._fallo("leer el análisis", r)
        if not r.json():
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/hallazgos",
            token,
            params={
                "analisis_id": f"eq.{aid}",
                "proyecto_id": f"eq.{pid}",
                "select": "id,archivo,linea,regla,rf,severidad,mensaje",
                "order": "archivo.asc,linea.asc",
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer los hallazgos", r)
        return r.json()

    def obtener_analisis_reporte(
        self, token: str, proyecto_id: str, analisis_id: str
    ) -> dict | None:
        """Obtiene el reporte consolidado de un análisis específico con su proyecto y hallazgos (SP9-A02, RF-26)."""
        pid = _uuid_o_none(proyecto_id)
        aid = _uuid_o_none(analisis_id)
        if pid is None or aid is None:
            return None

        # 1. Proyecto (la RLS garantiza que solo el dueño lo lea)
        r_p = self._peticion(
            "GET",
            "/rest/v1/proyectos",
            token,
            params={"id": f"eq.{pid}", "select": "id,nombre,descripcion"},
        )
        if r_p.status_code != 200:
            raise self._fallo("leer el proyecto", r_p)
        filas_p = r_p.json()
        if not filas_p:
            return None
        proyecto = filas_p[0]

        # 2. Análisis
        r_a = self._peticion(
            "GET",
            "/rest/v1/analisis",
            token,
            params={
                "id": f"eq.{aid}",
                "proyecto_id": f"eq.{pid}",
                "select": "id,total,por_severidad,por_regla,reglas_evaluadas,version_motor,created_at",
                "limit": "1",
            },
        )
        if r_a.status_code != 200:
            raise self._fallo("leer el análisis para reporte", r_a)
        filas_a = r_a.json()
        if not filas_a:
            return None
        analisis = filas_a[0]

        # 3. Hallazgos
        r_h = self._peticion(
            "GET",
            "/rest/v1/hallazgos",
            token,
            params={
                "analisis_id": f"eq.{aid}",
                "proyecto_id": f"eq.{pid}",
                "select": "id,archivo,linea,regla,rf,severidad,mensaje,instrumento,estado,version_motor",
                "order": "archivo.asc,linea.asc",
            },
        )
        if r_h.status_code != 200:
            raise self._fallo("leer los hallazgos para reporte", r_h)
        hallazgos = r_h.json()

        por_severidad = analisis.get("por_severidad") or {}
        return {
            "analisis_id": str(analisis["id"]),
            "proyecto": {
                "id": str(proyecto["id"]),
                "nombre": str(proyecto["nombre"]),
                "descripcion": proyecto.get("descripcion"),
            },
            "fecha": str(analisis.get("created_at") or ""),
            "version_motor": str(analisis.get("version_motor") or ""),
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
                    "version_motor": str(h.get("version_motor") or analisis.get("version_motor") or ""),
                }
                for h in hallazgos
            ],
        }

    # --- Conexión con GitHub (SP5-A10, ADR-0010) -----------------------------------------------
    # Tabla de supabase/migrations/20261024142528_sp5_a10_github_conexiones.sql: una fila por
    # usuario con installation_id, github_login y la firma de la API. Ningún token de GitHub.

    def leer_conexion_github(self, token: str, owner_id: str) -> dict | None:
        """La conexión del usuario, o None si no tiene (la RLS oculta la de los demás)."""
        oid = _uuid_o_none(owner_id)
        if oid is None:
            return None
        r = self._peticion(
            "GET",
            "/rest/v1/github_conexiones",
            token,
            params={
                "owner_id": f"eq.{oid}",
                "select": "installation_id,github_login,firma",
                "limit": "1",
            },
        )
        if r.status_code == 200:
            filas = r.json()
            return filas[0] if filas else None
        raise self._fallo("leer la conexión con GitHub", r)

    def guardar_conexion_github(
        self, token: str, owner_id: str, installation_id: int, github_login: str, firma: str
    ) -> None:
        """Crea o reemplaza la conexión del usuario (upsert por owner_id); creado_en: la base."""
        oid = _uuid_o_none(owner_id)
        if oid is None:
            raise ErrorSupabase("Usuario inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/github_conexiones",
            token,
            params={"on_conflict": "owner_id"},
            json={
                "owner_id": oid,
                "installation_id": installation_id,
                "github_login": github_login,
                "firma": firma,
            },
            extra={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )
        if r.status_code in (200, 201, 204):
            return
        raise self._fallo("guardar la conexión con GitHub", r)

    def borrar_conexion_github(self, token: str, owner_id: str) -> int:
        """Borra la conexión del usuario; cuántas filas borró (0 si no tenía)."""
        oid = _uuid_o_none(owner_id)
        if oid is None:
            return 0
        r = self._peticion(
            "DELETE",
            "/rest/v1/github_conexiones",
            token,
            params={"owner_id": f"eq.{oid}", "select": "owner_id"},
            extra={"Prefer": "return=representation"},
        )
        if r.status_code == 200:
            return len(r.json())
        if r.status_code == 204:
            return 0
        raise self._fallo("borrar la conexión con GitHub", r)


    # --- SP9-A04 · Administración (RF-28) -------------------------------------------------------
    # Migración 20261121120000_sp9_a04_administracion.sql. Todo con el token del usuario: la RLS
    # decide. Quien no es administrador no ve filas de configuracion ni la puede escribir.

    def configuracion_vigente(self, token: str) -> dict | None:
        """Los tres valores vigentes (cuota, reglas apagadas, proveedor), para cualquier sesión.

        Función security definer configuracion_vigente(): no devuelve nada más que esos tres.
        None si todavía no hay fila (se usan las variables de entorno).
        """
        r = self._peticion("POST", "/rest/v1/rpc/configuracion_vigente", token, json={})
        if r.status_code != 200:
            raise self._fallo("leer la configuración vigente", r)
        filas = r.json()
        if isinstance(filas, list):
            return filas[0] if filas else None
        return filas if isinstance(filas, dict) else None

    def es_administrador(self, token: str, usuario_id: str) -> bool:
        """True si el usuario de la sesión está en administradores (la RLS solo deja ver la propia)."""
        uid = _uuid_o_none(usuario_id)
        if uid is None:
            return False
        r = self._peticion(
            "GET",
            "/rest/v1/administradores",
            token,
            params={"select": "usuario_id", "usuario_id": f"eq.{uid}"},
        )
        if r.status_code != 200:
            raise self._fallo("saber si es administrador", r)
        return bool(r.json())

    def leer_configuracion(self, token: str) -> dict | None:
        """La fila de configuracion; solo la ve un administrador (para los demás, None)."""
        r = self._peticion(
            "GET",
            "/rest/v1/configuracion",
            token,
            params={
                "select": "consultas_ia_por_dia,reglas_apagadas,proveedor,actualizado_en",
                "id": "eq.1",
            },
        )
        if r.status_code != 200:
            raise self._fallo("leer la configuración", r)
        filas = r.json()
        return filas[0] if filas else None

    def guardar_configuracion(self, token: str, datos: dict) -> dict | None:
        """Crea o reemplaza la única fila (id = 1). None si la RLS no lo permitió."""
        cuerpo = {
            "id": 1,
            "consultas_ia_por_dia": datos["consultas_ia_por_dia"],
            "reglas_apagadas": list(datos["reglas_apagadas"]),
            "proveedor": datos["proveedor"],
        }
        r = self._peticion(
            "POST",
            "/rest/v1/configuracion",
            token,
            params={
                "on_conflict": "id",
                "select": "consultas_ia_por_dia,reglas_apagadas,proveedor,actualizado_en",
            },
            json=cuerpo,
            extra={"Prefer": "resolution=merge-duplicates,return=representation"},
        )
        if r.status_code in (401, 403):
            return None
        if r.status_code not in (200, 201):
            raise self._fallo("guardar la configuración", r)
        filas = r.json()
        return filas[0] if filas else None


class AceptacionDuplicadaError(ErrorSupabase):
    """Otra petición creó la aceptación vigente al mismo tiempo (índice único parcial)."""


def _codigo_postgres(respuesta: httpx.Response) -> str | None:
    try:
        cuerpo = respuesta.json()
    except ValueError:
        return None
    return cuerpo.get("code") if isinstance(cuerpo, dict) else None


def get_supabase() -> ClienteSupabase:
    """Dependencia de FastAPI. Los nombres de variables están en .env.example."""
    url = os.environ.get("SUPABASE_URL")
    anon = os.environ.get("SUPABASE_ANON_KEY")
    if not url or not anon:
        registro.error("Faltan SUPABASE_URL o SUPABASE_ANON_KEY")
        raise HTTPException(503, "El servicio externo no respondió; lo demás sigue funcionando.")
    return ClienteSupabase(url, anon)
