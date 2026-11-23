
from datetime import date


class GestorRecordatorios:
    def __init__(self, registro_vacunas):
        self.registro_vacunas = registro_vacunas

    def vacunas_proximas_a_vencer(self, dias=30):
        if dias < 0:
            raise ValueError("Los días no pueden ser negativos.")

        proximas = []

        for vacuna in self.registro_vacunas.listar():
            vencimiento = vacuna.fecha_vencimiento()
            dias_restantes = (vencimiento - date.today()).days

            if 0 <= dias_restantes <= dias:
                proximas.append({
                    "mascota_id": vacuna.mascota_id,
                    "vacuna": vacuna.nombre,
                    "enfermedad": vacuna.enfermedad,
                    "fecha_vencimiento": vencimiento,
                    "dias_restantes": dias_restantes
                })

        return proximas

    def generar_recordatorios(self, dias=30):
        proximas = self.vacunas_proximas_a_vencer(dias)

        recordatorios = []

        for vacuna in proximas:
            recordatorios.append(
                f"La vacuna {vacuna['vacuna']} de la mascota "
                f"{vacuna['mascota_id']} vence en "
                f"{vacuna['dias_restantes']} días."
            )

        return recordatorios

    def vacunas_vencidas(self):
        vencidas = []

        for vacuna in self.registro_vacunas.listar():
            if vacuna.fecha_vencimiento() < date.today():
                vencidas.append(vacuna)

        return vencidas
