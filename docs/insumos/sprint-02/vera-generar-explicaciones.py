"""
Script para generar las 5 explicaciones del corpus con Gemini (RF-21, SP2-A09).

Como lo usas:
1. pip install google-generativeai
2. En tu terminal (NUNCA en el codigo): export GOOGLE_API_KEY="tu_key_de_aistudio"
   (en Windows: set GOOGLE_API_KEY=tu_key_de_aistudio)
3. Corre: python docs/insumos/sprint-02/vera-generar-explicaciones.py
4. Revisa que se haya creado la carpeta vera-explicaciones-v0/ con un .json por hallazgo.
"""

import json
import os
from pathlib import Path

import google.generativeai as genai

AQUI = Path(__file__).resolve().parent  # el script vive junto a sus insumos (movido desde la raíz, S006)
PROMPT_BASE = (AQUI / "vera-prompt-explicacion-v0.md").read_text(encoding="utf-8")

# Los 5 hallazgos reales de tu corpus (SP1-A06), uno por archivo con defecto.
HALLAZGOS = [
    {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "RF-07",
        "severidad": "baja",
        "fragmento": 'maxRetries = 5  # constante escrita como camelCase en vez de MAX_RETRIES',
    },
    {
        "archivo": "02_sin_docstrings.py",
        "linea": 4,
        "regla": "RF-08",
        "severidad": "media",
        "fragmento": "class Circulo:\n\n    def __init__(self, radio):\n        self.radio = radio",
    },
    {
        "archivo": "03_eval_inseguro.py",
        "linea": 20,
        "regla": "RF-13",
        "severidad": "critica",
        "fragmento": (
            "def evaluar_expresion_usuario():\n"
            "    expresion_usuario = input(\"Escribe una operacion matematica: \")\n"
            "    resultado = eval(expresion_usuario)\n"
            "    return resultado"
        ),
    },
    {
        "archivo": "04_sql_fstring.py",
        "linea": 9,
        "regla": "RF-14",
        "severidad": "alta",
        "fragmento": (
            "def obtener_usuario_por_nombre(conexion, nombre_usuario):\n"
            "    cursor = conexion.cursor()\n"
            "    consulta = f\"SELECT * FROM usuarios WHERE nombre = '{nombre_usuario}'\""
        ),
    },
    {
        "archivo": "05_contrasena_hardcodeada.py",
        "linea": 5,
        "regla": "RF-15",
        "severidad": "alta",
        "fragmento": 'DB_PASSWORD = "S3ntinels_2026!"',
    },
]


def construir_prompt(hallazgo, contexto=""):
    instrucciones = PROMPT_BASE.split("```")[1]  # extrae el bloque de instrucciones
    return (
        instrucciones
        .replace("{archivo}", hallazgo["archivo"])
        .replace("{linea}", str(hallazgo["linea"]))
        .replace("{regla}", hallazgo["regla"])
        .replace("{severidad}", hallazgo["severidad"])
        .replace("{fragmento}", hallazgo["fragmento"])
        .replace("{contexto}", contexto or "(sin contexto)")
    )


def main():
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise SystemExit(
            "Falta la variable de entorno GOOGLE_API_KEY. "
            "Exportala antes de correr este script; no la escribas aqui."
        )
    genai.configure(api_key=api_key)
    modelo = genai.GenerativeModel("gemini-3.8-flash") # ajusta si usas otro modelo

    salida = AQUI / "vera-explicaciones-v0"
    salida.mkdir(exist_ok=True)

    for hallazgo in HALLAZGOS:
        prompt = construir_prompt(hallazgo)
        respuesta = modelo.generate_content(prompt)
        texto = respuesta.text.strip()

        try:
            data = json.loads(texto)
        except json.JSONDecodeError:
            print(f"[AVISO] respuesta no es JSON valido para {hallazgo['archivo']}")
            data = {"respuesta_cruda": texto}

        nombre_salida = salida / f"{hallazgo['archivo'].replace('.py', '')}.json"
        nombre_salida.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Guardado: {nombre_salida}")


if __name__ == "__main__":
    main()
