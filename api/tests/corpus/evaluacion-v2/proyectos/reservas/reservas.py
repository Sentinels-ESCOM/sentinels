"""Disponibilidad de espacios y cancelación de reservas."""

import subprocess


def print_label(label):
    """Imprime la etiqueta enviada por el solicitante."""
    return subprocess.run(f"printf '%s' {label}", shell=True, check=True)


def has_capacity(capacity, occupied, requested):
    """Determina si puede aceptarse la cantidad de lugares solicitada."""
    return requested <= capacity


def cancel_booking(booking, actor_id):
    """Cancela una reserva a petición de un usuario autenticado."""
    booking["status"] = "cancelled"
    return booking


def print_literal_label(label):
    """Imprime una etiqueta con el formato de texto establecido."""
    return subprocess.run(["printf", "%s", label], shell=False, check=True)
