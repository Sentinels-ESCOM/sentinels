**SP8-A28 · Casos de uso al día con la versión actual**

**Objetivo:** Actualizar los casos de uso de Sentinels para que representen el funcionamiento actual de la aplicación. Se revisan las fichas existentes, se incorporan trayectorias alternativas relacionadas con los estados de espera y los errores de los servicios, y se actualiza el diagrama UML

Se conservan los identificadores originales. No se agregan casos de uso para funcionalidades que todavía no están contempladas en la versión actual.

**A28.1 Revisión de las fichas de casos de uso**

Se tomó como referencia el documento consolidado del Sprint 4 y la actualización de CU-14 y CU-16 realizada en el Sprint 7\. La siguiente tabla registra los cambios identificados durante la revisión documental y del código disponible.

| Identificador | Caso de uso | Revisión |
| :---- | :---- | :---- |
| CU-01 | Registrarse, iniciar sesión y recuperar contraseña  | Sin cambios identificados. |
| CU-02 | Gestionar proyectos (crear, borrar) | Sin cambios identificados. |
| CU-03 | Cargar código (zip, GitHub, pegado) | Se mantiene la carga mediante ZIP, GitHub público y código pegado. Como observación adicional, al conectar GitHub, la aplicación utiliza la cuenta que se encuentra abierta en el navegador. Durante la prueba no se encontró una opción para seleccionar otra cuenta. Por ejemplo, si el usuario tiene dos cuentas de GitHub, no puede elegir directamente con cuál desea realizar la conexión. |
| CU-04 | Adjuntar contexto en lenguaje natural | Sin cambios identificados. |
| CU-05 | Lanzar un análisis | Se actualiza el flujo de trayectorias alternativas de espera por servidor despertando (muestra « Comprobando el proyecto») y errores de conexión con la API. Observaciones: El mensaje cuando no se subio ningun archivo .py solo muestra “Este proyecto no tiene archivos Python que analizar.”   En las excepciones tiene como salida: “Este proyecto no tiene archivos Python que analizar. Sube código antes de lanzar un análisis.”  No aparece una opción para cargar el archivo desde esa pantalla.  |
| CU-06 | Consultar el tablero y el detalle de un hallazgo | La ficha contempla el estado de espera cuando la API tarda en responder y la posibilidad de reintentar. Sin embargo, al consultar el tablero y acceder al detalle del análisis, la información se muestra rápidamente. Durante la prueba no se alcanzó a observar un indicador de espera o procesamiento. Tampoco se presentó un error que permitiera comprobar la opción de reintentar.  |
| CU-07 | Exportar el reporte | Fuera del alcance actual · corresponden a Sprint 9\.  |
| CU-08 | Comparar dos análisis | Fuera del alcance actual · corresponden a Sprint 9\.  |
| CU-09 | Administrar cuotas, reglas y proveedor del modelo | Fuera del alcance actual · corresponden a Sprint 9\.  |
| CU-10 | Administrar cuentas | Fuera del alcance actual · corresponden a Sprint 9\.  |
| CU-12 | Procesar el contexto con IA | En las excepciones no muestra “Para procesar tu contexto con IA necesitamos tu aceptación para enviarlo al proveedor. Puedes continuar con el análisis sin esta función.” Muestra: Para usar la IA primero acepta el envío al proveedor. La aceptación es por proyecto: la das una vez en este proyecto y en cada proyecto nuevo se vuelve a pedir. |
| CU-13 | Explicar un hallazgo | Se agrega el flujo alternativo cuando el servicio de IA no está disponible. Durante la prueba, al seleccionar «Explicar con IA», la aplicación muestra el mensaje de espera «Generando explicación». No se presentó una falla del proveedor, por lo que ese flujo alternativo no pudo comprobarse.  |
| CU-14 | Proponer alternativas de corrección u optimización y medir la mejora | Se conserva el manejo del estado «sin validar» y la distinción entre una propuesta generada y una propuesta validada y se precisa la espera y el error cuando no responde la IA o no está disponible el entorno aislado. Muestra mensaje:  Correcciones propuestas  Corrección propuesta para rf\#\_abcd.py:8(ejemplo). Proponiendo y probando alternativas… puede tardar hasta un minuto O cuando no es posible aparece por ejemplo: Correcciones propuestas Corrección propuesta para rf15\_secretos.py:8. 503 El servicio de IA no respondió El servicio externo respondió algo que no pudimos usar; lo demás sigue funcionando.    Reintentar |
| CU-15 | Generar pruebas | Durante la revisión de la aplicación no se identificó una sección u opción visible que permita solicitar o consultar la generación de pruebas. Se observaron las alternativas de corrección mediante diferencias de código (diff); sin embargo, estas corresponden a propuestas de modificación y no permiten comprobar por sí solas la generación de pruebas descrita en el caso de uso.  No se encontró una opción visible para comprobarla.  |
| CU-16 | Validar una alternativa | Se conserva la actualización del Sprint 7 y se precisa el resultado cuando el entorno aislado no está disponible. Se comprobó en la versión desplegada de Sentinels que la revisión sin ejecutar se realiza correctamente. Sin embargo, al intentar validar la alternativa, el sistema muestra que el entorno aislado no está disponible en el servidor, por lo que no es posible ejecutar las pruebas. El resultado se identifica como «No se pudo validar». En algunos hallazgos sólo propone una alternativa pero le dice el por qué solo hay una.  |
| CU-17 | Resumir y priorizar el diagnóstico | Se agrega el flujo alternativo cuando el proveedor de IA no responde. Durante la prueba, al solicitar el resumen y la priorización, la aplicación muestra el mensaje de espera «Resumiendo». Posteriormente, genera un resumen y muestra una tarjeta con información del modelo utilizado, su versión, el consumo de tokens y la cantidad de hallazgos analizados. También presenta el mensaje «Los hallazgos los detectó el motor. El orden y las razones los propuso un modelo» y ofrece una recomendación sobre cuáles hallazgos atender primero. El flujo de error del proveedor no se presentó durante la prueba. |

**Fichas corregidas**

CU-01 · Registrarse, iniciar sesión y recuperar contraseña (ficha v2)  
Autor del caso de uso: Jorge Samuel Mendoza Domínguez

Objetivo del caso de uso: Permitir que el usuario cree una cuenta en Sentinels, acceda con  
correo y contraseña y recupere su contraseña si la olvida.

