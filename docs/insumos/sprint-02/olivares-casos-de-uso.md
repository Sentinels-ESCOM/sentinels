Fichas de Casos de Uso (CU-01 a CU-11)

CU-01: Registrarse, iniciar sesión y recuperar contraseña  
Actor: Desarrollador, Administrador  
Precondición: El usuario tiene una dirección de correo electrónico válida.  
Flujo principal:  
El usuario accede a la pantalla de inicio.  
El usuario selecciona la opción de registro o inicio de sesión.  
El usuario ingresa sus credenciales (correo y contraseña).  
El sistema valida las credenciales.  
El sistema permite el acceso a la plataforma.  
Flujos alternos:  
Recuperar contraseña: El usuario selecciona "Olvidé mi contraseña", ingresa su correo, y el sistema envía un enlace de recuperación.  
Credenciales inválidas: El sistema muestra un mensaje de error y permite intentar de nuevo.  
Postcondición: El usuario ha iniciado sesión y tiene acceso a sus funciones correspondientes.  
RF: RF-01, RF-30

CU-02: Gestionar proyectos (crear, borrar)  
Actor: Desarrollador  
Precondición: El Desarrollador ha iniciado sesión.  
Flujo principal:  
El Desarrollador accede a la lista de proyectos.  
El Desarrollador selecciona "Nuevo Proyecto".  
El Desarrollador ingresa el nombre y la descripción.  
El sistema crea el proyecto y lo muestra en la lista.  
Flujos alternos:  
Borrar proyecto: El Desarrollador selecciona un proyecto existente y elige la opción de borrar. El sistema solicita confirmación, elimina el proyecto (junto con su código y reportes) y actualiza la lista.  
Postcondición: La lista de proyectos se actualiza con la creación o eliminación del proyecto.  
RF: RF-02, RF-29

CU-03: Cargar código (zip, GitHub, pegado)  
Actor: Desarrollador, GitHub (actor externo)  
Precondición: El Desarrollador ha creado un proyecto y está en la pantalla de carga.  
Flujo principal:  
El Desarrollador selecciona el origen del código (zip, GitHub o pegado directo).  
El Desarrollador proporciona el archivo, la URL o el texto del código.  
El sistema valida la entrada (tamaño, formato, acceso público).  
El sistema procesa y almacena temporalmente el código para el análisis.  
Flujos alternos:  
URL de GitHub inválida o privada: El sistema muestra un error y no carga el código.  
Archivo zip inválido: El sistema rechaza el archivo y muestra un mensaje de error.  
Postcondición: El código Python está disponible en el sistema para ser analizado.  
RF: RF-03, RF-04, RF-05

CU-04: Adjuntar contexto en lenguaje natural  
Actor: Desarrollador  
Precondición: El Desarrollador está en el proceso de carga de un proyecto.  
Flujo principal:  
El Desarrollador localiza el campo opcional de contexto.  
El Desarrollador escribe o pega texto, o adjunta un archivo .md o .txt con reglas de negocio, requerimientos, etc.  
El sistema asocia este contexto al proyecto.  
Flujos alternos: Ninguno. (Paso opcional).  
Postcondición: El contexto queda ligado al proyecto para su uso durante el análisis con IA.  
RF: RF-06

