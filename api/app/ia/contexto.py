"""Procesamiento del contexto en lenguaje natural con el modelo (SP3-A07, RF-32).

El usuario describe su sistema en texto libre; el modelo lo convierte en elementos
(regla_negocio, requerimiento o caso_de_uso), cada uno con la frase literal de la que salió.
Este módulo no habla con ningún proveedor por su cuenta: recibe uno que cumpla `LlmProvider`
(capa de SP2-A08), valida lo que devuelve y comprueba las frases de origen.
"""

import asyncio
import json
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any
import unicodedata

from .contracts import ResponseValidationError
from .poda import podar_y_registrar
from .provider import LlmProvider, ProviderUnavailableError

RUTA_ESQUEMA = Path(__file__).with_name("contexto.schema.json")
RUTA_INSTRUCCIONES_V1 = Path(__file__).with_name("prompts") / "contexto-v1.md"
RUTA_INSTRUCCIONES_V2 = Path(__file__).with_name("prompts") / "contexto-v2.md"
RUTA_INSTRUCCIONES = RUTA_INSTRUCCIONES_V2

TIPOS_ELEMENTO = ("regla_negocio", "requerimiento", "caso_de_uso")
MAX_CARACTERES_CONTEXTO = 20_000  # contrato de la API, sección 7 de la guía
MAX_TOKENS_SALIDA_CONTEXTO = 4096
TIMEOUT_SEGUNDOS_CONTEXTO = 35.0

_ID_ELEMENTO = re.compile(r"E[0-9]+")
_MARCA_CONTEXTO = re.compile(r"<(/?)\s*contexto", re.IGNORECASE)


@lru_cache(maxsize=1)
def esquema_contexto() -> dict[str, Any]:
    """El esquema de contexto.schema.json, listo para enviarlo al proveedor (sin `$schema`)."""
    esquema = json.loads(RUTA_ESQUEMA.read_text(encoding="utf-8"))
    esquema.pop("$schema", None)
    return esquema


def obtener_ruta_instrucciones() -> Path:
    """Devuelve la ruta al prompt según la variable SENTINELS_CONTEXTO_PROMPT_VERSION (por omisión v2)."""
    ver = os.environ.get("SENTINELS_CONTEXTO_PROMPT_VERSION", "v2").strip().lower()
    if ver in ("v1", "1", "contexto-v1"):
        return RUTA_INSTRUCCIONES_V1
    return RUTA_INSTRUCCIONES_V2


def instrucciones_contexto() -> str:
    """Las instrucciones del analizador de contexto (por omisión prompts/contexto-v2.md) enviadas al modelo."""
    return obtener_ruta_instrucciones().read_text(encoding="utf-8").strip()


def delimitar_contexto(texto: str) -> str:
    """El texto del usuario entre marcas, para que el modelo lo trate como dato (RNF-16).

    Si el propio texto trae algo que parece una marca (`</contexto>`), se le inserta un espacio
    para que no pueda cerrar el bloque y salirse de él. Solo cambia la copia que se envía.
    """
    seguro = _MARCA_CONTEXTO.sub(r"< \1contexto", texto)
    return f"<contexto>\n{seguro}\n</contexto>"


def normalizar_espacios(texto: str) -> str:
    """Quita espacios repetidos y saltos de línea (la comparación que pide la guía, A07 paso 5)."""
    return " ".join(texto.split())


@dataclass(frozen=True)
class ElementoContexto:
    id: str
    tipo: str
    texto: str
    frase_origen: str

    def to_mapping(self) -> dict[str, str]:
        return {
            "id": self.id,
            "tipo": self.tipo,
            "texto": self.texto,
            "frase_origen": self.frase_origen,
        }


@dataclass(frozen=True)
class RespuestaContexto:
    """Lo que devolvió el modelo, con la forma validada pero sin filtrar."""

    elementos: tuple[ElementoContexto, ...]
    advertencias: tuple[str, ...]

    @classmethod
    def from_mapping(cls, payload: Mapping[str, Any]) -> "RespuestaContexto":
        if not isinstance(payload, Mapping):
            raise ResponseValidationError("La respuesta debe ser un objeto JSON")
        esperadas = {"elementos", "advertencias"}
        if set(payload.keys()) != esperadas:
            raise ResponseValidationError(
                "Claves inválidas en la respuesta de contexto: "
                f"faltan={sorted(esperadas - set(payload))}, sobran={sorted(set(payload) - esperadas)}"
            )
        crudos = payload["elementos"]
        if not isinstance(crudos, list):
            raise ResponseValidationError("elementos debe ser una lista")
        elementos: list[ElementoContexto] = []
        vistos: set[str] = set()
        for posicion, crudo in enumerate(crudos, start=1):
            elemento = _elemento_desde(crudo, posicion)
            if elemento.id in vistos:
                raise ResponseValidationError(f"El id {elemento.id} está repetido")
            vistos.add(elemento.id)
            elementos.append(elemento)
        advertencias = payload["advertencias"]
        if not isinstance(advertencias, list) or not all(isinstance(a, str) for a in advertencias):
            raise ResponseValidationError("advertencias debe ser una lista de textos")
        return cls(tuple(elementos), tuple(a.strip() for a in advertencias))


