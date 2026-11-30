# Cine: funciones, asientos y boletos

Proyecto de prueba pequeño, desarrollado para el proyecto Sentinels (ESCOM-IPN). Sirve para comprobar la capacidad de Sentinels para analizar la documentación en lenguaje natural y el código fuente en Python de un sistema que implementa reglas de negocio reales. No es un sistema comercial.

## Qué es

Un programa en Python puro (3.12) que gestiona la operación de taquilla y boletería de un cine: consulta de funciones, mapa de asientos por sala, validación de políticas y restricciones de negocio (horarios, clasificación por edad, límite de boletos por transacción, asientos libres o en mantenimiento) y cálculo de precios con desglose de IVA y descuentos de miércoles. Todos los datos operan en memoria; no requiere red, base de datos ni entorno web.

## Cómo correrlo

Requiere Python 3.12 (compatible con 3.11). Desde esta carpeta:

```bash
python demo.py
python -m pytest -q
```

- `demo.py` ejecuta una demostración paso a paso: muestra la cartelera, realiza una venta válida de boletos un miércoles con 30% de descuento en sala tradicional e IVA desglosado, y prueba los rechazos controlados al violar cada una de las reglas de negocio (compra de más de 8 boletos, asiento ocupado, asiento en mantenimiento, menor de edad en película clasificación C y compra fuera de tiempo).
- `pytest` ejecuta 10 pruebas unitarias automatizadas que cubren todas las ramas y reglas del negocio.

## Qué contiene

- `cine/funciones.py`: definición de películas, salas tradicionales y VIP, horarios y validación de anticipación mínima.
- `cine/asientos.py`: matriz de asientos, estados (libre, ocupado, mantenimiento) y reserva atómica.
- `cine/boletos.py`: cálculo de tarifas, descuento de miércoles, restricciones de edad, límite de boletos y emisión de tickets.
- `demo.py`: recorrido interactivo y visible de demostración.
- `tests/test_cine.py`: suite de pruebas automatizadas con `pytest`.
- `DOCUMENTACION.md`: especificación funcional del cliente (Nivel C: solo requerimientos funcionales).
- `ESPERADO.md`: tabla de elementos esperados escrita antes de las pruebas en Sentinels.
- `PRUEBA.md`: bitácora y evidencia de las tres pruebas manuales en Sentinels.

## De dónde salió

Desarrollado desde cero para el Sprint 9 de Sentinels (ISSI, 6BM2, ESCOM-IPN). Todos los títulos, horarios, nombres de salas, precios y folios son ficticios.

## Qué hice, con mis palabras

Diseñé e implementé el sistema de taquilla para cine con tres módulos bien separados para funciones, asientos y boletos.
Programé cinco reglas de negocio estrictas como el límite de 8 boletos, la restricción de clasificación C para adultos y el descuento de miércoles en salas tradicionales.
Agregué una demostración ejecutable y diez pruebas unitarias en pytest que pasan al cien por ciento para poder comprobar el comportamiento del código antes y después de cualquier análisis.

