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

LOTE_ARCHIVOS = 50


class ErrorSupabase(Exception):
    """Supabase no respondió, respondió con error o falta configuración."""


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

    def guardar_archivos(self, token: str, proyecto_id: str, archivos: list[dict]) -> None: 
         r = self._peticion("POST", "/rest/v1/archivos", token, json=[{"proyecto_id": proyecto_id, **a} for a in archivos], extra={"Prefer": "return=minimal"},)

         if r.status_code != 201:
          registro.warning("Supabase guardar archivos respondió %s: %s", r.status_code, r.text[:200])
          raise ErrorSupabase("No se pudieron guardar los archivos")


def get_supabase() -> ClienteSupabase:
    """Dependencia de FastAPI. Los nombres de variables están en .env.example."""
    url = os.environ.get("SUPABASE_URL")
    anon = os.environ.get("SUPABASE_ANON_KEY")
    if not url or not anon:
        registro.error("Faltan SUPABASE_URL o SUPABASE_ANON_KEY")
        raise HTTPException(503, "El servicio externo no respondió; lo demás sigue funcionando.")
    return ClienteSupabase(url, anon)
