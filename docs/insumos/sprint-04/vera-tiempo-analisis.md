# Tiempo del análisis sobre el corpus v1 (SP4-A06, RNF-02)

Fecha: 18 de octubre de 2026, alrededor de las 20:17 a 20:25 hora de México (02:17 a 02:25 GMT del 19 de octubre).

Endpoint: POST https://sentinels-gaa7.onrender.com/proyectos/07803848-3cf4-4930-95a4-b9d88b60e7fc/analisis
Versión del motor: 0.1.0 (campo version_motor de la respuesta).

## Corpus analizado

Proyecto de prueba 07803848-3cf4-4930-95a4-b9d88b60e7fc, con el corpus v1 subido como archivo ZIP.

- Archivos: 9 en total, 7 analizables y 2 no analizables (etiquetas.json y LEEME.md).
- Líneas: 399 en total; 212 en los 7 archivos analizables.

## Tiempos de las tres corridas

Medidos con el Inspector de Red de Safari (columna Tiempo), sobre la petición POST /analisis.

| Corrida | Tiempo (s) | Código | Hallazgos |
| --- | --- | --- | --- |
| 1 | 3,14 | 201 | 20 |
| 2 | 2,91 | 201 | respuesta igual (201) |
| 3 | 3,02 | 201 | respuesta igual (201) |

Promedio: 3,02 s.

## Conclusión

RNF-02 pide que el análisis de hasta 50 archivos o 5 000 líneas termine en menos de 60 segundos. El corpus medido (9 archivos, 399 líneas) tardó entre 2,91 y 3,14 segundos, con un promedio de 3,02 segundos. Cumple el requisito.

## Evidencia

- vera-a06-tiempos-red.png: captura del Inspector de Red con las tres filas de la petición analisis y sus tiempos.
- vera-a06-corrida-1.png: captura de la primera respuesta (201, analysis_id bbccaca5-0ede-4b9c-a62d-3a2154e51e5e, 20 hallazgos).