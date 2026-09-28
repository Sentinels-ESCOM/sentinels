"""Archivo de prueba: uso de eval en dos contextos de severidad distinta."""


def evaluar_configuracion_fija():
    """eval sobre un valor fijo, escrito por el propio desarrollador.

    Severidad esperada: baja (no hay dato externo involucrado).
    """
    expresion = "2 + 2 * 10"
    resultado = eval(expresion)
    return resultado


def evaluar_expresion_usuario():
    """eval sobre datos que vienen directamente del usuario.

    Severidad esperada: critica (ejecucion de codigo arbitrario).
    """
    expresion_usuario = input("Escribe una operacion matematica: ")
    resultado = eval(expresion_usuario)
    return resultado


def procesar_comando_remoto(comando_recibido):
    """Otro caso critico: eval sobre un parametro que llega de fuera
    (por ejemplo, del cuerpo de una peticion HTTP).
    """
    return eval(comando_recibido)
