# SP10-A32 · Pruebas de funcionalidad · Diego González Hernández

Casos de uso: CU-05 (Lanzar un análisis (RF-07 a RF-18, RN-01, RN-04, RN-08, RNF-02)), CU-15 (Generar pruebas (RF-22, RN-09)) · **9 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/gonzalez/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T05.1 | P · Análisis completo | 28-nov 16:46 | Diego (Windows 11) | Pasa | Proyecto HOTEL-COPIA con su zip (8 archivos). Al presionar «Analizar código» se vieron las etapas en la misma pantalla (Subiendo, Revisando el archivo, Analizando 8 archivos, Listo) y al terminar se abrió el Tablero de hallazgos con el reporte: 55 hallazgos, 23 reglas evaluadas. [captura](capturas/gonzalez/T05.1-T05.2-despues.webp) | — |
| T05.2 | Postcondición · Cuota | 28-nov 16:46 | Diego (Windows 11) | Cambió la ficha | No existe una cuota de análisis en ninguna pantalla; la única cuota es la de consultas de IA. Antes de analizar HOTEL-COPIA decía «Consultas de IA hoy: 19 de 20» y después del análisis seguía en 19 de 20: analizar no gasta cuota. La ficha describe una cuota de análisis que el sistema no tiene (quedó fuera del alcance, LEEME del Sprint 10). [antes](capturas/gonzalez/T05.2-antes.webp) · [después](capturas/gonzalez/T05.1-T05.2-despues.webp) | Luis (decide si se corrige la ficha) |
| T05.3 | A1 · Con contexto y sin contexto | 28-nov 16:55 y 17:05 | Diego (Windows 11) | Falla | Con contexto: HOTEL-COPIA con `DOCUMENTACION.md` del Hotel guardado como contexto, analizado a las 16:55; 55 hallazgos (23 media, 32 baja). Sin contexto: «Hotel-sin contexto» con el mismo zip y sin contexto, analizado a las 17:05; los mismos 55 hallazgos (23 media, 32 baja). El análisis funciona sin contexto (RN-08), pero **en ninguna parte del tablero aparece «Este proyecto no tiene contexto; el análisis se hizo solo con el código»** (ese texto no existe en la web), y en el tablero no se ve en qué usó el análisis el contexto: los hallazgos son idénticos y el resumen de IA no lo menciona. [con](capturas/gonzalez/T05.3-con.webp) · [sin](capturas/gonzalez/T05.3-sin.webp) | Plataforma (falta el aviso «sin contexto» en el tablero o el reporte); Luis decide si en vez de eso se corrige la ficha |
| T05.4 | A2 · Servidor despertando |  |  |  |  |  |
| T05.5 | E1 · Cuota agotada | 28-nov 16:47 | Diego (Windows 11) | Cambió la ficha | En Administración solo se configura la «Cuota de consultas de IA» (consultas por día, 0 a 1000); no hay cuota de análisis, así que no se puede agotar ni aparece el mensaje «Llegaste a tu cuota diaria de análisis». [captura](capturas/gonzalez/T05.5.webp) | Luis (decide si se corrige la ficha) |
| T05.6 | E2 · Sin archivos analizables | 28-nov | Diego (Windows 11) | Cambió la ficha | Proyecto «Sin-py» con un zip que solo trae `README.md`. Al presionar «Analizar código» no se analiza nada: las etapas se detienen en «Analizando 0 archivos» y aparece «Lo que enviaste no se puede analizar: El proyecto no tiene archivos de Python para analizar.» El comportamiento es el esperado, pero el texto es otro y no dice «Sube código antes de lanzar un análisis». Debajo queda «Este proyecto todavía no se ha analizado. Sube el código en la página del proyecto y presiona «Analizar código»». **No hay botón ni enlace para subir código desde esa pantalla** (igual que en el Sprint 8). [captura](capturas/gonzalez/T05.6.webp) | Luis (decide si se corrige la ficha con el texto actual) |
| T05.7 | E3 · Error de conexión | 28-nov | Diego (Windows 11) | Pasa | En HOTEL-COPIA, con la pestaña Red de las herramientas del navegador en «Desconectado», se presionó «Analizar código». Las etapas se detuvieron en «Analizando los archivos» y apareció «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» con el botón «Reintentar». El proyecto y su análisis anterior (55 hallazgos) siguen en el tablero. [captura](capturas/gonzalez/T05.7.webp) | — |
| T15.1 | P · Buscar cómo generarlas | 28-nov | Diego (Windows 11) | Cambió la ficha | Se recorrió el tablero y el detalle de un hallazgo de HOTEL-COPIA (`tests	est_reservas.py:28`, código muerto). Las únicas acciones de IA son «Proponer alternativas» y «Explicar con IA»; no hay ninguna opción ni resultado para generar pruebas pytest marcadas [IA]. Igual que lo observado en el Sprint 8. [captura](capturas/gonzalez/T15.1.webp) | Luis (decide si se corrige la ficha o se pide la opción) |
| T15.2 | A · Sin aceptación | 28-nov | Diego (Windows 11) | No se pudo | El plan dice que se corre solo si T15.1 encontró la opción para generar pruebas; T15.1 no la encontró, así que no hay qué probar sin aceptación. Sin captura propia: la evidencia es la de T15.1. | — |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
|  |  |  |  |

## Qué hice, con mis palabras

(3 a 5 líneas tuyas)
