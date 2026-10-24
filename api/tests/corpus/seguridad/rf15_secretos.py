"""Credenciales inventadas con formato plausible; solo lectura."""

import os

# Valores sintéticos creados para A04; nunca emitidos por un proveedor ni usados en servicios.
DB_PASSWORD = "S5!Corpus_2026_Db#73"
API_TOKEN = "ghp_0123456789abcdefghijklmnopqrstuvwxyz"
API_KEY = "AKIA00000000CORPUS00"


# Frontera RF-15: el valor viene del entorno, no de un secreto literal.
password = os.environ["DB_PASSWORD"]
