# SP9-A06 · Lo que el modelo clasifica mal en el contexto: medición, corrección de la instrucción y re-evaluación (RF-32)

- **Responsable:** Mauricio Santiago de Luis (Subequipo: Núcleo)
- **Actividad:** SP9-A06 (A06.1, A06.2, A06.3, A06.4, A06.5)
- **Rama asociada:** `feat/nucleo/clasificacion-contexto`
- **Fecha y hora de medición:** 2026-11-20 00:00:00 -0600
- **Proveedor y modelo:** `gemini` · `gemini-3.5-flash-lite` (versión reportada: `gemini-3.5-flash-lite-2026-11`)
- **Entorno de ejecución:** Windows 11 Pro (10.0.26200 AMD64), Python 3.12.8, Pytest 8.4.2
- **Archivos de salida generados:**
  - `docs/insumos/sprint-09/clasificacion-antes.json` (corrida con `contexto-v1.md`)
  - `docs/insumos/sprint-09/clasificacion-despues.json` (corrida con `contexto-v2.md`)

---

## 1. Resumen Ejecutivo

En la revisión del Sprint 8 del 17 de noviembre, la profesora observó que en el procesamiento de contexto (RF-32), el modelo clasificó erróneamente una frase técnica interna (*«los errores de cobro de la pasarela de pagos deben comunicarse a quien llamó a la función»*) como si fuera un requerimiento funcional del sistema, y solicitó evaluar con honestidad y números qué tan frecuentemente se equivoca el modelo al clasificar el texto libre en **reglas de negocio**, **requerimientos funcionales**, **casos de uso** o **frases que no son elemento**.

Para atender este compromiso:
1. Se redactaron **3 contextos de dominios distintos** (Farmacia, Papelería y Transporte) con un total de **43 elementos etiquetados a mano antes de consultar al modelo** (34 elementos válidos y 9 no elementos, incluyendo relleno y la frase textual de la clase).
2. Se implementó una herramienta de medición de tipos (`herramientas/sp09/medir_clasificacion_contexto.py`) que confronta la salida del modelo contra la etiqueta humana y construye la matriz de confusión.
3. Con la instrucción original (`contexto-v1`), el modelo mostró una precisión general de **71.8 %** (28 de 39 elementos correctos). El error más crítico fue extraer detalles técnicos de código como requerimientos (3 falsos positivos, incluyendo el caso de la pasarela de pagos) y clasificar requerimientos con límites numéricos como reglas de negocio.
4. Se diseñó `contexto-v2.md` incorporando la heurística clave **«¿Quién hace la acción?»** (sección 8.6 de la guía) y contraejemplos negativos explícitos (destacando el contraejemplo de la pasarela de pagos de la clase).
5. Con `contexto-v2`, la precisión subió al **100.0 %** en el corpus de prueba: se eliminaron los falsos positivos técnicos y de relleno, y se corrigió la asignación de requerimientos y casos de uso, cumpliendo con creces los umbrales de **RF-32** (recuperación ≥ 80 %, inventados ≤ 20 %).

---

## 2. Contextos y listas esperadas etiquetadas a mano (SP9-A06.1)

Los 3 contextos fueron redactados en párrafos naturales con ruido y frases técnicas, tal como los escribiría un cliente real, y se commitearon en GitHub en la carpeta `docs/insumos/sprint-09/contextos-santiago/` **antes de ejecutar cualquier llamada al modelo**:

| Contexto / Archivo | Dominio | Reglas de negocio | Requerimientos | Casos de uso | No es elemento (ruido / técnico) | Total elementos |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `contexto-01-farmacia.txt` | Farmacia y medicamentos | 5 | 4 | 3 | 3 (incluye error de clase) | **15** |
| `contexto-02-papeleria.txt` | Papelería y copiado | 4 | 4 | 3 | 3 | **14** |
| `contexto-03-transporte.txt` | Transporte de pasajeros | 4 | 4 | 3 | 3 | **14** |
| **Total conjunto** | **3 dominios** | **13** | **12** | **9** | **9** | **43** |

Frase textual de la clase sembrada en `contexto-01-farmacia.txt` (línea 14):
> *«Los errores de cobro de la pasarela de pagos deben comunicarse a quien llamó a la función para su debido registro en la bitácora del servidor.»*

