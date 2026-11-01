### **A33 \- Prueba piloto de usabilidad**

**Objetivo**: Realizar una prueba piloto de usabilidad de Sentinels con dos personas ajenas al equipo, utilizando el instrumento elaborado en A32 \- Instrumento de la prueba de usabilidad, para evaluar la facilidad de uso de la aplicación, registrar los resultados de cada tarea y las puntuaciones SUS, así como identificar problemas de uso y posibles ajustes al instrumento antes de su aplicación formal. 

**A33 \- Aplicación del instrumento**

**Resultados del Participante 1**

| Tarea | ¿Completada? | Tiempo | Errores u observaciones |
| ----- | ----- | ----- | ----- |
| Crear proyecto | Sí | 6 s | No hubo errores al crear el proyecto. |
| Cargar ZIP | Sí | 11 s | No tuvo errores el sistema.  |
| Analizar código | Sí | 4 s | No tuvo errores el sistema.  |
| Encontrar hallazgo más grave | Sí | 2 a 3 s | Ningún error marcado y no hay observaciones. |
| Consultar explicación | Sí | 1:45 s | El participante le dio click en «Proponer corrección» y le dio un aviso «Para usar la IA primero acepta el envío al proveedor», lo cual el participante se fue al encabezado superior donde dice «Ajustes» no encontró nada acerca de la aceptación, le dio en «Volver al proyecto» «Ver reporte», volvió a seleccionar el hallazgo, nuevamente en «Proponer corrección» y le dio un aviso «Para usar la IA primero acepta el envío al proveedor» y le dio en «Explicar con IA» y le da el aviso de «Para usar la IA primero acepta el envío al proveedor, Ir a aceptar el uso de IA»  lo que lo dirige a «Aceptación para usar IA» botón de  «Aceptar»  botón «Volver al hallazgo»; lo que note aquí es que no lo llevaba como tal a la pantalla de «Tablero de hallazgos»  si no a la pantalla de «Cargar Código y Contexto» y tiene que volver a darle en el botón de «Ir al tablero de análisis». Después, selecciono de nuevo el hallazgo con severidad Baja cuando le dio en «Proponer corrección» si le mostró la colección (un recuadro negro con codigo) y despues dio click en «Explicar con IA» y todo bien.  |

| Métrica | Resultados |
| ----- | ----- |
| Tasa de éxito  | $=\left({\frac{1}{2}=0.5}\right)\times 100=50%$ |
| Errores  | 2 errores  |
| SUS | Impares: 3+4+4+5+4 \= 20 Pares: 2+2+2+2+1 \= 9 SUS= \[(20-5)+(25-9)\] x 2.5 \= SUS= \[15+16\] x 2.5 \= SUS= 31 x 2.5 \= 77.5 El resultado se interpreta como ACEPTABLE. |

El participante dio comentarios/sugerencias:

* Es muy redundante que tiene el botón de \+ nuevo proyecto y también tenga una sección que dice que no tengo proyecto y aparece "Crea tu primer proyecto para comenzar".  
* En la pantalla de «Tablero de hallazgos tanto en la propuesta de corrección y explicación con IA», sugiere que “se pueda elegir la IA porque tenemos el básico  y si hay códigos complejos puede fallar.”  
* En la pantalla de «Tablero de hallazgos», en la tarjeta de «Detalle de hallazgo», cuando consulta los hallazgos la descripción no se ve que cambie mucho la información, sugiere que tal vez se limpie la tarjeta cuando se cambie de hallazgo.   
* No entiende lo que quiere decir en la pantalla de «Tablero de hallazgos», la sección de abajo «Reglas evaluadas (21) — lo que no está aquí no se evaluó (RN-06)».   
* En la pantalla de «Tablero de hallazgos» «Explicación con IA», sugiere que el texto que genere se en un formato \- alinear- justificado. 

**Resultados del Participante 2**

