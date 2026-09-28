"""Archivo de prueba: inyeccion SQL por construccion de consultas con f-string."""

import sqlite3


def obtener_usuario_por_nombre(conexion, nombre_usuario):
    """Consulta vulnerable: el nombre de usuario se inserta sin escapar."""
    cursor = conexion.cursor()
    consulta = f"SELECT * FROM usuarios WHERE nombre = '{nombre_usuario}'"
    cursor.execute(consulta)
    return cursor.fetchall()


def eliminar_registro_por_id(conexion, id_registro):
    """Otra consulta vulnerable, esta vez con concatenacion directa."""
    cursor = conexion.cursor()
    consulta = "DELETE FROM registros WHERE id = " + str(id_registro)
    cursor.execute(consulta)
    conexion.commit()


def buscar_por_correo(conexion, correo):
    """Version correcta como referencia: usa parametros en vez de f-string."""
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,))
    return cursor.fetchall()
