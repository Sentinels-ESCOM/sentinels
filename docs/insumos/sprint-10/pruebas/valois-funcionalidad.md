# SP10-A31 · Pruebas de funcionalidad · Juan José Valois Domínguez

Casos de uso: CU-06 (Consultar el tablero y el detalle de un hallazgo (RF-25, RN-02, RN-03, RN-06)) · **11 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/valois/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T06.1 | P · Abrir el tablero | 28-nov 20:37 | laptop de Juan José, Windows 11, Opera GX | **Pasa** | HOTEL-COPIA (análisis de las 19:31): resumen con conteos por severidad (0 crítica, 0 alta, 23 media, 33 baja) y por eje (56 buenas prácticas, 0 seguridad, 0 optimización); lista con severidad, archivo:línea, hallazgo, regla y tipo; «Reglas evaluadas (23)» al final ([T06.1](capturas/valois/T06.1.jpg), [T06.1-2](capturas/valois/T06.1-2.jpg)) | — |
| T06.2 | P · Detalle de un hallazgo | 28-nov 20:39 | laptop de Juan José, Windows 11, Opera GX | **Pasa** | Al seleccionar `demo.py:19` se abre «Detalle del hallazgo» junto a la lista (que sigue a la vista): severidad Media, regla `funcion-larga`, RF-10, instrumento, versión del motor, estado y mensaje, con los botones «Proponer alternativas» y «Explicar con IA». La explicación y el diff se piden con esos botones; no aparecen en la captura ([T06.2](capturas/valois/T06.2.jpg)) | — |
| T06.3 | A · Sin hallazgos | 28-nov 20:46 | laptop de Juan José, Windows 11, Opera GX | **Cambió la ficha** | LIMPIO (análisis de las 20:46): 0 hallazgos en todos los ejes. La lista dice «Ningún hallazgo coincide con los filtros y la búsqueda.» con «Quitar filtros», no «Este análisis no tiene hallazgos registrados.» ([T06.3](capturas/valois/T06.3.jpg)) | Francisco (ficha) |
| T06.4 | E1 · Reporte no disponible | 28-nov 21:06 | laptop de Juan José, Windows 11, Opera GX | **Cambió la ficha** | Sin conexión simulado bloqueando el dominio de la API en DevTools («Block request domain», `*://sentinels-gaa7.onrender.com`); con «Offline» en todo el navegador sale la página de error del navegador, no la de Sentinels. Con la API bloqueada, el tablero dice «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» con «Reintentar», no el texto de la ficha ([T06.4](capturas/valois/T06.4.jpg)) | Francisco (ficha) |
| T06.5 | E2 · Detalle no disponible | 28-nov 21:09 | laptop de Juan José, Windows 11, Opera GX | **Cambió la ficha** | Con el tablero ya cargado y la API bloqueada (o el navegador sin conexión), los hallazgos se abren sin problema: el detalle ya viene con la lista y no se vuelve a pedir a la API, así que no aparece «No se pudo cargar el detalle de este hallazgo…» ([T06.5](capturas/valois/T06.5.jpg)) | Francisco (ficha) |
| T06.6 | Corrección del motor · Import sin uso (RF-09) | 28-nov 21:12 | laptop de Juan José, Windows 11, Opera GX | **Pasa** | HOTEL-COPIA: `hotel/cancelaciones.py:3`, Baja, regla `ruff F401`, RF-09, instrumento ruff 0.15.1, detectado por regla, «`os` imported but unused» ([T06.6](capturas/valois/T06.6.jpg)) | — |
| T06.7 | Corrección del motor · `eval` sobre `input()` (RF-13) | 28-nov 21:16 | laptop de Juan José, Windows 11, Opera GX | **Pasa** | PELIGROS (análisis de las 21:14): `consola.py:9`, la línea de `leer()` con `eval(input(...))`: **Crítica**, `regla propia eval-dato-externo`, RF-13, «eval() recibe un dato de afuera» ([T06.7](capturas/valois/T06.7.jpg)) | — |
| T06.8 | Corrección del motor · `eval` de un valor fijo (RF-13) | 28-nov 21:19 | laptop de Juan José, Windows 11, Opera GX | **Falla** | PELIGROS tiene solo **2** hallazgos (`consola.py:9` crítica y `consola.py:4` alta). **No hay hallazgo de `fijo()`** (`eval("2 + 3")`, línea 14), ni con severidad baja ni con otra ([T06.8](capturas/valois/T06.8.jpg)) | Mauricio (motor) |
| T06.9 | Corrección del motor · Secreto (RF-15) | 28-nov 21:19 | laptop de Juan José, Windows 11, Opera GX | **Pasa** | `consola.py:4`, **Alta**, `regla propia cadena-al-azar`, RF-15: «cadena de alta entropía asignada a CLAVE_ADMIN: Zq7x\*\*\*\*…sA»; el valor sale oculto. Misma captura que T06.8 ([T06.8](capturas/valois/T06.8.jpg)) | — |
| T06.10 | Corrección del motor · Dependencia vulnerable (RF-17) | 28-nov 21:26 | laptop de Juan José, Windows 11, Opera GX | **Falla** | DEPENDENCIA (`requirements.txt` con `PyYAML==5.3`): 0 hallazgos en todos los ejes; con el filtro Seguridad y la búsqueda «CVE», «Ningún hallazgo coincide». Entre las «Reglas evaluadas (23)» no hay ninguna de dependencias. No aparece ningún identificador CVE ni GHSA ([T06.10](capturas/valois/T06.10.jpg)) | Mauricio (motor) |
| T06.11 | Corrección del motor · Sin falsos positivos | 28-nov 21:30 | laptop de Juan José, Windows 11, Opera GX | **Falla** | HOTEL original: 0 de seguridad y ningún `ruff F401` (en «Por regla» solo hay D103 23, codigo-muerto 22, E501 9 y funcion-larga 1). Pero los 22 de `regla propia codigo-muerto` dicen que la fixture `hotel` y las funciones `test_*` de `tests/` «no se llaman en ningún lugar del proyecto», y sí se usan: las corre pytest. No todo hallazgo de otro eje existe de verdad (falso positivo conocido, PA-036.5) ([T06.11-1](capturas/valois/T06.11-1.jpg), [T06.11-2](capturas/valois/T06.11-2.jpg)) | Mauricio (motor, SP10-A01.1) |

Fecha y hora: la de cada captura (los análisis del tablero lo confirman: HOTEL-COPIA 19:31, LIMPIO 20:46, PELIGROS 21:14). Resumen: **5 Pasa · 3 Cambió la ficha · 3 Falla · 0 No se pudo**.

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
| (lunes 30-nov, 16:00 a 20:00) | | | Se re-prueban T06.3, T06.4, T06.5, T06.8, T06.10 y T06.11 |

## Qué hice, con mis palabras

11 pruebas de funcionalidad con 5 proyectos de los tableros de hallazgos para encontrar diferentes tipos de hallazgos y comprobar que el motor funciona bien y la pagina tambien responde bien anter algunas peticiones bajo ciertas condiciones de conexión
