# Renta de bicicletas

Proyecto pequeño de Python que permite rentar y devolver bicicletas mediante un menú en la terminal. Los datos se conservan únicamente mientras el programa está abierto; no utiliza red, interfaz web ni base de datos.


## Requisitos

- Python 3.12.
- El programa usa solamente la biblioteca estándar de Python.
- `pytest` se utiliza únicamente para ejecutar las pruebas automatizadas.

## Cómo ejecutarlo

1. Abrir una terminal.
2. Copiar la dirección completa de esta carpeta:

   `docs/insumos/sprint-09/proyectos/flores-bicicletas/`

3. En la terminal, escribir `cd`, dejar un espacio, pegar la dirección copiada y presionar Enter.
4. Ejecutar:

   ```text
   python demo.py
   ```

Al iniciar, el programa crea tres estaciones y cuatro bicicletas. Después muestra este menú:

```text
=== Renta de bicicletas ===
1. Ver estaciones
2. Iniciar una renta
3. Finalizar una renta
4. Ver rentas activas
5. Salir
```

Se elige una opción escribiendo su número y presionando Enter. El programa solicita los datos necesarios, como el nombre de la persona, la estación o el número de renta.

El tiempo de uso se cuenta desde que se inicia la renta hasta que se finaliza. Por eso, para observar cargos por periodos largos, el programa tendría que permanecer abierto durante ese tiempo.

## Cómo ejecutar las pruebas

Desde la misma carpeta del proyecto, ejecutar:

```text
python -m pytest -q
```

La suite contiene nueve pruebas automatizadas sobre las operaciones principales del sistema.

## Funciones principales

- Registrar estaciones con una capacidad definida.
- Registrar bicicletas en una estación.
- Consultar bicicletas y lugares disponibles.
- Iniciar la renta de una bicicleta.
- Finalizar la renta en una estación diferente.
- Calcular el cargo según los minutos de uso.
- Consultar las rentas que continúan activas.
- Realizar las operaciones desde un menú en la terminal.

## Reglas implementadas en el código

- Una estación no puede superar su capacidad.
- Una persona no puede tener dos rentas activas al mismo tiempo.
- Solo se puede iniciar una renta si hay una bicicleta disponible.
- La devolución debe realizarse después de la hora de inicio.
- La bicicleta no puede devolverse en una estación llena.
- Los primeros 30 minutos cuestan $20.00.
- Cada bloque adicional de hasta 30 minutos cuesta $12.00.
- Una renta mayor a cuatro horas agrega un recargo de $50.00.

## Estructura

| Archivo | Responsabilidad |
|---|---|
| `bicicletas/__init__.py` | Declara el paquete principal del proyecto. |
| `bicicletas/modelos.py` | Define bicicletas, estaciones y rentas. |
| `bicicletas/tarifas.py` | Calcula y describe los cargos. |
| `bicicletas/servicio.py` | Contiene las operaciones principales del sistema. |
| `demo.py` | Presenta el menú interactivo y recibe datos desde la terminal. |
| `tests/test_bicicletas.py` | Comprueba las principales operaciones y reglas programadas. |
| `DOCUMENTACION.md` | Contiene los requerimientos funcionales de nivel C. |
| `ESPERADO.md` | Registra lo que se espera que Sentinels identifique. |
