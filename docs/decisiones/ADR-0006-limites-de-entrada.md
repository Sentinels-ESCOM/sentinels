# ADR-0006: Límites de tamaño y reglas de rechazo para ingesta de archivos ZIP

**Estado:** Aceptado

## Contexto
Sentinels procesa proyectos en formato ZIP subidos por usuarios o descargados desde GitHub. Sin límites estrictos y filtros en memoria, el backend es vulnerable a ataques de denegación de servicio (DoS) por Zip Bombs, sobrescritura de archivos vía Zip Slip, agotamiento de memoria RAM en el contenedor de Render y ejecución accidental de binarios.

## Decisión
- Restricción estricta de procesamiento exclusivamente en memoria con `io.BytesIO` y `zipfile`, prohibiendo llamadas a disco (`extractall`).
- Límite de carga máxima de 5 MB por archivo comprimido (`SENTINELS_MAX_ZIP_SIZE_BYTES`).
- Límite de 200 archivos por archivo comprimido (`SENTINELS_MAX_FILES`).
- Límite de 20 MB totales descomprimidos (`SENTINELS_MAX_UNCOMPRESSED_BYTES`).
- Ratio máximo de compresión permitido de 100:1 (`SENTINELS_MAX_RATIO`) para neutralizar bombas de descompresión.
- Detección de Zip Slip (rutas relativas ascendentes `../` o absolutas) y enlaces simbólicos.
- Bloqueo de extensiones ejecutables/binarias y escaneo de byte nulo `b'\x00'`.
- Cumplimiento de regla RN-01: clasificación tolerante de archivos de texto no analizables.

## Consecuencias
- **Positivas:** Máxima seguridad operativa en memoria, protección del contenedor, tiempo de validación menor a 100 ms y contratos limpios para ingesta y GitHub.
- **Negativas:** Repositorios gigantescos que excedan 200 archivos o 20 MB no podrán procesarse sin ajustar las variables de entorno.
