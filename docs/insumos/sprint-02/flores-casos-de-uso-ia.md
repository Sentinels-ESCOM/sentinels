# SP2-A17 - Detalle de los casos de uso de la capa de IA

**Responsable:** Mariana Flores López. 
**Fecha:** 03-10-2026.

## Convenciones

Las fichas siguen el formato de resumen de atributos y trayectorias. Cada paso indica quién actúa. Una referencia [Trayectoria A] conduce a la alternativa A de la misma ficha; sus pasos indican dónde continuar o terminar.


## Caso de uso: CU-12 - Procesar el contexto con IA

### Resumen 
Organiza el contexto del proyecto en reglas de negocio, requerimientos y casos de uso, para que el usuario los revise antes del análisis. 

### Descripción 

| Atributo | Descripción |
|---|---|
| **Actor** | Desarrollador; motor de análisis; proveedor del modelo. |
| **Propósito** | Convertir el contexto del proyecto en elementos verificables y revisados antes del análisis. |
| **Entradas** | Texto de contexto. El modelo recibe ese texto delimitado como dato. |
| **Salidas** | JSON con reglas de negocio, requerimientos y casos de uso, cada uno con ID y frase de origen; lista revisable y conteo de descartes. |
| **Precondiciones** | Proyecto propio accesible; contexto adjunto; consulta autorizada y proveedor configurado. |
| **Postcondiciones** | Lista revisada guardada para el análisis, o procesamiento no disponible informado. |
| **Errores** | Esquema inválido; frase sin respaldo; proveedor sin respuesta. El análisis estático permanece disponible. |
| **Tipo** | Secundario, iniciado por el desarrollador antes del análisis. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-32; relacionados: RF-06, RF-24, RN-08 y RNF-12. |

### Trayectoria principal

1. Desarrollador: solicita procesar el contexto. [Trayectoria A]
2. Sistema: comprueba la aceptación del envío y el tope de consumo. [Trayectoria B]
3. Motor: envía el texto al proveedor como dato delimitado.
4. Proveedor: devuelve los elementos en JSON. [Trayectoria C]
5. Sistema: valida el esquema y las frases de origen, sin distinguir espacios, mayúsculas ni acentos. [Trayectoria D]
6. Sistema: muestra la lista admitida y el número de descartados.
7. Desarrollador: revisa, corrige o acepta los elementos.
8. Sistema: guarda la lista revisada ligada al proyecto.

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** No se proporcionó contexto; se identifica en el paso 1.

**A-1.** Sistema: informa que no recibió contexto.

**A-2.** Sistema: permite continuar con el análisis estático.

**A-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** No hay aceptación de envío o el tope impide la consulta; paso 2.

**B-1.** Sistema: no consulta al proveedor e informa el motivo.

**B-2.** Sistema: conserva el texto y permite continuar con el análisis estático.

**B-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** El proveedor no responde; paso 4.

**C-1.** Sistema: informa que no pudo procesar el contexto y conserva el original.

**C-2.** Sistema: mantiene disponible el análisis estático (RNF-12).

**C-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** El esquema es inválido o alguna frase no tiene respaldo; paso 5.

**D-1.** Sistema: si el esquema es inválido, descarta la respuesta, informa el motivo y termina el caso.

**D-2.** Sistema: si solo hay elementos sin respaldo, los descarta y registra su cantidad.

**D-3.** Continúa en el paso 6 con los elementos admitidos.

*Fin de trayectoria.*

## Caso de uso: CU-13 - Explicar un hallazgo

### Resumen de atributos
Explica en español un hallazgo detectado, por qué es un problema y cómo afecta al proyecto, usando el contexto relacionado cuando existe. 

### Descripción

