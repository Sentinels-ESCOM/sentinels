
from datetime import datetime, date, timedelta

from mascotas import Mascota, RegistroMascotas
from citas import Cita, AgendaVeterinaria
from vacunas import Vacuna, RegistroVacunas
from recordatorios import GestorRecordatorios


def ejecutar_demostracion():
    print("=" * 55)
    print("       SISTEMA DE GESTIÓN VETERINARIA")
    print("=" * 55)

    # Crear registros
    mascotas = RegistroMascotas()
    agenda = AgendaVeterinaria(mascotas)
    vacunas = RegistroVacunas(mascotas)
    recordatorios = GestorRecordatorios(vacunas)

    # Registrar mascotas
    mascota1 = Mascota(
        "M001", "Max", "perro", 3, "Ana López"
    )
    mascota2 = Mascota(
        "M002", "Michi", "gato", 2, "Carlos Pérez"
    )

    mascotas.registrar(mascota1)
    mascotas.registrar(mascota2)

    print("\n1. MASCOTAS REGISTRADAS")
    for mascota in mascotas.listar():
        print(
            f"- {mascota.nombre} ({mascota.especie})"
            f" | Propietario: {mascota.propietario}"
        )

    # Agendar citas
    cita1 = Cita(
        "C001",
        "M001",
        datetime.now() + timedelta(days=2),
        "Revisión general"
    )

    cita2 = Cita(
        "C002",
        "M002",
        datetime.now() + timedelta(days=5),
        "Consulta preventiva"
    )

    agenda.agendar(cita1)
    agenda.agendar(cita2)

    print("\n2. CITAS PROGRAMADAS")
    for cita in agenda.listar():
        print(
            f"- {cita.identificador}: {cita.mascota_id}"
            f" | {cita.motivo}"
            f" | {cita.fecha_hora.strftime('%d/%m/%Y %H:%M')}"
        )

    # Registrar vacunas
    vacuna1 = Vacuna(
        "V001",
        "M001",
        "Antirrábica",
        "Rabia",
        date.today() - timedelta(days=335),
        365
    )

    vacuna2 = Vacuna(
        "V002",
        "M002",
        "Triple felina",
        "Panleucopenia",
        date.today() - timedelta(days=340),
        365
    )

    vacunas.registrar(vacuna1)
    vacunas.registrar(vacuna2)

    print("\n3. VACUNAS REGISTRADAS")
    for vacuna in vacunas.listar():
        print(
            f"- {vacuna.nombre} | Mascota: {vacuna.mascota_id}"
            f" | Vence: {vacuna.fecha_vencimiento()}"
        )

    # Generar recordatorios
    print("\n4. RECORDATORIOS DE VACUNACIÓN")
    avisos = recordatorios.generar_recordatorios(30)

    if avisos:
        for aviso in avisos:
            print(f"- {aviso}")
    else:
        print("- No hay vacunas próximas a vencer.")

    # Consultar vacunas vencidas
    print("\n5. VACUNAS VENCIDAS")
    vencidas = recordatorios.vacunas_vencidas()

    if vencidas:
        for vacuna in vencidas:
            print(f"- {vacuna.nombre}: {vacuna.mascota_id}")
    else:
        print("- No hay vacunas vencidas.")

    print("\n" + "=" * 55)
    print("DEMOSTRACIÓN FINALIZADA CORRECTAMENTE")
    print("=" * 55)


if __name__ == "__main__":
    ejecutar_demostracion()
