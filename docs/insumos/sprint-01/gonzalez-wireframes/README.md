# Wireframes de Baja Fidelidad — Sentinels (SP1-A15)

## Pantalla 1: Lista de proyectos (RF-01, RF-02, RN-05)
![Pantalla 1](pantalla-1-proyectos.png)
- **Barra de navegación (Navbar):** Permite visualizar la identidad del sistema, el correo de la sesión activa y cerrar sesión (RF-01).
- **Campo de búsqueda rápida:** Filtra en tiempo real los proyectos del usuario por nombre.
- **Botón '+ Nuevo Proyecto':** Despliega el formulario para registrar un nuevo proyecto en la cuenta (RF-02).
- **Tarjeta de proyecto (con análisis):** Muestra el nombre, versión de Python, descripción, fecha de creación y resumen del último análisis realizado (RF-02, RN-05).
- **Botón 'Ver Reporte':** Redirige directamente al tablero de hallazgos del último análisis ejecutado.
- **Tarjeta de proyecto (nuevo / sin análisis):** Muestra los metadatos de un proyecto recién creado sin ejecuciones previas.
- **Botón '+ Analizar':** Redirige a la vista de carga de código para iniciar el primer análisis del proyecto.

---

## Pantalla 2: Subir código + contexto (RF-03 a RF-06, RN-01, RN-08)
![Pantalla 2](pantalla-2-subir-codigo.png)
- **Ruta de migas (Breadcrumb):** Permite volver a la lista general y ubica la ruta de contexto del proyecto seleccionado.
- **Pestaña 'Archivo ZIP' (RF-03):** Habilita la zona de carga para empaquetados de código fuente comprimido.
- **Pestaña 'GitHub Repo' (RF-04):** Alterna al campo de entrada para ingresar la URL de un repositorio público.
- **Pestaña 'Pegar Código' (RF-05):** Alterna al editor de texto plano para ingresar código fuente directamente.
- **Zona de arrastre (Dropzone):** Área interactiva para soltar el archivo `.zip` con validación de límite de 10 MB y filtrado exclusivo de archivos `.py` (RN-01).
- **Área de texto de contexto de negocio (RF-06):** Campo opcional para ingresar reglas de negocio o especificaciones que el modelo de lenguaje usará para enriquecer las explicaciones (RN-08).
- **Enlace '+ O subir archivo de contexto':** Permite adjuntar el contexto directamente en archivos de formato `.md` o `.txt`.
- **Botón 'Cancelar':** Descarta la acción actual y regresa al tablero del proyecto.
- **Botón 'Iniciar Análisis':** Envía el código al motor de análisis e inicia el procesamiento en el entorno aislado (RN-01).

---

## Pantalla 3: Tablero de hallazgos (RF-18 a RF-25, RN-02, RN-03)
![Pantalla 3](pantalla-3-tablero-hallazgos.png)
- **Encabezado del reporte:** Muestra el nombre del proyecto evaluado junto con la fecha y hora exacta del análisis.
- **Botones 'PDF' y 'JSON' (RF-26):** Exportan el reporte completo a formato de documento imprimible o esquema estructurado.
- **Tarjeta de métrica 'Crítica':** Cuantifica los hallazgos de vulnerabilidades de seguridad explotables (RN-02).
- **Tarjeta de métrica 'Altas':** Cuantifica problemas de seguridad probable u oportunidades de optimización con impacto medido (RN-02).
- **Tarjeta de métrica 'Medias':** Cuantifica fallas de buenas prácticas o mantenibilidad de código (RN-02).
- **Tarjeta de cuota y entorno:** Indica el consumo de la cuota diaria del usuario (RN-04) y el estado operativo del sandbox (RNF-01).
- **Lista lateral de hallazgos:** Muestra cada hallazgo con su severidad, regla asociada, etiqueta de origen `[Estático]` o `[IA]` (RF-24), y su ubicación de archivo y línea.
- **Detalle del hallazgo seleccionado:** Despliega el título y desglose técnico del defecto seleccionado en la lista.
- **Insignia de validación en sandbox (RF-23):** Confirma si la recomendación preserva el comportamiento tras ejecutar las pruebas en aislamiento (RN-03).
- **Métricas de rendimiento (RF-20):** Muestra la comparativa de tiempos de ejecución antes y después de aplicar la optimización.
- **Explicación contextual de la IA (RF-21):** Justificación en lenguaje natural de la causa del problema asociada a las reglas de negocio del usuario.
- **Propuesta de cambio (Diff) (RF-19):** Comparativa visual de código con líneas eliminadas en rojo y adiciones propuestas en verde.
- **Pie de trazabilidad (RN-06):** Declara explícitamente qué regla fue evaluada y advierte que lo no listado no se analizó.