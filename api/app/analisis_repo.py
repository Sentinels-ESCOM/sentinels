"""Acceso a las tablas analisis y hallazgos de Supabase (SP4-A19.2 y A19.3).

Hereda el cliente de app.supabase: consulta con la llave anon y el token del usuario, de modo que
la RLS decide qué ve cada quien. Nunca se usa la service_role.
"""

import logging
import os
import uuid

from fastapi import HTTPException

from app.supabase import ClienteSupabase, ErrorSupabase

registro = logging.getLogger(__name__)

LOTE_HALLAZGOS = 200
PAGINA = 1000


def _uuid(valor: str) -> str | None:
    try:
        return str(uuid.UUID(str(valor)))
    except ValueError:
        return None


def _fila_hallazgo(analisis_id: str, owner_id: str, h: dict) -> dict:
    return {
        "analisis_id": analisis_id,
        "id": h["id"],
        "owner_id": owner_id,
        "archivo": h["archivo"],
        "linea": h["linea"],
        "regla": h["regla"],
        "rf": h["rf"],
        "severidad": h["severidad"],
        "mensaje": h["mensaje"],
        "instrumento_nombre": h["instrumento"]["nombre"],
        "instrumento_version": h["instrumento"]["version"],
        "estado": h["estado"],
        "version_motor": h["version_motor"],
    }


def _hallazgo_desde_fila(f: dict) -> dict:
    return {
        "id": f["id"],
        "archivo": f["archivo"],
        "linea": f["linea"],
        "regla": f["regla"],
        "rf": f["rf"],
        "severidad": f["severidad"],
        "mensaje": f["mensaje"],
        "instrumento": {"nombre": f["instrumento_nombre"], "version": f["instrumento_version"]},
        "estado": f["estado"],
        "version_motor": f["version_motor"],
    }


class RepositorioAnalisis(ClienteSupabase):
    def archivos_analizables(self, token: str, proyecto_id: str) -> list[dict]:
        """Ruta y contenido de los archivos .py del proyecto (los que se pueden analizar)."""
        pid = _uuid(proyecto_id)
        if pid is None:
            return []
        r = self._peticion(
            "GET",
            "/rest/v1/archivos",
            token,
            params={
                "proyecto_id": f"eq.{pid}",
                "analizable": "is.true",
                "select": "ruta,contenido",
                "order": "ruta.asc",
            },
        )
        if r.status_code == 200:
            return r.json()
        raise self._fallo("leer los archivos del proyecto", r)

    def guardar_analisis(
        self, token: str, owner_id: str, proyecto_id: str, resultado: dict
    ) -> dict:
        """Guarda el análisis y sus hallazgos; si algo falla, no deja un análisis a medias."""
        pid = _uuid(proyecto_id)
        if pid is None:
            raise ErrorSupabase("Proyecto inválido")
        r = self._peticion(
            "POST",
            "/rest/v1/analisis",
            token,
            json={
                "proyecto_id": pid,
                "owner_id": owner_id,
                "version_motor": resultado["version_motor"],
                "total": resultado["total"],
                "por_severidad": resultado["por_severidad"],
                "por_regla": resultado["por_regla"],
                "reglas_evaluadas": resultado["reglas_evaluadas"],
            },
            extra={"Prefer": "return=representation"},
        )
        if r.status_code != 201:
            raise self._fallo("guardar el análisis", r)
        fila = r.json()[0]
        try:
            filas = [_fila_hallazgo(fila["id"], owner_id, h) for h in resultado["hallazgos"]]
            for i in range(0, len(filas), LOTE_HALLAZGOS):
                r = self._peticion(
                    "POST",
                    "/rest/v1/hallazgos",
                    token,
                    json=filas[i : i + LOTE_HALLAZGOS],
                    extra={"Prefer": "return=minimal"},
                )
                if r.status_code != 201:
                    raise self._fallo("guardar los hallazgos", r)
        except ErrorSupabase:
            self._deshacer(token, fila["id"])
            raise
        return fila

    def _deshacer(self, token: str, analisis_id: str) -> None:
        """Borra el análisis incompleto (sus hallazgos caen en cascada)."""
        try:
            r = self._peticion(
                "DELETE", "/rest/v1/analisis", token, params={"id": f"eq.{analisis_id}"}
            )
        except ErrorSupabase:
            registro.warning("No se pudo deshacer el análisis incompleto %s", analisis_id)
            return
        if r.status_code not in (200, 204):
            registro.warning("Deshacer el análisis respondió %s", r.status_code)

    def ultimo_analisis(self, token: str, proyecto_id: str) -> dict | None:
        """El análisis más reciente del proyecto con sus hallazgos, o None si no hay."""
        pid = _uuid(proyecto_id)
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
            raise self._fallo("leer el último análisis", r)
        filas = r.json()
        if not filas:
            return None
        fila = dict(filas[0])
        fila["hallazgos"] = self._leer_hallazgos(token, fila["id"])
        return fila

    def _leer_hallazgos(self, token: str, analisis_id: str) -> list[dict]:
        hallazgos: list[dict] = []
        desde = 0
        while True:
            r = self._peticion(
                "GET",
                "/rest/v1/hallazgos",
                token,
                params={
                    "analisis_id": f"eq.{analisis_id}",
                    "select": "*",
                    "order": "archivo.asc,linea.asc,id.asc",
                    "limit": str(PAGINA),
                    "offset": str(desde),
                },
            )
            if r.status_code != 200:
                raise self._fallo("leer los hallazgos", r)
            pagina = r.json()
            hallazgos.extend(_hallazgo_desde_fila(f) for f in pagina)
            if len(pagina) < PAGINA:
                return hallazgos
            desde += PAGINA


def get_repositorio_analisis() -> RepositorioAnalisis:
    """Dependencia de FastAPI. Los nombres de variables están en .env.example."""
    url = os.environ.get("SUPABASE_URL")
    anon = os.environ.get("SUPABASE_ANON_KEY")
    if not url or not anon:
        registro.error("Faltan SUPABASE_URL o SUPABASE_ANON_KEY")
        raise HTTPException(503, "El servicio externo no respondió; lo demás sigue funcionando.")
    return RepositorioAnalisis(url, anon)
