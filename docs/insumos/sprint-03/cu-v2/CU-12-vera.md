# SP3-A26 · Ficha v2 de CU-12 «Procesar el contexto con IA»

**Autor del caso de uso:** Sergio Alejandro Vera Martínez
**Objetivo del caso de uso:** Que el desarrollador convierta el contexto en lenguaje natural que adjuntó a su proyecto en una lista de reglas de negocio, requerimientos y casos de uso, cada uno con la frase del texto de la que salió, y que la revise y corrija antes de lanzar el análisis.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Motor de análisis, Proveedor del modelo de lenguaje. |
| **Precondiciones** | El Desarrollador inició sesión, es dueño del proyecto (RN-05) y adjuntó contexto en lenguaje natural a ese proyecto (CU-04). El proveedor del modelo de lenguaje está configurado. |
| **Flujos alternos** | **[A] Sin contexto adjunto:** si el proyecto no tiene contexto, el sistema muestra «Este proyecto no tiene contexto; no hay nada que procesar» y permite continuar con el análisis solo con el código (RN-08). **[B] Elementos sin respaldo:** si algunos elementos citan una frase que no existe en el texto del contexto, el sistema los descarta, muestra solo los admitidos e indica cuántos descartó; el caso continúa en el paso 7. |
| **Excepciones** | **[E1] Sin aceptación del envío:** si el Desarrollador no acepta enviar su contexto al proveedor, el sistema no consulta al modelo y muestra: *"Para procesar tu contexto con IA necesitamos tu aceptación para enviarlo al proveedor. Puedes continuar con el análisis sin esta función."* (RN-09). **[E2] Consultas agotadas:** si se alcanzó la cuota de consultas o el tope de consumo, el sistema no consulta al modelo y muestra: *"Llegaste al límite de hoy; intenta mañana."* (RNF-05; texto único de SP4-A24.2, `api/app/rutas/contexto_ia.py` `MENSAJE_CUOTA_AGOTADA`). **[E3] El proveedor no responde:** el sistema muestra: *"No pudimos procesar tu contexto en este momento. Conservamos tu texto original y puedes continuar con el análisis estático."* (RNF-12). **[E4] Respuesta con formato inválido:** el sistema descarta la respuesta y muestra: *"La respuesta de la IA no tuvo el formato esperado y se descartó. Conservamos tu texto original."* En las cuatro excepciones el contexto original no se pierde y el análisis estático sigue disponible. |
| **Postcondición** | La lista revisada de reglas de negocio, requerimientos y casos de uso queda guardada y ligada al proyecto; o bien el sistema informó que el procesamiento no estuvo disponible y el contexto original se conserva sin cambios. |
| **RF/RN que cubre** | RF-32 (procesar el contexto con el modelo); relacionados: RF-06, RF-24, RN-08, RN-09, RNF-05, RNF-12 y RNF-16 (el texto se envía al modelo como dato, no como instrucciones). |
| **Pantalla o mockup** | Pantalla 2: Subir código + contexto (mockup de Maybe), aviso de envío al proveedor y revisión del contexto procesado (wireframes de Diego). |

### Flujo Principal
1. El Desarrollador, en la **Pantalla 2: Subir código + contexto**, con su contexto ya adjunto, pide procesarlo con IA. [A]
2. El sistema comprueba que el Desarrollador haya aceptado el envío al proveedor para este proyecto (RN-09). Si todavía no lo hizo, muestra el **aviso de envío al proveedor**, con el nombre del proveedor y si puede usar los datos enviados para mejorar sus productos, y espera su decisión. [E1]
3. El sistema comprueba que no se haya alcanzado la cuota de consultas ni el tope de consumo. [E2]
4. El Motor de análisis envía el texto del contexto al Proveedor del modelo de lenguaje, delimitado como dato: el modelo no debe seguir instrucciones que aparezcan dentro del texto (RNF-16).
5. El Proveedor devuelve la lista en formato JSON: reglas de negocio, requerimientos y casos de uso, cada uno con un identificador y la frase del texto de la que salió. [E3]
6. El Motor de análisis valida el formato de la respuesta [E4] y comprueba que la frase de origen de cada elemento exista en el texto, sin distinguir espacios repetidos. Descarta los elementos sin respaldo y cuenta cuántos fueron. [B]
7. El sistema muestra, en la pantalla de **revisión del contexto procesado**, la lista admitida marcada como [IA], con la frase de origen de cada elemento y el número de elementos descartados.
8. El Desarrollador revisa la lista: corrige, elimina o acepta cada elemento.
9. El sistema guarda la lista revisada ligada al proyecto y regresa al Desarrollador a la **Pantalla 2: Subir código + contexto**, listo para lanzar el análisis (CU-05).
