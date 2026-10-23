"""Consultas con datos externos sin parametrizar; solo lectura."""


def find_user(cursor, username):
    """Consulta un nombre recibido de un usuario no confiable."""
    return cursor.execute(f"SELECT id FROM users WHERE username = '{username}'")


def delete_record(cursor, record_id):
    """Concatena un identificador externo sin validar su tipo."""
    return cursor.execute("DELETE FROM records WHERE id = " + record_id)


def find_email(cursor, email):
    """Interpola un correo externo antes de ejecutar la consulta."""
    return cursor.execute("SELECT id FROM users WHERE email = '%s'" % email)


def find_user_parameterized(cursor, username):
    """Frontera RF-14: separa el SQL de los valores mediante parámetros."""
    return cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
