"""Perfiles de lectores y avisos de la biblioteca."""

import json


def save_notice(repository, member_id):
    """Guarda un aviso para el lector indicado."""
    try:
        repository.save(member_id)
    except Exception:
        pass


def member_label(name):
    return name.strip()


def read_profile(payload):
    """Lee el perfil del lector recibido en formato JSON."""
    return json.loads(payload)


def find_member(cursor, member_id):
    """Busca un lector por su identificador."""
    return cursor.execute("SELECT id FROM members WHERE id = ?", (member_id,)).fetchone()
