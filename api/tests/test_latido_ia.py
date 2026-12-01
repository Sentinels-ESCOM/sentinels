"""S042-P2 (H1): las verificaciones de la IA no congelan el event loop.

«Proponer alternativas» y «proponer corrección» corren el motor estático sobre todo el proyecto.
Dentro de una función `async` eso detenía el event loop: mientras duraba, la API no contestaba ni
`/health`. Aquí una tarea «latido» corre al mismo tiempo que el servicio y mide el hueco más largo
entre dos latidos. El tope (0,5 s) está escrito a mano: sin el arreglo el hueco es de varios segundos.

Sin llave ni red: proveedor simulado. El motor es el real (texto y ruff; nada se ejecuta).
"""

import asyncio
import time

from app.ia.contracts import CorrectionRequest
from app.ia.service_alternativas import AlternativesService
from app.ia.service_correccion import CorrectionService
from app.ia.simulated import SimulatedProvider

ARCHIVOS_DE_RELLENO = 30
INTERVALO_LATIDO = 0.02
HUECO_MAXIMO_SEGUNDOS = 0.5

CODIGO = "def MiFuncion():\n    return 1\n"
DIFF = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "+def mi_funcion():\n"
    "     return 1\n"
)
EXPLICACION = {
    "que_cambia": "Renombra la función.",
    "por_que_resuelve": "El nombre deja de estar en CamelCase.",
    "que_conserva": "Lo que devuelve la función.",
}
HALLAZGO = {
    "id": "h-1", "archivo": "calculos.py", "linea": 1, "regla": "ruff N802", "severidad": "baja",
}


def _proyecto() -> list[dict]:
    archivos = [{"ruta": "calculos.py", "contenido": CODIGO}]
    for n in range(ARCHIVOS_DE_RELLENO):
        archivos.append(
            {
                "ruta": f"paquete/modulo_{n}.py",
                "contenido": (
                    f"def sumar_{n}(a, b):\n"
                    f"    total = a + b\n"
                    f"    return total\n\n\n"
                    f"def usar_{n}():\n"
                    f"    return sumar_{n}(1, 2)\n"
                ),
            }
        )
    return archivos


def _solicitud() -> CorrectionRequest:
    return CorrectionRequest(
        finding_id="h-1", file_path="calculos.py", line=1, rule="ruff N802", severity="baja",
        function_code=CODIGO, file_content=CODIGO, function_start_line=1, function_end_line=2,
    )


async def _hueco_mas_largo_mientras(corrutina) -> tuple[float, object]:
    """Corre la corrutina con un latido al lado; devuelve el hueco más largo entre latidos."""
    huecos = [0.0]
    activo = True

    async def latido():
        anterior = time.perf_counter()
        while activo:
            await asyncio.sleep(INTERVALO_LATIDO)
            ahora = time.perf_counter()
            huecos[0] = max(huecos[0], ahora - anterior)
            anterior = ahora

    tarea = asyncio.create_task(latido())
    await asyncio.sleep(0)  # el latido arranca antes que el servicio
    try:
        resultado = await corrutina
    finally:
        activo = False
        await tarea
    return huecos[0], resultado


def test_proponer_alternativas_no_congela_el_event_loop():
    proveedor = SimulatedProvider(
        alternatives_response={"alternativas": [{"diff": DIFF, "explicacion": dict(EXPLICACION)}]}
    )
    archivos = _proyecto()
    assert len(archivos) == 31

    hueco, outcome = asyncio.run(
        _hueco_mas_largo_mientras(
            AlternativesService(proveedor).propose_alternatives(
                _solicitud(), archivos, dict(HALLAZGO)
            )
        )
    )

    assert len(outcome.respuesta["alternativas"]) == 1  # la verificación sí corrió
    assert hueco < HUECO_MAXIMO_SEGUNDOS, f"el event loop estuvo detenido {hueco:.2f} s"


def test_proponer_correccion_no_congela_el_event_loop():
    proveedor = SimulatedProvider(correction_response={"diff": DIFF})
    archivos = _proyecto()

    hueco, outcome = asyncio.run(
        _hueco_mas_largo_mientras(
            CorrectionService(proveedor).propose_correction(_solicitud(), archivos, dict(HALLAZGO))
        )
    )

    assert outcome.diff is not None  # la verificación sí corrió
    assert hueco < HUECO_MAXIMO_SEGUNDOS, f"el event loop estuvo detenido {hueco:.2f} s"
