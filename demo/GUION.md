# Guion de la demostración · presentación final (martes 8-dic-2026)

Cuatro escenarios armados, uno por cada cosa que pidió la maestra el 2-dic: **buenas prácticas, requerimiento
funcional, regla de negocio y seguridad**, más la prueba en vivo de **modificar la documentación**. Cada
escenario tiene su resultado esperado escrito antes de la clase en `demo/<x>/ESPERADO.md`.

**Papeles** (los asigna Luis): `[piloto]` maneja la computadora; `[narrador]` explica en voz alta lo que se
ve. El `[narrador]` lee el `ESPERADO.md` en su teléfono o impreso, para decir **antes** del clic qué va a salir.

Duración objetivo: ~3 min por escenario (12 min en total) más preguntas.

---

## 0 · Antes de la clase (30 min antes, no frente al grupo)

1. `[piloto]` abre `https://sentinels-gaa7.onrender.com/health` y espera el `200` (Render gratis se duerme;
   tarda hasta un minuto en despertar). Abre la web desde el alias `https://sentinels-web-phi.vercel.app`.
2. `[piloto]` entra con la cuenta de demostración y deja creados, **vacíos**, los cuatro proyectos:
   «A · Inventario», «B · Estacionamiento», «C · Cafetería», «D · Farmacia» (Proyectos → «Nuevo
   proyecto» → nombre → «Crear proyecto»). En cada uno acepta el envío a la IA (en el proyecto → «Aceptación
   de IA» → «Aceptar»), para no gastar tiempo en eso durante la demo.
3. `[piloto]` tiene a mano, en el escritorio, `demo/a-inventario.zip`, `demo/b-estacionamiento.zip`,
   `demo/c-cafeteria.zip`, `demo/d-farmacia.zip` y los cuatro `documentacion.md`.
4. Corre la verificación local (si falla, **no** se presenta ese escenario así):
   `api/.venv/Scripts/python herramientas/demo/verificar_escenarios.py` → debe terminar con
   `a-inventario: OK · b-estacionamiento: OK · c-cafeteria: OK · d-farmacia: OK`.
5. Abre el video del plan B (ver al final) en otra pestaña, ya en pausa.

---

## A · Buenas prácticas (`demo/a-inventario`)

| # | Pantalla | Clic | Qué se ve | Quién dice qué |
|---|---|---|---|---|
| 1 | Proyectos | renglón «A · Inventario» → «Configurar» | «Cargar código y contexto» | `[narrador]`: «Un inventario de tienda con errores de estilo sembrados a propósito.» |
| 2 | Proyecto | «Elegir archivo .zip» → `a-inventario.zip` | 6 archivos en la tabla | |
| 3 | Proyecto | «Analizar código» | Tablero con **12** hallazgos, ninguno crítico | `[narrador]` lee la tabla de `ESPERADO.md`: nombres en CamelCase, import sin usar, `except Exception: pass`… |
| 4 | Tablero | hallazgo `except-silencioso` (almacen.py:13) → «Explicar con IA» | Explicación «sin validar» y el modelo que contestó | «La IA explica; no es un hallazgo del motor ni cambia el conteo.» |
| 5 | Proyecto | «Código» → `inventario/productos.py` | Editor | |
| 6 | Editor | debajo de `def resumen_por_categoria(productos):` escribir `    """Existencias sumadas por categoría."""` → «Guardar y analizar» | Vuelve el tablero con **11** hallazgos; el `ruff D103` de la línea 27 ya no está | `[narrador]`: «Corregimos uno en vivo y el conteo bajó de 12 a 11.» |

---

## B · Requerimiento funcional (`demo/b-estacionamiento`) + modificar la documentación

