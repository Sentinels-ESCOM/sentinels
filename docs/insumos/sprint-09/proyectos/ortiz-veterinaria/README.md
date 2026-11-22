
# Proyecto de prueba: Veterinaria

**Actividad:** SP9-A18  
**Autora:** Hannia Ortiz Santillan  
**Dominio:** Veterinaria  
**Nivel de documentación:** D (sin documento de especificación previo)

## Descripción

Sistema de gestión veterinaria desarrollado en Python para administrar mascotas, citas, vacunas y recordatorios de vacunación.

El proyecto permite registrar mascotas, programar y cancelar citas, llevar un historial de vacunas e identificar vacunas próximas a vencer o vencidas.

## Requisitos

- Python 3.12
- Biblioteca estándar de Python
- pytest para ejecutar las pruebas automatizadas

No requiere conexión a Internet, bases de datos ni servicios externos para funcionar.

## Estructura

```text
ortiz-veterinaria/
├── README.md
├── main.py
├── mascotas.py
├── citas.py
├── vacunas.py
├── recordatorios.py
├── test_veterinaria.py
└── Evidencias/
    ├── pruebas-python312.png
    └── demostracion-python312.png
```

## Ejecución de la demostración

Desde la carpeta del proyecto, ejecutar:

```bash
python main.py
```

El programa muestra las mascotas registradas, las citas programadas, las vacunas y los recordatorios generados.

## Ejecución de pruebas

Instalar pytest si todavía no está disponible:

```bash
python -m pip install pytest
```

Ejecutar las pruebas:

```bash
python -m pytest -v
```

Las pruebas verifican el registro de mascotas, las validaciones de citas, el registro de vacunas y la generación de recordatorios.


