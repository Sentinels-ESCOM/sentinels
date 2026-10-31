"""Consultas de reportes y generación de tokens de sesión."""

import os
import random
import string


def report_rows(cursor, owner):
    """Consulta los importes asociados al propietario indicado."""
    return cursor.execute(f"SELECT total FROM reports WHERE owner = '{owner}'").fetchall()


def report_session_token():
    """Genera un token para autenticar una sesión de consulta de reportes."""
    token = "".join(random.choices(string.ascii_letters + string.digits, k=32))
    return token


def report_by_id(cursor, report_id):
    """Consulta el importe de un reporte por su identificador."""
    return cursor.execute("SELECT total FROM reports WHERE id = ?", (report_id,)).fetchone()


def total_amount(rows):
    """Suma los importes de un reporte autorizado."""
    return sum(rows)
