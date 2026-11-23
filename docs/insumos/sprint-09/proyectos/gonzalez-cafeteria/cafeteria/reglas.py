"""Reglas de negocio de la cafetería, en un solo lugar.

Cada constante es un límite o una condición que el negocio pone, con o sin sistema.
"""

# Un pedido no puede llevar más de 15 artículos en total.
MAX_ARTICULOS_POR_PEDIDO = 15

# Un combo (una bebida y un alimento) cuesta 15 % menos que comprarlos por separado.
DESCUENTO_COMBO = 0.15

# El 2x1 en café americano solo vale de lunes a jueves (0 = lunes ... 6 = domingo).
DIAS_DOS_POR_UNO = (0, 1, 2, 3)
PRODUCTO_DOS_POR_UNO = "americano"

# Los pedidos para llevar pagan 5 pesos de empaque por cada artículo.
CARGO_EMPAQUE_POR_ARTICULO = 5.0

# Sumadas todas las promociones, el descuento nunca pasa del 30 % del subtotal.
TOPE_DESCUENTO = 0.30

# Una bebida no se vende si quedan menos de 2 tazas del grano del día.
MINIMO_TAZAS_GRANO = 2
