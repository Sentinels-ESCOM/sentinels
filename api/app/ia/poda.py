"""Poda de campos que el modelo inventa, ANTES de validar su respuesta (S043-P7).

Existe porque el 2-dic «Probar una regla» dio 503 tres de tres veces: el modelo agregó una llave
(`retorno`, `realizado`) que nadie usa y la validación contra un esquema con `additionalProperties: false`
tiraba la respuesta entera, aunque `archivo`, `linea` y `razon` vinieran bien.

Solo se aplica a lo que DEVUELVE EL MODELO. Las entradas del cliente nunca pasan por aquí: ahí
`additionalProperties: false` es control de entrada y se queda. Lo obligatorio sigue obligatorio: la
poda no agrega nada ni arregla tipos; si falta `razon` o `linea` es texto, la validación lo rechaza igual.
"""

import logging
from collections.abc import Mapping
from typing import Any

registro_log = logging.getLogger("app.ia.poda")

MAX_NOMBRES_EN_LOG = 10
MAX_CARACTERES_NOMBRE = 40


def podar_campos_de_mas(datos: Any, esquema: Mapping[str, Any]) -> tuple[Any, list[str]]:
    """Copia de `datos` sin las llaves que el esquema no declara donde dice `additionalProperties: false`.

    Recorre el esquema (objetos por `properties` e `items` de los arreglos). Devuelve la copia y las
    rutas podadas (`coincidencias.1.retorno`). No toca lo que no reconoce: un valor de otro tipo se
    devuelve tal cual para que la validación lo rechace.
    """
    podadas: list[str] = []
    return _podar(datos, esquema, "", podadas), podadas


def _podar(datos: Any, esquema: Any, ruta: str, podadas: list[str]) -> Any:
    if not isinstance(esquema, Mapping):
        return datos
    if isinstance(datos, Mapping):
        propiedades = esquema.get("properties")
        propiedades = propiedades if isinstance(propiedades, Mapping) else {}
        cerrado = esquema.get("additionalProperties") is False
        resultado: dict[str, Any] = {}
        for llave, valor in datos.items():
            if cerrado and llave not in propiedades:
                podadas.append(f"{ruta}{llave}")
                continue
            resultado[llave] = _podar(valor, propiedades.get(llave), f"{ruta}{llave}.", podadas)
        return resultado
    if isinstance(datos, list) and isinstance(esquema.get("items"), Mapping):
        return [_podar(v, esquema["items"], f"{ruta}{i}.", podadas) for i, v in enumerate(datos)]
    return datos


def podar_y_registrar(datos: Any, esquema: Mapping[str, Any], donde: str) -> Any:
    """`podar_campos_de_mas` + una línea de log con cuántas llaves y cuáles (solo nombres, nunca valores)."""
    podado, podadas = podar_campos_de_mas(datos, esquema)
    if podadas:
        nombres = [str(n)[:MAX_CARACTERES_NOMBRE] for n in podadas[:MAX_NOMBRES_EN_LOG]]
        registro_log.warning(
            "Respuesta del modelo (%s): %d campo(s) de más podado(s): %s%s",
            donde,
            len(podadas),
            ", ".join(nombres),
            "…" if len(podadas) > MAX_NOMBRES_EN_LOG else "",
        )
    return podado