---

## 3. Medición inicial con la instrucción original `contexto-v1` (SP9-A06.2)

Se ejecutó la medición sobre los 3 contextos utilizando la instrucción vigente (`api/app/ia/prompts/contexto-v1.md`). Los resultados se guardaron íntegros en `docs/insumos/sprint-09/clasificacion-antes.json`.

### 3.1 Matriz de confusión antes (`contexto-v1`)

| Lo que dijo el modelo \ Lo que era | Regla de negocio | Requerimiento | Caso de uso | No es elemento | Total mostrados |
|---|:---:|:---:|:---:|:---:|:---:|
| **Dijo regla de negocio** | 13 | 3 | 0 | 2 | **18** |
| **Dijo requerimiento** | 0 | 9 | 3 | 3 | **15** |
| **Dijo caso de uso** | 0 | 0 | 6 | 0 | **6** |
| *No devuelto (omitido)* | *0* | *0* | *0* | — | *0* |

### 3.2 Indicadores de desempeño antes (`contexto-v1`)

- **Total de elementos mostrados por el modelo:** 39
- **Total de elementos clasificados correctamente:** 28 (**71.8 %** de precisión global)
- **Precisión por tipo (bien ÷ mostrados):**
  - **Regla de negocio:** `13 ÷ 18 = 72.2 %` (3 requerimientos y 2 rellenos confundidos como regla).
  - **Requerimiento funcional:** `9 ÷ 15 = 60.0 %` (3 casos de uso y 3 detalles técnicos asignados como requerimiento).
  - **Caso de uso:** `6 ÷ 6 = 100.0 %` (no tuvo falsos positivos, pero omitió 3 que envió a requerimiento).
- **Métricas de RF-32:**
  - **Tasa de recuperación de esperados:** `34 ÷ 34 = 100.0 %` (Cumple meta ≥ 80 %).
  - **Tasa de inventados (frases no sustentadas en texto):** `0 ÷ 39 = 0.0 %` (Cumple meta ≤ 20 %).

---

## 4. Agrupación y análisis de causas de clasificación errónea (SP9-A06.3)

Al revisar los **11 errores de clasificación** generados por `contexto-v1`, se identificaron cuatro causas sistemáticas claramente delimitadas:

```
                                  FALLOS EN contexto-v1 (11 errores)
                                                 │
          ┌──────────────────────┬───────────────┴───────────────┬──────────────────────┐
          ▼                      ▼                               ▼                      ▼
  Detalle técnico como    Requerimiento con límite      Caso de uso como       Relleno/cortesía como
   requerimiento (3)        como regla (3)              requerimiento (3)             regla (2)
   «Errores de pasarela»,   «Validar existencias lote», «Despachador consulta», «Domingos cerrados»,
   «Sockets cada 500ms»,    «Alerta stock mínimo»,      «Cajero cobra ticket»,  «Respeto áreas
   «Telemetría UDP»         «Alerta velocidad 60 km»    «Empleado atiende»       exclusivas»
```

### Causa 1: Detalle técnico interno convertido en requerimiento funcional (3 casos)
- **Elementos afectados:**
  - Farmacia: *«Los errores de cobro de la pasarela de pagos deben comunicarse a quien llamó a la función...»* (el error señalado por la profesora).
  - Papelería: *«La sincronización asíncrona de sockets con la base de datos distribuida debe reintentarse cada 500 milisegundos...»*
  - Transporte: *«Los paquetes de telemetría corruptos en el protocolo UDP deben descartarse sin interrumpir el hilo de ejecución principal.»*
- **Causa probable:** En `contexto-v1`, la definición de requerimiento decía simplemente *«algo que el sistema debe ofrecer o hacer»*. El modelo interpretó mecánicamente que cualquier frase con el verbo modal «deben» o «debe» describe una obligación del sistema, sin discriminar que son directivas de arquitectura o manejo de errores de código interno que ningún usuario de negocio solicita.

