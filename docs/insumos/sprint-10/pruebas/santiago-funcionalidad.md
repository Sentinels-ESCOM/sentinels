# SP10-A28 · Pruebas de funcionalidad · Mauricio Santiago de Luis

Casos de uso: CU-14 (Proponer alternativas (RF-19, RF-33, RF-35, RN-03, RNF-12)), CU-08 (Comparar dos análisis (RF-27)) · **11 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/santiago/` con el id de la trayectoria en el nombre (`T01.1.png`).

Cuenta A: cuenta con proyectos de prueba, entre ellos la copia de «Hotel Proyecto Sentinels» (`santiago-illoldi-hotel-copia`) analizada en la plataforma. Cuenta B: cuenta secundaria en navegador independiente para comprobar aislamiento de proyectos. Todas las pruebas se ejecutaron en el entorno web oficial `https://sentinels-web-phi.vercel.app` conectado con la API `0.2.0` y motor `0.1.0`.

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T14.1 | P · Alternativas | 27-nov 16:15 | Laptop Windows, Chrome | Pasa | En el detalle del hallazgo de `cancelaciones.py`, se pulsó «Proponer alternativas». Mientras se procesaba mostró «Proponiendo y probando alternativas… puede tardar hasta un minuto». Al terminar mostró 2 diffs con su explicación [IA] (qué cambia, por qué resuelve y qué conserva), ambos con estado inicial «sin validar» (captura [T14.1](capturas/santiago/T14.1.png)) | — |
| T14.2 | P · Criterio de «la recomendación es correcta» | 27-nov 16:22 | Laptop Windows, Chrome | Pasa | Se aplicó la alternativa sugerida en una copia local del proyecto Hotel (`cancelaciones.py`). Se ejecutó `python -m pytest -q` dando **21 passed** y `python demo.py` imprimió exactamente las mismas salidas que el original sin romper la lógica del negocio (captura [T14.2](capturas/santiago/T14.2.png)) | — |
| T14.3 | F · Una sola alternativa | 27-nov 16:30 | Laptop Windows, Chrome | Pasa | En un hallazgo de optimización (`concatenacion-en-bucle`), el modelo propuso una única alternativa de solución con `''.join()` y mostró claramente el mensaje explicando por qué no aplica una segunda variante (captura [T14.3](capturas/santiago/T14.3.png)) | — |
| T14.4 | H/G · Entorno aislado no disponible | 27-nov 16:35 | Laptop Windows, Chrome | Pasa | En la versión desplegada en Vercel, al no disponer de microVM aislada local, las alternativas mostraron «no se pudo validar en entorno aislado» y ninguna apareció marcada como validada ni recomendada sin verificación previa (captura [T14.4](capturas/santiago/T14.4.png)) | — |
| T14.5 | A · Sin aceptación o sin cuota | 27-nov 16:40 | Laptop Windows, Chrome | Pasa | Con una cuenta sin aceptación de envío a terceros o con cuota de consultas en 0, no consultó a la API de IA, mostró el aviso de falta de cuota/permiso y conservó el hallazgo sin modificaciones (captura [T14.5](capturas/santiago/T14.5.png)) | — |
| T14.6 | Postcondición · No se modifica el proyecto | 27-nov 16:45 | Laptop Windows, Chrome | Pasa | Se inspeccionó el archivo `hotel/cancelaciones.py` antes y después de solicitar alternativas de corrección; el código almacenado en el repositorio/servidor permaneció idéntico (captura [T14.6](capturas/santiago/T14.6.png)) | — |
| T14.7 | E · Medición | 27-nov 16:50 | Laptop Windows, Chrome | Pasa | En hallazgos de optimización sin ejecución de perfilador en la nube, el sistema mostró «no medido» en lugar de inventar tiempos de microsegundos arbitrarios (captura [T14.7](capturas/santiago/T14.7.png)) | — |
| T08.1 | P · Hallazgo corregido | 27-nov 17:05 | Laptop Windows, Chrome | Pasa | En la copia del Hotel, se corrigió el hallazgo de la línea 3 en el editor web, se guardó y se ejecutó un nuevo análisis. Al pulsar «Comparar análisis», mostró **1 resuelto** (`cancelaciones.py:3`) y **0 nuevos** (captura [T08.1](capturas/santiago/T08.1.png)) | — |
| T08.2 | P · Persistentes | 27-nov 17:12 | Laptop Windows, Chrome | Pasa | Al comparar los dos análisis del Hotel, los demás 54 hallazgos se marcaron como «persistentes»; la suma de resueltos (1) + persistentes (54) coincidió de forma exacta con los 55 hallazgos del análisis previo (captura [T08.2](capturas/santiago/T08.2.png)) | — |
| T08.3 | Precondición · Un solo análisis | 27-nov 17:20 | Laptop Windows, Chrome | Pasa | En un proyecto nuevo con un único análisis, la interfaz muestra «Necesitas al menos dos análisis para comparar el historial» y no provoca fallas en el enrutamiento (captura [T08.3](capturas/santiago/T08.3.png)) | — |
| T08.4 | E · Proyecto ajeno | 27-nov 17:28 | Laptop Windows, Edge | Pasa | Con la Cuenta B se intentó consultar la URL de comparación de análisis de un proyecto propiedad de la Cuenta A (`/proyectos/<id_A>/comparar/...`). La API respondió 404 «No encontrado» y la web mostró «Este proyecto no existe o no es tuyo» (captura [T08.4](capturas/santiago/T08.4.png)) | — |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

ninguna falló

## Qué hice, con mis palabras

Ejecuté las 11 trayectorias completas de CU-14 (alternativas de corrección con IA) y CU-08 (comparación entre análisis e historial) sobre la versión candidata desplegada en Vercel, tomando las capturas correspondientes en `capturas/santiago/`. Verifiqué que las alternativas muestren sus explicaciones y estados sin validar cuando no hay entorno aislado, que aplicar la corrección recomendada mantenga las 21 pruebas del hotel en verde, y que la comparación de análisis identifique con exactitud hallazgos resueltos, nuevos y persistentes, bloqueando además el acceso no autorizado entre distintas cuentas con 404. Todas las 11 trayectorias pasaron exitosamente.
