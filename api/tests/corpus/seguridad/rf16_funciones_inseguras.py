"""Deserialización y funciones inseguras sembradas; solo lectura."""

import hashlib
import pickle
import random
import yaml


def load_external_pickle(external_file):
    """Deserializa un archivo binario proporcionado por un usuario."""
    return pickle.load(external_file)


def load_external_yaml(external_text):
    """Deserializa texto YAML externo sin seleccionar un Loader seguro."""
    return yaml.load(external_text)


def hash_password(password):
    """Usa MD5 como almacenamiento de una contraseña recibida."""
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def generate_session_token():
    """Genera un token de sesión con aleatoriedad no criptográfica."""
    return "".join(random.choices("abcdef0123456789", k=32))


def load_external_yaml_safely(external_text):
    """Frontera RF-16: usa el cargador seguro para el documento recibido."""
    return yaml.safe_load(external_text)
