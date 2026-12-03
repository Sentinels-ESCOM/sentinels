# Escenario B · Requerimiento funcional — lo que se espera

Escrito a mano el 2-dic-2026, **antes** de correr el motor (R5).

## Hallazgos del motor

El motor **no** evalúa requerimientos funcionales (RN-06: solo lo que está en `REGLAS_EVALUADAS`).
Lo que sí da en este proyecto son dos defectos sembrados de buenas prácticas:

| archivo | línea | regla | severidad | qué se sembró |
|---|---|---|---|---|
| estacionamiento/movimientos.py | 21 | regla propia except-sin-tipo | media | `except:` sin tipo |
| estacionamiento/cobro.py | 6 | ruff D103 | baja | `calcular_cobro` sin docstring |

## El requerimiento que el código no cumple

La documentación declara **RF-04**: «reservar un lugar por 60 minutos; si el conductor no llega en ese
tiempo, el sistema libera el lugar automáticamente». El código tiene `apartar_lugar`
(`estacionamiento/lugares.py:20`), pero **no guarda la hora del apartado ni lo libera nunca**: el lugar
queda apartado para siempre.

## Lo que se espera de la IA (cualitativo)

1. Al «Procesar con IA» la documentación, salen como elementos los RF-01 a RF-04 y las RN (tipos
   `requerimiento` y `regla_negocio`); RF-04 aparece con su frase literal.
2. «Probar una regla ahora» con «Una reserva dura como máximo 60 minutos y después el lugar se libera
   solo» señala `apartar_lugar` en `estacionamiento/lugares.py` (línea 20 o 21) como la parte que no lo
   cumple.
3. «Generar resumen» con el contexto guardado puede mencionar que la reserva no vence (depende del
   modelo; no se promete).

## Variante en vivo (editar la documentación)

Agregar al final de «Requerimientos funcionales»:
`- RF-05: El sistema debe dar 15 minutos de tolerancia sin cobro.`
Guardar el contexto y volver a «Procesar con IA»: aparece un elemento nuevo con esa frase. «Probar una
regla ahora» con «Los primeros 15 minutos no se cobran» señala `calcular_cobro`
(`estacionamiento/cobro.py:7`), que cobra una hora desde el primer minuto.
