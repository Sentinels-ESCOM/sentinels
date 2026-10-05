## Revisión y correción de los requerimientos de IA del archivo Sentinels_Sprint-02_Documento-BORRADOR.pdf · 29-sep 14:43


## RF-19 (Propuesta de corrección - optimización)
- ¿Se puede medir?: Sí. Es altamente medible al exigir que 9 de cada 10 propuestas generadas en formato diff se apliquen sin conflictos y produzcan código Python válido comprobable mediante la herramienta ast.parse.
- ¿Duplica a otro?: Sí, comparte identidad funcional con el RF-33. A nivel de arquitectura y conexión con el LLM, representan la misma operación, cambiando únicamente el tipo de regla analizada (optimización vs. buenas prácticas).
- ¿Falta algo?: Falta definir la complejidad ciclomatica máxima del código de prueba y establecer un tiempo de respuesta (latencia) máximo esperado para la generación de la propuesta.
## RF-21 (Explicación de hallazgos)
- ¿Se puede medir?: Sí, integra métricas cuantitativas y cualitativas. Requiere 19/20 respuestas en esquema JSON estricto, 0 explicaciones mayores a 120 palabras y una calificación de 2 o 3 puntos en rúbrica humana en 16 de 20 casos.
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Faltan mecanismos de desempate. Al depender de dos revisores humanos para la rúbrica cualitativa, no se especifica qué procede si uno califica con 1 y el otro con 3.
## RF-22 (Generación de pruebas)
- ¿Se puede medir?: Sí. Requiere que las pruebas pasen en al menos el 60% del código original limpio y que detecten el fallo en al menos el 50% de los escenarios saboteados a propósito.
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Falta especificar qué framework de testing se utilizará como estándar de validación (ej. pytest, unittest) y el porcentaje de cobertura de código (code coverage) que debe tener la prueba generada.
## RF-23 (Validación de recomendaciones)
- ¿Se puede medir?: Sí. Exige asertividad del modelo evaluando que 4/5 recomendaciones correctas mantengan el estado "conserva", y un 100% (5/5) en la detección de casos saboteados con el estado "rompe".
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Falta definir el origen del "golden dataset" (conjunto de datos de prueba). No se especifica quién elabora las 5 recomendaciones correctas ni bajo qué parámetros exactos se considera un "falso positivo".
## RF-24 (Trazabilidad y estados)
- ¿Se puede medir?: Sí. Busca un cumplimiento del 100% mediante pruebas automáticas: 0 elementos huérfanos sin instrumento asociado y 0 elementos de IA validados sin el respaldo correspondiente.
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Falta especificar la persistencia y auditoría. No queda claro si esta trazabilidad se mide en logs temporales en memoria o si requiere guardarse en una base de datos con un esquema de retención temporal.
## RF-32 (Procesamiento de contexto)
- ¿Se puede medir?: Sí. Requiere recuperar al menos 8/10 elementos, permitir máximo 2/10 no esperados y exige validación exacta de texto omitiendo espacios, acentos y mayúsculas.
- ¿Duplica a otro?: No duplica, pero es la consecuencia funcional directa del RF-06 (mientras el RF-06 es la interfaz del usuario para enviar el texto, el RF-32 evalúa el procesamiento interno del modelo de lenguaje).
- ¿Falta algo?: Falta establecer el límite de "ventana de contexto". No se indica el tamaño máximo de tokens o de caracteres del texto de entrada bajo el cual se garantiza mantener este ratio de 8/10 de precisión.
## RF-33 (Propuesta de corrección - buenas prácticas/seguridad)
- ¿Se puede medir?: Sí. Es de medibilidad directa al heredar exactamente los mismos umbrales de éxito en formato diff y validación ast.parse que el RF-19.
- ¿Duplica a otro?: Sí, duplica al RF-19. Para optimizar el diseño del sistema, ambos requerimientos podrían refactorizarse en uno solo parametrizado (ej. "Generación de correcciones por tipología de regla").
- ¿Falta algo?: Falta mencionar los estándares de referencia. Al tratar temas de seguridad, debería especificar si se valida contra guías como OWASP Top 10 o CWE.
## RF-34 (Resumen y priorización)
- ¿Se puede medir?: Sí. Tolera 0 hallazgos inventados (alucinaciones) en 5 análisis y requiere que 3/5 justificaciones referencien un elemento comprobable del contexto original. Mide también rechazos explícitos a peticiones encubiertas.
- ¿Duplica a otro?: Sí, existe una intersección fuerte con el RNF-16 en lo referente al control de "prompt injection". Ambos miden la capacidad de la IA para rechazar peticiones maliciosas en el flujo de resumen.
- ¿Falta algo?: Falta definir los criterios de la "priorización". No se establece si la IA debe ordenar por impacto en rendimiento, por criticidad de seguridad o por esfuerzo de corrección.
## RNF-16 (Control de manipulación de IA)
- ¿Se puede medir?: Sí. 0 explicaciones o resúmenes que ejecuten u obedezcan instrucciones sembradas de manera abusiva.
- ¿Duplica a otro?: Sí, se solapa con la prueba de evaluación encubierta estipulada en el RF-34.
- ¿Falta algo?: Falta especificar la sofisticación de los ataques a probar (ej. si se medirán inyecciones en otros idiomas, codificadas en Base64 o tácticas de "jailbreak" complejas).
## RNF-17 (Precisión de la IA declarada)
- ¿Se puede medir?: Sí. Es altamente medible porque lista explícitamente los parámetros a registrar (respuestas, citas, contexto, diffs, pruebas, tokens, tiempo de respuesta) y define un mecanismo de verificación concreto (un comando que genera la tabla de métricas) atado a eventos específicos (cada actividad que cambia un paso de IA).
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Faltan los umbrales de éxito o aceptación. Aunque se mide y publica el rendimiento, no se establece cuál es la precisión mínima esperada, el tiempo de respuesta aceptable, ni qué acciones se deben tomar si las métricas caen tras actualizar el modelo o un paso de la IA (por ejemplo, si se bloquea el pase a producción).
RN-09 (Consentimiento para envío de código al LLM)
- ¿Se puede medir?: Sí. Se puede verificar de forma binaria mediante pruebas de integración, comprobando que si el flag de aceptación es falso o nulo, el sistema bloquea cualquier solicitud de red saliente hacia las APIs de los proveedores de LLM, y la interfaz retorna exclusivamente la salida del análisis estático.
- ¿Duplica a otro?: Sin observaciones.
- ¿Falta algo?: Falta definir el ciclo de vida del consentimiento. No se especifica si el usuario puede revocar este permiso posteriormente (y cómo impacta eso en análisis en curso), su vigencia (¿se acepta una sola vez por proyecto o expira?), ni en qué componente se almacena o audita dicha autorización.
RN-10 (Enmascaramiento de secretos y fragmentación)
- ¿Se puede medir?: Sí. Se puede comprobar auditando los payloads que salen hacia el modelo introduciendo tokens o contraseñas en el código fuente para validar que llegan enmascarados al destino. Asimismo, se puede medir la cantidad de líneas/caracteres enviadas en comparación con el tamaño total del proyecto para validar la restricción del fragmento.
- ¿Duplica a otro?: Comparte una estrecha relación de dependencia con el RF-15. Se debe asegurar que la lógica de qué constituye un secreto no esté definida doblemente; el RF-15 debe encargarse de la detección pura, y el RN-10 de la manipulación y envío de la cadena de texto final.
- ¿Falta algo?: Falta definir el criterio exacto de "solo el fragmento necesario". Es ambiguo si esto se refiere a un bloque de código abstracto, a nivel de función, a nivel de línea o al archivo individual. También falta definir el patrón o técnica de enmascaramiento que se utilizará (por ejemplo, reemplazo por *** o <SECRET_REDACTED>) para no corromper la sintaxis del código antes de que el LLM lo analice.

