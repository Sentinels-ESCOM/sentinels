"""Piezas simuladas para probar el análisis sin motor real ni Supabase (SP4-A19.4)."""

import copy


def _hallazgo(ruta, linea, regla, rf, severidad, mensaje, nombre, version):
    return {
        "id": "sin-asignar",
        "archivo": ruta,
        "linea": linea,
        "regla": regla,
        "rf": rf,
        "severidad": severidad,
        "mensaje": mensaje,
        "instrumento": {"nombre": nombre, "version": version},
        "estado": "detectado por regla",
        "version_motor": "0.1.0",
    }


class MotorSimulado:
    """Devuelve siempre dos hallazgos fijos sobre el primer archivo que recibe."""

    version = "0.1.0"

    def __init__(self):
        self.recibidos = []

    def analizar(self, archivos):
        self.recibidos = [dict(a) for a in archivos]
        if not archivos:
            return []
        ruta = archivos[0]["ruta"]
        return [
            _hallazgo(
                ruta, 3, "complejidad-ciclomatica", "RF-10", "media",
                "La función tiene complejidad ciclomática de 12", "regla propia", "0.1.0",
            ),
            _hallazgo(
                ruta, 1, "ruff N802", "RF-07", "baja",
                "La función CalcularTotal no está en snake_case", "ruff", "0.16.9",
            ),
        ]

    def reglas_evaluadas(self):
        return ["ruff N802", "ruff D100", "complejidad-ciclomatica"]


class MotorMalo(MotorSimulado):
    """Produce un hallazgo al que le falta la línea: la API debe rechazarlo."""

    def analizar(self, archivos):
        hallazgos = super().analizar(archivos)
        del hallazgos[0]["linea"]
        return hallazgos


class RepoAnalisisFalso:
    """Simula las tablas analisis y hallazgos, con la RLS por dueño de la migración."""

    def __init__(self, falso):
        self.falso = falso
        self.analisis = []

    def archivos_analizables(self, token, proyecto_id):
        if self.falso.obtener_proyecto(token, proyecto_id) is None:
            return []
        filas = sorted(self.falso.archivos.get(proyecto_id, []), key=lambda f: f["ruta"])
        return [
            {"ruta": f["ruta"], "contenido": f["contenido"]} for f in filas if f["analizable"]
        ]

    def guardar_analisis(self, token, owner_id, proyecto_id, resultado):
        numero = len(self.analisis)
        fila = {
            "id": f"a{numero + 1}",
            "proyecto_id": proyecto_id,
            "owner_id": owner_id,
            "created_at": f"2026-10-17T12:00:{numero:02d}+00:00",
            "version_motor": resultado["version_motor"],
            "total": resultado["total"],
            "por_severidad": copy.deepcopy(resultado["por_severidad"]),
            "por_regla": copy.deepcopy(resultado["por_regla"]),
            "reglas_evaluadas": list(resultado["reglas_evaluadas"]),
        }
        self.analisis.append(dict(fila, hallazgos=copy.deepcopy(resultado["hallazgos"])))
        return fila

    def ultimo_analisis(self, token, proyecto_id):
        dueno = self.falso.usuarios[token]["id"]
        mios = [
            a for a in self.analisis if a["proyecto_id"] == proyecto_id and a["owner_id"] == dueno
        ]
        return copy.deepcopy(mios[-1]) if mios else None
