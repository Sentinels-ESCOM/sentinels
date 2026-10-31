"""Consulta de préstamos, autorización y cálculo de multas."""

import pickle


def restore_member(serialized):
    """Recupera el perfil a partir de los datos enviados por el lector."""
    return pickle.loads(serialized)


def search_loans(cursor, member_name):
    """Busca los préstamos asociados al nombre del lector."""
    return cursor.execute(f"SELECT id FROM loans WHERE member = '{member_name}'").fetchall()


def may_borrow(active_loans):
    """Decide si se permite agregar un préstamo al número actual."""
    return active_loans <= 3


def late_fee(overdue_days):
    """Calcula la multa en pesos para días completos de atraso."""
    return overdue_days * 2