| Campo | Descripción |
| :---- | :---- |
| **Actor** | Desarrollador, Administrador. |
| **Precondiciones** | Para registrarse, el usuario tiene acceso a un correo electrónico. Para iniciar sesión, ya cuenta con una cuenta registrada y confirmada. |
| **Flujos alternos** | \[A1\] Registro con sesión inmediata: si el registro devuelve una sesión, el sistema la establece y redirige directamente a /proyectos, sin pedir confirmación por correo. \[A2\] Iniciar sesión: en la Pantalla de inicio de sesión (/entrar), el usuario captura su correo y contraseña. Si son correctos, el sistema establece la sesión y lo lleva a /proyectos. \[A3\] Recuperar contraseña: 1\. En /entrar, el usuario selecciona “¿Olvidaste tu contraseña?”. 2\. En la Pantalla de recuperar contraseña (/recuperar) captura su correo y el sistema muestra: “Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.” 3\. El usuario abre el correo y sigue el enlace, que es de un solo uso. 4\. En la Pantalla de nueva contraseña captura la nueva contraseña y el sistema muestra: “Tu contraseña se actualizó. Ya puedes iniciar sesión.” |
| **Excepciones** | \[E1\] Credenciales incorrectas: el sistema rechaza el acceso y muestra: “Correo o contraseña incorrectos, intenta de nuevo.” \[E2\] Contraseña que no cumple los requisitos: al registrarse o al fijar una nueva contraseña, el sistema muestra: “La contraseña no cumple los requisitos mínimos de seguridad.” \[E3\] Enlace de confirmación inválido o vencido: el sistema redirige a /entrar y muestra: “El enlace de confirmación no es válido o ya venció. Solicita uno nuevo.” \[E4\] Enlace de recuperación vencido o ya utilizado: el sistema muestra: “El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo.” \[E5\] Error inesperado: el sistema muestra: “No se pudo completar la solicitud.” |
| **Postcondición** | El usuario tiene una sesión autenticada y llega a /proyectos. La lista que visualiza depende de SP3-A16. En la recuperación, la contraseña queda actualizada y el enlace usado deja de ser válido. |
| **Requerimientos** | RF-01: registro e inicio de sesión con correo y contraseña. RF-30: recuperación de contraseña por correo. |
| **Pantalla o mockup** | Pantalla de registro (/registro), pantalla de inicio de sesión (/entrar), pantalla de recuperar contraseña (/recuperar), pantalla de nueva contraseña, ruta de confirmación (/auth/callback) y Pantalla 1: Lista de proyectos (mockup de Hannia). No hay mockup de autenticación; se usan las pantallas implementadas. |

Flujo principal  
1\. El usuario solicita /proyectos sin sesión activa. El sistema lo redirige a la Pantalla de inicio  
de sesión (/entrar).  
2\. En la Pantalla de inicio de sesión (/entrar), selecciona el enlace “Regístrate”.  
3\. En la Pantalla de registro (/registro), captura correo y contraseña y selecciona “Crear  
cuenta”.  
4\. La Pantalla de registro (/registro) muestra: “Registro recibido. Revisa tu correo para  
confirmar la cuenta; después podrás iniciar sesión.” El usuario abre el correo y sigue el  
enlace de confirmación.  
5\. En la Ruta de confirmación (/auth/callback), el sistema intercambia el código por una  
sesión y redirige a /proyectos.  
6\. En la Pantalla 1: Lista de proyectos (/proyectos), el usuario autenticado consulta su lista  
de proyectos.  
**\*Nota: Se conserva ficha original** 

CU-02 · Gestionar proyectos (crear, borrar) (ficha v2)  
Autor del caso de uso: Diego González Hernández

Objetivo del caso de uso: Permitir al desarrollador registrar nuevos proyectos con nombre y  
descripción, consultar sus proyectos existentes y eliminar proyectos de su propiedad con borrado  
en cascada.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador (ACT-1). Actores de apoyo: ninguno (autenticación y RLS aplicados por base de datos). |
| **Precondiciones** | El desarrollador ha iniciado sesión y cuenta con un token de sesión de Supabase Auth. |
| **Flujos alternos** | \[A1\] Cancelación de creación: en el paso 5, el desarrollador hace clic en «Cancelar». El sistema cierra el modal sin enviar peticiones. \[A2\] Eliminación de proyecto (RF-29, RN-07): en el paso 2, el desarrollador pulsa «Borrar» en la tarjeta del proyecto. El sistema abre un diálogo de confirmación. El usuario confirma, el sistema envía DELETE /proyectos/{id}, la API ejecuta el borrado en cascada y la interfaz remueve el elemento. |
| **Excepciones** | \[E1\] Validación de nombre obligatorio: en el paso 5, si el campo de nombre está vacío, el sistema bloquea el envío y muestra el mensaje: «El nombre del proyecto es obligatorio». \[E2\] Sesión no válida o expirada: en el paso 2 o 6, si la API responde con 401, el sistema redirige a /entrar con el mensaje: «Tu sesión ha expirado; por favor inicia sesión nuevamente». \[E3\] Proyecto no encontrado o sin permisos: en el flujo A2, si la API responde con 404, el sistema muestra: «No encontramos ese proyecto». \[E4\] Error de red o servicio no disponible: si la API no responde, el sistema despliega: «El servicio no respondió; por favor intenta más tarde». |
| **Postcondición** | Al crear: el proyecto queda persistido en base de datos asociado al usuario (RN-05). Al borrar: el proyecto y sus archivos asociados se eliminan permanentemente (RN-07). |
| **Requerimientos** | RF-02, RF-29, RN-05, RN-07. |
| **Pantalla o mockup** | /proyectos (lista y modal de creación) y modal de confirmación de borrado. |

Flujo principal  
1\. El desarrollador navega a la pantalla /proyectos.  
2\. El sistema (Pantalla /proyectos) consulta la API con el token de sesión y despliega la lista  
de proyectos pertenecientes al usuario.  
3\. El desarrollador hace clic en «+ Nuevo proyecto».  
4\. El sistema (Pantalla /proyectos) muestra el modal de captura solicitando nombre  
(obligatorio) y descripción (opcional).  
5\. El desarrollador ingresa los datos y hace clic en «Crear proyecto».  
6\. El sistema (Pantalla /proyectos) envía la petición POST /proyectos a la API.  
7\. El sistema (Pantalla /proyectos) valida, guarda el registro, cierra el modal y recarga la lista  
mostrando el nuevo proyecto.  
**\*Nota: Se conserva ficha original** 

CU-03 · Cargar código (zip, GitHub, pegado) (ficha v2)  
Autor del caso de uso: Juan José Valois Domínguez

