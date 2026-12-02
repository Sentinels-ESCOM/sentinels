# Escenario C · Regla de negocio — lo que se espera

Escrito a mano el 2-dic-2026, **antes** de correr el motor (R5).

## Hallazgos del motor

El motor **no** evalúa reglas de negocio (RN-06). Los defectos sembrados que sí da:

| archivo | línea | regla | severidad | qué se sembró |
|---|---|---|---|---|
| cafeteria/pedidos.py | 16 | regla propia codigo-muerto | media | `pedido_vacio` no se llama nunca |
| cafeteria/pedidos.py | 21 | regla propia codigo-muerto | media | `productos_repetidos` no se llama nunca |
| cafeteria/pedidos.py | 26 | regla propia in-lista-en-bucle | baja | `producto in vistos` con `vistos` lista |

## La regla que el código no cumple

**RN-01**: «El cobro mínimo es de 10 pesos». `cobrar` (`cafeteria/caja.py:6`) y `total_pedido`
(`cafeteria/pedidos.py:8`) cobran cualquier monto: `main.py` vende una galleta de 6.50 y cobra 6.50.

## Lo que se espera de la IA (cualitativo)

- «Probar una regla ahora» con «Ningún cobro puede ser menor a 10 pesos» (sin volver a subir el
  contexto) señala `cobrar` en `cafeteria/caja.py` y/o `total_pedido` en `cafeteria/pedidos.py`.
- Con la regla «Un producto que no está en el menú no se puede vender» señala `precio` en
  `cafeteria/menu.py`, que **sí** la cumple (lanza error): sirve para mostrar que la IA también encuentra
  dónde se cumple una regla, no solo dónde falta.
- Las coincidencias no son hallazgos: no se guardan ni cambian el conteo del tablero.