CU-05: Lanzar un análisis  
Actor: Desarrollador, Motor de análisis  
Precondición: El Desarrollador ha cargado código en un proyecto y no ha excedido su cuota diaria.  
Flujo principal:  
El Desarrollador selecciona la opción para iniciar el análisis.  
El sistema verifica la cuota del usuario.  
El sistema envía el código (y el contexto, si existe) al Motor de análisis.  
El Motor de análisis procesa el código (ejecuta herramientas estáticas, interactúa con IA).  
El sistema muestra el progreso al Desarrollador.  
Flujos alternos:  
Cuota excedida: El sistema informa al usuario y no inicia el análisis.  
Postcondición: Se genera un reporte con los hallazgos y recomendaciones del análisis.  
RF: [RF-07...RF](http://RF-07...RF)\-18

CU-06: Consultar el tablero y el detalle de un hallazgo  
Actor: Desarrollador  
Precondición: Existe un análisis completado para un proyecto.  
Flujo principal:  
El Desarrollador abre el reporte de un proyecto.  
El sistema muestra un tablero resumen (conteos por severidad, etc.).  
El Desarrollador selecciona un hallazgo específico de la lista.  
El sistema despliega los detalles del hallazgo (explicación, diff propuesto, resultado de validación).  
Flujos alternos: Ninguno.  
Postcondición: El Desarrollador visualiza la información detallada del análisis.  
RF: RF-25

CU-07: Exportar el reporte  
Actor: Desarrollador  
Precondición: Existe un análisis completado para un proyecto y el Desarrollador está viendo el reporte.  
Flujo principal:  
El Desarrollador selecciona la opción de exportar.  
El Desarrollador elige el formato (PDF o JSON).  
El sistema genera el archivo y lo descarga en el dispositivo del usuario.  
Flujos alternos: Ninguno.  
Postcondición: El Desarrollador obtiene una copia local del reporte.  
RF: RF-26

CU-08: Comparar dos análisis  
Actor: Desarrollador  
Precondición: Existen al menos dos análisis completados para el mismo proyecto.  
Flujo principal:  
El Desarrollador accede al historial del proyecto.  
El Desarrollador selecciona dos análisis para comparar.  
El sistema procesa la diferencia y muestra los hallazgos nuevos, resueltos y persistentes.  
Flujos alternos: Ninguno.  
Postcondición: El Desarrollador visualiza la evolución del código entre dos puntos en el tiempo.  
RF: RF-27

CU-09: Administrar cuotas, reglas y proveedor del modelo  
Actor: Administrador  
Precondición: El Administrador ha iniciado sesión.  
Flujo principal:  
El Administrador accede a la sección de administración del sistema.  
El Administrador modifica configuraciones como: tamaño máximo de proyecto, análisis diarios por usuario, reglas activas/inactivas, umbrales o el proveedor de IA.  
El sistema guarda los cambios.  
Flujos alternos: Ninguno.  
Postcondición: La configuración global del sistema se actualiza y afecta a los futuros análisis.  
RF: RF-28

CU-10: Administrar cuentas  
Actor: Administrador  
Precondición: El Administrador ha iniciado sesión.  
Flujo principal:  
El Administrador accede a la gestión de usuarios.  
El Administrador busca una cuenta específica.  
El Administrador selecciona bloquear o eliminar la cuenta.  
El sistema ejecuta la acción (si elimina, borra también los proyectos asociados).  
Flujos alternos: Ninguno.  
Postcondición: El estado de la cuenta del usuario seleccionado se modifica.  
RF: RF-31

CU-11: Consultar un reporte compartido (revisor)  
Actor: Revisor o profesora  
Precondición: El Revisor tiene acceso a un enlace compartido o permisos de visualización de un reporte.  
Flujo principal:  
El Revisor accede al enlace del reporte.  
El sistema muestra el tablero y los detalles de los hallazgos en modo de solo lectura.  
Flujos alternos:  
Acceso denegado: Si el enlace expiró o no tiene permisos, el sistema bloquea el acceso.  
Postcondición: El Revisor visualiza los resultados sin poder modificar el proyecto o lanzar nuevos análisis.  
RF: sin RF todavía (se decide en este sprint)

Código mermaid:

\`\`\`mermaid  
%%{init: {"theme": "default"}}%%  
flowchart LR  
  %% Actores  
  Desarrollador\["Desarrollador"\]  
  Administrador\["Administrador"\]  
  Revisor\["Revisor o profesora"\]

  subgraph "Sistema Sentinels"  
    direction TB  
    CU01(CU-01 Registrarse, iniciar sesión y recuperar contraseña)  
    CU02(CU-02 Gestionar proyectos)  
    CU03(CU-03 Cargar código)  
    CU04(CU-04 Adjuntar contexto en lenguaje natural)  
    CU05(CU-05 Lanzar un análisis)  
    CU06(CU-06 Consultar el tablero y el detalle de un hallazgo)  
    CU07(CU-07 Exportar el reporte)  
    CU08(CU-08 Comparar dos análisis)  
    CU09(CU-09 Administrar cuotas, reglas y proveedor del modelo)  
    CU10(CU-10 Administrar cuentas)  
    CU11(CU-11 Consultar un reporte compartido)  
    CU12(CU-12 Procesar el contexto con IA)  
    CU13(CU-13 Explicar un hallazgo)  
    CU14(CU-14 Proponer una corrección u optimización y medir la mejora)  
    CU15(CU-15 Generar pruebas)  
    CU16(CU-16 Validar una recomendación)  
    CU17(CU-17 Resumir y priorizar el diagnóstico)  
  end

  GitHub\["GitHub"\]  
  Motor\["Motor de análisis"\]  
  Proveedor\["Proveedor del modelo"\]

  %% Conexiones de actores a casos de uso  
  Desarrollador \--- CU01  
  Desarrollador \--- CU02  
  Desarrollador \--- CU03  
  Desarrollador \--- CU04  
  Desarrollador \--- CU05  
  Desarrollador \--- CU06  
  Desarrollador \--- CU07  
  Desarrollador \--- CU08

  Administrador \--- CU01  
  Administrador \--- CU09  
  Administrador \--- CU10

  Revisor \--- CU11

  CU03 \--- GitHub

  CU05 \--- Motor  
  CU12 \--- Motor  
  CU13 \--- Motor  
  CU14 \--- Motor  
  CU15 \--- Motor  
  CU16 \--- Motor  
  CU17 \--- Motor

  CU12 \--- Proveedor  
  CU13 \--- Proveedor  
  CU14 \--- Proveedor  
  CU15 \--- Proveedor  
  CU16 \--- Proveedor  
  CU17 \--- Proveedor