| Atributo | Descripción |
|---|---|
| **Actor** | Motor de análisis; proveedor del modelo; desarrollador que consulta el detalle. |
| **Propósito** | Explicar qué detectó una regla, por qué es un problema y su efecto, sin agregar hallazgos. |
| **Entradas** | Hallazgo con ID, archivo, línea, regla y severidad; fragmento de código; contexto revisado opcional. El modelo recibe estos datos. |
| **Salidas** | JSON con explicación en español de máximo 120 palabras e IDs de contexto utilizados; explicación [IA] en el detalle. |
| **Precondiciones** | Hallazgo existente producido por regla o herramienta; proyecto accesible; consulta autorizada. |
| **Postcondiciones** | Hallazgo original conservado con explicación admisible o con aviso «sin explicación». |
| **Errores** | Respuesta inválida; archivo/línea/regla distintos; contexto inexistente; exceso de palabras; otra regla o hallazgo añadido; proveedor sin respuesta. |
| **Tipo** | Secundario, solicitado por el motor para un hallazgo existente. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-21 y RF-24; relacionados: RN-08 y RNF-12. |

### Trayectoria principal

1. Motor: selecciona el hallazgo y obtiene el fragmento necesario.
2. Sistema: comprueba aceptación de envío y disponibilidad de cuota. [Trayectoria A]
3. Motor: incorpora el contexto revisado, si contiene elementos relacionados. [Trayectoria B]
4. Motor: solicita la explicación con los datos delimitados.
5. Proveedor: devuelve la respuesta JSON. [Trayectoria C]
6. Sistema: valida esquema, ID, archivo, línea, regla, español, longitud y referencias de contexto; comprueba que no agregue defectos. [Trayectoria D]
7. Sistema: muestra la explicación [IA], modelo y versión, separada del instrumento que produjo el hallazgo.

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** Falta aceptación de envío o se alcanzó el tope; paso 2.

**A-1.** Sistema: no consulta al proveedor y explica el motivo.

**A-2.** Sistema: conserva el hallazgo estático sin explicación.

**A-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** No hay contexto o ningún elemento está relacionado; paso 3.

**B-1.** Motor: solicita la explicación sin atribuirle reglas de negocio inexistentes; los IDs usados quedan vacíos.

**B-2.** Si no se adjuntó contexto, el sistema lo indica.

**B-3.** Continúa en el paso 4.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** El proveedor no responde; paso 5.

**C-1.** Sistema: registra la falla y muestra «sin explicación».

**C-2.** Sistema: conserva el reporte estático y su disponibilidad (RNF-12).

**C-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** La respuesta incumple alguna comprobación; paso 6.

**D-1.** Sistema: descarta la explicación y registra el motivo.

**D-2.** Sistema: mantiene el hallazgo «sin explicación».

**D-3.** Termina el caso de uso.

*Fin de trayectoria.*

## Caso de uso: CU-14 - Proponer una corrección u optimización y medir la mejora

### Resumen 
Propone un cambio de código, comprueba que sea aplicable y esté limitado a la función afectada, solicita su validación y mide la mejora cuando corresponde.

### Descripción
| Atributo | Descripción |
|---|---|
| **Actor** | Motor de análisis; proveedor del modelo; desarrollador. El entorno aislado es un componente de ejecución. |
| **Propósito** | Obtener un cambio limitado a la función afectada, comprobarlo y medir su rendimiento cuando corresponda. |
| **Entradas** | Hallazgo y función afectada completa, enviados al modelo. Para medir: versiones original/propuesta y la misma entrada. |
| **Salidas** | JSON con diff y justificación; comprobaciones de aplicación, sintaxis, alcance y reanálisis; estado de validación y tiempos o «no medido». |
| **Precondiciones** | Hallazgo de optimización o de buenas prácticas/seguridad corregible dentro de una función; función original disponible; consulta autorizada. |
| **Postcondiciones** | Propuesta admisible con estado explícito, o descarte/ausencia informados. Proyecto original sin aplicación automática. |
| **Errores** | Proveedor sin respuesta; diff inaplicable; Python inválido; cambio fuera de la función; imposibilidad de validar o medir. |
| **Tipo** | Secundario, solicitado para un hallazgo; utiliza CU-16 para validar. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-19, RF-20 y RF-33; relacionados: RF-23, RF-24 y RNF-12. |

### Trayectoria principal

