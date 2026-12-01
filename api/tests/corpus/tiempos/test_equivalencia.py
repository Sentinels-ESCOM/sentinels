"""Pruebas de equivalencia entre versiones lentas y optimizadas.

Verifica que, para cada uno de los cinco patrones, la función original
y su versión optimizada producen exactamente el mismo resultado ante
las mismas entradas fijas.

Ejecución:
    pytest api/tests/corpus/tiempos/test_equivalencia.py -v
"""

import sys
from pathlib import Path

# Permite importar los módulos del corpus sin instalar el paquete
sys.path.insert(0, str(Path(__file__).parent))

from f01_concatenacion_bucle import (
    construir_csv_lento,
    construir_csv_rapido,
    entrada as entrada_f01,
)
from f02_range_len import (
    etiquetar_posiciones_lento,
    etiquetar_posiciones_rapido,
    entrada as entrada_f02,
)
from f03_in_lista_bucle import (
    filtrar_permitidos_lento,
    filtrar_permitidos_rapido,
    entrada as entrada_f03,
)
from f04_append_bucle import (
    cuadrados_positivos_lento,
    cuadrados_positivos_rapido,
    entrada as entrada_f04,
)
from f05_bucles_anidados import (
    valores_comunes_lento,
    valores_comunes_rapido,
    entrada as entrada_f05,
)


# ---------------------------------------------------------------------------
# Patrón 1: concatenación en bucle
# ---------------------------------------------------------------------------

class TestConcatenacionBucle:
    """Equivalencia entre construir_csv_lento y construir_csv_rapido."""

    def test_resultado_identico_entrada_completa(self):
        """Ambas funciones producen la misma cadena CSV para la entrada fija."""
        palabras = entrada_f01()
        assert construir_csv_lento(palabras) == construir_csv_rapido(palabras)

    def test_lista_vacia(self):
        """Ambas funciones devuelven cadena vacía para lista vacía."""
        assert construir_csv_lento([]) == construir_csv_rapido([]) == ""

    def test_un_elemento(self):
        """Ambas funciones devuelven el único elemento sin coma."""
        assert construir_csv_lento(["hola"]) == construir_csv_rapido(["hola"]) == "hola"

    def test_separador_es_coma(self):
        """La cadena resultante usa coma como separador, sin espacios."""
        palabras = ["alfa", "beta", "gamma"]
        esperado = "alfa,beta,gamma"
        assert construir_csv_lento(palabras) == esperado
        assert construir_csv_rapido(palabras) == esperado


# ---------------------------------------------------------------------------
# Patrón 2: range(len(x))
# ---------------------------------------------------------------------------

class TestRangeLen:
    """Equivalencia entre etiquetar_posiciones_lento y _rapido."""

    def test_resultado_identico_entrada_completa(self):
        """Ambas producen la misma lista de etiquetas para la entrada fija."""
        valores = entrada_f02()
        assert etiquetar_posiciones_lento(valores) == etiquetar_posiciones_rapido(valores)

    def test_lista_vacia(self):
        """Ambas devuelven lista vacía para entrada vacía."""
        assert etiquetar_posiciones_lento([]) == etiquetar_posiciones_rapido([]) == []

    def test_indice_base_1(self):
        """El primer elemento tiene etiqueta '1: ...' (base 1, no base 0)."""
        valores = [10, 20, 30]
        lento = etiquetar_posiciones_lento(valores)
        rapido = etiquetar_posiciones_rapido(valores)
        assert lento[0] == "1: 10"
        assert rapido[0] == "1: 10"

    def test_longitud_conservada(self):
        """La lista resultante tiene el mismo tamaño que la entrada."""
        valores = entrada_f02()
        assert len(etiquetar_posiciones_lento(valores)) == len(valores)
        assert len(etiquetar_posiciones_rapido(valores)) == len(valores)

    def test_formato_etiqueta(self):
        """Cada etiqueta sigue el formato 'posición: valor'."""
        lento = etiquetar_posiciones_lento([5, 10])
        rapido = etiquetar_posiciones_rapido([5, 10])
        assert lento == ["1: 5", "2: 10"]
        assert rapido == ["1: 5", "2: 10"]


# ---------------------------------------------------------------------------
# Patrón 3: búsqueda 'in' sobre lista en bucle
# ---------------------------------------------------------------------------

