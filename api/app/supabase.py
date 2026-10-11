"""Cliente mínimo de Supabase (SP3-A01.2).

Habla con Supabase por HTTP usando la llave anon y el token del usuario, de modo que la RLS de la
base decide qué ve cada quien. Nunca se usa la service_role aquí.
"""

import logging
import os
from datetime import datetime, timezone

import httpx
from fastapi import HTTPException

registro = logging.getLogger(__name__)

TABLA_CONTEXTO = "contextos"
COLUMNA_TEXTO_CONTEXTO = "texto"


class ErrorSupabase(Exception):
    """Supabase no respondió, respondió con error o falta configuración."""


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
        """Consultas al modelo del dueño del token con desde <= creada_en < hasta."""
        r = self._peticion(
            "HEAD",
            "/rest/v1/consultas_llm",
            token,
            params=[
                ("select", "id"),
                ("creada_en", f"gte.{desde.isoformat()}"),
                ("creada_en", f"lt.{hasta.isoformat()}"),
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