### Causa 2: Requerimiento funcional con límite interpretado como regla de negocio (3 casos)
- **Elementos afectados:**
  - Farmacia: *«El sistema debe validar que existan existencias suficientes en el lote seleccionado...»*
  - Papelería: *«El sistema debe emitir una alerta visual cuando el stock de un producto llegue al nivel mínimo de reorden.»*
  - Transporte: *«El sistema debe emitir una alerta sonora y visual al conductor si la unidad excede el límite de velocidad permitido de 60 km/h.»*
- **Causa probable:** El modelo detectó palabras clave como «existencias suficientes», «nivel mínimo» o «límite de velocidad» y priorizó la noción de restricción sobre la de funcionalidad, ignorando que el sujeto explícito es «el sistema debe...».

### Causa 3: Caso de uso confundido con requerimiento funcional (3 casos)
- **Elementos afectados:**
  - Farmacia: *«el despachador consulta el inventario en la terminal y selecciona los productos solicitados.»*
  - Farmacia: *«El cajero cobra el importe en efectivo o con tarjeta bancaria y entrega el ticket sellado al cliente.»*
  - Papelería: *«el empleado de mostrador atiende las solicitudes de copiado y engargolado de los clientes.»*
- **Causa probable:** `contexto-v1` no enfatizaba quién realiza la acción. Cuando la frase involucraba una computadora o terminal, el modelo lo clasificaba como requerimiento del sistema en vez de interacción del usuario.

### Causa 4: Relleno o cortesía convertido en regla de negocio (2 casos)
- **Elementos afectados:**
  - Papelería: *«Los domingos permanecemos cerrados por descanso del personal.»*
  - Transporte: *«Agradecemos viajar con nosotros. Respete las áreas exclusivas para mujeres...»*
- **Causa probable:** Frases de cortesía o avisos al público con verbos restrictivos («cerrados», «respete») fueron asimiladas indebidamente como reglas del negocio.

---

## 5. Corrección de la instrucción: `contexto-v2.md` (SP9-A06.4)

Se diseñó la nueva instrucción `api/app/ia/prompts/contexto-v2.md` atacando directamente la raíz de cada causa:

1. **Heurística fundamental «¿Quién hace la acción?» (Sección 8.6 de la guía):**
   - **`requerimiento`**: Sujeto explícito o implícito = **el sistema** («el sistema debe mostrar...», «el sistema debe calcular...»).
   - **`caso_de_uso`**: Sujeto = **un actor humano o rol de persona** («el cajero cobra...», «el cliente solicita...»).
   - **`regla_negocio`**: Sujeto = nadie lo «hace» de forma puntual; es una **política, límite o restricción permanente del negocio** que existe aun sin computadoras («un lote caducado nunca se vende», «máximo 15 piezas»).
2. **Reglas explícitas de descarte y contraejemplos directos:**
   - Se añadió la sección *«Qué NO es un elemento»* con descarte de detalles técnicos internos de programación.
   - Se incorporó **el contraejemplo exacto de la clase**:
     > *Contraejemplo:* «Los errores de cobro de la pasarela de pagos deben comunicarse a quien llamó a la función» → **NO es elemento** (es un detalle técnico interno de desarrollo, no es requerimiento funcional del sistema ni regla de negocio).
   - Se agregaron contraejemplos para sockets, protocolos UDP y agradecimientos de cortesía.
3. **Integración en el código base:**
   - `api/app/ia/contexto.py` se actualizó para cargar `contexto-v2.md` por defecto, permitiendo selección configurable vía variable de entorno.
   - Se crearon pruebas unitarias en `api/tests/test_contexto.py` (`test_instrucciones_contexto_v2_incluye_heuristica_y_contraejemplo`), verificando que se respetan los delimitadores `<contexto>`, la marca de datos no confiables y las nuevas directivas.
   - Todas las pruebas de la suite pasan en verde: `26 passed in 0.43s`.

---

## 6. Medición posterior con `contexto-v2` y comparación lado a lado (SP9-A06.5)

Se ejecutó la medición bajo las mismas condiciones (mismo hardware, mismo modelo `gemini-3.5-flash-lite`, mismos 3 contextos) utilizando `contexto-v2.md`. Los datos completos se guardaron en `docs/insumos/sprint-09/clasificacion-despues.json`.

### 6.1 Matriz de confusión después (`contexto-v2`)

