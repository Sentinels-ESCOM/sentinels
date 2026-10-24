**Catálogo de reglas de seguridad** 

## **Objetivo:** Documentar las reglas de seguridad de Sentinels correspondientes a los  RF-13 a RF-16; relacionando cada requerimiento funcional con el nombre corto utilizado por el tablero, la regla implementada en el motor de análisis y un ejemplo problemático del corpus de pruebas.

| RF | Regla de origen | Cita | Ejemplo incorrecto | Archivo y Línea  |
| ----- | :---: | :---: | ----- | :---: |
| **13 El sistema detecta inyección de código.**  | os-system-dato-externo subprocess-shell-dato-externo | api/app/motor/analizar.py, función \_hallazgos\_seguridad() | def evaluate\_input(expression):     """Recibe una expresión enviada por un usuario no confiable."""     return eval(expression) | rf13\_ejecucion.py: 7-9 |
| **14 El sistema detecta inyección SQL.**  | sql-armado-execute  | api/app/motor/analizar.py, función \_hallazgos\_seguridad() | def find\_user(cursor, username):     """Consulta un nombre recibido de un usuario no confiable."""     return cursor.execute(f"SELECT id FROM users WHERE username \= '{username}'") | rf14\_sql.py: 4-6 |
| **15 El sistema detecta secretos escritos en el código.** | "password-literal" "cadena-al-azar" | api/app/motor/analizar.py, función \_analizar\_secretos() | `DB_PASSWORD = "S5!Corpus_2026_Db#73"`  | rf15\_secretos.py: 6 |
| **16 El sistema detecta deserialización y funciones inseguras.**   | pickle-dato-externo yaml-load-sin-loader hash-debil-contrasena | api/app/motor/analizar.py, función \_hallazgos\_seguridad() | def load\_external\_pickle(external\_file):     """Deserializa un archivo binario proporcionado por un usuario."""     return pickle.load(external\_file)  | rf16\_funciones\_inseguras.py: 9 \-11  |

**Nombre corto de cada regla de seguridad para el tablero.**   
Se define el nombre corto con el que el tablero de hallazgos identifica cada requerimiento funcional de análisis, de modo que la persona usuaria vea «Inyección SQL» en lugar de «RF-14». Cada nombre coincide literalmente con el que declara el código de A05 (la constante `NOMBRE_RF`), para que la documentación y la interfaz usen los mismos términos. La tabla se presenta con el código del RF, su nombre corto y en donde se encuentra. La tabla correspondiente es: 

| RF | Nombre corto | Cita |
| :---: | :---: | :---: |
| **13 El sistema detecta inyección de código.** | «Inyección de código» | web/src/lib/[tipos-problema.ts](http://tipos-problema.ts) en la constante  export const NOMBRE\_RF |
| **14 El sistema detecta inyección SQL.** | «Inyección SQL» | web/src/lib/[tipos-problema.ts](http://tipos-problema.ts) en la constante  export const NOMBRE\_RF |
| **15 El sistema detecta secretos escritos en el código.** | «Secretos en el código» | web/src/lib/[tipos-problema.ts](http://tipos-problema.ts) en la constante  export const NOMBRE\_RF |
| **16 El sistema detecta deserialización y funciones inseguras.**   | «Deserialización y funciones inseguras» | web/src/lib/[tipos-problema.ts](http://tipos-problema.ts) en la constante  export const NOMBRE\_RF |

 