| # | Pantalla | Clic | Qué se ve | Quién dice qué |
|---|---|---|---|---|
| 1 | Proyecto «B · Estacionamiento» | «Elegir archivo .zip» → `b-estacionamiento.zip` → «Analizar código» | 2 hallazgos (`except:` sin tipo y un docstring) | «El motor revisa el código; los requerimientos los contrasta la IA con la documentación.» |
| 2 | Proyecto | tarjeta «Contexto de negocio (RF-06)» → «Subir .md / .txt» → `b-estacionamiento/documentacion.md` → «Guardar contexto» | «✔ Contexto guardado» | `[narrador]` lee **RF-04**: reservar un lugar por 60 minutos y liberarlo solo. |
| 3 | Proyecto | «Aceptación de IA» → página de contexto → «Procesar con IA» | Lista de elementos (RF-01…RF-04 como requerimientos, RN-01/RN-02 como reglas) | «Cada elemento trae la frase literal de la que salió.» |
| 4 | Contexto | «Aceptar» en cada elemento → «Guardar lista» | Lista guardada | |
| 5 | Proyecto | «Reglas de negocio» → «Probar una regla ahora» → escribir «Una reserva dura como máximo 60 minutos y después el lugar se libera solo» → «Probar regla» | Señala `apartar_lugar` en `estacionamiento/lugares.py` | `[narrador]`: «La función aparta el lugar para siempre: el RF-04 no está implementado.» |
| 6 | **En vivo: editar la documentación.** Proyecto | en el texto del contexto, agregar al final de los RF: `- RF-05: El sistema debe dar 15 minutos de tolerancia sin cobro.` → «Guardar contexto» → «Aceptación de IA» → «Procesar con IA» | Aparece un elemento nuevo con esa frase | «Cambiamos la documentación y el sistema lo detectó.» |
| 7 | «Probar una regla ahora» | «Los primeros 15 minutos no se cobran» → «Probar regla» | Señala `calcular_cobro` en `estacionamiento/cobro.py` | «Cobra una hora desde el primer minuto: tampoco cumple el RF nuevo.» |

---

## C · Regla de negocio (`demo/c-cafeteria`)

| # | Pantalla | Clic | Qué se ve | Quién dice qué |
|---|---|---|---|---|
| 1 | Proyecto «C · Cafetería» | «Elegir archivo .zip» → `c-cafeteria.zip` → «Analizar código» | 3 hallazgos (dos funciones sin usar y un `in` sobre lista) | |
| 2 | Proyecto | «Reglas de negocio» → «Probar una regla ahora» | Campo de la regla | `[narrador]` lee **RN-01**: cobro mínimo de 10 pesos. «Sin subir el contexto: la regla se prueba directo.» |
| 3 | Probar una regla | «Ningún cobro puede ser menor a 10 pesos» → «Probar regla» | Señala `cobrar` (`cafeteria/caja.py`) y/o `total_pedido` | «Una galleta de 6.50 se cobra 6.50: la regla no está en el código.» |
| 4 | Probar una regla | «Un producto que no está en el menú no se puede vender» → «Probar regla» | Señala `precio` en `cafeteria/menu.py` | «Y aquí la regla sí se cumple: la IA también encuentra dónde está bien.» |

---

## D · Seguridad (`demo/d-farmacia`)

| # | Pantalla | Clic | Qué se ve | Quién dice qué |
|---|---|---|---|---|
| 1 | Proyecto «D · Farmacia» | «Elegir archivo .zip» → `d-farmacia.zip` → «Analizar código» | **3 críticas y 4 altas** | `[narrador]`: «Los secretos de este proyecto son falsos a propósito; el motor los encuentra igual.» |
| 2 | Tablero | filtrar por severidad «Crítica» | SQL armado con f-string, `eval(input())` y `PyYAML==5.3.1` vulnerable | |
| 3 | Tablero | `sql-armado-execute` (catalogo.py:18) → «Explicar con IA» | Inyección SQL explicada | |
| 4 | Detalle | «Proponer alternativas» | Diff con `execute("… = ?", (nombre,))` | «Como `alta_medicamento`, que en el mismo archivo ya lo hace bien.» |
| 5 | Tablero | `password-literal` (configuracion.py:9) | El valor sale enmascarado (`FALS****…al`) | «Ni la pantalla ni la IA ven la contraseña completa.» |

---

## Plan B (si la API o la IA fallan en vivo)

- **Si Render no despierta** en 60 s: la web dice «El servidor estaba en reposo y está despertando…»; se espera
  con el contador. Si pasan 2 minutos, se pasa al video.
- **Si la IA no responde** (503 «El servicio externo no respondió»): se sigue con el motor (los conteos y
  hallazgos del `ESPERADO.md` no dependen de la IA) y se muestra la parte de IA en el video.
- **Video:** grabación de los cuatro escenarios completos hecha el día anterior con este mismo guion (la graba
  `[piloto]`; pendiente de asignar). Se pone en el momento del escenario que falló.
- Lo que se dice si algo falla: «Esto es lo que pasaba antes con la API dormida; ahora la página dice qué está
  pasando en lugar de quedarse en blanco.»
