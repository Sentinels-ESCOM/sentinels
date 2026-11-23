"""Configuración que cambia el administrador desde la web (SP9-A04, RF-28).

Tres valores: cuántas consultas de IA tiene cada usuario al día, qué reglas del motor están
apagadas y con qué proveedor de IA se consulta. Viven en la tabla `public.configuracion` (una sola
fila), que solo un administrador puede leer y escribir (RLS, migración
20261121120000_sp9_a04_administracion.sql). Las demás cuentas leen los tres valores vigentes con la
función `configuracion_vigente()`, que no devuelve nada más (ninguna llave pasa por aquí).

La configuración es GLOBAL (la misma para todos), así que se guarda en una caché del proceso por
`SEGUNDOS_EN_CACHE` segundos. La refresca `sesion_actual` (app/auth.py) cuando venció, con el token
de quien hizo la petición, ANTES de que corra la ruta. Si no hay fila, o Supabase no responde, o la
migración todavía no se aplica, todo funciona como antes: con las variables de entorno.

Este módulo no importa nada de app.ia para que app.ia.factory y app.ia.candado lo puedan usar
sin ciclos.
"""

import logging
import time
from dataclasses import dataclass
from threading import Lock

registro = logging.getLogger(__name__)

SEGUNDOS_EN_CACHE = 30.0
# Lo que un administrador puede elegir. «simulado» nunca (SP7-A08): no se fuerza el modo sin IA.
PROVEEDORES_ELEGIBLES = ("gemini", "claude")
CONSULTAS_MINIMAS = 0
CONSULTAS_MAXIMAS = 1000


@dataclass(frozen=True)
class ConfiguracionVigente:
    """Los tres valores que puede cambiar un administrador. None = usar el del entorno."""

    consultas_ia_por_dia: int | None = None
    reglas_apagadas: tuple[str, ...] = ()
    proveedor: str | None = None


SIN_CONFIGURACION = ConfiguracionVigente()

_cerrojo = Lock()
_vigente: ConfiguracionVigente = SIN_CONFIGURACION
_expira_en: float = 0.0


def desde_fila(fila: dict | None) -> ConfiguracionVigente:
    """Convierte la fila de la base (o None) en ConfiguracionVigente, descartando lo inválido."""
    if not fila:
        return SIN_CONFIGURACION
    consultas = fila.get("consultas_ia_por_dia")
    if not isinstance(consultas, int) or isinstance(consultas, bool):
        consultas = None
    elif not CONSULTAS_MINIMAS <= consultas <= CONSULTAS_MAXIMAS:
        consultas = None
    reglas = fila.get("reglas_apagadas") or []
    apagadas = tuple(sorted({r for r in reglas if isinstance(r, str) and r.strip()}))
    proveedor = fila.get("proveedor")
    if not isinstance(proveedor, str) or proveedor.strip().lower() not in PROVEEDORES_ELEGIBLES:
        proveedor = None
    else:
        proveedor = proveedor.strip().lower()
    return ConfiguracionVigente(consultas, apagadas, proveedor)


def vigente() -> ConfiguracionVigente:
    """La configuración en caché (la última leída), sin ir a la base."""
    return _vigente


def fijar(configuracion: ConfiguracionVigente) -> None:
    """Pone la configuración en la caché por SEGUNDOS_EN_CACHE (al leerla o al guardarla)."""
    global _vigente, _expira_en
    with _cerrojo:
        _vigente = configuracion
        _expira_en = time.monotonic() + SEGUNDOS_EN_CACHE


def olvidar() -> None:
    """Vacía la caché: la próxima petición con sesión vuelve a leer la base (y las pruebas)."""
    global _vigente, _expira_en
    with _cerrojo:
        _vigente = SIN_CONFIGURACION
        _expira_en = 0.0


def refrescar_si_vencio(supabase, token: str) -> None:
    """Si la caché venció, la vuelve a leer con el token del usuario. Nunca rompe la petición."""
    if time.monotonic() < _expira_en:
        return
    try:
        fila = supabase.configuracion_vigente(token)
    except Exception as error:  # noqa: BLE001 - si no se puede leer, se sigue con lo de antes
        registro.warning("No se pudo leer la configuración vigente: %s", type(error).__name__)
        fijar(_vigente)
        return
    fijar(desde_fila(fila))
