**SP10-A25 y A25.3 · Manual de usuario (RNF-15, arrastre de SP9-A05)**
Para evaluar la claridad de las instrucciones, una persona externa al equipo de desarrollo deberá utilizar Sentinels siguiendo únicamente este manual.

La prueba contempla tres tareas principales:

1. Crear un proyecto y cargar código mediante un archivo ZIP.
2. Escribir el contexto, iniciar el análisis y localizar los hallazgos.
3. Abrir un hallazgo, consultar su explicación con IA y revisar las alternativas.

Durante la prueba no se proporcionarán explicaciones adicionales. Se registran las dificultades que presente la persona y los cambios realizados al manual para mejorar su comprensión.

|Tarea|¿Se atoró? (Sí/No)|¿En qué paso y qué ocurrió?|¿Qué se corrigió en el manual?|
|-|:-:|:-:|:-:|
|Crear un proyecto y cargar código mediante ZIP.|No|Todo fue claro|Sin cambios|
|Escribir el contexto, iniciar el análisis y localizar los hallazgos.|No|Todo fue claro|Sin cambios|
|Abrir un hallazgo, consultar su explicación con IA y revisar las alternativas.|No|Todo fue claro|Sin cambios|

**Observaciones generales de la prueba:**

Inicialmente el usuario leyó el manual, después el usuario iba realizando las tareas y si tenía duda abría el manual. Todo fue claro para el usuario sólo que cuando quiso consultar sobre el contexto y actualizarlo no la llevaba como tal a un apartado para que lo actualizara, tuve que regresar a la pantalla de Cargar código y contexto.

\*\*\* Notas observadas:\*

* Cuando carga un zip y no es válido sigue mostrando que carga y como si se estuviera revisando el proyecto, aunque ya arrojo el mensaje de error.
* Se hizo prueba con pegar un código que no sea Python, el sistema si lo proceso y lo analizo pero no dio hallazgos, y no arrojo mensaje de que no era compatible.
-En la pantalla de Reglas de negocio esta un botón de editar contexto pero cuando le das clic no te lleva a que puedas editar el contexto si no a Revisión del contexto procesado, pero es para que la IA proponga no para que el usuario modifique su contexto.

**Cambios realizados después de la prueba:**
De la versión 1 cambiaron unas secciones, pero no influyo en el procedimiento ya que se agregaron algunas opciones para el usuario como exportar los resultados.

**A05.4 ¿Qué hice?**

Realice la segúnda versión del manuial de Sentinels, con la versión desplegada el Jueves 26 de noviembre, se realizó la prueba con una persona externa para evaluar la claridad de las instrucciones y la facilidad para completar las actividades descritas.

**Nota**: Las subactividades A25.1, A25.2 y A25.4, se comparten en pdf para no perder el formato del archivo, se encuentra como ortiz-manual-s10.pdf.
