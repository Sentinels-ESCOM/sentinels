"""Lectura de archivos subidos y registro de sus datos."""

import json
import pickle


def load_upload(external_file):
    """Lee los datos del archivo binario subido por el usuario."""
    return pickle.load(external_file)


def apply_formula(expression):
    """Calcula la fórmula recibida en una columna del archivo subido."""
    return eval(expression)


def store_row(cursor, label):
    """Guarda una etiqueta del archivo en la tabla de importaciones."""
    return cursor.execute(f"INSERT INTO imports(label) VALUES ('{label}')")


def read_json(payload):
    """Lee el contenido recibido en formato JSON."""
    return json.loads(payload)
