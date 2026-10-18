"""Modelos de entrada y salida de la API (coinciden con toribio-api-v0-2.yaml)."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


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
    id: str
    tipo: TipoElemento
    texto: str
    frase_origen: str


class ListaElementos(BaseModel):
    elementos: list[Elemento]

