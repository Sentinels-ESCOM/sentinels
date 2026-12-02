"""Usuarios del sistema de la farmacia."""

import hashlib


def guardar_usuario(usuarios, nombre, password):
    """Guarda el usuario con su contraseña cifrada."""
    usuarios[nombre] = hashlib.md5(password.encode()).hexdigest()
    return usuarios[nombre]
