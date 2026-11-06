"""Validador de alternativas de corrección en entorno aislado (SP7-A12, RF-23).

A12.1: Aplica el diff de una alternativa sobre el código original y corre las pruebas
       en el entorno aislado (Docker) sin ejecutar código de usuario en la API.
A12.2: Devuelve 'conserva' (todas las pruebas pasan), 'rompe' (rompe N pruebas con sus nombres)
       o 'no se pudo validar' (sin pruebas, entorno apagado o tiempo agotado).
       Sin pruebas NUNCA es 'conserva'.
"""

import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.aislado import ejecutar_pruebas
from app.ia.contracts import TestGenerationRequest
from app.ia.generador_pruebas import GeneradorPruebasService
from app.ia.verificador_correccion import DiffNoAplica, aplicar_diff


ESTADO_CONSERVA = "conserva"
ESTADO_ROMPE = "rompe"
ESTADO_NO_VALIDADO = "no se pudo validar"

MOTIVO_ENTORNO_APAGADO = "entorno aislado apagado"
MOTIVO_SIN_PRUEBAS = "sin pruebas generadas (SP7-A12 pendiente)"
MOTIVO_DIFF_NO_APLICA = "el diff no aplica sobre el archivo original"
MOTIVO_TIEMPO_AGOTADO = "tiempo agotado al ejecutar pruebas en entorno aislado"
MOTIVO_ERROR_CONTENEDOR = "el contenedor no arrancó o falló la ejecución"


def _normalizar_archivos_dict(
    archivos_proyecto: Mapping[str, str] | list[dict[str, Any]],
) -> dict[str, str]:
    """Convierte lista de dicts o mapping a dict {ruta: contenido}."""
    if isinstance(archivos_proyecto, Mapping):
        return {str(k): str(v) for k, v in archivos_proyecto.items()}
    resultado: dict[str, str] = {}
    for item in archivos_proyecto:
        if isinstance(item, dict) and "ruta" in item and "contenido" in item:
            resultado[str(item["ruta"])] = str(item["contenido"])
        elif isinstance(item, dict) and "path" in item and "content" in item:
            resultado[str(item["path"])] = str(item["content"])
    return resultado