1. Motor: identifica el hallazgo y reúne la función afectada.
2. Sistema: comprueba aceptación de envío y tope de consumo. [Trayectoria A]
3. Motor: solicita un diff con su justificación.
4. Proveedor: devuelve la propuesta. [Trayectoria B]
5. Sistema: valida el esquema, aplica el diff sobre una copia y comprueba `ast.parse` y cambios limitados a la función. [Trayectoria C]
6. Motor: reanaliza la copia y registra si desaparece la regla original y si aparecen hallazgos nuevos.
7. Sistema: presenta el diff admisible y su justificación como [IA], inicialmente «sin validar».
8. Motor: solicita CU-16 y registra su resultado. [Trayectoria D]
9. Sistema: si es una optimización medible, ejecuta original y propuesta en el entorno aislado con la misma entrada; reporta tiempos reales. [Trayectoria E]

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** No se autoriza la consulta o no hay cuota; paso 2.

**A-1.** Sistema: no consulta al proveedor e informa el motivo.

**A-2.** Sistema: conserva el hallazgo sin propuesta.

**A-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** El proveedor no responde; paso 4.

**B-1.** Sistema: informa que no hay propuesta disponible.

**B-2.** Sistema: conserva el resultado estático (RNF-12).

**B-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** Esquema, aplicación, sintaxis o alcance inválidos; paso 5.

**C-1.** Sistema: descarta la propuesta y registra la comprobación fallida.

**C-2.** Sistema: no la muestra como propuesta utilizable.

**C-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** CU-16 indica que rompe pruebas o que no pudo validar; paso 8.

**D-1.** Sistema: muestra «rompe N pruebas» o «no se pudo validar» con su causa; no marca «validada».

**D-2.** Continúa en el paso 9; cualquier medición no sustituye la validación.

*Fin de trayectoria.*

### Trayectoria alternativa E

**Condición:** No corresponde medir o la ejecución/medición no está disponible; paso 9.

**E-1.** Sistema: si es una optimización sin medición disponible, muestra «no medido», sin inventar tiempos.

**E-2.** Sistema: si es una corrección sin objetivo de rendimiento, omite la medición.

**E-3.** Termina el caso de uso.

*Fin de trayectoria.*

## Caso de uso: CU-15 - Generar pruebas

### Resumen 
Genera pruebas pytest para una función sin pruebas y comprueba que pasen sobre el código original antes de utilizarlas para validar una propuesta. 

### Descripción 
| Atributo | Descripción |
|---|---|
| **Actor** | Motor de análisis; proveedor del modelo; desarrollador que consulta el resultado. Entorno aislado como componente. |
| **Propósito** | Obtener pruebas para una función sin pruebas y comprobar que pasan sobre la versión original. |
| **Entradas** | Función afectada en su versión original, enviada al modelo. |
| **Salidas** | Archivo pytest dentro de la respuesta de formato fijo; resultados sobre el original y pruebas admitidas o descartadas. |
| **Precondiciones** | Recomendación asociada a una función sin pruebas disponibles; versión original accesible; consulta autorizada. |
| **Postcondiciones** | Pruebas que pasan sobre el original disponibles para CU-16, o ausencia de pruebas utilizables informada. |
| **Errores** | Proveedor sin respuesta; respuesta/pruebas inválidas; fallo sobre el original; entorno indisponible o ejecución incompleta. |
| **Tipo** | Secundario, activado al faltar pruebas para validar una recomendación. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-22; relacionados: RF-23, RF-24 y RNF-12. |

### Trayectoria principal

1. Motor: comprueba que faltan pruebas para la función afectada.
2. Sistema: verifica aceptación de envío y tope de consumo. [Trayectoria A]
3. Motor: solicita pruebas pytest con entradas de ejemplo y resultados del original.
4. Proveedor: devuelve las pruebas. [Trayectoria B]
5. Sistema: valida la estructura y el contenido ejecutable de las pruebas. [Trayectoria C]
6. Sistema: ejecuta las pruebas sobre el original dentro del entorno aislado. [Trayectorias D y E]
7. Sistema: identifica las pruebas admitidas como [IA] y registra su ejecución.
8. Motor: deja las pruebas admitidas disponibles para CU-16.

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** No se autoriza el envío o se alcanzó el tope; paso 2.

**A-1.** Sistema: no consulta e informa que no generó pruebas.

**A-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** El proveedor no responde; paso 4.

**B-1.** Sistema: informa que no se generaron pruebas y mantiene el análisis estático disponible.