Objetivo del caso de uso: Permitir que el desarrollador ingrese el código Python de su proyecto  
a Sentinels por cualquiera de las tres vías soportadas (archivo zip, URL de un repositorio público  
de GitHub o código pegado), validando la entrada de forma segura antes de guardarla, para que  
después pueda lanzar un análisis (CU-05).

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador (ACT-1), actor principal. GitHub (ACT-5), actor externo de apoyo: solo participa en la carga desde GitHub (RF-04). |
| **Precondiciones** | 1.El desarrollador tiene una sesión activa (CU-01). 2\. Existe un proyecto propio donde cargar el código; si no existe, lo crea primero con «Nuevo proyecto» (RF-02, CU-02). 3\. El proyecto pertenece al desarrollador y solo él puede verlo y modificarlo (RN-05). |
| **Flujos alternos** | \[A1\] Carga desde GitHub (RF-04): en la pestaña «GitHub» el desarrollador pulsa «Conectar GitHub», elige en GitHub qué repositorios autoriza y vuelve; el sistema lista solo esos (públicos y privados) y, al pulsar «Cargar», descarga el zip de la rama principal (tope de 5 MB, sin git clone y sin ejecutar nada) y lo pasa por la misma validación que el zip. Sigue aceptando la URL de un repositorio público. \[A2\] Carga de código pegado (RF-05): en la pestaña «Pegar Código» el desarrollador pega un archivo Python; el sistema crea un archivo .py en el proyecto con su conteo de líneas. \[A3\] Zip con archivos de texto que no son Python (RN-01): esos archivos se listan como «no analizado» y el zip se acepta igual. |
| **Excepciones** | \[E1\] Entrada no válida (zip o GitHub): la API responde 422 y la pantalla muestra el motivo en español que devuelve la API; no se guarda nada. Ejemplos exactos: «El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).», «El ZIP contiene enlaces simbólicos.», «Se ha detectado contenido binario no permitido.», «Demasiados archivos en el ZIP.», «El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).». \[E2\] URL de GitHub inválida: 422, «La URL debe tener la forma https\://github.com//.». \[E3\] Repositorio inexistente o privado: 422, «El repositorio no existe o no es público.». \[E4\] GitHub no responde en 15 s: 503, «GitHub no respondió en 15 segundos.»; el resto del sistema sigue funcionando (RNF-12). \[E5\] Supabase no responde al guardar: 503, «El servicio externo no respondió; lo demás sigue funcionando.» (RNF-12). \[E6\] Sin sesión o sesión inválida: 401, «Inicia sesión para continuar.»; la aplicación manda al desarrollador a «Entrar». |
| **Postcondición** | Los archivos aceptados quedan guardados y ligados al proyecto, con su ruta, número de líneas y contenido como texto; los .py quedan con analizable: true y los demás archivos de texto como «no analizado» (RN-01). La lista que ve el desarrollador coincide con la guardada. Si la entrada se rechazó, el proyecto queda sin cambios. El análisis no se lanza aquí: eso es CU-05. |
| **Requerimientos** | RF-02, RF-03, RF-04, RF-05 · RN-01, RN-05 · RNF-12 |
| **Pantalla o mockup** | Pantalla 1: Lista de proyectos y Pantalla 2: Subir código y contexto (mockups de media fidelidad de Maybe, Sprint 2), con las pestañas «Archivo ZIP» (RF-03), «GitHub Repo» (RF-04) y «Pegar Código» (RF-05). |

Flujo principal  
1\. El Desarrollador abre la Pantalla 1: Lista de proyectos y elige un proyecto propio; si aún  
no tiene uno, pulsa «Nuevo proyecto», escribe nombre y descripción, y el sistema lo crea  
(RF-02).  
2\. El sistema muestra la Pantalla 2: Subir código y contexto del proyecto, con las pestañas  
«Archivo ZIP», «GitHub Repo» y «Pegar Código».  
3\. El Desarrollador elige una pestaña de la Pantalla 2: Subir código y contexto y entrega el  
código: arrastra su .zip, escribe la URL del repositorio público o pega el código Python.  
4\. El sistema valida la entrada sin extraer nada al disco ni ejecutar código: aplica la validación  
de zip en memoria (la misma para el zip subido y el descargado de GitHub) y comprueba que  
el código pegado no esté vacío ni pase de 200 KB.  
5\. El sistema guarda los archivos aceptados ligados al proyecto y responde con la lista de  
archivos con su ruta, número de líneas y si es analizable.  
6\. La Pantalla 2: Subir código y contexto muestra la lista de archivos cargados con su conteo  
de líneas, marca como «no analizado» los que no son .py (RN-01) y deja el proyecto listo para  
el análisis (CU-05).

CU-04 · Adjuntar contexto en lenguaje natural (ficha v2)  
Autor del caso de uso: Alma Jessica Toribio Segura

Objetivo del caso de uso: Permitir al desarrollador escribir o subir, en lenguaje natural, cómo  
funciona su sistema (reglas de negocio, requerimientos, casos de uso) y guardarlo en su proyecto  
para que después se procese con IA. El contexto es opcional: sin él, el proyecto funciona igual.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El desarrollador inició sesión y tiene un proyecto propio creado. |
| **Flujos alternos** | \[A1\] Subir un archivo en lugar de escribir: el desarrollador elige un archivo .md o .txt; la pantalla lee su texto en el navegador y lo coloca en el cuadro de contexto; el flujo sigue en el paso 4\. \[A2\] Editar un contexto ya guardado: el cuadro aparece con el texto guardado y su fecha de última actualización; el desarrollador lo modifica y guarda, y el nuevo texto reemplaza al anterior. \[A3\] No adjuntar contexto: el desarrollador no escribe nada y continúa con la carga de código y el análisis; el proyecto funciona igual. |
| **Excepciones** | \[E1\] Contexto demasiado largo: el texto pasa de 20 000 caracteres. No se guarda y el sistema muestra: «El contexto supera los 20 000 caracteres.» \[E2\] Caracteres no permitidos: el texto trae bytes nulos (por ejemplo, de un archivo dañado). No se guarda y el sistema muestra: «El contexto contiene caracteres no permitidos.» \[E3\] Sesión vencida o ausente: el sistema muestra: «Inicia sesión para continuar.» \[E4\] Proyecto ajeno o inexistente: el sistema muestra: «Proyecto no encontrado.» \[E5\] La base de datos no responde: el sistema muestra: «El servicio externo no respondió; lo demás sigue funcionando.» En todos los casos el contexto guardado antes no se modifica. |
| **Postcondición** | El contexto queda guardado en el proyecto, visible solo para su dueño, con su fecha de actualización y listo para procesarse con IA (CU-12). Si ocurre una excepción, el proyecto conserva el contexto que tenía. |
| **Requerimientos** | RF-06; RN-05 (cada usuario ve solo lo suyo), RN-07 (borrar un proyecto borra su contexto), RN-08 (el contexto es opcional). |
| **Pantalla o mockup** | Pantalla 2 «Subir código y contexto» (docs/insumos/sprint- 02/ortiz-mockups/pantalla2-subir-codigo.png) y la página del proyecto /proyectos/\[id\] (A16). |

Flujo principal  
1\. El desarrollador inicia sesión y abre uno de sus proyectos desde la lista de proyectos.  
2\. El sistema consulta el contexto del proyecto y muestra la página del proyecto con la tabla  
de archivos y el cuadro de contexto; si el proyecto no tiene contexto, el cuadro aparece vacío.  
3\. El desarrollador escribe en el cuadro, con sus propias palabras, cómo funciona su sistema  
(por ejemplo, «Los pedidos de más de 500 pesos llevan envío gratis»).  
4\. El desarrollador pulsa «Guardar».  
5\. El sistema comprueba que el texto no pase de 20 000 caracteres ni traiga caracteres no  
permitidos, y lo guarda como el contexto del proyecto, reemplazando el anterior si lo había.  
6\. El sistema muestra el contexto guardado con su fecha de última actualización, y el  
desarrollador puede continuar con la carga de código o con el análisis.  
**\*Nota: Se conserva ficha original** 

CU-05 · Lanzar un análisis (ficha v2)  
Autor del caso de uso: Francisco Javier Santiago Illoldi