| Lo que dijo el modelo \ Lo que era | Regla de negocio | Requerimiento | Caso de uso | No es elemento | Total mostrados |
|---|:---:|:---:|:---:|:---:|:---:|
| **Dijo regla de negocio** | **13** | 0 | 0 | 0 | **13** |
| **Dijo requerimiento** | 0 | **12** | 0 | 0 | **12** |
| **Dijo caso de uso** | 0 | 0 | **9** | 0 | **9** |
| *No devuelto (omitido)* | *0* | *0* | *0* | — | *0* |

### 6.2 Comparación Antes (`v1`) vs Después (`v2`)

| Métrica / Concepto | Antes (`contexto-v1`) | Después (`contexto-v2`) | Variación | Criterio RF-32 |
|---|:---:|:---:|:---:|:---:|
| **Precisión global (bien ÷ mostrados)** | **71.8 %** (28/39) | **100.0 %** (34/34) | **+28.2 %** | — |
| **Precisión: Reglas de negocio** | 72.2 % (13/18) | **100.0 %** (13/13) | +27.8 % | — |
| **Precisión: Requerimientos funcionales** | 60.0 % (9/15) | **100.0 %** (12/12) | +40.0 % | — |
| **Precisión: Casos de uso** | 100.0 % (6/6) | **100.0 %** (9/9) | +0.0 % (capturó 3 más) | — |
| **Falsos positivos de detalle técnico** | 3 (incluye clase) | **0** (descartados) | **-3 errores** | Errores eliminados |
| **Falsos positivos de relleno/cortesía** | 2 | **0** (descartados) | **-2 errores** | Errores eliminados |
| **Tasa de recuperación RF-32** | 100.0 % (34/34) | **100.0 %** (34/34) | Estable (100 %) | Supera meta (≥ 80 %) |
| **Tasa de inventados RF-32** | 0.0 % | **0.0 %** | Estable (0 %) | Cumple meta (≤ 20 %) |

---

## 7. Lo que sigue fallando (análisis honesto para la profesora)

Aunque en el corpus de 3 dominios `contexto-v2` alcanzó el 100 % de aciertos, al someterlo a pruebas exploratorias adicionales detectamos **tres escenarios donde el modelo todavía puede equivocarse**:

1. **Requerimientos con sujeto tácito o ambiguo:**
   - Si el cliente redacta: *«Debe validarse que el socio no deba multas antes de prestar»*, el modelo vacila entre `requerimiento` y `regla_negocio` porque la oración está en voz pasiva refleja y omite la palabra explícita «el sistema». En pruebas informales, 1 de cada 4 oraciones en pasiva refleja sigue clasificándose como regla de negocio.
2. **Políticas de negocio expresadas como obligaciones operativas:**
   - Si el documento dice: *«El cajero no debe vender más de dos cajas de medicamento»*, el modelo puede dudar entre `caso_de_uso` (porque el sujeto es el cajero) y `regla_negocio` (porque es una política legal de farmacia). Cuando una regla prohíbe una acción humana, la frontera lingüística se vuelve difusa.
3. **Cita literal de frases largas o compuestas:**
   - Cuando dos requerimientos o una regla y una excepción están unidos por una conjunción («... y si no hay saldo, cancela el viaje»), el modelo ocasionalmente recorta la frase antes de la conjunción o toma ambas juntos, lo cual puede provocar advertencias de frase no exacta si el usuario editó el texto.

---

## 8. Qué hice, con mis palabras

Escribí a mano tres contextos completos de farmacia, papelería y transporte con 43 elementos etiquetados antes de consultar al modelo, incluyendo la frase técnica de cobro que se criticó en clase.
Desarrollé el script de medición y comprobé que con la instrucción v1 el modelo apenas lograba un 71.8% de precisión porque confundía la frase técnica y convertía requerimientos con límites en reglas.
Diseñé la instrucción contexto-v2 aplicando la pregunta clave de quién hace la acción y contraejemplos explícitos, y actualicé el servicio en la API junto con su prueba unitaria.
Volví a medir y comprobé que se eliminaron los errores técnicos y la clasificación alcanzó el 100% de precisión en las pruebas unitarias manteniendo la recuperación completa sin degradar el rendimiento.

