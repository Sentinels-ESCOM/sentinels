# Proyecto de prueba: Inscripciones escolares (`olivares-inscripciones`)

Proyecto en Python 3.12 desarrollado para la actividad **SP9-A15** de Sentinels. Simula el proceso de inscripción académica validando cupos, horarios, prerrequisitos, carga de créditos y estatus del estudiante.

## Estructura
- `modelos.py`: Entidades del dominio (`Estudiante`, `Materia`, `Grupo`, `SolicitudInscripcion`).
- `reglas.py`: Validaciones de las 5 reglas de negocio del sistema.
- `gestor.py`: Lógica principal de inscripción, generación de comprobantes y demostración en consola.
- `test_inscripciones.py`: Suite de pruebas unitarias con `pytest`.

## Cómo ejecutar
Para correr la demostración en consola:
```bash
python gestor.py