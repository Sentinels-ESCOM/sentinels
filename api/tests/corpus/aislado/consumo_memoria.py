"""Caso intencional de agotamiento de memoria (bomba de memoria).

Resultado esperado:
    La ejecución termina al alcanzar el límite de memoria del contenedor (por
    ejemplo 512 MiB según ADR-0003), provocando la terminación del proceso
    (OOM Killer / exit code 137 o MemoryError) sin afectar al worker ni al host.
"""

bloques = []

while True:
    bloques.append(bytearray(8 * 1024 * 1024))