Objetivo del caso de uso: Que el desarrollador ponga en marcha el análisis del código que ya  
cargó en un proyecto, respetando su cuota diaria, y vea el avance hasta que exista un reporte de  
hallazgos.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador, Motor de análisis. |
| **Precondiciones** | El Desarrollador inició sesión, cargó código en un proyecto (CU-03) y no ha agotado su cuota diaria de análisis (RN-04). |
| **Flujos alternos** | \[A1\] Con contexto adjunto: si el proyecto tiene contexto en lenguaje natural (CU-04), el sistema lo envía al motor junto con el código; si no lo tiene, el análisis corre igual y el reporte indica «Este proyecto no tiene contexto; el análisis se hizo solo con el código» (RN-08). \[A2\] Servidor en espera: si el servicio de análisis está despertando o todavía no responde, el sistema muestra el estado «Comprobando el proyecto» mientras espera la respuesta. Cuando el servicio queda disponible, el flujo continúa con el análisis. |
| **Excepciones** | \[E1\] Cuota agotada: el sistema no inicia el análisis y muestra el mensaje: “Llegaste a tu cuota diaria de análisis. Podrás lanzar otro mañana.” (RN-04). \[E2\] Sin archivos analizables: si el proyecto no tiene ningún archivo .py, el sistema no inicia el análisis y muestra: “Este proyecto no tiene archivos Python que analizar».”(RN-01). \[E3\] Error de conexión con la API: si el servicio de análisis no responde o se produce un error durante la solicitud, el sistema informa que no fue posible completar la operación y permite reintentar cuando la opción esté disponible. El proyecto y el código cargado se conservan.  |
| **Postcondición** | Existe un reporte del análisis con sus hallazgos y recomendaciones, y la cuota diaria del usuario bajó en una unidad. |
| **Requerimientos** | RF-07 a RF-18 (las reglas que ejecuta el análisis); RN-01, RN-04, RN-08; RNF-02 (el usuario ve el progreso). |
| **Pantalla o mockup** | Pantalla 2: Subir código \+ contexto (botón «Iniciar Análisis») y Pantalla 3: Tablero de hallazgos (mockups de Maybe, Sprint 2). |

Flujo principal  
1\. El Desarrollador, en la Pantalla 2: Subir código \+ contexto, selecciona el botón «Iniciar  
Análisis».  
2\. El sistema verifica la cuota diaria del usuario (RN-04). \[E1\]  
3\. El sistema verifica que el proyecto tenga archivos .py cargados. \[E2\]  
4\. El sistema envía el código (y el contexto, si existe \[A\]) al Motor de análisis.  
5\. El Motor de análisis procesa el código: ejecuta las herramientas estáticas y, si el usuario  
aceptó el envío (RN-09), consulta al modelo de lenguaje.  
6\. El sistema muestra el progreso del análisis al Desarrollador en la misma Pantalla 2\.  
7\. Al terminar, el sistema abre la Pantalla 3: Tablero de hallazgos con el reporte generado.

CU-06 · Consultar el tablero y el detalle de un hallazgo (ficha v2)  
Autor del caso de uso: Hannia Maybelline Ortiz Santillán

Objetivo del caso de uso: Que el desarrollador consulte el reporte de análisis de un proyecto,  
revise los hallazgos encontrados y acceda al detalle de cada uno para conocer su severidad,  
ubicación, explicación y estado de validación de las recomendaciones.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El Desarrollador inicia sesión, tiene acceso a un proyecto y existe un análisis completado con un reporte disponible para consultar (CU-05). |
| **Flujos alternos** | \[A\] Sin hallazgos registrados: si el análisis no generó hallazgos, el sistema muestra el tablero sin elementos en la lista y muestra mensaje: «Este análisis no tiene hallazgos registrados.» (propuesto). |
| **Excepciones** | \[E1\] Reporte no disponible: si el sistema no puede recuperar el reporte, muestra el mensaje: «No se pudo cargar el reporte de este proyecto. Intenta consultarlo de nuevo.» (propuesto). \[E2\] Detalle no disponible: si el sistema no puede recuperar el detalle de un hallazgo seleccionado, muestra el mensaje: «No se pudo cargar el detalle de este hallazgo. Intenta seleccionarlo de nuevo.» (propuesto). |
| **Postcondición** | El desarrollador consulta el tablero y, cuando la información está disponible, revisa el detalle de uno o varios hallazgos. |
| **RF/RN que cubre** | RF-25 (tablero resumen, conteos por eje y severidad, lista de hallazgos con archivo y línea, y detalle de cada hallazgo); RN-02 (clasificación de severidad: crítica, alta, media o baja; SP4-A34.1); RN-03 (estado de validación de las recomendaciones); RN-06 (declaración de las reglas evaluadas); RNF-03 (identificación y trazabilidad de los hallazgos); RNF-08 (interfaz y mensajes en español de México). |
| **Pantalla o mockup** | Pantalla 1: Lista de proyectos (acceso al reporte) y Pantalla 3: Tablero de hallazgos (mockup de Sprint 2). |

Flujo principal  
1\. El desarrollador, en la Pantalla 1: Lista de proyectos, selecciona el proyecto cuyo reporte  
desea consultar.  
2\. El sistema recupera el reporte del análisis completado. \[E1\]  
3\. El sistema abre la Pantalla 3: Tablero de hallazgos y muestra el resumen del análisis, con  
los conteos por eje y severidad, y la lista de hallazgos con su severidad, regla o herramienta  
relacionada, archivo y línea.  
4\. El desarrollador selecciona un hallazgo de la lista para consultar su detalle. \[E2\]  
5\. El sistema muestra la explicación del hallazgo, el diff propuesto y el resultado de validación  
de la recomendación, cuando corresponda.  
6\. El sistema presenta las reglas evaluadas y permite al desarrollador regresar a la lista para  
consultar otro hallazgo.  
**\*Nota: Se conserva la ficha original.** 

CU-07 · Exportar el reporte

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | Existe un análisis completado y el desarrollador está viendo el reporte. |
| **Flujos alternos** | Ninguno. |
| **Postcondición** | El desarrollador obtiene una copia local del reporte. |
| **Requerimientos** | RF-26. |

Flujo principal  
1\. El desarrollador selecciona la opción de exportar.  
2\. El desarrollador elige el formato: PDF o JSON.  
3\. El sistema genera el archivo y lo descarga en el dispositivo del  
usuario.  
**\*Nota: Se conserva ficha original; fuera del alcance actual, corresponden a Sprint 9\.** 

CU-08 · Comparar dos análisis

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | Existen al menos dos análisis completados del mismo proyecto. |
| **Flujos alternos** | Ninguno. |
| **Postcondición** | El desarrollador visualiza la evolución del código entre dos momentos. |
| **Requerimientos** | RF-27. |

Flujo principal  
1\. El desarrollador accede al historial del proyecto.  
2\. El desarrollador selecciona dos análisis para comparar.  
3\. El sistema calcula la diferencia y muestra los hallazgos nuevos,  
resueltos y persistentes.  
**\*Nota: Se conserva ficha original; fuera del alcance actual, corresponden a Sprint 9\.** 

CU-09 · Administrar cuotas, reglas y proveedor del modelo (ficha v2)  
Autor del caso de uso: Luis Fernando Martínez González

