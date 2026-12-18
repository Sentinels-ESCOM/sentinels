"""Simulación de tres ventas en la cafetería."""

from cafeteria.caja import cobrar


def main():
    """Una venta normal, una con descuento de estudiante y una muy pequeña."""
    print(cobrar(["cafe", "galleta"], 50))
    print(cobrar(["chilaquiles", "agua"], 100, es_estudiante=True))
    print(cobrar(["galleta"], 10))


if __name__ == "__main__":
    main()
