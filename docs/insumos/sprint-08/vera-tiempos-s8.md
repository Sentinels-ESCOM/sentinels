# SP8-A07 · Tiempos antes y después (RF-20)

## Estado

- A07.1 ✓ Medición real dentro del entorno aislado: mediana de 5 corridas, mejora en %, número de corridas (commit 94f45cc). Probada con una función de demostración.
- A07.2 ✓ Sin entorno aislado, sin entrada fija o con tiempo agotado: «no medido» con su razón (commit 39a8e40).
- A07.3 ✗ No completada. El contrato v0.8 (A13, de Jessica) no define el campo de tiempos en develop al momento de la revisión, así que no hay formato contra el cual integrar las alternativas. Pendiente de A13.
- A07.4 ✗ No completada. Falta el corpus de tiempos de Mariana (A22); no está en develop al momento de la revisión.

## Causa

La parte que depende de otros (contrato v0.8 y corpus de tiempos) no se encontró en develop; la parte de medición sí está hecha y probada.