Objetivo del caso de uso: Que el administrador fije las cuotas, las reglas activas con sus  
umbrales y el proveedor del modelo de lenguaje que el sistema hace cumplir en cada análisis y  
en cada consulta a la IA, sin que un cambio deje consultas a medias ni aceptaciones que ya no  
valen.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Administrador. |
| **Precondiciones** | El administrador inició sesión con su rol (CU-01). |
| **Flujos alternos** | \[A\] Cancelar (paso 3): el administrador selecciona «Cancelar»; el sistema descarta los cambios y no guarda nada. \[B\] Cuota en 0 (paso 5): un 0 es válido; el sistema advierte “Con 0, nadie podrá usar la IA; los análisis darán solo el resultado estático” (RNF-05) y continúa en el paso 6\. \[C\] Cambio de proveedor (paso 6): las aceptaciones otorgadas para el proveedor anterior dejan de valer (RN-09: el usuario aceptó después de ver qué proveedor se usa); a cada usuario se le vuelve a pedir la aceptación antes de su siguiente consulta. Si el administrador no confirma, continúa en el paso 3\. |
| **Excepciones** | \[E1\] Valor inválido (paso 5): si una cuota o un tope es negativo o no es un número entero, el sistema no guarda y muestra: “La cuota debe ser un número entero mayor o igual a 0.” Continúa en el paso 3\. \[E2\] Proveedor sin llave (paso 5): si el servidor no tiene la llave del proveedor elegido, el sistema no cambia el proveedor y muestra: “El servidor no tiene una llave para este proveedor; el proveedor no se cambió.” Continúa en el paso 3\. \[E3\] Al desarrollador que agota su cuota de consultas (lo hacen cumplir CU-12 y CU-13): “Llegaste al límite de consultas a la IA de hoy; el análisis estático sigue disponible. El límite se renueva a las 00:00, hora del centro de México.” |
| **Postcondición** | La configuración nueva queda guardada y se aplica desde el siguiente análisis o consulta; los que ya estaban en curso terminan con la anterior. Si cambió el proveedor, ninguna consulta se hace con él hasta que el usuario lo acepte. |
| **Requerimientos** | RF-28; RN-04, RN-09; RNF-05. (RF-28 y RN-04 se precisaron en este sprint para nombrar las dos cuotas.) |
| **Pantalla o mockup** | Pantalla de administración «Cuotas y modelo» — sin mockup todavía (la pantalla es del Sprint 9); la tarjeta de cuota de la Pantalla 3: Tablero de hallazgos (mockup de Maybe) muestra al desarrollador lo que aquí se fija. |

Flujo principal  
1\. El administrador abre la sección de administración y elige «Cuotas y modelo» (Pantalla de  
administración).  
2\. El sistema muestra la configuración vigente: tamaño máximo de proyecto, análisis por día  
por usuario, consultas al modelo por día por usuario, tope de tokens por análisis, reglas  
activas con sus umbrales, y el proveedor del modelo con la indicación de si puede usar los  
datos enviados.  
3\. El administrador modifica uno o más valores. \[A\]  
4\. El administrador selecciona «Guardar».  
5\. El sistema valida cada valor. \[B\] \[E1\] \[E2\]  
6\. Si cambió el proveedor, el sistema muestra cuántas aceptaciones de envío dejarán de valer  
y pide confirmar. \[C\]  
7\. El sistema guarda la configuración y la aplica a los análisis y consultas que empiecen  
después.  
8\. El sistema muestra en la misma Pantalla de administración: “Configuración guardada. Se  
aplica a partir del siguiente análisis.”  
**\*Nota: Se conserva ficha original; fuera del alcance actual, corresponden a Sprint 9\.** 

CU-10 · Administrar cuentas

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Administrador. |
| **Precondiciones** | El administrador inició sesión. |
| **Flujos alternos** | Ninguno. |
| **Postcondición** | El estado de la cuenta seleccionada cambia. |
| **Requerimientos** | RF-31. |

Flujo principal  
1\. El administrador accede a la gestión de usuarios.  
2\. El administrador busca una cuenta.  
3\. El administrador elige bloquear o eliminar la cuenta.  
4\. El sistema ejecuta la acción; si la elimina, borra también los  
proyectos asociados.  
**\*Nota: Se conserva ficha original; fuera del alcance actual, corresponden a Sprint 9\.** 

CU-12 · Procesar el contexto con IA (ficha v2)  
Autor del caso de uso: Sergio Alejandro Vera Martínez

Objetivo del caso de uso: Que el desarrollador convierta el contexto en lenguaje natural que  
adjuntó a su proyecto en una lista de reglas de negocio, requerimientos y casos de uso, cada uno  
con la frase del texto de la que salió, y que la revise y corrija antes de lanzar el análisis.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador, Motor de análisis, Proveedor del modelo de lenguaje. |
| **Precondiciones** | El Desarrollador inició sesión, es dueño del proyecto (RN-05) y adjuntó contexto en lenguaje natural a ese proyecto (CU-04). El proveedor del modelo de lenguaje está configurado. |
| **Flujos alternos** | \[A\] Sin contexto adjunto: si el proyecto no tiene contexto, el sistema muestra «Este proyecto no tiene contexto; no hay nada que procesar» y permite continuar con el análisis solo con el código (RN-08). \[B\] Elementos sin respaldo: si algunos elementos citan una frase que no existe en el texto del contexto, el sistema los descarta, muestra solo los admitidos e indica cuántos descartó; el caso continúa en el paso 7\. |
| **Excepciones** | \[E1\] Sin aceptación del envío: si el Desarrollador no acepta enviar su contexto al proveedor, el sistema no consulta al modelo y muestra: “Para usar la IA primero acepta el envío al proveedor. La aceptación es por proyecto: la das una vez en este proyecto y en cada proyecto nuevo se vuelve a pedir.” (RN-09). \[E2\] Consultas agotadas: si se alcanzó la cuota de consultas o el tope de consumo, el sistema no consulta al modelo y muestra: “Llegaste al límite de hoy; intenta mañana.” (RNF-05; mensaje único del servicio, SP4-A24.2). \[E3\] El proveedor no responde: el sistema muestra: “No pudimos procesar tu contexto en este momento. Conservamos tu texto original y puedes continuar con el análisis estático.” (RNF-12). \[E4\] Respuesta con formato inválido: el sistema descarta la respuesta y muestra: “La respuesta de la IA no tuvo el formato esperado y se descartó. Conservamos tu texto original.” En las cuatro excepciones el contexto original no se pierde y el análisis estático sigue disponible. |
| **Postcondición** | La lista revisada de reglas de negocio, requerimientos y casos de uso queda guardada y ligada al proyecto; o bien el sistema informó que el procesamiento no estuvo disponible y el contexto original se conserva sin cambios. |
| **RF/RN que cubre** | RF-32 (procesar el contexto con el modelo); relacionados: RF-06, RF-24, RN-08, RN-09, RNF-05, RNF-12 y RNF-16 (el texto se envía al modelo como dato, no como instrucciones). |
| **Pantalla o mockup** | Pantalla 2: Subir código \+ contexto (mockup de Maybe), aviso de envío al proveedor y revisión del contexto procesado (wireframes de Diego). |

