# **SP4-A31 · Mockups del tablero y del detalle del hallazgo**

## **Archivos**

* `Tablero-c.png`: mockup del tablero de hallazgos en modo claro.  
* `Tablero-o.png`: mockup del tablero de hallazgos en modo oscuro.  
* `DetalleHallazgo-c.png`: mockup del detalle de un hallazgo en modo claro.  
* `DetalleHallazgo-o.png`: mockup del detalle de un hallazgo en modo oscuro.

Los mockups representan las pantallas del sistema Sentinels y utilizan datos ilustrativos para mostrar la distribución de los componentes y la información que presenta cada pantalla. Los datos mostrados no representan necesariamente resultados reales de una ejecución de la API.

### **Paleta compartida: modo claro**

* **Fondo principal:** `#EAF1F3`, para el fondo general de las pantallas.  
* **Superficie:** `#FFFFFF`, para las tarjetas y los paneles de información.  
* **Superficie suave:** `#F9FAFB`, para encabezados de tablas y superficies auxiliares.  
* **Barra de navegación:** `#123C4A`, para conservar la identidad visual de Sentinels.  
* **Color de marca:** `#123C4A`, para los elementos que utilizan el color principal de marca.  
* **Marca al pasar el cursor:** `#0C2C37`, para el estado de interacción correspondiente.  
* **Color de acento:** `#19C7A5`, para destacar elementos interactivos y estados seleccionados.  
* **Color de acento fuerte:** `#0B7A66`, para indicadores activos y contornos de enfoque.  
* **Texto asociado al acento:** `#123C4A`, para el texto de los botones principales.  
* **Texto principal:** `#111827`, para títulos y contenido principal.  
* **Texto secundario:** `#344054`, para descripciones y datos secundarios.  
* **Texto terciario:** `#475467`, para etiquetas y metadatos.  
* **Texto suave:** `#667085`, para notas y textos de apoyo.  
* **Bordes:** `#E5E7EB`, para delimitar paneles, tablas, controles y divisores.  
* **Controles:** `#7D8B96`, para los bordes de los controles de formulario.  
* **Severidad crítica:** `#DC2626`.  
* **Severidad alta:** `#C2410C`.  
* **Severidad media:** `#A16207`.  
* **Severidad baja:** `#4A6170`.  
* **Muescas vacías de severidad:** `#C9D2D8`.  
* **Texto de aviso:** `#8A5A12`.  
* **Fondo de aviso:** `#FCF3DF`.  
* **Fondo del código:** `#111827`.  
* **Texto del código:** `#E5E7EB`.  
* **Números de línea:** `#98A2B3`.  
* **Línea de código resaltada:** token semántico `codigo-linea-resaltada`, con valor `#243044`. El borde izquierdo del resaltado utiliza el color asociado a la severidad del hallazgo.

### **Paleta compartida: modo oscuro**

* **Fondo principal:** `#0D1518`, para el fondo general de las pantallas.  
* **Superficie:** `#141D21`, para las tarjetas y los paneles de información.  
* **Superficie suave:** `#1B262A`, para encabezados de tablas y superficies auxiliares.  
* **Superficie elevada:** `#233035`, para los elementos que necesitan distinguirse del fondo.  
* **Barra de navegación:** `#123C4A`, para conservar la identidad visual de Sentinels.  
* **Color de marca:** `#B9CED5`, para los elementos que utilizan el color principal de marca en modo oscuro.  
* **Marca al pasar el cursor:** `#E3EDF0`, para el estado de interacción correspondiente.  
* **Color de acento:** `#19C7A5`, para destacar elementos interactivos y estados seleccionados.  
* **Color de acento fuerte:** `#4BD6BA`, para indicadores activos y contornos de enfoque.  
* **Texto asociado al acento:** `#082029`, para el texto de los botones principales.  
* **Texto principal:** `#E2E9EC`, para títulos y contenido principal.  
* **Texto secundario:** `#C3CCD0`, para descripciones y datos secundarios.  
* **Texto terciario:** `#9CAAB0`, para etiquetas y metadatos.  
* **Texto suave:** `#87989F`, para notas y textos de apoyo.  
* **Bordes:** `#314046`, para delimitar paneles, tablas, controles y divisores.  
* **Controles:** `#6D7F86`, para los bordes de los controles de formulario.  
* **Severidad crítica:** `#F97066`.  
* **Severidad alta:** `#F97A51`.  
* **Severidad media:** `#D59651`.  
* **Severidad baja:** `#B0C4D2`.  
* **Muescas vacías de severidad:** `#314046`.  
* **Texto de aviso:** `#EBB57D`.  
* **Fondo de aviso:** `#361D00`.  
* **Fondo del código:** `#070D10`.  
* **Texto del código:** `#E5E7EB`.  
* **Números de línea:** `#98A2B3`.  
* **Línea de código resaltada:** token semántico `codigo-linea-resaltada`, con valor `#243044`. El borde izquierdo del resaltado utiliza el color asociado a la severidad del hallazgo.

