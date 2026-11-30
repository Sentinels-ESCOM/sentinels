"""Control de asientos, distribución de sala y disponibilidad."""

from enum import Enum


class EstadoAsiento(str, Enum):
    LIBRE = "L"
    OCUPADO = "X"
    MANTENIMIENTO = "M"


class AsientoNoDisponibleError(Exception):
    """Se produce cuando un asiento seleccionado no está libre para su venta."""
    pass


class MapaAsientos:
    """Administra la disponibilidad de los asientos de una función en memoria."""

    def __init__(self, filas: int, columnas: int) -> None:
        self.filas = filas
        self.columnas = columnas
        # Matriz: fila (letra A, B, ...) y columna (1, 2, ...)
        self._asientos: dict[str, EstadoAsiento] = {}
        for f in range(filas):
            letra = chr(ord("A") + f)
            for c in range(1, columnas + 1):
                codigo = f"{letra}{c}"
                self._asientos[codigo] = EstadoAsiento.LIBRE

    def poner_en_mantenimiento(self, codigo: str) -> None:
        """Marca un asiento como fuera de servicio por mantenimiento."""
        codigo = codigo.upper().strip()
        if codigo in self._asientos:
            self._asientos[codigo] = EstadoAsiento.MANTENIMIENTO

    def esta_disponible(self, codigo: str) -> bool:
        """Verifica si un código de asiento existe y se encuentra libre."""
        codigo = codigo.upper().strip()
        return self._asientos.get(codigo) == EstadoAsiento.LIBRE

    def asientos_disponibles(self) -> list[str]:
        """Devuelve la lista de asientos con estado libre."""
        return [c for c, e in self._asientos.items() if e == EstadoAsiento.LIBRE]

    def conteo_disponibles(self) -> int:
        """Retorna la cantidad de asientos disponibles."""
        return len(self.asientos_disponibles())

    def reservar(self, codigos: list[str]) -> None:
        """Reserva atómicamente una lista de asientos.
        
        Regla de negocio: si algún asiento está ocupado o en mantenimiento,
        se rechaza la operación completa sin apartar ninguno.
        """
        normalizados = [c.upper().strip() for c in codigos]
        # Validación previa de todos los asientos solicitados
        for cod in normalizados:
            if cod not in self._asientos:
                raise AsientoNoDisponibleError(f"El asiento {cod} no existe en la sala.")
            if self._asientos[cod] == EstadoAsiento.OCUPADO:
                raise AsientoNoDisponibleError(f"El asiento {cod} ya se encuentra ocupado.")
            if self._asientos[cod] == EstadoAsiento.MANTENIMIENTO:
                raise AsientoNoDisponibleError(f"El asiento {cod} está fuera de servicio por mantenimiento.")

        # Asignación atómica
        for cod in normalizados:
            self._asientos[cod] = EstadoAsiento.OCUPADO

    def liberar(self, codigos: list[str]) -> None:
        """Libera asientos cancelados."""
        for cod in codigos:
            cod_norm = cod.upper().strip()
            if self._asientos.get(cod_norm) == EstadoAsiento.OCUPADO:
                self._asientos[cod_norm] = EstadoAsiento.LIBRE