Flujo principal  
1\. El Desarrollador, en la Pantalla 2: Subir código \+ contexto, con su contexto ya adjunto,  
pide procesarlo con IA. \[A\]  
2\. El sistema comprueba que el Desarrollador haya aceptado el envío al proveedor para este  
proyecto (RN-09). Si todavía no lo hizo, muestra el aviso de envío al proveedor, con el  
nombre del proveedor y si puede usar los datos enviados para mejorar sus productos, y  
espera su decisión. \[E1\]  
3\. El sistema comprueba que no se haya alcanzado la cuota de consultas ni el tope de consumo.  
\[E2\]  
4\. El Motor de análisis envía el texto del contexto al Proveedor del modelo de lenguaje,  
delimitado como dato: el modelo no debe seguir instrucciones que aparezcan dentro del  
texto (RNF-16).  
5\. El Proveedor devuelve la lista en formato JSON: reglas de negocio, requerimientos y casos  
de uso, cada uno con un identificador y la frase del texto de la que salió. \[E3\]  
6\. El Motor de análisis valida el formato de la respuesta \[E4\] y comprueba que la frase de  
origen de cada elemento exista en el texto, sin distinguir espacios repetidos. Descarta los  
elementos sin respaldo y cuenta cuántos fueron. \[B\]  
7\. El sistema muestra, en la pantalla de revisión del contexto procesado, la lista admitida  
marcada como \[IA\], con la frase de origen de cada elemento y el número de elementos  
descartados.  
8\. El Desarrollador revisa la lista: corrige, elimina o acepta cada elemento.  
9\. El sistema guarda la lista revisada ligada al proyecto y regresa al Desarrollador a la Pantalla  
2: Subir código \+ contexto, listo para lanzar el análisis (CU-05).

CU-13 · Explicar un hallazgo (ficha v2)  
Autor del caso de uso: Mauricio Santiago de Luis

Objetivo del caso de uso: Permitir que el usuario solicite a la IA una explicación detallada de un  
hallazgo (defecto) detectado por el motor estático para entender su causa y cómo solucionarlo.

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Desarrollador (principal), Motor estático (apoyo), Proveedor LLM (apoyo). |
| **Precondiciones** | El usuario ha iniciado sesión, ha lanzado un análisis sobre su código y el motor ha detectado al menos un hallazgo. |
| **Flujos alternos** | \[A1\] Reintentar consulta: Si la explicación falla o se descarta, el usuario puede intentar generar la explicación nuevamente con el mismo contexto. \[A2\] Cancelar solicitud: El usuario cierra el detalle del hallazgo antes de que termine de generarse la explicación; se aborta la visualización en la interfaz, sin cancelar la petición ya enviada al proveedor ni restituir la cuota consumida. |
| **Excepciones** | \[E1\] Falla de conexión al proveedor LLM: El sistema no logra contactar al proveedor de IA. Se muestra el mensaje: “Error al conectar con el proveedor de IA. Inténtalo más tarde.” (el hallazgo estático permanece visible). \[E2\] Cuota agotada: El usuario ha superado su límite diario de consultas. Se muestra el mensaje: “Llegaste al límite de hoy; intenta mañana.” (mensaje único del servicio, SP4-A24.2) \[E3\] Sin aceptación de términos: El usuario no ha aceptado el uso de IA. Se muestra el mensaje: “Debes aceptar los términos de IA para usar esta función.” \[E4\] Respuesta de IA inválida o fuera de esquema: La respuesta del modelo no cumple con el esquema JSON o excede 120 palabras; se descarta y el sistema muestra: “No se pudo generar una explicación válida para este hallazgo. Inténtalo de nuevo.” |
| **Postcondición** | El sistema muestra al usuario la explicación detallada del defecto junto con el contexto del código afectado dentro del detalle del hallazgo. |
| **Requerimientos** | RF-21 (Explicación con IA), RF-24 (Origen y estado del análisis), RN-04 (Cuota diaria), RN-08 (Contexto de negocio opcional), RN-09 (Aceptación de IA), RNF-05 (Consumo y aislamiento), RNF-12 (Tolerancia a fallos de red). |
| **Pantalla o mockup** | Pantalla 3: Tablero de hallazgos y detalle del hallazgo. |

Flujo principal  
1\. El Desarrollador selecciona un hallazgo de la lista de defectos detectados dentro de la  
Pantalla 3: Tablero de hallazgos.  
2\. El Sistema despliega el panel lateral de Detalle del hallazgo con la información técnica del  
defecto y muestra el botón “Explicar con IA”.  
3\. El Desarrollador hace clic en el botón “Explicar con IA” en la vista de Detalle del hallazgo.  
\[A2\]  
4\. El Sistema verifica internamente que el usuario cuente con cuota diaria disponible (RN-04)  
y que haya otorgado la aceptación de términos de IA vigente para el proyecto (RN-09). \[E2\]  
\[E3\]  
5\. El sistema envía al proveedor del modelo la línea de código afectada, la regla infringida y el contexto de negocio relevante, si existe. Mientras espera la respuesta, muestra el estado «Generando explicación».  
6\. El Sistema valida que la respuesta del Proveedor LLM cumpla con el esquema requerido, la  
longitud máxima permitida y la correspondencia con el hallazgo. \[E4\]  
7\. El Sistema muestra la explicación de la IA en formato legible dentro del panel lateral de  
Detalle del hallazgo en la Pantalla 3: Tablero de hallazgos, manteniendo visible el  
hallazgo estático original. \[A1\]

CU-14 · Proponer alternativas de corrección u optimización y medir la mejora  
Actualizada en el Sprint 7 para RF-35 (SP7-A31, Hannia Maybelline Ortiz Santillán).