## **1\. Pantalla: Tablero**
![Pantalla 1](Tablero-c.png)
![Pantalla 1](Tablero-o.png)

El tablero presenta un resumen del análisis y permite consultar los hallazgos detectados.

* **Encabezado del tablero:** identifica los resultados del análisis. RF-25.  
* **Conteos por eje y severidad:** resume los hallazgos detectados según los criterios de agrupación definidos. RF-25, RN-02.  
* **Conteos por regla:** agrupa los resultados según la regla que los originó. RF-25.  
* **Lista de hallazgos:** presenta los resultados en una tabla compacta con los datos principales. RF-25.  
* **Severidad:** muestra la clasificación asignada a cada hallazgo: crítica, alta, media o baja. RN-02.  
* **Regla o instrumento de origen:** identifica la regla o herramienta responsable del hallazgo. RF-24.  
* **Archivo y línea:** muestra la ubicación del hallazgo dentro del código para facilitar su localización. RNF-03.  
* **Etiqueta \[IA\]:** distingue el contenido generado por inteligencia artificial cuando esté disponible. RF-24.  
* **Lista de reglas evaluadas:** permite identificar qué reglas se ejecutaron durante el análisis y distinguirlas de las que no se evaluaron. RN-06.  
* **Acceso al detalle:** permite consultar la información del hallazgo seleccionado. RF-25.

## **2\. Pantalla: Detalle del hallazgo**
![Pantalla 1](DetalleHallazgo-c.png)
![Pantalla 1](DetalleHagazgo-o.png)

La pantalla de detalle presenta la información necesaria para identificar, comprender y localizar un hallazgo.

* **Identificación del hallazgo:** presenta el resultado seleccionado y los datos que permiten distinguirlo. RF-25.  
* **Regla de origen:** identifica la regla que produjo el hallazgo. RF-24, RNF-03.  
* **Severidad:** muestra el nivel asignado al hallazgo. RN-02.  
* **Archivo y línea:** indica la ubicación del problema dentro del código fuente. RNF-03.  
* **Mensaje del hallazgo:** describe el problema detectado por el motor. RF-25.  
* **Instrumento y versión:** muestra la herramienta o instrumento que produjo el hallazgo y su versión cuando corresponda. RF-24, RNF-03.  
* **Versión del motor:** identifica la versión del motor que generó el resultado, cuando esté disponible en la respuesta. RNF-03.  
* **Código relacionado:** muestra el fragmento de código asociado al hallazgo. La línea señalada utiliza el token `codigo-linea-resaltada` y un borde izquierdo con el color correspondiente a la severidad.  
* **Explicación contextual:** presenta la explicación en español generada a partir del hallazgo y del contexto del proyecto, cuando esté disponible. RF-21.  
* **Etiqueta \[IA\]:** identifica el contenido generado por el modelo y muestra su nombre y versión cuando esos datos estén disponibles. RF-24.  
* **Estado del resultado de IA:** se muestra únicamente cuando el sistema proporciona ese estado y permite distinguir los resultados según las reglas definidas para la funcionalidad de IA. RF-24.  
* **Estado de validación de una recomendación:** indica si una recomendación fue validada mediante pruebas en el entorno aislado o si permanece sin validar. RF-23, RN-03.

La información de IA y la validación de recomendaciones se presenta por separado de los campos básicos del hallazgo. No se deben mostrar como datos obligatorios del hallazgo si no forman parte de la respuesta correspondiente del sistema.

## **Requisitos cubiertos**

* **RF-21:** explicación de cada hallazgo con el contexto del proyecto.  
* **RF-23:** validación de una recomendación mediante pruebas en el entorno aislado.  
* **RF-24:** identificación del origen de cada hallazgo y de los resultados generados por IA y su estado, cuando corresponda.  
* **RF-25:** tablero del análisis con conteos por eje y severidad, lista de hallazgos y detalle.  
* **RN-02:** cada hallazgo tiene exactamente una severidad: crítica, alta, media o baja.  
* **RN-03:** una recomendación solo se considera validada si sus pruebas pasan en el entorno aislado; si no se pudo ejecutar la validación, se muestra como sin validar.  
* **RN-06:** cada reporte declara las reglas evaluadas. Las reglas que no aparecen en esa lista no se consideran evaluadas.  
* **RNF-03:** trazabilidad mediante archivo, línea, regla o instrumento, y versión del motor.