| Tarea | ¿Completada? | Tiempo | Errores u observaciones |
| ----- | ----- | ----- | ----- |
| Crear proyecto | Sí | 6 segundos | No hubo errores al crear el proyecto. |
| Cargar ZIP | Sí | 25  segundos | Lo que pasó es que en la pantalla «Cargar Código y Contexto», en la tarjeta para cargar el ZIP, hay un botón que dice «Subir archivo ZIP»  pero esta solo como lectura, el participante le daba click y no pasaba nada, hasta que después le dio en «Seleccionar archivo» que está dentro de la zona punteada, el botón  «Subir archivo ZIP» se activo (cambio de color) y ya le dio click y aparecen los documentos que tiene su archivo. |
| Analizar código | Sí | 6 segundos | No tuvo errores el sistema.  |
| Encontrar hallazgo más grave | Sí | 2 a 3 segundos | Ningún error marcado y no hay observaciones. |
| Consultar explicación | Sí | 46.50 s | El participante le dio click en «Proponer corrección» y le dio un aviso «Para usar la IA primero acepta el envío al proveedor», enseguida le dio en «Explicar con IA» y le da el aviso de «Para usar la IA primero acepta el envío al proveedor,   Ir a aceptar el uso de IA»  lo que lo dirige a «Aceptación para usar IA» botón de  «Aceptar»  botón «Volver al hallazgo»; lo que note aquí es que no lo llevaba como tal a la pantalla de «Tablero de hallazgos»  si no a la pantalla de «Cargar Código y Contexto» y tiene que volver a darle en el botón de «Ir al tablero de análisis». La participante seleccionó un hallazgo con severidad Crítica, le dio click en  «Proponer corrección» y le notifica que «No se pudo proponer una corrección aplicable», la explicación con IA si la genero.  |

Nota: Como observación, el participante terminó de realizar la tarea con la que se solicitó ayuda, después por curiosidad seleccionó un hallazgo con severidad Baja y en el «Detalle del hallazgo» «Proponer corrección» le arrojó «El servicio externo no respondió; lo demás sigue funcionando».

* Solo mencionó que como sugerencia estaría bien que también se pudiera subir un solo archivo .py y no un ZIP completo. 

| Métrica | Resultados |
| ----- | ----- |
| Tasa de éxito  | $=\left({\frac{1}{2}=0.5}\right)\times 100=50%$ |
| Errores  | 2 errores  |
| SUS | Impares: 4+4+4+4+5 \=21 Pares: 3+2+2+1+1 \= 9 SUS= \[(21-5)+(25-9)\] x 2.5 \= SUS= \[16+16\] x 2.5 \= SUS= 33 x 2.5 \= 80 El resultado se interpreta como ACEPTABLE. |


  


  


  


  


  


  


  

**A33.2 \- Cambios y Problemas** 

A partir de los resultados obtenidos durante la prueba piloto, se identificaron algunos aspectos del instrumento que necesitan modificarse antes de su aplicación definitiva. También se analizaron las dificultades que tuvieron los participantes al utilizar Sentinels, considerando las pantallas en las que ocurrieron.

Los problemas de uso identificados son: 

1. **Cuota de uso:** Lo que identifique es que desde el inicio cuando el nuevo usuario ingresa le indica «Cuota de IA hoy: 20 de 20», y es visible en todas las pantallas porque aparece en el encabezado superior; la cuota va cambiando, por ejemplo, dice 20 de 20, y si hace una Propuesta de corrección y después una Explicación con IA, cuando regresa a  proyectos ya le aparece «Cuota de IA hoy: 18 de 20».

![][image1]

2. **Aceptación de IA:** Lo que identifique que en la pantalla de «Tablero de hallazgos» cuando dan click en «Proponer corrección» le arroja que «Para usar la IA primero acepta el envío al proveedor», el usuario no sabe a dónde dirigirse para aceptarlo; en el caso de cuando da click en «Explicar con IA»  le da el aviso de «Para usar la IA primero acepta el envío al proveedor,   Ir a aceptar el uso de IA» pero si tiene en donde ir para aceptarlo; en la pantalla de «Cargar Código y Contexto» a lado izquierdo del botón «Ir al tablero de análisis» hay otro que dice «Aceptación de IA»  pero el usuario no le tomo importancia o no se percato de el porque esta en color balnco.   
   Nota: El participante después por curiosidad quiso probar el sistema con con otro archivo lo cual creó otro proyecto, hizo el mismo procedimiento hasta la pantalla de «Tablero de hallazgos» «Proponer corrección» y le volvió a solicitar que aceptara el envío al proveedor; entonces la aceptación de la IA el sistema lo hace por proyecto y no en general, es decir, que solo haga la configuración de aceptar la IA una sola vez para su uso definitivo.   
3. **Pantalla principal SENTINELS:** Lo que identifique es que cuando el usuario accede a la plataforma solo aparece el nombre **SENTINELS \- Gestión y diagnóstico de proyectos Python** y el botón de «\+Nuevo proyecto» y aparece la silueta esqueleto como si estuviera cargando y fuera aparecer pero no aparece nada, esto en la pantalla de inicio. Como fue en el caso de los participantes:  
* Participante 1: Creo la cuenta en Sentinels, lo que la dirigió a su correo para la confirmación, en su correo al abrir el mensaje le apareció una liga que al darle click  le abrió una nueva pestaña de la plataforma de Sentinels y puso nuevamente el correo y contraseña, cuando la dejó acceder apareció lo descrito anteriormente, la reacción de la participante fue de no saber que hacer, espero un minuto y la página siguió igual, lo que hizo fue cerrar esa pestaña y se  dirigió a la pestaña donde le solicitó registrarse, ingreso de nuevo el correo y la contraseña, cuando accedió apareció  **SENTINELS \- Gestión y diagnóstico de proyectos Python** y el botón de «\+Nuevo proyecto», unos 5 segundos despues aparecio la sección que dice que no tiene proyectos "Crea tu primer proyecto para comenzar".  
* Participante 2: En el caso de este participante fue lo mismo pero el si se espero en la pestaña donde le dio click en la liga de la confirmación del correo, tardo aprox dos minutos para que desapareciera el esqueleto y apareciera la sección que dice que no tiene proyectos "Crea tu primer proyecto para comenzar".

