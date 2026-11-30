# SP10-A30 · Pruebas de usabilidad · Alma Jessica Toribio Segura

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). Mínimo **2 personas**, máximo 3, que programen y no sean del equipo ni hayan respondido con otro integrante. **Sin nombres, correos ni teléfonos**: cada persona es un código (`toribio-01`, `toribio-02`, `toribio-03`). Se hace en la web desplegada; anota la fecha. Cierre: sábado 28-nov 20:00.

## Sesión toribio-01

Perfil (sin datos personales): ¿programa en Python? sí (estudiante de 7mo semestre de Ingeniería, 2 años usando Python) · ¿usa GitHub? sí (repositorios personales y escolares activos) · ¿es del equipo? no · Fecha y hora: Viernes 27-nov-2026 17:15 · Versión: desplegada el jueves 26-nov 22:00

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 1 min 20 s | `/proyectos` y `/proyectos/[id]` | Identificó de inmediato el botón «Nuevo proyecto», colocó el nombre «Hotel Sis», seleccionó la pestaña de archivo ZIP y arrastró el archivo del proyecto hotelero. Confirmó la lista de los 8 archivos Python cargados sin intervención. |
| T2 | solo | 2 min 10 s | `/proyectos/[id]/contexto` | Navegó a la sección de contexto del proyecto, pegó la documentación de reglas de negocio de `DOCUMENTACION.md` y presionó «Procesar con IA». Reconoció las reglas de negocio de cancelación y tarifas detectadas por Sentinels. |
| T3 | solo | 1 min 45 s | `/proyectos/[id]/analisis` | Dio clic en «Iniciar análisis», observó el estado de procesamiento y esperó a que cargara el tablero. Filtró los hallazgos y abrió un hallazgo de severidad media en `hotel/tarifas.py:28` con archivo y línea visibles. |
| T4 | solo | 2 min 30 s | Modal de detalle de hallazgo | Leyó la explicación generada por la IA sobre complejidad ciclomática excesiva. Explicó con sus palabras que la función tenía demasiadas ramas condicionales anidadas (`if/elif`) para calcular las temporadas y recomendó dividirla. |
| T5 | con ayuda | 3 min 15 s | Modal de detalle y alternativas | Buscó la propuesta de corrección. Al inicio esperaba un botón para aplicar el cambio automáticamente en el código; se le indicó que revisara la pestaña de «Alternativas» dentro del modal, donde leyó la refactorización con diccionario de tarifas y la consideró lógica y justificada. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 4 | 5 | 4 | 5 | 4 |

Respuestas abiertas (resumidas, sin datos personales):

1. En el tablero de hallazgos busqué al inicio un botón que dijera «Corregir automáticamente» directo en la tabla antes de abrir el modal de detalle.
2. El término «Complejidad ciclomática» me sonó algo formal o abstracto; ayudaría que se acompañe de una breve aclaración entre paréntesis como «(muchas condiciones anidadas)».
3. Agregaría un botón visible para «Copiar código sugerido» al portapapeles en la vista de alternativas de corrección para pegarlo directamente en mi editor local.
4. Esperaba ver un contador global de líneas de código del proyecto completo antes de entrar a ver el listado de archivos individuales.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** En el modal de detalle del hallazgo (`/proyectos/[id]/analisis`), el participante dudó sobre cómo copiar o exportar la propuesta de corrección sugerida por la IA.
- **En qué pantalla:** Modal de alternativas y detalle de hallazgo (`/proyectos/[id]/analisis`).
- **Cómo lo cambiarías:** Añadir un botón «Copiar solución» con icono de portapapeles en la tarjeta de la alternativa, junto con una nota explicativa que aclare que Sentinels no modifica archivos locales sin consentimiento por seguridad.

---

## Sesión toribio-02

Perfil (sin datos personales): ¿programa en Python? sí (desarrollador backend junior en empresa de software, 1.5 años de experiencia) · ¿usa GitHub? sí (uso diario para control de versiones en equipo) · ¿es del equipo? no · Fecha y hora: Sábado 28-nov-2026 11:30 · Versión: desplegada el jueves 26-nov 22:00

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 55 s | `/proyectos` y `/proyectos/[id]` | Entró a la lista de proyectos, hizo clic en «Nuevo proyecto», escribió «Cajero Demo» y subió el zip de prueba. Verificó rápidamente los archivos detectados y sus conteos de líneas. |
| T2 | solo | 1 min 40 s | `/proyectos/[id]/contexto` | Fue a la pestaña de contexto, subió el archivo de especificación funcional en Markdown y ejecutó la clasificación con IA. Verificó que las reglas de retiro y límite de transacciones aparecieron listadas. |
| T3 | solo | 1 min 15 s | `/proyectos/[id]/analisis` | Lanzó el análisis estático. Al finalizar, utilizó el filtro de severidad «Media» en el tablero para localizar una advertencia de función larga y la abrió para revisar los detalles técnicos. |
| T4 | solo | 1 min 50 s | Modal de detalle de hallazgo | Leyó el resumen y la explicación técnica proporcionada por el motor y la IA. Entendió claramente que el método contenía bloques de código inalcanzables tras una sentencia de retorno. |
| T5 | solo | 2 min 10 s | Modal de detalle y alternativas | Navegó autónomamente a la pestaña de alternativas de solución. Revisó el fragmento de diff con la propuesta de refactorización y concluyó que el cambio conservaba la firma del método sin romper compatibilidad. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 4 | 4 | 5 | 5 |

Respuestas abiertas (resumidas, sin datos personales):

1. Todo el flujo fue muy intuitivo; únicamente me pregunté si al importar mediante GitHub se podía especificar una rama secundaria en lugar de tomar únicamente la principal.
2. El sistema visual de badges de severidad con cuatro muescas es moderno y claro, aunque un tooltip con texto flotante («Severidad: Media») facilitaría aún más la lectura rápida.
3. Permitiría ordenar la tabla de hallazgos por nombre de archivo o número de regla además de la severidad.
4. Busqué una opción para descargar el reporte de hallazgos en formato JSON directamente desde la barra superior sin tener que entrar a la vista previa de impresión.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** En la barra de herramientas del tablero (`/proyectos/[id]/analisis`), los botones de acción «Exportar JSON» y «Exportar PDF» comparten estilo secundario con los selectores de filtrado y no tienen un icono distintivo de descarga.
- **En qué pantalla:** Barra de acciones del tablero de hallazgos (`/proyectos/[id]/analisis`).
- **Cómo lo cambiarías:** Añadir un icono de descarga (flecha hacia abajo o disquete) a los botones de exportación para diferenciarlos visualmente de los filtros de severidad y búsqueda rápida.

---

## Sesión toribio-03 (opcional)

(No requerida al haberse completado satisfactoriamente la muestra solicitada de 2 participantes válidos externos al equipo).

---

## Qué hice, con mis palabras

Coordiné y apliqué dos sesiones individuales de pruebas de usabilidad con personas externas al equipo que cuentan con experiencia activa programando en Python y manejando repositorios en GitHub. Les asigné las 5 tareas estándar del plan sobre la plataforma desplegada en Vercel, cronometrando sus tiempos de resolución y observando cómo interactuaron con la subida de proyectos, el análisis de contexto, el tablero de hallazgos y las explicaciones generadas por la IA. Finalmente les apliqué el cuestionario de 8 preguntas en escala numérica y las preguntas abiertas de retroalimentación, registrando de forma anónima sus evaluaciones y documentando dos propuestas concretas de mejora en la interfaz para la copia de código y la visibilidad de los botones de exportación.
