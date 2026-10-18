# ADR-0006 — Límites de tamaño y reglas de rechazo para ingesta de archivos ZIP

- **Estado:** aceptada
- **Fecha:** 2026-10-06 · **Decide:** Mauricio Santiago (responsable de ingesta y validación) · **Consultado:** Luis Fernando Martínez González (líder técnico), Jessica Toribio (Plataforma / API proyectos), Valois (Plataforma / carga GitHub) · **Informado:** equipo de desarrollo y auditoría del Sprint 3

## Contexto y problema

Sentinels procesa proyectos en formato ZIP subidos por usuarios a través de la interfaz web (`POST /proyectos/{id}/zip`) o descargados automáticamente desde repositorios públicos de GitHub (`POST /proyectos/{id}/github`). Sin límites estrictos y filtros de descompresión en memoria, el backend es vulnerable a ataques de denegación de servicio (DoS) por Zip Bombs, sobrescritura arbitraria de archivos o escalación de directorios mediante Zip Slip (rutas relativas `../` o absolutas), agotamiento de memoria RAM en el contenedor de Render (cuya capa gratuita dispone de memoria y CPU restringidas), y ejecución accidental de binarios o bibliotecas compartidas hostiles.

Por reglas de seguridad estrictas (CLAUDE.md §(a), RNF-05 y RN-01), el código analizado jamás debe extraerse en el sistema de archivos del servidor backend ni ejecutarse fuera del entorno aislado sandbox.

## Opciones consideradas

1. **Extracción en disco temporal (`tempfile` + `extractall`) con análisis posterior:** Descartada por alto riesgo de seguridad: expone el sistema de archivos del host/contenedor a ataques de Zip Slip, requiere cuotas de disco e introduce sobrecarga de I/O y riesgo de no limpiar directorios temporales tras excepciones.
2. **Uso de biblioteca externa de sanitización de archivos (e.g. ClamAV o microservicio de escaneo):** Descartada para este sprint: introduce dependencias pesadas y costos de infraestructura incompatibles con la capa gratuita y el plazo del Sprint 3.
3. **Validación estricta y lectura por streams exclusivamente en memoria (`io.BytesIO` + `zipfile.ZipFile`) con límites configurables por entorno (Elegida):** Procesa los archivos sin tocar el disco, inspecciona metadatos y contenido por chunks de bytes, y aborta de forma determinista ante cualquier anomalía antes de retornar la lista de archivos analizables.

## Decisión

Elegimos la **opción 3**: procesar los ZIPs **exclusivamente en memoria** con `io.BytesIO` y `zipfile.ZipFile`, aplicando límites estrictos configurables por variables de entorno y reglas de rechazo deterministas:

- **Sin extracción a disco:** Prohibido el uso de `extractall`, escritura en rutas al sistema de archivos del contenedor o ejecución de código.
- **Tamaño de archivo ZIP:** Límite máximo de 5 MB por archivo comprimido (`SENTINELS_MAX_ZIP_SIZE_BYTES=5242880`).
- **Cantidad de archivos:** Límite máximo de 200 archivos por archivo comprimido (`SENTINELS_MAX_FILES=200`).
- **Tamaño total descomprimido:** Límite máximo de 20 MB totales (`SENTINELS_MAX_UNCOMPRESSED_BYTES=20971520`).
- **Tasa de compresión (Zip Bomb):** Límite de ratio máximo de 100:1 (`SENTINELS_MAX_RATIO=100`), evaluado por archivo y sobre la relación total de descompresión.
- **Prevención de Zip Slip y Path Traversal:** Inspección de rutas con `pathlib.PurePosixPath(filename.replace('\\', '/')).parts` verificando que `'..'` no figure en los segmentos, junto con el bloqueo de rutas absolutas (`/`, `\\`, prefijos de volumen `:`) y enlaces simbólicos (`external_attr`).
- **Detección de binarios y extensiones hostiles:** Bloqueo de extensiones prohibidas (`.exe`, `.dll`, `.so`, `.pyc`, `.bin`) e inspección exhaustiva de todo el flujo de bytes en chunks para garantizar la ausencia del byte nulo `b'\x00'`.
- **Cumplimiento de RN-01:** Identificación tolerante de archivos Python `.py` como `analizable: True` con conteo de líneas, y catalogación tolerante de otros archivos de texto UTF-8 o no analizables como `analizable: False` sin abortar el ZIP válido.

## Consecuencias

- **Bueno:** Máxima seguridad operativa en memoria, protección absoluta del contenedor frente a DoS y RCE, tiempos de validación inferiores a 100 ms para proyectos típicos, y contratos desacoplados y reusables para `POST /proyectos/{id}/zip` y `POST /proyectos/{id}/github`.
- **Malo:** Proyectos legítimos que excedan 200 archivos o 20 MB descomprimidos son rechazados a menos que se ajusten las variables de entorno.
- **Neutro:** Proyectos en otros lenguajes o con archivos binarios legítimos de soporte (e.g. imágenes) requieren ajuste o se limitan al alcance de análisis de código fuente Python definido en ADR-0001.

## Comprobación

Esta decisión se comprueba mediante:
1. Suite automatizada `api/tests/test_validacion_zip.py` ejecutada con `pytest`, la cual consume el corpus físico de pruebas hostiles ubicado en `api/tests/corpus_ingesta/` (generado por `api/tests/generar_corpus.py`).
2. Existencia de un caso de prueba explícito para cada motivo de rechazo:
   - `test_zip_valido_aceptado`: Acepta zip limpio con `.py` analizable y `.txt` no analizable (RN-01).
   - `test_zip_slip_rechazado`: Rechaza rutas ascendentes `../` detectadas por `PurePosixPath.parts`.
   - `test_symlink_rechazado`: Rechaza entradas con atributos de enlace simbólico.
   - `test_binario_rechazado`: Rechaza archivos con byte nulo `\x00` en cualquier posición mediante lectura en chunks.
   - `test_extension_prohibida_rechazada`: Rechaza extensiones `.exe`, `.dll`, `.so`, etc.
   - `test_exceso_archivos_rechazado`: Rechaza ZIPs con más de 200 archivos.
   - `test_tamano_zip_excedido_rechazado`: Rechaza ZIPs con peso comprimido > 5 MB.
   - `test_descomprimido_excedido_rechazado`: Rechaza ZIPs con tamaño descomprimido acumulado > 20 MB.
   - `test_ratio_compresion_excedido_rechazado`: Rechaza bombas de descompresión con ratio > 100:1.
3. Prueba de mutación / prueba en rojo: Al comentar temporalmente la validación de Zip Slip en `validacion.py`, la prueba `test_zip_slip_rechazado` falla de inmediato (`AssertionError: assert True is False`), comprobando que las validaciones son efectivas y no falsos positivos.

## Evidencia

- Ejecución de `pytest -v tests/test_validacion_zip.py` con 9 pruebas pasando al 100% en 0.05 segundos en Python 3.12.8.
- Ejecución completa de la suite de la API con 42 pruebas pasando exitosamente sin advertencias de linter (`ruff check .` limpio).
- Mediciones de rendimiento en memoria: generación y validación de archivos del corpus completada en memoria con consumo insignificante de RAM (< 15 MB) y respuesta menor a 50 ms por archivo.
- Prueba manual de vulnerabilidad simulada registrada en `docs/insumos/sprint-03/santiago-validacion.md`.
