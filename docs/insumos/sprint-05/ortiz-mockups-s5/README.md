# Mockups de Sprint 5

## Descripción

Mockups de las pantallas de Sentinels para representar el encabezado de navegación, los ajustes, la conexión con GitHub y la visualización de una corrección propuesta por IA. Los datos mostrados son ilustrativos y no representan operaciones reales de la APIv(es solo para ejemplificar).

# Pantalla de Encabezado
![Pantalla 1](Encabezado.png)

- **Logotipo y nombre Sentinels:** identifican la aplicación; elemento visual.
- **Menú Inicio:** identifica la sección actual de la aplicación; elemento de navegación.
- **Menú de cuenta:** muestra el correo de la cuenta y permite desplegar las opciones del usuario; relacionado con RF-01 por el flujo de sesión.
- **Opción «Mi perfil»:** representa el acceso al perfil del usuario.
- **Opción «Ajustes»:** representa el acceso a la configuración.
- **Opción «Tema — Claro/Oscuro»:** representa la selección del tema visual.
- **Opción «Salir»:** representa el cierre de sesión; RF-01.
- **Indicador «Cuota restantes hoy: n de m»:** muestra el consumo diario de consultas; RN-04.
- **Título «Inicio»:** identifica la pantalla principal; elemento visual.
- **Texto descriptivo:** explica que desde esta pantalla se puede consultar el estado de los análisis; elemento informativo.
- **Botón «Ir a repositorios»:** representa la navegación hacia los repositorios disponibles; RF-04.
- **Tarjeta «Repositorios analizados»:** muestra el total de repositorios analizados; elemento de resumen.
- **Tarjeta «Hallazgos encontrados»:** muestra el total de hallazgos; relacionada con RF-07 a RF-18, que definen las reglas de análisis.
- **Tarjeta «Consultas restantes hoy»:** presenta el saldo diario de consultas; RN-04.
- **Sección «Actividad reciente»:** presenta los análisis recientes y sus resultados; relacionada con la consulta de reportes del CU-06.
- **Columna «Repositorio»:** identifica el repositorio de cada registro; elemento informativo.
- **Columna «Hallazgos»:** muestra la cantidad de hallazgos de cada análisis; relacionada con RF-07 a RF-18.
- **Columna «Último análisis»:** muestra cuándo se realizó el análisis; elemento informativo.
- **Columna «Estado»:** indica el resultado o estado del análisis; relacionada con el seguimiento del análisis.
- **Estado vacío «Aún no tienes proyectos»:** informa que todavía no hay proyectos disponibles; relacionado con RF-02, creación de proyectos.
- **Texto «Crea uno para subir tu código Python»:** orienta al usuario sobre el siguiente paso; relacionado con RF-02.
- **Botón «Nuevo proyecto»:** representa el inicio de la creación de un proyecto; RF-02.


# Pantalla de Ajustes
![Pantalla 1](Ajustes.png)

- **Logotipo y nombre Sentinels:** identifican la aplicación; elemento visual.
- **Enlace «Inicio»:** permite regresar a la pantalla principal.
- **Ruta «Ajustes»:** identifica la sección actual.
- **Indicador de cuota diaria:** representa las consultas disponibles del usuario; relacionado con RN-04.
- **Menú de cuenta:** muestra el correo de ejemplo y permite abrir las opciones de usuario.
- **Texto «Administra tus preferencias y las conexiones de tu cuenta»:** describe la finalidad de la sección.
- **Menú lateral «Cuenta»:** muestra el panel de información de la cuenta.
- **Menú lateral «Notificaciones»:** muestra las preferencias de notificación.
- **Menú lateral «GitHub»:** dirige a la pantalla de conexión con GitHub.
- **Apartado «Información de cuenta»:** agrupa los datos básicos del usuario.
- **Campo «Nombre»:** muestra un nombre de ejemplo editable.
- **Campo «Correo electrónico»:** muestra un correo de ejemplo editable.
- **Campo «Plan actual»:** presenta el plan como información ilustrativa y deshabilitada.
- **Botón «Guardar cambios»:** muestra un aviso de demostración-
- **Apartado «Uso diario»:** presenta información sobre el consumo de consultas.
- **Texto «Consultas utilizadas»:** identifica el consumo diario de consultas.
- **Barra de progreso:** representa visualmente el uso de la cuota; su porcentaje es ilustrativo.
- **Aviso sobre la cuota:** indica que el dato debe obtenerse del servicio real de la API.

# Pantalla de Detalle del hallazgo con diff
![Pantalla 1](Diff.png)


