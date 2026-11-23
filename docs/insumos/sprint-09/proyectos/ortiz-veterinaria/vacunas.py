
from datetime import date


class Vacuna:
    def __init__(
        self,
        identificador,
        mascota_id,
        nombre,
        enfermedad,
        fecha_aplicacion,
        vigencia_dias
    ):
        if not identificador or not identificador.strip():
            raise ValueError("El identificador de la vacuna es obligatorio.")

        if not mascota_id or not mascota_id.strip():
            raise ValueError("Se necesita identificar a la mascota.")

        if not nombre or not nombre.strip():
            raise ValueError("El nombre de la vacuna es obligatorio.")

        if not enfermedad or not enfermedad.strip():
            raise ValueError("La enfermedad es obligatoria.")

        if not isinstance(fecha_aplicacion, date):
            raise ValueError("La fecha de aplicación no es válida.")

        if fecha_aplicacion > date.today():
            raise ValueError("La fecha de aplicación no puede ser futura.")

        if vigencia_dias <= 0:
            raise ValueError("La vigencia debe ser mayor a cero.")

        self.identificador = identificador
        self.mascota_id = mascota_id
        self.nombre = nombre
        self.enfermedad = enfermedad
        self.fecha_aplicacion = fecha_aplicacion
        self.vigencia_dias = vigencia_dias

    def fecha_vencimiento(self):
        from datetime import timedelta
        return self.fecha_aplicacion + timedelta(days=self.vigencia_dias)


class RegistroVacunas:
    def __init__(self, registro_mascotas):
        self.vacunas = {}
        self.registro_mascotas = registro_mascotas

    def registrar(self, vacuna):
        if vacuna.mascota_id not in self.registro_mascotas.mascotas:
            raise ValueError("La mascota no está registrada.")

        if vacuna.identificador in self.vacunas:
            raise ValueError("El identificador de vacuna ya existe.")

        for existente in self.vacunas.values():
            if (
                existente.mascota_id == vacuna.mascota_id
                and existente.enfermedad.lower() == vacuna.enfermedad.lower()
            ):
                raise ValueError(
                    "La mascota ya tiene registrada una vacuna para esta enfermedad."
                )

        self.vacunas[vacuna.identificador] = vacuna
        return True

    def historial(self, mascota_id):
        return [
            vacuna
            for vacuna in self.vacunas.values()
            if vacuna.mascota_id == mascota_id
        ]

    def listar(self):
        return list(self.vacunas.values())
