# SP7-A10.3 · Comparación de la prueba de usabilidad del Sprint 7 con el piloto

*Actividad de Hannia Maybelline Ortiz Santillán. La comparación no llegó al corte y, por decisión del líder (9-nov,
17:20), la cerró el coordinador con los datos de `ortiz-usabilidad-s7.md` (5-nov, 3 personas) y del piloto de SP6-A33
(2 personas).*

## 1 · Cifras

| Métrica | Piloto (SP6-A33) | Sprint 7 (SP7-A10.2) |
|---|---|---|
| Personas ajenas al equipo | 2 | 3 |
| Tareas completadas | 10 de 10 | 14 de 15 (la persona 1 necesitó orientación para iniciar el análisis) |
| Tasa de éxito por persona | 100 % y 100 % | 80 %, 100 % y 100 % |
| SUS | 77.5 y 80 (promedio 78.8) | 95, 60 y 85 (promedio 80) |

*Corrección del coordinador:* en `ortiz-usabilidad-s7.md` la tasa de éxito dice 33 % para las tres personas; con sus
propias tablas (tareas completadas ÷ 5 tareas) es 80 %, 100 % y 100 %.

## 2 · Los tres problemas del piloto

| Problema del piloto | Arreglo | ¿Aparece en el Sprint 7? |
|---|---|---|
| 1 · La cuota de IA del encabezado no se entiende (SP7-A22) | «Cada consulta usa 1 de las 20 del día» junto a la cuota y en cada botón de IA (PR #298) | Ninguna de las 3 personas lo mencionó. La prueba se aplicó antes de integrar el arreglo, así que no lo mide. |
| 2 · El aviso de aceptación no dice dónde aceptar (SP7-A20) | Botón que lleva a la aceptación del proyecto y regresa al hallazgo (PR #298) | No apareció: en las tres sesiones la explicación respondió «El servidor externo no respondió», antes de llegar al aviso. |
| 3 · El inicio se queda en la silueta de carga (SP7-A21) | Mensaje de que el servidor está despertando a los 5 s y «Reintentar» a los 90 s (#299, integrado el 8-nov) | Ninguna persona se quedó en la silueta. |

## 3 · Lo que sigue o es nuevo

- **El proveedor del modelo no respondió en las tres sesiones** («El servidor externo no respondió»). El 8-nov se
  encontró y corrigió una causa (la llave del proveedor se reemplazó) y otra de las propuestas vacías (cabeceras `@@`
  mal contadas). Se vuelve a medir en el Sprint 8.
- **Los botones no dicen «Analizar código»**: la persona 1 necesitó orientación y la persona 2 lo comentó. Va al
  Sprint 8 con la observación de la profesora del 4-nov (que el usuario sepa en todo momento qué está pasando).

## 4 · Lo que esta comparación no puede afirmar

Que los arreglos de A20 a A22 resuelvan los problemas: la prueba del Sprint 7 se aplicó el 5-nov, antes de integrarlos.
