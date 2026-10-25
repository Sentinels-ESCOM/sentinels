"""Casos intencionales de ejecución de entradas externas; solo lectura."""

import os
import subprocess


def evaluate_input(expression):
    """Recibe una expresión enviada por un usuario no confiable."""
    return eval(expression)


def execute_input(source):
    """Recibe código enviado por un usuario no confiable."""
    exec(source)


def compile_and_execute(source):
    """Compila y ejecuta código enviado por un usuario no confiable."""
    compiled = compile(source, "<entrada_externa>", "exec")
    exec(compiled)


def run_system_command(command):
    """Recibe un comando enviado por un usuario no confiable."""
    return os.system(command)


def run_shell_command(command):
    """Pasa un comando externo al intérprete de comandos."""
    return subprocess.run(command, shell=True, check=True)


def evaluate_constant():
    """Frontera RF-13: evalúa un literal fijo sin entrada externa."""
    return eval("2 + 2")
