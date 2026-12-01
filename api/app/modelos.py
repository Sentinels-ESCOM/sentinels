"""Modelos de entrada y salida de la API (coinciden con toribio-api-v0-2.yaml)."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProyectoNuevo(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)
    descripcion: str | None = Field(default=None, max_length=500)


class Proyecto(BaseModel):
    id: str
    nombre: str
    descripcion: str | None = None
    creado_en: str | None = None

    @classmethod
    def desde_fila(cls, fila: dict) -> "Proyecto":
        """Convierte una fila de la tabla proyectos. No expone owner_id."""
        return cls(
            id=str(fila["id"]),
            nombre=fila["nombre"],
            descripcion=fila.get("descripcion"),
            creado_en=fila.get("created_at"),
        )


class ListaProyectos(BaseModel):
    proyectos: list[Proyecto]


class ArchivoInfo(BaseModel):
    ruta: str
    lineas: int
    analizable: bool


class ListaArchivos(BaseModel):
    archivos: list[ArchivoInfo]


class ListaArchivosConVersion(ListaArchivos):
    """GET /proyectos/{id}/archivos (S033-P4): la lista de siempre y la versión vigente del código.

    Campo nuevo: quien ya leía `archivos` no cambia. Las respuestas de las cargas no lo llevan.
    """

    version: int


class PegadoNuevo(BaseModel):
    nombre_archivo: str
    codigo: str


class ContextoNuevo(BaseModel):
    texto: str


class Contexto(BaseModel):
    texto: str
    actualizado_en: str | None = None


class TipoElemento(str, Enum):
    regla_negocio = "regla_negocio"
    requerimiento = "requerimiento"
    caso_de_uso = "caso_de_uso"


class Elemento(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    # Los mismos límites que los check de la tabla elementos_contexto (SP6-A21)
    id: str = Field(min_length=1, max_length=40)
    tipo: TipoElemento
    texto: str = Field(min_length=1, max_length=2000)
    frase_origen: str = Field(min_length=1, max_length=2000)


class ListaElementos(BaseModel):
    elementos: list[Elemento] = Field(max_length=200)

    @field_validator("elementos")
    @classmethod
    def ids_sin_repetir(cls, elementos: list[Elemento]) -> list[Elemento]:
        vistos: set[str] = set()
        for elemento in elementos:
            if elemento.id in vistos:
                raise ValueError(f"el identificador {elemento.id} está repetido")
            vistos.add(elemento.id)
        return elementos


class ElementosGuardados(ListaElementos):
    """Lo que devuelve GET /proyectos/{id}/contexto/elementos: la lista y cuándo se guardó."""

    actualizado_en: str | None = None