- **Logotipo y nombre Sentinels:** identifican la aplicación; elemento visual.
- **Enlace «Inicio»:** permite regresar a la pantalla principal.
- **Ruta «Análisis»:** identifica la sección a la que pertenece el detalle.
- **Indicador de cuota diaria:** representa las consultas restantes; relacionado con RN-04.
- **Encabezado «Análisis de código»:** identifica el contexto de la pantalla.
- **Título «Detalle del hallazgo»:** identifica la vista del hallazgo seleccionado.
- **Texto descriptivo:** indica que se deben revisar la explicación y la propuesta antes de decidir.
- **Indicador de severidad «Alta»:** muestra la clasificación del hallazgo.
- **Muescas de severidad:** representan visualmente el nivel de severidad mediante cuatro marcas, con la última sin relleno.
- **Botón «Volver al inicio»:** permite regresar a la pantalla de inicio.
- **Campo «Archivo»:** identifica la ruta del archivo donde se encuentra el hallazgo.
- **Campo «Regla»:** identifica la regla asociada al hallazgo; en el ejemplo se muestra RF-13, inyección de código.
- **Aviso «Importante: Solo es ejemplo»:** advierte que el contenido mostrado es ilustrativo.
- **Panel «Código original»:** muestra el fragmento original de código y resalta la línea eliminada.
- **Panel «Código sugerido»:** presenta la propuesta de modificación y resalta la línea agregada.
- **Resaltado rojo:** identifica el fragmento que se propone eliminar o sustituir.
- **Resaltado verde:** identifica el fragmento propuesto como reemplazo.
- **Apartado «Explicación de la propuesta»:** describe el motivo del cambio sugerido por la IA.
- **Etiqueta «[IA] · no validada»:** advierte que la propuesta requiere revisión.
- **Advertencia sobre compatibilidad:** indica que debe verificarse que el cambio funcione con los datos que espera el programa.
- **Texto de revisión:** recuerda que la propuesta no debe aplicarse automáticamente.
- **Botón «Rechazar»:** muestra un aviso de demostración; no ejecuta cambios reales.
- **Botón «Aplicar corrección»:** muestra un aviso de demostración; no modifica archivos reales.

# Pantalla de Conexión con GitHub
![Pantalla 1](GitHub.png)

- **Logotipo y nombre Sentinels:** identifican la aplicación; elemento visual.
- **Enlace «Inicio»:** permite regresar a la pantalla principal.
- **Enlace «Ajustes»:** permite acceder a las opciones de configuración.
- **Enlace «GitHub»:** identifica la sección actual.
- **Indicador de cuota diaria:** representa las consultas restantes; relacionado con RN-04.
- **Menú de cuenta:** muestra el correo de ejemplo y permite desplegar opciones del usuario.
- **Título «Conexión con GitHub»:** identifica la finalidad de la pantalla.
- **Texto «Conexión de tu cuenta»:** describe brevemente la sección.
- **Botón «Desconectar»:** representa la acción de desvincular la cuenta de GitHub; solo muestra un aviso y no desconecta una cuenta real.
- **Tarjeta «GitHub»:** agrupa la información de la cuenta conectada.
- **Campo «Nombre de usuario»:** muestra un nombre de ejemplo asociado a la cuenta.
- **Campo «Correo electrónico»:** muestra el correo de ejemplo de la cuenta.
- **Campo «Conectado desde»:** presenta una fecha ilustrativa de conexión.
- **Indicador «Conectado»:** representa el estado de la conexión; es un botón deshabilitado y no verifica el estado real.
- **Apartado «Tus repositorios»:** agrupa los repositorios disponibles para consulta.
- **Buscador «Buscar repositorios...»:** permite filtrar la lista por nombre de repositorio.
- **Columna «Repositorio»:** muestra el nombre de cada repositorio.
- **Columna «Visibilidad»:** indica si el repositorio es público o privado.
- **Columna «Último análisis»:** muestra cuándo se analizó por última vez cada repositorio o si aún no tiene análisis.
- **Repositorio «sentinels-web»:** ejemplo de repositorio privado con un análisis de hace dos días.
- **Repositorio «proyecto-final»:** ejemplo de repositorio público con un análisis de hace cinco días.
- **Repositorio «mi-app»:** ejemplo de repositorio público que todavía no tiene análisis.
- **Apartado «Permisos de acceso»:** informa que la aplicación debe explicar los permisos solicitados a GitHub.
- **Aviso sobre repositorios privados:** señala que su visualización debe depender de la autorización concedida por GitHub.

## Consideraciones

- Los números,textos, repositorios, fechas y estados mostrados son datos ilustrativos del mockup.
- Los botones y enlaces representan la navegación prevista; su presencia visual no confirma que estén conectados a la API.