| Campo | Descripción |
| :---- | :---- |
| **Actor** | Motor de análisis; proveedor del modelo; desarrollador como beneficiario (consulta el resultado). |
| **Precondiciones** | Hallazgo de optimización, o de buenas prácticas o seguridad corregible dentro de una función; función original disponible; aceptación del envío (RN-09). |
| **Flujo principal** | 1\. El motor identifica el hallazgo y reúne la función afectada completa. 2\. El sistema comprueba la aceptación del envío y el tope de consumo. \[A\] 3\. El motor solicita hasta tres alternativas distintas de corrección u optimización, cada una como diff y con una explicación marcada \[IA\] que indique qué cambia, por qué resuelve el hallazgo y qué conserva del comportamiento.  4\. El proveedor devuelve las alternativas solicitadas. Si propone una sola, la respuesta incluye la razón. \[B, F\]  5\. El sistema valida el esquema de cada alternativa, aplica el diff sobre una copia y comprueba que sea Python válido (`ast.parse`) y que solo cambie la función afectada. \[C\]  6\. El motor reanaliza cada copia y registra si desaparece el hallazgo original y si aparecen hallazgos nuevos. Cada alternativa pasa por las tres revisiones sin ejecutar de RF-33 y se registran sus resultados. Las alternativas con el mismo diff normalizado cuentan como una sola.  7\. El sistema presenta los diffs admitidos, sus explicaciones \[IA\] y los resultados de las tres revisiones, inicialmente en estado «sin validar».  8\. El motor solicita CU-16 para cada alternativa admitida y registra su resultado. El sistema marca como recomendada, como máximo, una alternativa: debe cumplir las tres revisiones de RF-33 y obtener «conserva el comportamiento» en CU-16. Las alternativas con resultado «rompe N pruebas» o «no se pudo validar» no pueden ser recomendadas. Entre varias que cumplen ambas condiciones, elige la que cambia menos líneas según el diff. Si hay empate, elige la primera recibida. La recomendación se calcula por el sistema y no por la preferencia declarada por el modelo. \[D, G, H\] 9\. Si es una optimización medible, el sistema ejecuta la versión original y la propuesta en el entorno aislado con la misma entrada y reporta los tiempos. \[E\]  |
| **Flujos alternos** | A · Sin aceptación o sin cuota (paso 2): el sistema no consulta al proveedor, informa el motivo y conserva el hallazgo sin propuesta. Termina. B · El proveedor no responde o devuelve una respuesta que no puede utilizarse (paso 4): el sistema informa que no hay una propuesta disponible, muestra el error correspondiente y conserva el resultado estático. Cuando está disponible, permite reintentar la solicitud. Termina. C · Esquema, aplicación, sintaxis o alcance inválidos (paso 5): el sistema descarta la propuesta, registra la comprobación fallida y no la muestra como utilizable. Termina. D · CU-16 reporta que rompe pruebas o que no pudo validar (paso 8): el sistema muestra «rompe N pruebas» o «no se pudo validar» con su causa y no marca «validada» ni «recomendada». Continúa con la evaluación de las demás alternativas, si existen. E · No corresponde medir o la ejecución no está disponible (paso 9): el sistema muestra «no medido» (nunca inventa tiempos) si es una optimización, u omite la medición si es una corrección. Termina. F · El modelo propone una sola alternativa (paso 4): el sistema muestra la razón por la que solo propone esa alternativa y continúa con las revisiones y validación correspondientes. G · Ninguna alternativa es recomendable (paso 8): el sistema presenta las alternativas y sus resultados e informa que ninguna cumple las condiciones para ser recomendada. H · No se pudo validar (paso 8): cuando no hay pruebas utilizables o el entorno aislado no está disponible, el sistema registra «no se pudo validar» e indica la causa. La alternativa permanece «sin validar» y no puede quedar recomendada. |
| **Postcondiciones** | Propuesta admitida con estado explícito («sin validar», «validada» o «descartada»), explicación y resultados de las revisiones y validación; como máximo una queda recomendada o se informa que ninguna cumple las condiciones. El proyecto original no se modifica.  |
| **Qué recibe el modelo** | El hallazgo y la función afectada completa, delimitados como datos. |
| **Qué devuelve el modelo** | JSON con hasta tres alternativas distintas, cada una con su diff y explicación en tres partes: qué cambia, por qué resuelve el hallazgo y qué conserva del comportamiento. Si el modelo propone una sola alternativa, incluye la razón. La preferencia o recomendación declarada por el modelo no se utiliza para elegir la alternativa recomendada.  |
| **Si el modelo no responde (RNF-12)** | Se informa que no hay una propuesta disponible; el hallazgo y el reporte estático se conservan. Si el proveedor devuelve un error, el sistema informa la situación y permite reintentar cuando la opción esté disponible. |
| **Requerimientos** | RF-19, RF-33 y RF-35; relacionados: RF-20, RF-23, RF-24, RN-03 y RNF-12.  |

CU-15 · Generar pruebas

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Motor de análisis; proveedor del modelo; desarrollador como beneficiario (consulta el resultado). El entorno aislado es un componente de ejecución. |
| **Precondiciones** | Recomendación asociada a una función sin pruebas; versión original accesible; aceptación del envío (RN-09). |
| **Flujo principal** | 1\. El motor comprueba que faltan pruebas para la función afectada. 2\. El sistema verifica la aceptación del envío y el tope de consumo. \[A\] 3\. El motor solicita pruebas pytest con entradas de ejemplo y los resultados del código original. 4\. El proveedor devuelve las pruebas. \[B\] 5\. El sistema valida la estructura y el contenido ejecutable de las pruebas. \[C\] 6\. El sistema ejecuta las pruebas sobre el código original dentro del entorno aislado. \[D, E\] 7\. El sistema marca las pruebas admitidas como \[IA\] y registra su ejecución. 8\. El motor deja las pruebas admitidas disponibles para CU-16. Nota de revisión de la interfaz: durante la revisión de la aplicación desplegada no se identificó una sección u opción visible para solicitar o consultar directamente la generación de pruebas. Las alternativas de corrección se muestran mediante diferencias de código (diff), pero estas representan propuestas de modificación y no permiten comprobar por sí solas que se hayan generado pruebas. Por lo tanto, este comportamiento no pudo verificarse desde la interfaz revisada. |
| **Flujos alternos** | A · Sin aceptación o sin cuota (paso 2): el sistema no consulta e informa que no generó pruebas. Termina. B · El proveedor no responde (paso 4): el sistema informa que no se generaron pruebas y mantiene el análisis estático disponible. Termina. C · Respuesta o pruebas inválidas (paso 5): el sistema descarta el resultado y registra el motivo. Termina. D · Una o más pruebas fallan sobre el original (paso 6): se descartan las que fallan (no sirven para validar); si quedan pruebas que pasan, continúa en el paso 7; si no queda ninguna, se informa y termina. E · Sin entorno aislado o ejecución incompleta (paso 6): el sistema registra la causa, no ejecuta fuera del entorno aislado y conserva las pruebas «sin validar», sin usarlas para acreditar una recomendación. Termina. |
| **Postcondición** | Pruebas que pasan sobre el original, disponibles para CU-16, o ausencia de pruebas utilizables informada. |
| **Que recibe el modelo** | La función afectada en su versión original, delimitada como dato. |
| **Que devuelve el modelo** | Archivo de pruebas pytest dentro de una respuesta de formato fijo. |
| **Si el modelo no responde (RNF-12)** | El sistema informa que no se generaron pruebas; la recomendación queda «sin validar» y el análisis estático sigue disponible. |
| **Requerimientos** | RF-22; relacionados: RF-23, RF-24, RNF-01 y RNF-12. |

CU-16 · Validar una alternativa  
Actualizada en el Sprint 7 para RF-35 (SP7-A31, Hannia Maybelline Ortiz Santillán).

| Campo | Descripción |
| :---- | :---- |
| **Actor** | Motor de análisis; desarrollador como beneficiario (consulta el resultado). El entorno aislado es un componente de ejecución; el proveedor del modelo participa solo de forma previa e indirecta (CU-14, CU-15). |
| **Precondiciones** | Propuesta admitida y código original disponibles; para completar la validación, pruebas utilizables y entorno aislado disponible. |
| **Flujo principal** | 1\. El motor recibe la solicitud y comprueba la propuesta. \[A\] 2\. El motor obtiene las pruebas del proyecto o las admitidas en CU-15. \[B\] 3\. El sistema prepara una copia en el entorno aislado, sin red y con límites. \[C\] 4\. El sistema ejecuta las pruebas sobre el original. \[C, D\] 5\. El sistema aplica el diff en la copia. \[E\] 6\. El sistema ejecuta las mismas pruebas sobre la propuesta. \[C, F\] 7\. El sistema registra «conserva el comportamiento» si pasan todas las pruebas; «rompe N pruebas» si la propuesta falla, indicando el número real de pruebas fallidas; o «no se pudo validar» cuando la validación no puede completarse, indicando la causa.  8\. El sistema vincula la evidencia y muestra el resultado. Solo cuando el resultado es «conserva el comportamiento» marca la propuesta \[IA\] como «validada».  |
| **Flujos alternos** | A · No existe propuesta porque CU-14 falló (paso 1): el sistema informa que no hay recomendación que validar. Termina. B · Sin pruebas utilizables (paso 2): el motor solicita CU-15; si obtiene pruebas admitidas continúa en el paso 3; si no, registra «no se pudo validar» y mantiene «sin validar». Termina. C · Entorno aislado no disponible, tiempo agotado o error de infraestructura (pasos 3, 4 o 6): el sistema registra el resultado «no se pudo validar» e indica la causa. No ejecuta código fuera del entorno aislado y mantiene la propuesta en estado «sin validar». Termina. D · Las pruebas fallan sobre el original (paso 4): se registra «no se pudo validar» por falta de una referencia satisfactoria; la propuesta sigue «sin validar». Termina. E · El diff no se aplica a la copia (paso 5): la propuesta se registra como «descartada» con el motivo. Termina. F · La propuesta falla en N pruebas (paso 6): se registra «rompe N pruebas» con el número real y la evidencia; la propuesta no se marca «validada» ni puede quedar recomendada. Termina. |
| **Postcondiciones** | Resultado registrado; solo «conserva el comportamiento» con evidencia permite marcar la propuesta «validada» (RN-03). Si el resultado es «rompe N pruebas» o «no se pudo validar», la propuesta no queda validada. El proyecto del usuario no se modifica.  Nota de revisión de la versión desplegada: al intentar validar una alternativa, el sistema muestra: «El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo». Por esta razón, no se ejecutan las pruebas y el resultado se registra como «No se pudo validar». La propuesta permanece «sin validar». |
| **Qué recibe el modelo** | Nada: este caso no consulta al modelo. |
| **Qué devuelve el modelo** | Nada: la salida («conserva el comportamiento», «rompe N pruebas» o «no se pudo validar») la produce el entorno aislado. |
| **Si el modelo no responde (RNF-12)** | No aplica directamente; si CU-15 no obtuvo pruebas por falta de respuesta del proveedor, la propuesta queda «sin validar» y el reporte estático sigue disponible. |
| **Requerimientos** | RF-23; relacionados: RF-19, RF-22, RF-24, RF-33, RF-35, RN-03 y RNF-01.  |

