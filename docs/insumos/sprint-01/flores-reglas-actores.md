# SP1-A19 — Reglas de negocio y descripción de actores

**Responsable:** Mariana Flores López  
**Fecha de entrega:** 2026-09-26

## 2.2 Reglas de Negocio

Las reglas de negocio establecen las restricciones operativas, políticas y directrices funcionales que rigen el comportamiento del sistema Sentinels.

| ID | Regla de negocio | Descripción |
| :--- | :--- | :--- |
| RN-01 | Análisis exclusivo de Python | Sentinels únicamente analizará código Python. Si el proyecto contiene archivos de otros lenguajes, estos se identificarán como no analizados. |
| RN-02 | Clasificación de severidad | Cada hallazgo deberá tener exactamente un nivel de severidad: Crítica (vulnerabilidades de seguridad explotables), Alta (problemas probables de seguridad u oportunidades de optimización con impacto cuantificado), Media (infracciones de buenas prácticas que incrementan el costo de mantenimiento) o Baja (desviaciones de estilo). |
| RN-03 | Validación de recomendaciones | Una recomendación de código solo se marcará como validada cuando las pruebas realizadas en un entorno aislado sean satisfactorias. |
| RN-04 | Cuota de análisis | Cada análisis realizado consumirá una unidad de la cuota diaria del usuario. El administrador podrá configurar la cuota. |
| RN-05 | Propiedad de proyectos | Cada proyecto pertenecerá a un usuario. Únicamente el propietario y el administrador podrán consultar sus datos y reportes. |
| RN-06 | Transparencia del análisis | Cada reporte deberá indicar las reglas que fueron evaluadas durante el análisis. |
| RN-07 | Ciclo de Vida del Código Fuente | El código fuente cargado por el usuario se conservará en el almacenamiento persistente exclusivamente durante la vigencia del proyecto. Al ejecutar la eliminación del proyecto, el sistema borrará de manera definitiva tanto el código fuente como sus respectivos reportes históricos. |
| RN-08 | Opcionalidad del Contexto de Negocio | El usuario podrá proporcionar contexto en lenguaje natural. Si no lo proporciona, el análisis podrá realizarse y deberá indicarse que no se contó con dicho contexto. |

## 2.3 Descripción de Actores (SP1-A19)

A continuación, se definen los actores que interactúan de forma directa o indirecta con el sistema Sentinels, especificando su rol y responsabilidades dentro de la arquitectura conceptual.

### ACT-1 Desarrollador (Usuario)
* **Descripción:** Usuario principal del sistema, típicamente estudiante o desarrollador, interesado en obtener una revisión preliminar y diagnóstico automatizado de un proyecto desarrollado en Python.
* **Responsabilidades:** Registrarse e iniciar sesión de forma segura, registrar nuevos proyectos, cargar código mediante archivo ZIP, URL pública de GitHub o pegado directo, adjuntar contexto opcional en lenguaje natural, lanzar y supervisar análisis, revisar hallazgos, aceptar o descartar recomendaciones y exportar los reportes resultantes.
* **Interacción:** Acceso a través de la interfaz web mediante credenciales de autenticación (correo y contraseña), con visibilidad restringida exclusivamente a sus propios proyectos (RN-05).

### ACT-2 Administrador
* **Descripción:** Personal técnico o líder encargado de la supervisión operativa y parametrización general de la plataforma Sentinels.
* **Responsabilidades:** Gestionar las cuentas de usuario, configurar cuotas operativas (tamaño máximo de proyectos, número de análisis permitidos por día), encender o apagar reglas del motor de análisis, ajustar umbrales de complejidad, y seleccionar o configurar el proveedor y los topes de consumo del modelo de lenguaje.
* **Interacción:** Acceso mediante una sección de administración especializada en la aplicación web. Los ajustes realizados impactarán de manera global en los análisis posteriores.

### ACT-3 Motor de Análisis (Actor de Sistema)
* **Descripción:** Servicio interno del sistema responsable de ejecutar de forma asíncrona las tareas de procesamiento tras la solicitud de un análisis.
* **Responsabilidades:** Aplicar las reglas de análisis estático y herramientas externas, coordinar las solicitudes de explicación y propuestas de código al modelo de lenguaje, y gestionar el envío y ejecución de código en el entorno aislado.
* **Interacción:** Recibe las colas de análisis pendientes, procesa los flujos internos y devuelve resultados estructurados (hallazgos y recomendaciones), operando bajo la premisa de no ejecutar código del usuario fuera del entorno seguro (RNF-01).

### ACT-4 Proveedor del Modelo de Lenguaje (Actor Externo)
* **Descripción:** Servicio externo de inteligencia artificial contratado o integrado mediante API (cuya selección y parametrización define el equipo).
* **Responsabilidades:** Generar explicaciones en lenguaje natural para los hallazgos detectados, proponer fragmentos de código mejorado y asistir en la generación de pruebas unitarias.
* **Interacción:** Recibe fragmentos de código y contexto de negocio como entradas de datos respetando los topes de consumo establecidos (RNF-05). Sus respuestas se procesan estrictamente como sugerencias sujetas a validación técnica (RF-24).

### ACT-5 GitHub (Actor Externo)
* **Descripción:** Plataforma de control de versiones externa desde la cual se pueden clonar o descargar repositorios públicos.
* **Responsabilidades:** Proveer el contenido del código fuente de un repositorio cuando el usuario proporcione una URL pública válida.
* **Interacción:** El sistema interactúa con GitHub exclusivamente en modo de lectura para repositorios públicos, sin realizar modificaciones, publicaciones de cambios ni apertura de solicitudes de extracción.

### ACT-6 Revisor o Profesora
* **Descripción:** Rol académico o de auditoría con privilegios de consulta sobre los resultados y la trazabilidad del sistema.
* **Responsabilidades:** Inspeccionar los reportes emitidos, verificar el historial de ejecuciones y comprobar la correspondencia entre el comportamiento documentado del sistema y los resultados obtenidos en las evaluaciones.
* **Interacción:** Acceso de carácter consultivo a los reportes compartidos para fines de evaluación académica.