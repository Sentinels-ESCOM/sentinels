"""Operaciones principales del sistema de renta de bicicletas."""

from datetime import datetime
from math import ceil

from .modelos import Bicicleta, Estacion, EstadoBicicleta, EstadoRenta, Renta
from .tarifas import Tarifa, calcular_cargo


class SistemaBicicletas:
    """Administra estaciones, bicicletas y rentas en memoria."""

    def __init__(self, tarifa: Tarifa | None = None) -> None:
        self.estaciones: dict[str, Estacion] = {}
        self.bicicletas: dict[str, Bicicleta] = {}
        self.rentas: dict[int, Renta] = {}
        self.tarifa = tarifa or Tarifa()
        self._siguiente_renta = 1

    def registrar_estacion(self, codigo: str, nombre: str, capacidad: int) -> Estacion:
        codigo_limpio = codigo.strip().upper()
        nombre_limpio = nombre.strip()

        if not codigo_limpio or not nombre_limpio:
            raise ValueError("El código y el nombre de la estación son obligatorios.")
        if codigo_limpio in self.estaciones:
            raise ValueError("Ya existe una estación con ese código.")
        if capacidad <= 0:
            raise ValueError("La capacidad de la estación debe ser mayor que cero.")

        estacion = Estacion(codigo_limpio, nombre_limpio, capacidad)
        self.estaciones[codigo_limpio] = estacion
        return estacion

    def registrar_bicicleta(self, codigo: str, codigo_estacion: str) -> Bicicleta:
        codigo_limpio = codigo.strip().upper()
        estacion = self._obtener_estacion(codigo_estacion)

        if not codigo_limpio:
            raise ValueError("El código de la bicicleta es obligatorio.")
        if codigo_limpio in self.bicicletas:
            raise ValueError("Ya existe una bicicleta con ese código.")

        estacion.recibir_bicicleta(codigo_limpio)
        bicicleta = Bicicleta(
            codigo=codigo_limpio,
            estado=EstadoBicicleta.DISPONIBLE,
            estacion_actual=estacion.codigo,
        )
        self.bicicletas[codigo_limpio] = bicicleta
        return bicicleta

    def iniciar_renta(
        self,
        usuario: str,
        codigo_estacion: str,
        inicio: datetime | None = None,
    ) -> Renta:
        usuario_limpio = usuario.strip()
        estacion = self._obtener_estacion(codigo_estacion)

        if not usuario_limpio:
            raise ValueError("El nombre del usuario es obligatorio.")
        if self._buscar_renta_activa(usuario_limpio) is not None:
            raise ValueError("El usuario ya tiene una renta activa.")
        if not estacion.bicicletas:
            raise ValueError("No hay bicicletas disponibles en la estación.")

        codigo_bicicleta = estacion.bicicletas[0]
        bicicleta = self.bicicletas[codigo_bicicleta]
        estacion.retirar_bicicleta(codigo_bicicleta)
        bicicleta.estado = EstadoBicicleta.EN_RENTA
        bicicleta.estacion_actual = None

        renta = Renta(
            numero=self._siguiente_renta,
            usuario=usuario_limpio,
            bicicleta=codigo_bicicleta,
            estacion_origen=estacion.codigo,
            inicio=inicio or datetime.now(),
        )
        self.rentas[renta.numero] = renta
        self._siguiente_renta += 1
        return renta

    def finalizar_renta(
        self,
        numero_renta: int,
        codigo_estacion: str,
        fin: datetime | None = None,
    ) -> Renta:
        renta = self._obtener_renta(numero_renta)
        estacion = self._obtener_estacion(codigo_estacion)
        momento_fin = fin or datetime.now()

        if renta.estado != EstadoRenta.ACTIVA:
            raise ValueError("La renta ya fue finalizada.")
        if momento_fin <= renta.inicio:
            raise ValueError("La hora de devolución debe ser posterior al inicio.")
        if estacion.lugares_disponibles <= 0:
            raise ValueError("La estación de destino está llena.")

        duracion_segundos = (momento_fin - renta.inicio).total_seconds()
        minutos = ceil(duracion_segundos / 60)
        cargo = calcular_cargo(minutos, self.tarifa)

        bicicleta = self.bicicletas[renta.bicicleta]
        estacion.recibir_bicicleta(bicicleta.codigo)
        bicicleta.estado = EstadoBicicleta.DISPONIBLE
        bicicleta.estacion_actual = estacion.codigo

        renta.estado = EstadoRenta.FINALIZADA
        renta.estacion_destino = estacion.codigo
        renta.fin = momento_fin
        renta.minutos = minutos
        renta.cargo = cargo
        return renta

    def consultar_estaciones(self) -> list[dict[str, int | str]]:
        """Devuelve la disponibilidad actual de todas las estaciones."""

        resultado: list[dict[str, int | str]] = []
        for codigo in sorted(self.estaciones):
            estacion = self.estaciones[codigo]
            resultado.append(
                {
                    "codigo": estacion.codigo,
                    "nombre": estacion.nombre,
                    "bicicletas": len(estacion.bicicletas),
                    "lugares": estacion.lugares_disponibles,
                }
            )
        return resultado

    def consultar_rentas_activas(self) -> list[Renta]:
        """Devuelve las rentas que todavía no han sido finalizadas."""

        return sorted(
            (
                renta
                for renta in self.rentas.values()
                if renta.estado == EstadoRenta.ACTIVA
            ),
            key=lambda renta: renta.numero,
        )

    def _obtener_estacion(self, codigo: str) -> Estacion:
        codigo_limpio = codigo.strip().upper()
        try:
            return self.estaciones[codigo_limpio]
        except KeyError as error:
            raise ValueError("La estación indicada no existe.") from error

    def _obtener_renta(self, numero_renta: int) -> Renta:
        try:
            return self.rentas[numero_renta]
        except KeyError as error:
            raise ValueError("La renta indicada no existe.") from error

    def _buscar_renta_activa(self, usuario: str) -> Renta | None:
        for renta in self.rentas.values():
            if renta.usuario == usuario and renta.estado == EstadoRenta.ACTIVA:
                return renta
        return None

