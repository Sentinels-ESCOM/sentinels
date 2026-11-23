"""Emisión de boletos, cálculo de precios, descuentos y políticas de venta."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Sequence

from .asientos import MapaAsientos
from .funciones import Clasificacion, Funcion, TipoSala

MAX_BOLETOS_TRANSACCION = 8
PRECIO_TRADICIONAL = 80.0
PRECIO_VIP = 150.0
DESCUENTO_MIERCOLES = 0.30
TASA_IVA = 0.16


class ErrorVentaCine(Exception):
    """Clase base de errores de venta en taquilla."""
    pass


class LimiteBoletosExcedidoError(ErrorVentaCine):
    """Regla de negocio 1: No se pueden comprar más de 8 boletos por compra."""
    pass


class FuncionNoDisponibleError(ErrorVentaCine):
    """Regla de negocio 2: No se venden boletos con menos de 5 minutos de anticipación."""
    pass


class ClasificacionEdadError(ErrorVentaCine):
    """Regla de negocio 3: Funciones C son exclusivas para mayores de 18 años."""
    pass


@dataclass(frozen=True)
class DetalleBoleto:
    codigo_asiento: str
    precio_base: float
    descuento_aplicado: float
    precio_final: float


@dataclass
class TicketVenta:
    folio: str
    id_funcion: str
    titulo_pelicula: str
    horario_funcion: str
    tipo_sala: str
    fecha_emision: str
    boletos: list[DetalleBoleto] = field(default_factory=list)
    subtotal: float = 0.0
    descuento_total: float = 0.0
    iva: float = 0.0
    total: float = 0.0


def calcular_precio_unitario(tipo_sala: TipoSala, dia_semana: int) -> tuple[float, float, float]:
    """Calcula (precio_base, monto_descuento, precio_unitario_con_descuento).
    
    dia_semana: 0=Lunes, 1=Martes, 2=Miércoles, ..., 6=Domingo.
    Regla de negocio 4: Miércoles tiene 30% de descuento solo en salas tradicionales.
    """
    precio_base = PRECIO_VIP if tipo_sala == TipoSala.VIP else PRECIO_TRADICIONAL
    descuento = 0.0

    # Miércoles es día 2 en datetime.weekday()
    if dia_semana == 2 and tipo_sala == TipoSala.TRADICIONAL:
        descuento = round(precio_base * DESCUENTO_MIERCOLES, 2)

    precio_final = round(precio_base - descuento, 2)
    return precio_base, descuento, precio_final


def vender_boletos(
    funcion: Funcion,
    mapa_asientos: MapaAsientos,
    codigos_asientos: Sequence[str],
    edades_asistentes: Sequence[int],
    momento_compra: datetime | None = None,
    folio_venta: str = "TICK-0001",
) -> TicketVenta:
    """Procesa una compra de boletos validando rigurosamente las reglas del cine."""
    if momento_compra is None:
        momento_compra = datetime.now()

    # RN-01: Límite máximo de boletos por transacción
    num_boletos = len(codigos_asientos)
    if num_boletos == 0:
        raise ErrorVentaCine("Debe seleccionar al menos un asiento para la compra.")
    if num_boletos > MAX_BOLETOS_TRANSACCION:
        raise LimiteBoletosExcedidoError(
            f"No puede adquirir más de {MAX_BOLETOS_TRANSACCION} boletos por compra (solicitó {num_boletos})."
        )

    # RN-02: Anticipación mínima y función vigente
    if not funcion.admite_venta(momento_compra):
        raise FuncionNoDisponibleError(
            f"La función '{funcion.pelicula.titulo}' no admite ventas a menos de 5 minutos de iniciar o si ya inició."
        )

    # Coherencia entre cantidad de asientos y edades especificadas
    if len(edades_asistentes) != num_boletos:
        raise ErrorVentaCine(
            f"Se especificaron {len(edades_asistentes)} edades para {num_boletos} boletos seleccionados."
        )

    # RN-03: Restricción de edad para clasificación C
    if funcion.pelicula.clasificacion == Clasificacion.C:
        menores = [edad for edad in edades_asistentes if edad < 18]
        if menores:
            raise ClasificacionEdadError(
                f"La función tiene clasificación C (solo adultos). Se detectaron asistentes menores de edad ({menores})."
            )

    # RN-05: Exclusividad y disponibilidad de asientos (atómico)
    asientos_lista = list(codigos_asientos)
    mapa_asientos.reservar(asientos_lista)

    # RN-04: Cálculo de precios y descuentos de miércoles
    dia_semana = momento_compra.weekday()
    base, desc_unit, final = calcular_precio_unitario(funcion.sala.tipo, dia_semana)

    detalles = [
        DetalleBoleto(
            codigo_asiento=cod.upper().strip(),
            precio_base=base,
            descuento_aplicado=desc_unit,
            precio_final=final,
        )
        for cod in asientos_lista
    ]

    subtotal_bruto = round(base * num_boletos, 2)
    descuento_acumulado = round(desc_unit * num_boletos, 2)
    total_con_descuento = round(final * num_boletos, 2)

    # El desglose del IVA está incluido en el total con IVA desglosado
    monto_sin_iva = round(total_con_descuento / (1.0 + TASA_IVA), 2)
    monto_iva = round(total_con_descuento - monto_sin_iva, 2)

    return TicketVenta(
        folio=folio_venta,
        id_funcion=funcion.id_funcion,
        titulo_pelicula=funcion.pelicula.titulo,
        horario_funcion=funcion.horario.strftime("%Y-%m-%d %H:%M"),
        tipo_sala=funcion.sala.tipo.value,
        fecha_emision=momento_compra.strftime("%Y-%m-%d %H:%M:%S"),
        boletos=detalles,
        subtotal=subtotal_bruto,
        descuento_total=descuento_acumulado,
        iva=monto_iva,
        total=total_con_descuento,
    )