class ValidadorAlternativaService:
    """Aplica diffs y ejecuta pruebas en entorno aislado para clasificar 'conserva' o 'rompe'."""

    def __init__(
        self,
        runner: Callable[..., dict[str, Any]] = ejecutar_pruebas,
        generador_pruebas: GeneradorPruebasService | None = None,
        tiempo_max: int = 15,
    ) -> None:
        self.runner = runner
        self.generador_pruebas = generador_pruebas
        self.tiempo_max = tiempo_max

    def _invocar_runner(
        self, archivos_dict: dict[str, str], archivo_pruebas_contenido: str
    ) -> dict[str, Any]:
        """Ejecuta el runner adaptando rutas temporales en disco si es necesario."""
        import tempfile

        try:
            return self.runner(
                archivos=archivos_dict,
                archivo_pruebas=archivo_pruebas_contenido,
                tiempo_max=self.tiempo_max,
            )
        except (TypeError, AttributeError, OSError):
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                rutas = []
                for rel, cont in archivos_dict.items():
                    dest = tdp / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(cont, encoding="utf-8")
                    rutas.append(str(dest))
                test_f = tdp / "test_val.py"
                test_f.write_text(archivo_pruebas_contenido, encoding="utf-8")
                return self.runner(
                    archivos=rutas,
                    archivo_pruebas=str(test_f),
                    tiempo_max=self.tiempo_max,
                )

    def validar_alternativa_sync(
        self,
        archivos_proyecto: Mapping[str, str] | list[dict[str, Any]],
        hallazgo: Mapping[str, Any],
        diff: str,
        archivo_pruebas_contenido: str | None = None,
        pruebas_supervivientes: list[str] | None = None,
    ) -> dict[str, Any]:
        """Aplica el diff y corre pruebas sobre el corregido (A12.1, A12.2)."""
        archivos_orig = _normalizar_archivos_dict(archivos_proyecto)
        ruta_archivo = str(hallazgo.get("archivo", ""))

        # 1. Comprobar si el sandbox está apagado
        if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": MOTIVO_ENTORNO_APAGADO,
            }

        # 2. Si no hay pruebas provistas, buscar si en el proyecto hay pruebas
        if not archivo_pruebas_contenido:
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": MOTIVO_SIN_PRUEBAS,
            }

        # 3. Aplicar diff para obtener archivos corregidos
        if ruta_archivo not in archivos_orig:
            # Buscar coincidencia por nombre base si la ruta tiene prefijos
            coincidencias = [k for k in archivos_orig if Path(k).name == Path(ruta_archivo).name]
            if coincidencias:
                ruta_archivo = coincidencias[0]
            else:
                return {
                    "estado": ESTADO_NO_VALIDADO,
                    "pasan_original": 0,
                    "pasan_corregido": 0,
                    "total": 0,
                    "rotas": [],
                    "motivo": f"archivo {ruta_archivo} no encontrado",
                }

        contenido_original = archivos_orig[ruta_archivo]
        try:
            contenido_corregido = aplicar_diff(contenido_original, diff, ruta_archivo)
        except DiffNoAplica:
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": MOTIVO_DIFF_NO_APLICA,
            }

        archivos_corregidos = dict(archivos_orig)
        archivos_corregidos[ruta_archivo] = contenido_corregido

        # 4. Correr pruebas sobre el código original para saber cuántas pasan ahí
        res_original = self._invocar_runner(
            archivos_dict=archivos_orig,
            archivo_pruebas_contenido=archivo_pruebas_contenido,
        )

        if res_original.get("estado") == "tiempo agotado":
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": MOTIVO_TIEMPO_AGOTADO,
            }

        if res_original.get("estado") == "no se pudo validar: el contenedor no arrancó":
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": MOTIVO_ERROR_CONTENEDOR,
            }

        pasan_orig = res_original.get("pasan", 0)
        fallan_orig = res_original.get("fallan", 0)
        if isinstance(pasan_orig, list):
            pasan_orig_count = len(pasan_orig)
            total_pruebas = len(pasan_orig) + len(fallan_orig) if isinstance(fallan_orig, list) else len(pasan_orig)
        else:
            pasan_orig_count = int(pasan_orig)
            total_pruebas = pasan_orig_count + int(fallan_orig)

        # Regla A12.2: Sin pruebas nunca es 'conserva'
        if pasan_orig_count == 0 or total_pruebas == 0:
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": total_pruebas,
                "rotas": [],
                "motivo": MOTIVO_SIN_PRUEBAS,
            }

        # 5. Correr pruebas sobre el código corregido
        res_corregido = self._invocar_runner(
            archivos_dict=archivos_corregidos,
            archivo_pruebas_contenido=archivo_pruebas_contenido,
        )

        if res_corregido.get("estado") == "tiempo agotado":
            return {
                "estado": ESTADO_NO_VALIDADO,
                "pasan_original": pasan_orig_count,
                "pasan_corregido": 0,
                "total": total_pruebas,
                "rotas": [],
                "motivo": MOTIVO_TIEMPO_AGOTADO,
            }

        pasan_corr = res_corregido.get("pasan", 0)
        fallan_corr = res_corregido.get("fallan", 0)
        nombres_fallidos = res_corregido.get("nombres_fallidos", [])

        if isinstance(pasan_corr, list):
            pasan_corr_count = len(pasan_corr)
            rotas = list(fallan_corr) if isinstance(fallan_corr, list) else []
        else:
            pasan_corr_count = int(pasan_corr)
            rotas = [n.split("::")[-1].strip() for n in nombres_fallidos]

        # 6. Clasificar: conserva vs rompe
        if pasan_corr_count == pasan_orig_count and len(rotas) == 0:
            return {
                "estado": ESTADO_CONSERVA,
                "pasan_original": pasan_orig_count,
                "pasan_corregido": pasan_corr_count,
                "total": pasan_orig_count,
                "rotas": [],
                "motivo": None,
            }
        else:
            return {
                "estado": ESTADO_ROMPE,
                "pasan_original": pasan_orig_count,
                "pasan_corregido": pasan_corr_count,
                "total": pasan_orig_count,
                "rotas": rotas,
                "motivo": f"rompe {len(rotas)} pruebas",
            }
