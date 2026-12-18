# Escenario A · Buenas prácticas — lo que se espera

Escrito a mano el 2-dic-2026 a partir de los defectos sembrados, **antes** de correr el motor (R5).
`herramientas/demo/verificar_escenarios.py` comprueba la tabla de abajo contra el motor local.

## Hallazgos del motor

Cada renglón es un defecto sembrado a propósito. El verificador exige que **todos** aparezcan
(mismo archivo, línea, regla y severidad).

| archivo | línea | regla | severidad | qué se sembró |
|---|---|---|---|---|
| inventario/productos.py | 3 | ruff F401 | baja | `import os` que no se usa |
| inventario/productos.py | 5 | regla propia constante-minuscula | baja | constante `iva` en minúsculas |
| inventario/productos.py | 13 | ruff N802 | baja | función `CalcularValorTotal` en CamelCase |
| inventario/productos.py | 15 | ruff N806 | baja | variable `TotalGeneral` en CamelCase |
| inventario/productos.py | 17 | ruff N806 | baja | la misma variable, en su segunda asignación (**agregado tras la primera corrida**: no lo previ; ruff marca cada asignación) |
| inventario/productos.py | 16 | regla propia range-len | baja | `for i in range(len(productos))` |
| inventario/productos.py | 23 | ruff F841 | baja | variable `descartados` que no se usa |
| inventario/productos.py | 27 | ruff D103 | baja | `resumen_por_categoria` sin docstring (**la que se corrige en vivo**) |
| inventario/almacen.py | 4 | ruff D101 | baja | clase `Almacen` sin docstring |
| inventario/almacen.py | 13 | regla propia except-silencioso | media | `except Exception: pass` |
| inventario/reportes.py | 3 | ruff E501 | baja | línea de más de 99 caracteres |
| inventario/reportes.py | 10 | regla propia concatenacion-en-bucle | baja | `texto +=` dentro de un `for` |

## Corrección en vivo

Se agrega el docstring a `resumen_por_categoria` desde el editor de código (`correccion-en-vivo.json`
describe el cambio exacto). Al re-analizar, el hallazgo `ruff D103` de `inventario/productos.py`
desaparece y el **total baja en 1**; los demás siguen.

## Lo que se espera de la IA (cualitativo)

- «Explicar con IA» sobre `except-silencioso` (almacen.py:13): dice que `except Exception: pass` oculta el
  error y que con una clave inexistente la venta no se registra sin avisar; puede citar **RNF-02** del
  contexto.
- «Proponer alternativas» sobre `CalcularValorTotal`: renombrar a `calcular_valor_total` (y sus llamadas) o
  usar `sum(...)` en lugar de `range(len(...))`.
- Lo que la IA diga queda «sin validar»: no es un hallazgo del motor ni cambia los conteos.
