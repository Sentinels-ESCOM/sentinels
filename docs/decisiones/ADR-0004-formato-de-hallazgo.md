# ADR-0004 — Formato único de hallazgo

- **Estado:** propuesta (pasa a aceptada cuando Sergio confirme que el motor lo produce)
- **Fecha:** 2026-10-15 · **Decide:** Alma Jessica Toribio Segura · **Consultado:** Sergio (motor),
  Juan José (tablero), Jorge (detalle), Mauricio (explicación) · **Informado:** el equipo

## Contexto y problema

Un hallazgo pasa por cuatro manos: el motor lo produce (`api/app/motor/`, Python), la API lo guarda
y lo devuelve, el tablero lo cuenta y lo lista, y el detalle lo explica con IA (`web/`, TypeScript).
Sin un formato común, cada quien lo interpreta a su modo. Lo que pesa:

- **RNF-03:** todo hallazgo debe decir archivo, línea, regla o instrumento y versión del motor, y una
  prueba automática debe comprobarlo (0 hallazgos incompletos).
- **RN-02:** exactamente una severidad: crítica, alta, media o baja.
- **RF-24:** cada hallazgo dice qué lo produjo. **RF-25:** los conteos del tablero coinciden con la
  lista. **RN-06:** el reporte dice qué reglas se evaluaron. **RF-21:** la explicación cita archivo,
  línea y regla del hallazgo.
- Dos lenguajes (Python y TypeScript) y plazo de una semana: hace falta algo legible por todos y
  validable por máquina.

## Opciones consideradas

1. **Cada módulo con su formato** y traductores entre ellos. Rápido al inicio; cada traductor es un
   lugar donde se pierde un campo.
2. **Un esquema JSON propio** (JSON Schema 2020-12) en un solo archivo, validado en la API.
3. **SARIF**, el estándar de las herramientas de análisis estático. Más completo, pero con una
   estructura anidada y campos que el tablero no necesita todavía.

## Decisión

Elegimos la **opción 2**: `api/app/motor/hallazgo.schema.json`. Diez campos, **todos obligatorios**, sin
campos extra (`additionalProperties: false`):

| Campo | Valor |
|---|---|
| `id`, `archivo`, `regla`, `mensaje` | texto no vacío (la regla, por ejemplo, `ruff N802`) |
| `linea` | entero desde 1 |
| `rf` | `RF-NN` |
| `severidad` | `crítica`, `alta`, `media` o `baja` (con acento, RN-02) |
| `instrumento` | `{nombre: ruff \| regla propia, version: x.y.z}` |
| `estado` | `detectado por regla` (en el Sprint 4 no hay otro) |
| `version_motor` | `x.y.z` |

La razón que pesó: un solo archivo que Python valida y que la web puede leer, sin traductores. SARIF
se descarta por ahora; si hace falta exportarlo (RF-26), se genera a partir de este formato sin
cambiarlo.

## Consecuencias

- **Bueno:** un solo lugar para los campos; un hallazgo incompleto se rechaza antes de guardarse; el
  contrato OpenAPI v0.3 usa el mismo esquema.
- **Malo:** agregar un campo exige cambiar el esquema y avisar; la severidad con acento obliga a la web
  a escribirla igual que la API; el motor no puede inventar campos ni nombres de instrumento.
- **Neutro:** los hallazgos de IA (Sprint 6) y el estado «validado» llegarán con una versión nueva del
  esquema. Las explicaciones no son hallazgos: llevan su propio formato.

## Comprobación

`api/tests/test_hallazgo.py` (A03.3), desde `api/`:

```
pytest tests/test_hallazgo.py -q --force-enable-socket
```

Comprueba que un hallazgo completo pasa; que uno sin línea y otro sin instrumento se rechazan, igual
que cada uno de los diez campos que falte; que solo valen las cuatro severidades, la línea entera
desde 1, el `RF-NN` y el instrumento con nombre y versión válidos; que un campo extra se rechaza; y que
el esquema del contrato OpenAPI v0.3 es el mismo. La API llama a `validar_hallazgo`
(`api/app/hallazgos.py`) antes de guardar cada hallazgo (A19.3).

## Evidencia

No se midió nada para decidir: es un acuerdo de formato, comparado contra RNF-03, RN-02 y lo que
necesita cada consumidor. Evidencia de que está implementado, corrida el 2026-10-17 en Windows con
Python 3.12:

```
pytest tests/test_hallazgo.py -q
46 passed, 1 warning in 0.21s
```
