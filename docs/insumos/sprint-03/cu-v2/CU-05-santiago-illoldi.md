# SP3-A23 · Ficha v2 de CU-05 «Lanzar un análisis»

> Recibida por WhatsApp el sáb 10-oct 07:49 (Francisco Javier Santiago Illoldi) y subida por Fer a su nombre, como permite el LEEME
> («si esa semana no puedes usar git, mándaselo a Fer»). El coordinador la pasó a la **plantilla final del vie 9-oct 16:49** (la
> recibida seguía la del jueves) y corrigió dos datos que se le avisaron al autor el mismo día: el mensaje de cuota («actualiza tu plan»
> no existe en Sentinels) y el nombre de la pantalla (los mockups 2 y 3 de Maybe sí existen). El contenido es del autor.

**Autor del caso de uso:** Francisco Javier Santiago Illoldi
**Objetivo del caso de uso:** Que el desarrollador ponga en marcha el análisis del código que ya cargó en un proyecto, respetando su cuota diaria, y vea el avance hasta que exista un reporte de hallazgos.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Motor de análisis. |
| **Precondiciones** | El Desarrollador inició sesión, cargó código en un proyecto (CU-03) y no ha agotado su cuota diaria de análisis (RN-04). |
| **Flujos alternos** | **[A] Con contexto adjunto:** si el proyecto tiene contexto en lenguaje natural (CU-04), el sistema lo envía al motor junto con el código; si no lo tiene, el análisis corre igual y el reporte indica «Este proyecto no tiene contexto; el análisis se hizo solo con el código» (RN-08). |
| **Excepciones** | **[E1] Cuota agotada:** el sistema no inicia el análisis y muestra el mensaje: *"Llegaste a tu cuota diaria de análisis. Podrás lanzar otro mañana."* (RN-04). **[E2] Sin archivos analizables:** si el proyecto no tiene ningún archivo `.py`, el sistema no inicia el análisis y muestra: *"Este proyecto no tiene archivos Python que analizar. Sube código antes de lanzar un análisis."* (RN-01). |
| **Postcondición** | Existe un reporte del análisis con sus hallazgos y recomendaciones, y la cuota diaria del usuario bajó en una unidad. |
| **RF/RN que cubre** | RF-07 a RF-18 (las reglas que ejecuta el análisis); RN-01, RN-04, RN-08; RNF-02 (el usuario ve el progreso). |
| **Pantalla o mockup** | Pantalla 2: Subir código + contexto (botón «Iniciar Análisis») y Pantalla 3: Tablero de hallazgos (mockups de Maybe, Sprint 2). |

### Flujo Principal
1. El Desarrollador, en la **Pantalla 2: Subir código + contexto**, selecciona el botón «Iniciar Análisis».
2. El sistema verifica la cuota diaria del usuario (RN-04). [E1]
3. El sistema verifica que el proyecto tenga archivos `.py` cargados. [E2]
4. El sistema envía el código (y el contexto, si existe [A]) al Motor de análisis.
5. El Motor de análisis procesa el código: ejecuta las herramientas estáticas y, si el usuario aceptó el envío (RN-09), consulta al modelo de lenguaje.
6. El sistema muestra el progreso del análisis al Desarrollador en la misma **Pantalla 2**.
7. Al terminar, el sistema abre la **Pantalla 3: Tablero de hallazgos** con el reporte generado.