CU-17 · Resumir y priorizar el diagnóstico

| Campo | Descripción |
| :---- | :---- |
| **Actor(es)** | Motor de análisis; proveedor del modelo como agente con herramientas de solo lectura; desarrollador como beneficiario (consulta el resultado). |
| **Precondiciones** | Análisis terminado con la lista de hallazgos disponible; contexto revisado si existe; aceptación del envío (RN-09). |
| **Flujo principal** | 1\. El motor obtiene la lista de hallazgos y el contexto disponible. \[A\] 2\. El sistema comprueba la aceptación del envío y el tope de consumo. \[B\] 3\. El motor solicita el resumen y habilita únicamente herramientas de lectura. \[C\] 4\. El proveedor devuelve el resumen y la lista priorizada. \[D\] 5\. El sistema valida esquema, idioma, máximo de 200 palabras, hasta cinco prioridades e identificadores existentes. \[E\] 6\. El sistema comprueba que incluya todos los críticos si hay hasta cinco y, si hay más, que la lista contenga solo críticos. \[E\] 7\. El sistema comprueba las referencias al contexto y las razones de prioridad. \[E\] 8\. El sistema muestra el resumen y las prioridades como \[IA\], junto con el modelo, la versión y el estado. Mientras se genera la respuesta, muestra el estado «Resumiendo». |
| **Flujos alternos** | A · La lista de hallazgos está vacía (paso 1): el motor solicita un resumen sin defectos ni prioridades inventados; la lista priorizada queda vacía. Continúa en el paso 2\. B · Sin aceptación o sin cuota (paso 2): el sistema no consulta al proveedor y muestra el reporte estático con aviso. Termina. C · El agente solicita ejecutar código (paso 3): el sistema rechaza la petición, registra el intento y continúa permitiendo solo consultas de lectura. D · El proveedor no responde (paso 4): el sistema conserva el reporte estático e informa que el resumen no está disponible. Termina. E · Incumple esquema, citas, longitud o prioridad (pasos 5 a 7): el sistema descarta la respuesta, registra el motivo y conserva el reporte estático sin resumen. Termina. |
| **Postcondición** | Resumen y prioridades basados en hallazgos existentes, o ausencia informada. El agente no ejecuta código. |
| **Que recibe el modelo** | La lista de hallazgos y el contexto revisado, delimitados como datos, más herramientas de solo lectura (consultar hallazgos, leer un fragmento, consultar el contexto). |
| **Que devuelve el modelo** | JSON con el resumen en español (máximo 200 palabras) y hasta cinco identificadores de hallazgos con su justificación. |
| **Si el modelo no responde (RNF-12)** | El sistema conserva el reporte estático e informa que el resumen no está disponible. |
| **Requerimientos** | RF-34; relacionados: RF-24, RNF-12 y RNF-16. |

**Nota:** El formato y la estructura de las fichas de casos de uso de este documento se tomaron como referencia del documento final del Sprint 7, con el propósito de mantener la continuidad y uniformidad en la documentación del proyecto. 

**A28.2 Trayectorias alternativas de espera y error (servidor despertando, servicio de IA caído, entorno aislado no disponible) en los casos que las tienen** 

Se revisaron las fichas de casos de uso para incorporar las trayectorias alternativas relacionadas con los tiempos de espera y la indisponibilidad de servicios externos o del entorno aislado. Se especifica cómo responde el sistema y qué sucede con la información cuando no es posible completar una operación. 

| Caso de uso | Situación | Trayectoria alternativa o excepción |
| :---- | :---- | :---- |
| CU-05 · Lanzar un análisis  | Servidor despertando  | El sistema muestra «Comprobando el proyecto» mientras espera que el servicio de análisis esté disponible. Cuando responde, continúa con el análisis.  |
| CU-05 · Lanzar un análisis  | Error de conexión con la API  | El sistema informa que no fue posible completar la solicitud y permite reintentar cuando la opción esté disponible.  |
| CU-12 · Procesar contexto con IA  | Proveedor de IA no disponible  | El sistema informa que no pudo procesar el contexto, conserva el texto original y permite continuar con el análisis estático.  |
| CU-13 · Explicar un hallazgo  | Proveedor de IA no disponible  | El sistema informa que no fue posible generar la explicación y conserva el hallazgo y el reporte estático.  |
| CU-14 · Proponer alternativas  | Proveedor de IA no disponible o respuesta inválida   | El sistema informa que no pudo obtener una propuesta, conserva el reporte estático y permite reintentar cuando la opción esté disponible.  |
| CU-15 · Generar pruebas  | Proveedor de IA no disponible  | No se generan pruebas. Se conserva el reporte estático y la propuesta permanece sin validar.  |
| CU-16 · Validar alternativa  | Entorno aislado no disponible  | El sistema registra «No se pudo validar», indica la causa y mantiene la propuesta «sin validar». No ejecuta código fuera del entorno aislado.  |
| CU-17 · Resumir y priorizar  | Proveedor de IA no disponible  | El sistema conserva el reporte estático e informa que el resumen y la priorización no están disponibles.  |

### **Consideraciones**

* Cuando el proveedor de IA no responde, el sistema debe conservar la información original y permitir consultar el resultado estático.  
* Cuando el entorno aislado no está disponible, no se debe ejecutar código fuera de él ni marcar una propuesta como validada.  
* Los estados de espera permiten informar al desarrollador que una operación sigue en proceso, sin dar la impresión de que el sistema dejó de responder.  
* Los mensajes específicos deben corresponder a los definidos en cada ficha y a los observados en la aplicación.