def _elemento_desde(crudo: Any, posicion: int) -> ElementoContexto:
    donde = f"elementos[{posicion}]"
    if not isinstance(crudo, Mapping):
        raise ResponseValidationError(f"{donde} debe ser un objeto")
    campos = {"id", "tipo", "texto", "frase_origen"}
    if set(crudo.keys()) != campos:
        raise ResponseValidationError(
            f"{donde}: faltan={sorted(campos - set(crudo))}, sobran={sorted(set(crudo) - campos)}"
        )
    for nombre in campos:
        if not isinstance(crudo[nombre], str) or not crudo[nombre].strip():
            raise ResponseValidationError(f"{donde}.{nombre} debe ser texto no vacío")
    identificador = crudo["id"].strip()
    if not _ID_ELEMENTO.fullmatch(identificador):
        raise ResponseValidationError(f"{donde}.id debe tener la forma E1, E2…")
    if crudo["tipo"] not in TIPOS_ELEMENTO:
        raise ResponseValidationError(f"{donde}.tipo no es uno de {', '.join(TIPOS_ELEMENTO)}")
    return ElementoContexto(
        id=identificador,
        tipo=crudo["tipo"],
        texto=crudo["texto"].strip(),
        frase_origen=crudo["frase_origen"].strip(),
    )


def frase_aparece_en(frase_origen: str, contexto: str) -> bool:
    """True si la frase está textual en el contexto, ignorando espacios repetidos, mayúsculas y acentos (A07 paso 5, RF-32)."""
    frase = _sin_acentos_y_minusculas(normalizar_espacios(frase_origen))
    contexto_n = _sin_acentos_y_minusculas(normalizar_espacios(contexto))
    return bool(frase) and frase in contexto_n


def _sin_acentos_y_minusculas(texto: str) -> str:
    sin_acentos = "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )
    return sin_acentos.casefold()

@dataclass(frozen=True)
class ContextoDepurado:
    elementos: tuple[ElementoContexto, ...]
    advertencias: tuple[str, ...]
    descartados: tuple[ElementoContexto, ...]


def depurar_por_frase_origen(respuesta: RespuestaContexto, contexto: str) -> ContextoDepurado:
    """Descarta los elementos cuya frase_origen no aparece textual en el contexto.

    Cada descarte deja una advertencia con su id, para que el usuario sepa que el modelo
    propuso algo que el texto no respalda. Se aplica DESPUÉS de medir (A07.5): la medición
    cuenta sobre todo lo que devolvió el modelo.
    """
    validos: list[ElementoContexto] = []
    descartados: list[ElementoContexto] = []
    for elemento in respuesta.elementos:
        if frase_aparece_en(elemento.frase_origen, contexto):
            validos.append(elemento)
        else:
            descartados.append(elemento)
    avisos = list(respuesta.advertencias)
    avisos.extend(
        f"Se descartó {e.id}: su frase de origen no aparece en el contexto." for e in descartados
    )
    return ContextoDepurado(tuple(validos), tuple(avisos), tuple(descartados))


async def procesar_contexto(
    proveedor: LlmProvider,
    contexto: str,
    *,
    max_output_tokens: int = MAX_TOKENS_SALIDA_CONTEXTO,
    timeout_seconds: float = TIMEOUT_SEGUNDOS_CONTEXTO,
) -> RespuestaContexto:
    """Consulta al proveedor y valida la forma de su respuesta; no filtra nada.

    Lanza `ProviderUnavailableError` si no responde o agota el tiempo, y
    `ResponseValidationError` si lo que devuelve no cumple contexto.schema.json.
    """
    try:
        crudo = await asyncio.wait_for(
            proveedor.generate_context_elements(contexto, max_output_tokens),
            timeout=timeout_seconds,
        )
    except TimeoutError:
        raise ProviderUnavailableError("El proveedor de IA agotó el tiempo de espera") from None
    # S043-P7: una llave de más del modelo se poda; lo obligatorio sigue obligatorio.
    crudo = podar_y_registrar(crudo, esquema_contexto(), "contexto procesado")
    return RespuestaContexto.from_mapping(crudo)
