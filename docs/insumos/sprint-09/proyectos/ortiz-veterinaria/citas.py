
from datetime import datetime


class Cita:
    def __init__(self, identificador, mascota_id, fecha_hora, motivo):
        if not identificador or not identificador.strip():
            raise ValueError("El identificador de la cita es obligatorio.")

        if not mascota_id or not mascota_id.strip():
            raise ValueError("Se necesita identificar a la mascota.")

        if not isinstance(fecha_hora, datetime):
            raise ValueError("La fecha debe ser un objeto datetime.")

        if fecha_hora <= datetime.now():
            raise ValueError("No se pueden agendar citas en fechas pasadas.")

        if not motivo or not motivo.strip():
            raise ValueError("El motivo de la cita es obligatorio.")

        self.identificador = identificador
        self.mascota_id = mascota_id
        self.fecha_hora = fecha_hora
        self.motivo = motivo
        self.estado = "programada"


class AgendaVeterinaria:
    def __init__(self, registro_mascotas):
        self.citas = {}
        self.registro_mascotas = registro_mascotas

    def agendar(self, cita):
        if cita.mascota_id not in self.registro_mascotas.mascotas:
            raise ValueError("La mascota no está registrada.")

        if cita.identificador in self.citas:
            raise ValueError("El identificador de la cita ya existe.")

        for existente in self.citas.values():
            if (
                existente.fecha_hora == cita.fecha_hora
                and existente.estado == "programada"
            ):
                raise ValueError("Ya existe una cita en ese horario.")

        self.citas[cita.identificador] = cita
        return True

    def consultar(self, identificador):
        return self.citas.get(identificador)

    def cancelar(self, identificador):
        cita = self.consultar(identificador)

        if cita is None:
            raise ValueError("La cita no existe.")

        if cita.estado == "cancelada":
            raise ValueError("La cita ya fue cancelada.")

        cita.estado = "cancelada"
        return True

    def listar(self):
        return list(self.citas.values())