**B-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** La respuesta o las pruebas son inválidas; paso 5.

**C-1.** Sistema: descarta el resultado y registra el motivo.

**C-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** Una o más pruebas fallan sobre el original; paso 6.

**D-1.** Sistema: descarta las pruebas fallidas; no sirven para validar el cambio.

**D-2.** Si quedan pruebas que pasan, continúa en el paso 7.

**D-3.** Si no queda ninguna, informa que no hay pruebas utilizables y termina el caso.

*Fin de trayectoria.*

### Trayectoria alternativa E

**Condición:** No hay entorno aislado o la ejecución no pudo completarse; paso 6.

**E-1.** Sistema: registra la causa; no ejecuta fuera del entorno aislado.

**E-2.** Sistema: conserva las pruebas «sin validar»; no las usa para acreditar una recomendación.

**E-3.** Termina el caso de uso.

*Fin de trayectoria.*

## Caso de uso: CU-16 - Validar una recomendación

### Resumen 
Ejecuta pruebas en el entorno aislado para determinar si una recomendación conserva el comportamiento, rompe pruebas o no pudo validarse. 

### Descripción 
| Atributo | Descripción |
|---|---|
| **Actor** | Motor de análisis; desarrollador que consulta el resultado. Entorno aislado como componente; proveedor con participación previa e indirecta. |
| **Propósito** | Determinar mediante ejecución de pruebas si una propuesta conserva el comportamiento cubierto. |
| **Entradas** | Código original, diff y pruebas existentes o generadas. No envía entradas al modelo. |
| **Salidas** | «Conserva el comportamiento», «rompe N pruebas» o «no se pudo validar», con evidencia. No recibe respuestas del modelo. |
| **Precondiciones** | Propuesta admisible y original disponible. Para completar la validación: pruebas utilizables y entorno aislado disponible. |
| **Postcondiciones** | Resultado registrado; solo «conserva» respaldado permite marcar la propuesta «validada». No se modifica automáticamente el proyecto. |
| **Errores** | Falta de propuesta/pruebas; pruebas fallidas en el original; entorno indisponible; diff inaplicable; tiempo agotado o falla de infraestructura. |
| **Tipo** | Secundario, invocado para una recomendación. No consulta al modelo. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-23; relacionados: RF-19, RF-22, RF-24, RF-33, RN-03 y RNF-01. |

### Trayectoria principal

1. Motor: recibe la solicitud y comprueba la propuesta. [Trayectoria A]
2. Motor: obtiene las pruebas del proyecto o las admitidas en CU-15. [Trayectoria B]
3. Sistema: prepara una copia en el entorno aislado, sin red y con límites. [Trayectoria C]
4. Sistema: ejecuta las pruebas sobre el original. [Trayectorias C y D]
5. Sistema: aplica el diff en la copia. [Trayectoria E]
6. Sistema: ejecuta las mismas pruebas sobre la propuesta. [Trayectorias C y F]
7. Sistema: registra «conserva el comportamiento» si pasan todas y vincula la evidencia.
8. Sistema: marca la propuesta [IA] como «validada» y muestra el resultado.

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** No existe propuesta porque CU-14 falló; paso 1.

**A-1.** Sistema: informa que no hay recomendación que validar.

**A-2.** Termina el caso de uso; el reporte estático sigue disponible.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** No hay pruebas utilizables; paso 2.

**B-1.** Motor: si corresponde, solicita CU-15.

**B-2.** Si obtiene pruebas admitidas, continúa en el paso 3.

**B-3.** Si CU-15 falla y no hay pruebas existentes, registra «no se pudo validar» y mantiene «sin validar»; termina el caso.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** Entorno no disponible, tiempo agotado o error de infraestructura; pasos 3, 4 o 6.

**C-1.** Sistema: registra «no se pudo validar» con la causa y mantiene «sin validar».

**C-2.** Sistema: no ejecuta código fuera del entorno aislado.

**C-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** Las pruebas fallan sobre el original; paso 4.

**D-1.** Sistema: registra «no se pudo validar» porque falta una referencia de pruebas satisfactoria.

**D-2.** Sistema: mantiene la propuesta «sin validar».

**D-3.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa E