Los ajustes que se considera necesario realizar al instrumento para obtener información más precisa durante su aplicación definitiva son: 

* T1. Crear un proyecto: especificar en el criterio de éxito que el proyecto debe quedar creado y aparecer en la lista de proyectos.  
* T2. Cargar un ZIP: precisar que se debe registrar si el participante identifica por sí mismo las opciones disponibles para cargar el código.  
* T3. Iniciar el análisis: conservar la tarea, pero agregar un registro del tiempo que tarda en iniciar o finalizar el análisis, así como de cualquier mensaje que genere confusión.  
* T4. Encontrar el hallazgo más grave: precisar que se considera exitosa cuando el participante identifica correctamente el hallazgo con mayor severidad.  
* T5. Consultar la explicación: agregar un criterio para registrar si el participante logra encontrar la opción de explicación con IA y si comprende el consumo de cuota.

Sería conveniente agregar al formato de observación un espacio para registrar cuánto tiempo espera el participante cuando una pantalla está cargando, qué acciones realiza mientras espera y si necesita ayuda para encontrar alguna función. Esto no solo ayudaría a medir si se completan las tareas, sino que también ayude a identificar con mayor claridad dónde surgen las dificultades.

Recomendación:   
En mi punto de vista y partiendo de ver las reacciones de los participantes, en general de las tareas que puede realizar un usuario, es que si aparezcan las instrucciones explicitas en la pantalla inicial de SENTINELS \- Gestión y diagnóstico de proyectos Python, el botón de «+Nuevo proyecto» y la sección que indica que no tiene proyectos «Crea tu primer proyecto para comenzar» podría aparecer información dando un pequeño contexto de lo que hace SENTINELS y lo que puede y no puede hacer el usuario. Por ejemplo:  
T1. Crear un proyecto   
T2. Cargar un ZIP (aquí indicar todas las opciones que tiene para cargar su código).  
T3. Iniciar el análisis (esta parte esta bien porque solo cuando el proyecto no se ha analizado se lo hace saber)  
T4. Encontrar el hallazgo más grave (indicar  que puede consultar cada uno de los hallazgos encontrados y ver su explicación, etc.; porque los participantes si completaron la tarea pero se quedaron pensando que hacer hasta pues dieron click en el hallazgo)  
T5. Consultar la explicación (podría ser que le indique que por cada consulta consume 1 cuota)

Nota: Antes de registrarse en Sentinels les llega correo a los usuarios, lo que identifique es que este usuario en lo que abrió una pestaña para abrir su correo y checar el mensaje, cuando dio click en la liga de confirmación quiso ingresar su contraseña y le mandó un aviso de que había expirado el tiempo.

Investigue un poco porque el participante se le hizo raro de que dio muy poco tiempo y encontré:  
   
La verificación del correo electrónico permite comprobar que el usuario tiene acceso a la dirección proporcionada durante el registro. Para ello, se recomienda utilizar enlaces seguros, de un solo uso y con una vigencia limitada, evitando activar la cuenta antes de completar la verificación (OWASP Foundation, s. f.).

Aunque no existe un periodo de caducidad universal, plataformas como GitHub y Stripe utilizan 24 y 48 horas, respectivamente (GitHub Docs, s. f.; Stripe, s. f.). Por ello, se propone una vigencia de 24 horas para los enlaces de confirmación, que deberán invalidar después de su uso y permitir solicitar uno nuevo si caducan.  
**Referencias:**   
OWASP Foundation. (s. f.). Email validation and verification. OWASP Cheat Sheet Series. https\://cheatsheetseries.owasp.org/cheatsheets/Email\_Validation\_and\_Verification\_Cheat\_Sheet.html

GitHub Docs. (s. f.). Troubleshooting email verification. https\://docs.github.com/en/account-and-profile/how-tos/email-preferences/troubleshooting-email-verification

Stripe. (s. f.). Preguntas frecuentes sobre el vencimiento del enlace. https\://support.stripe.com/questions/verification-link-expiration-faq?locale=es-419  


[image1]: <data:image/png;base64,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>