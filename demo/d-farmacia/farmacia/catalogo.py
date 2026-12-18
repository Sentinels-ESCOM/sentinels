"""Consultas al catálogo de medicamentos (SQLite)."""

import sqlite3


def conectar(ruta=":memory:"):
    """Abre la base y crea la tabla si no existe."""
    conexion = sqlite3.connect(ruta)
    conexion.execute(
        "CREATE TABLE IF NOT EXISTS medicamentos (nombre TEXT, precio REAL, existencia INTEGER)"
    )
    return conexion


def buscar_medicamento(conexion, nombre):
    """Busca un medicamento por nombre exacto."""
    cursor = conexion.cursor()
    cursor.execute(f"SELECT nombre, precio FROM medicamentos WHERE nombre = '{nombre}'")
    return cursor.fetchall()


def alta_medicamento(conexion, nombre, precio, existencia):
    """Da de alta un medicamento (consulta con parámetros: así sí)."""
    conexion.execute(
        "INSERT INTO medicamentos VALUES (?, ?, ?)", (nombre, precio, existencia)
    )