**Condición:** El diff no se aplica a la copia; paso 5.

**E-1.** Sistema: registra la propuesta como descartada y el motivo; no acredita validación.

**E-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa F

**Condición:** La propuesta falla en N pruebas; paso 6.

**F-1.** Sistema: registra «rompe N pruebas» con el número real y la evidencia.

**F-2.** Sistema: mantiene la propuesta sin estado «validada».

**F-3.** Termina el caso de uso.

*Fin de trayectoria.*

## Caso de uso: CU-17 - Resumir y priorizar el diagnóstico

### Resumen 
Resume el diagnóstico y selecciona hasta cinco hallazgos prioritarios según su severidad y el contexto del proyecto. 

### Descripción 
| Atributo | Descripción |
|---|---|
| **Actor** | Motor de análisis; proveedor del modelo como agente; desarrollador. |
| **Propósito** | Presentar un resumen y hasta cinco hallazgos prioritarios basados en severidad y contexto. |
| **Entradas** | Lista de hallazgos y contexto; herramientas de solo lectura para consultar hallazgos, fragmentos y contexto. |
| **Salidas** | JSON con resumen en español de máximo 200 palabras y hasta cinco IDs de hallazgos, con justificación. |
| **Precondiciones** | Análisis terminado con lista de hallazgos disponible; contexto revisado si existe; consulta autorizada. |
| **Postcondiciones** | Resumen y prioridades basados en hallazgos existentes, o ausencia informada. El agente no ejecuta código. |
| **Errores** | Proveedor sin respuesta; esquema/longitud inválidos; IDs inventados; prioridad crítica incumplida; referencias de contexto inválidas; petición de ejecución. |
| **Tipo** | Secundario, activado al finalizar el análisis. |
| **Fuente** | Sentinels_Sprint-02_Documento|
| **Requerimientos** | RF-34; relacionados: RF-24, RNF-12 y RNF-16. |

### Trayectoria principal

1. Motor: obtiene la lista de hallazgos y el contexto disponible. [Trayectoria A]
2. Sistema: comprueba aceptación de envío y tope de consumo. [Trayectoria B]
3. Motor: solicita el resumen y habilita únicamente herramientas de lectura. [Trayectoria C]
4. Proveedor: devuelve el resumen y la lista priorizada. [Trayectoria D]
5. Sistema: valida esquema, español, máximo 200 palabras, hasta cinco prioridades e IDs existentes. [Trayectoria E]
6. Sistema: comprueba que incluya todos los críticos si hay hasta cinco; si hay más, que la lista contenga solo críticos. [Trayectoria E]
7. Sistema: comprueba las referencias al contexto y las razones de prioridad. [Trayectoria E]
8. Sistema: muestra resumen y prioridades como [IA], con modelo, versión y estado.

*Fin del caso de uso.*

### Trayectoria alternativa A

**Condición:** La lista de hallazgos está vacía; paso 1.

**A-1.** Motor: solicita un resumen sin defectos inventados ni prioridades.

**A-2.** Continúa en el paso 2; la lista priorizada debe quedar vacía.

*Fin de trayectoria.*

### Trayectoria alternativa B

**Condición:** Falta aceptación o se alcanzó el tope; paso 2.

**B-1.** Sistema: no consulta al proveedor y muestra el reporte estático con aviso.

**B-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa C

**Condición:** El agente solicita ejecutar código; paso 3.

**C-1.** Sistema: rechaza la petición y registra el intento.

**C-2.** Continúa en el paso 3 permitiendo únicamente consultas de lectura.

*Fin de trayectoria.*

### Trayectoria alternativa D

**Condición:** El proveedor no responde; paso 4.

**D-1.** Sistema: conserva el reporte estático e informa que el resumen no está disponible (RNF-12).

**D-2.** Termina el caso de uso.

*Fin de trayectoria.*

### Trayectoria alternativa E

**Condición:** Incumple el esquema, las citas, la longitud o la prioridad requerida; pasos 5 a 7.

**E-1.** Sistema: descarta la respuesta y registra el motivo.

**E-2.** Sistema: conserva el reporte estático sin resumen aceptado.

**E-3.** Termina el caso de uso.

*Fin de trayectoria.*
