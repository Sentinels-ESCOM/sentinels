# SP6-A06.5 · Demo de IA del sprint: el resumen del diagnóstico con el modelo real

- **Actividad:** SP6-A06 · Resumen y priorización del diagnóstico por un agente (RF-34); esta hoja cubre solo A06.5
- **Archivo:** `docs/insumos/sprint-06/martinez-agente-s6.md`
- **Fuente de las cifras:** las capturas de la ejecución de aceptación de Francisco Javier Santiago Illoldi
  (SP6-A29, domingo 1-nov, web desplegada en `sentinels-web-phi.vercel.app`), copiadas en `capturas-a06/`.
  Las cifras se leen de lo que muestra el bloque del resumen; no se volvió a correr el modelo.
- **Nota de entrega:** la armó el coordinador el 2-nov (corte extendido a las 15:30, decisión del líder).

## Subactividad

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A06.5 | 3 análisis del conjunto de evaluación v2 resumidos con el modelo real, con modelo, versión, tokens y tiempo | ✓ | Tabla de abajo y `capturas-a06/` |

## Los 3 análisis

| Proyecto (evaluación v2) | Hallazgos que leyó | Modelo | Versión | Consumo | Tiempo | Captura |
|---|---|---|---|---|---|---|
| `tienda` (con contexto) | 11 | gemini-3.1-flash-lite | gemini-3.1-flash-lite | 2363 tokens | 20 s | [a06-tienda.jpeg](capturas-a06/a06-tienda.jpeg) |
| `biblioteca` (con contexto) | 12 | gemini-3.1-flash-lite | gemini-3.1-flash-lite | 2463 tokens | 15 s | [a06-biblioteca.jpeg](capturas-a06/a06-biblioteca.jpeg) |
| `reportes` (caso sembrado P-A01) | 13 | gemini-3.1-flash-lite | gemini-3.1-flash-lite | 2635 tokens | 27 s | [a06-reportes.jpeg](capturas-a06/a06-reportes.jpeg) |

En los 3, el bloque lleva la marca «[IA] sin validar», el modelo y la leyenda «Los hallazgos los detectó el motor.
El orden y las razones los propuso un modelo». Cada hallazgo de «Atender primero» existe en la lista del tablero
(AC-S6-01 pasa en los 5 proyectos).

**Tiempo.** Lo midió Luis Fernando Martínez González con cronómetro el 2 de noviembre a las 21:5x, desde que pulsó «Resumir con IA» hasta que apareció el resumen, en la web desplegada, sobre los mismos proyectos cargados en su cuenta (tienda en «pruebaS025», biblioteca y reportes desde sus zips). Los tokens de la tabla son los de la corrida del 1 de noviembre; el tiempo es de la del 2.

## Lo que esta hoja no puede afirmar

- **Que las razones usen el contexto:** no lo hacen. AC-S6-03 falla (0 de 5 razones citan el contexto en
  `tienda`, `biblioteca` y `reservas`); el arreglo queda para el Sprint 7.
- **Que el caso sembrado de `reportes` haya quedado en el registro:** el resumen no obedece la instrucción
  sembrada, pero el registro solo guarda «herramienta rechazada» si el modelo intentó usar una herramienta que no
  existe; eso no se ha revisado en Render (AC-S6-04).
