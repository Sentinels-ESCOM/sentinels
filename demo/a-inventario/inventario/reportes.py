"""Texto de los reportes que se imprimen al cerrar el día."""

ENCABEZADO = "Reporte de existencias de la tienda al cierre del día (clave, nombre del producto, piezas)"


def reporte_agotados(productos):
    """Una línea por producto agotado, para pegar en el pedido al proveedor."""
    texto = ""
    for producto in productos:
        texto += f"- {producto['clave']} {producto['nombre']}\n"
    return texto


def reporte_existencias(productos):
    """Tabla sencilla de existencias, una línea por producto."""
    lineas = [f"{p['clave']:<8}{p['nombre']:<24}{p['existencia']:>5}" for p in productos]
    return ENCABEZADO + "\n" + "\n".join(lineas)
