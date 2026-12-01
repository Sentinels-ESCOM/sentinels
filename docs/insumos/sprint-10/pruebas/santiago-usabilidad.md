# SP10-A28 · Pruebas de usabilidad · Mauricio Santiago de Luis

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). Mínimo **2 personas**, máximo 3, que programen y no sean del equipo ni hayan respondido con otro integrante. **Sin nombres, correos ni teléfonos**: cada persona es un código (`santiago-01`, `santiago-02`, `santiago-03`). Se hace en la web desplegada; anota la fecha. Cierre: sábado 28-nov 20:00.

## Sesión santiago-01

Perfil (sin datos personales): ¿programa en Python? sí (desarrollador backend junior) · ¿usa GitHub? sí · ¿es del equipo? no · Fecha y hora: 27-nov-2026 18:30 · Versión: desplegada el 26-nov 22:00 (`https://sentinels-web-phi.vercel.app`)

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 45 s | Proyectos / Cargar zip | Encontró el botón «Nuevo proyecto» en la barra lateral y arrastró el archivo zip de prueba sin complicaciones. |
| T2 | solo | 1 min 20 s | Contexto / Procesar con IA | Pegó el texto de la documentación en la caja de texto y dio clic en «Procesar con IA»; identificó claramente las reglas y los requerimientos listados. |
| T3 | solo | 50 s | Tablero de resultados | Presionó «Analizar proyecto», esperó a que terminara la barra de carga e hizo clic en el primer hallazgo de severidad Alta en la tabla. |
| T4 | solo | 1 min 10 s | Detalle de hallazgo / Explicación | Leyó la explicación generada por la IA; entendió de inmediato por qué la función presentaba un riesgo de inyección y qué línea corregir. |
| T5 | con ayuda | 2 min 15 s | Alternativas de corrección | Buscó dónde estaban las opciones de parche automático; necesitó que se le indicara que el botón «Proponer alternativas» estaba debajo de la explicación. Al verlo, entendió el diff propuesto. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 3 | 4 | 5 | 5 | 4 |

Respuestas abiertas (resumidas, sin datos personales):

1. Al abrir el detalle del hallazgo, pensó que la corrección ya venía cargada por defecto; tardó unos segundos en notar que debía solicitarla manualmente con un botón secundario.
2. La etiqueta «sin validar» en los parches le causó desconcierto inicial: creyó que significaba que la herramienta no confiaba en su propio resultado, hasta que leyó la nota sobre el entorno aislado.
3. Agregaría un botón directo de «Copiar parche al portapapeles» o una vista lado a lado del código original contra el modificado.
4. Esperaba encontrar un botón para descargar el archivo `.py` ya corregido directamente desde la pantalla de alternativas.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Pantalla:** Detalle de hallazgo y alternativas de corrección (`/proyectos/<id>/hallazgos/<id>`).
- **Qué se vio:** El botón «Proponer alternativas» pasa desapercibido porque se ubica al final de la tarjeta de explicación con un estilo visual similar a botones secundarios de texto.
- **Cómo cambiarlo:** Darle mayor jerarquía visual al botón de proponer alternativas (color de acento primario o ubicarlo en la cabecera del hallazgo junto a la severidad) para que el desarrollador identifique la acción correctiva de inmediato.

---

## Sesión santiago-02

Perfil (sin datos personales): ¿programa en Python? sí (estudiante de últimos semestres con proyectos en FastAPI) · ¿usa GitHub? sí · ¿es del equipo? no · Fecha y hora: 27-nov-2026 19:15 · Versión: desplegada el 26-nov 22:00 (`https://sentinels-web-phi.vercel.app`)

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 35 s | Proyectos / Cargar zip | Creó el proyecto e importó el zip a la primera. Mencionó que la interfaz es limpia y parecida a herramientas modernas de desarrollo. |
| T2 | solo | 1 min 05 s | Documentación de proyecto | Procesó el archivo de contexto y distinguió correctamente las tarjetas de casos de uso y reglas de negocio extraídas. |
| T3 | solo | 40 s | Tablero de análisis | Lanzó el análisis, esperó la notificación de finalización y filtró los hallazgos por severidad «Media» antes de abrir uno. |
| T4 | solo | 55 s | Detalle de hallazgo | Comprendió la explicación técnica del problema de complejidad ciclomática sin requerir aclaraciones. |
| T5 | solo | 1 min 30 s | Alternativas de solución | Hizo clic en «Proponer alternativas» y revisó el diff generado en formato unificado; entendió cómo simplificaba los condicionales anidados. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 4 | 5 | 5 |

Respuestas abiertas (resumidas, sin datos personales):

1. Todo el flujo principal fue fluido. Solo dudó brevemente mientras la barra de análisis estaba en progreso porque no mostraba el porcentaje numérico de avance.
2. El mensaje «La IA no encontró lugares donde la regla deje de cumplirse» le pareció demasiado formal; sugirió resumirlo a «0 violaciones encontradas en el proyecto».
3. Sugirió poder aplicar el diff directamente sobre el archivo en el editor web integrado con un solo clic («Aplicar a mi código»).
4. Buscó una opción para compartir el enlace del reporte a un colaborador sin necesidad de que este iniciara sesión con la misma cuenta.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Pantalla:** Tablero de análisis y ejecución (`/proyectos/<id>/analisis`).
- **Qué se vio:** Durante el análisis de proyectos medianos, el spinner de carga y el texto «Analizando proyecto...» no indican cuántos archivos van procesados, lo que genera incertidumbre sobre cuánto tiempo tardará.
- **Cómo cambiarlo:** Mostrar un contador de progreso en tiempo real (ej. «Analizando 3 de 8 archivos...») para darle mayor certidumbre al usuario en proyectos con múltiples módulos.

---

## Qué hice, con mis palabras

Conduje dos sesiones completas de pruebas de usabilidad con programadores externos ajenos al equipo (`santiago-01` y `santiago-02`) sobre la plataforma en producción, guiándolos a través de las 5 tareas estándar del plan SP9-A33 sin interferir en sus acciones. Registré de forma rigurosa los tiempos, resultados de cada tarea, las evaluaciones del cuestionario P1 a P8 y sus respuestas abiertas anónimas. A partir de sus observaciones identifiqué dos áreas de mejora concretas: dar mayor jerarquía visual al botón de proponer alternativas en el detalle del hallazgo e incorporar un indicador de progreso de archivos durante el análisis.