class TestInListaBucle:
    """Equivalencia entre filtrar_permitidos_lento y _rapido."""

    def test_resultado_identico_entrada_completa(self):
        """Ambas producen la misma lista filtrada para la entrada fija."""
        candidatos, permitidos = entrada_f03()
        assert (
            filtrar_permitidos_lento(candidatos, permitidos)
            == filtrar_permitidos_rapido(candidatos, permitidos)
        )

    def test_sin_candidatos(self):
        """Ambas devuelven lista vacía cuando no hay candidatos."""
        assert filtrar_permitidos_lento([], [1, 2]) == []
        assert filtrar_permitidos_rapido([], [1, 2]) == []

    def test_sin_permitidos(self):
        """Ambas devuelven lista vacía cuando la lista de permitidos está vacía."""
        assert filtrar_permitidos_lento([1, 2, 3], []) == []
        assert filtrar_permitidos_rapido([1, 2, 3], []) == []

    def test_orden_conservado(self):
        """El orden de los candidatos aceptados se conserva."""
        candidatos = [3, 1, 4, 1, 5, 9]
        permitidos = [1, 5, 9]
        esperado = [1, 1, 5, 9]
        assert filtrar_permitidos_lento(candidatos, permitidos) == esperado
        assert filtrar_permitidos_rapido(candidatos, permitidos) == esperado

    def test_ninguno_permitido(self):
        """Ningún candidato pasa el filtro cuando no hay coincidencias."""
        candidatos = [10, 20, 30]
        permitidos = [1, 2, 3]
        assert filtrar_permitidos_lento(candidatos, permitidos) == []
        assert filtrar_permitidos_rapido(candidatos, permitidos) == []


# ---------------------------------------------------------------------------
# Patrón 4: append en bucle
# ---------------------------------------------------------------------------

class TestAppendBucle:
    """Equivalencia entre cuadrados_positivos_lento y _rapido."""

    def test_resultado_identico_entrada_completa(self):
        """Ambas producen la misma lista de cuadrados para la entrada fija."""
        enteros = entrada_f04()
        assert cuadrados_positivos_lento(enteros) == cuadrados_positivos_rapido(enteros)

    def test_lista_vacia(self):
        """Ambas devuelven lista vacía para entrada vacía."""
        assert cuadrados_positivos_lento([]) == cuadrados_positivos_rapido([]) == []

    def test_excluye_negativos(self):
        """Los enteros negativos no aparecen en el resultado."""
        enteros = [-3, -1, 0, 2, 4]
        esperado = [0, 4, 16]
        assert cuadrados_positivos_lento(enteros) == esperado
        assert cuadrados_positivos_rapido(enteros) == esperado

    def test_solo_negativos(self):
        """Lista vacía cuando todos los enteros son negativos."""
        enteros = [-5, -2, -10]
        assert cuadrados_positivos_lento(enteros) == []
        assert cuadrados_positivos_rapido(enteros) == []

    def test_cero_incluido(self):
        """El cero (>= 0) se incluye y su cuadrado es 0."""
        assert cuadrados_positivos_lento([0]) == [0]
        assert cuadrados_positivos_rapido([0]) == [0]


# ---------------------------------------------------------------------------
# Patrón 5: bucles anidados
# ---------------------------------------------------------------------------

class TestBuclesAnidados:
    """Equivalencia entre valores_comunes_lento y _rapido."""

    def test_resultado_identico_entrada_completa(self):
        """Ambas producen la misma lista ordenada para la entrada fija."""
        lista_a, lista_b = entrada_f05()
        assert valores_comunes_lento(lista_a, lista_b) == valores_comunes_rapido(lista_a, lista_b)

    def test_listas_vacias(self):
        """Ambas devuelven lista vacía cuando ambas entradas están vacías."""
        assert valores_comunes_lento([], []) == []
        assert valores_comunes_rapido([], []) == []

    def test_sin_interseccion(self):
        """Ambas devuelven lista vacía cuando no hay valores comunes."""
        assert valores_comunes_lento([1, 2], [3, 4]) == []
        assert valores_comunes_rapido([1, 2], [3, 4]) == []

    def test_resultado_ordenado(self):
        """El resultado siempre está ordenado ascendentemente."""
        lista_a = [5, 1, 3, 2]
        lista_b = [3, 1, 5]
        esperado = [1, 3, 5]
        assert valores_comunes_lento(lista_a, lista_b) == esperado
        assert valores_comunes_rapido(lista_a, lista_b) == esperado

    def test_duplicados_en_lista_a(self):
        """Si un valor aparece k veces en lista_a y está en lista_b, aparece k veces."""
        lista_a = [2, 2, 3]
        lista_b = [2, 7]
        esperado = [2, 2]
        assert valores_comunes_lento(lista_a, lista_b) == esperado
        assert valores_comunes_rapido(lista_a, lista_b) == esperado

    def test_un_elemento_comun(self):
        """Caso mínimo con un único valor compartido."""
        assert valores_comunes_lento([7], [7]) == [7]
        assert valores_comunes_rapido([7], [7]) == [7]
