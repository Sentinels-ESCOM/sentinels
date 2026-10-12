**Responsable:** Hannia Ortiz Santillán  
**Fecha:** 10 de octubre de 2026  
**Actividad:** SP3-A31 Anexo: catálogo de reglas del analizador   
Se encuentran en docs/insumos/sprint-03/ortiz-catalogo-reglas.md  
**Catálogo de reglas del analizador**

Este catálogo contiene las doce reglas correspondientes a los requerimientos funcionales RF-07 a RF-18. Los ejemplos son ilustrativos y se incluyen únicamente para lectura.

| RF | ¿Qué detecta? | Ejemplo incorrecto | Ejemplo correcto | Severidad | ¿Quién la revisa? | Referencia |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **07** | Nombres que incumplen PEP 8: funciones y variables en snake\_case,clases que no están en CapWords, constantes que no están en UPPER\_CASE. | def CalcularTotal(Precio):  | def  calcular\_total(precio):  | **Baja** Incumplimiento de estilo en nombres. | **Ruff \+ Pylint** Nombres de funciones, variables, clases y constantes. | Python Software Foundation (s. f.-a).  |
| **08** | Funciones, clases y módulos que no cuentan con docstrings.  | def sumar(a, b): return a \+ b  | def sumar(a, b): """Suma dos valores.""" return a \+ b  | **Baja**  Falta de docstrings como problema de estilo y documentación. | **Pylint**  Detecta funciones y clases sin docstrings. | Goodger y van Rossum (2001).  |
| **09** | Problemas de formato, indentación inconsistente, líneas mayores a 99 caracteres, importaciones sin usar y variables sin usar.  | import math x \= 10  | x \= 10  | **Baja** Problemas de formato, imports y variables sin usar. | **Ruff \+ Pylint** Indentación, líneas largas, imports y variables sin usar. | Python Software Foundation (s. f.-a).  |
| **10** | Complejidad ciclomática mayor a 10, funciones de más de 50 líneas o anidamiento superior a cuatro niveles.  | def revisar(x): if x: if x \> 0: if x \< 10: if x \!= 5: if x % 2: return True  | def es\_positivo(x): return x \> 0  | **Media**  Complejidad elevada que aumenta el costo de mantenimiento. | **Radon \+ regla propia**  Radon mide la complejidad ciclomática; la regla propia verifica los límites de longitud y anidamiento. | Python Software Foundation (s. f.-a).  |
| **11** | Funciones que nunca se llaman dentro del proyecto y bloques de código idénticos de seis líneas o más (código muerto y duplicado) | def funcion\_sin\_uso(): return 10  | Eliminar la función si se confirma que no se utiliza; extraer código repetido a una función compartida.  | **Media**  Código muerto o duplicado que dificulta el mantenimiento. | **Vulture \+ regla propia**  Vulture detecta código muerto; una regla propia identifica bloques duplicados de seis líneas o más. | Python Software Foundation (s. f.-a).  |
| **12** | Manejo deficiente de excepciones: except: sin tipo y except Exception: pass.  | try: procesar() except Exception: pass  | try: procesar() except ValueError as error: registrar\_error(error)  | **Media**  Manejo inadecuado de excepciones que complica el mantenimiento y el diagnóstico. | **Bandit \+ regla propia** Bandit revisa patrones de manejo de errores inseguros. | Python Software Foundation (s. f.-a).  |
| **13** | Uso de eval, exec, compile seguido de exec, os.system o subprocess con shell=True sobre datos externos.  | eval(input())  | entrada \= input() resultado \= int(entrada)  | **Crítica**  Cuando la ejecución de código no confiable permite una explotación; por ejemplo, eval(input()). | **Bandit \+ Semgrep** Detectan patrones de ejecución de código y comandos potencialmente inseguros. Semgrep permite ajustar las reglas al origen de los datos. | MITRE (s. f.-a, s. f.-b, s. f.-c).  |
| **14**  | Inyección SQL: consultas armadas por concatenación o f-string con datos externos. | sql \= f"SELECT \* FROM usuarios WHERE id \= {id\_usuario}"  | cursor.execute("SELECT \* FROM usuarios WHERE id \= ?", (id\_usuario,))  | **Alta** Inyección SQL probable al incorporar datos externos en consultas. | **Semgrep**	 Permite definir reglas para detectar consultas SQL construidas con concatenación o f-strings. | MITRE (s. f.-d).  |
| **15**  | Secretos escritos en el código: contraseñas, tokens y llaves de API, por patrón y por entropía. | API\_KEY \= "abc123secreto"  | API\_KEY \= os.environ\["API\_KEY"\]  | **Alta**  Secretos expuestos en el código que pueden comprometer credenciales o servicios. | **Bandit \+ regla propia** Bandit detecta posibles secretos; una regla propia puede complementar la búsqueda por patrones y entropía y enmascarar el valor reportado. | MITRE (s. f.-e).  |
| **16**  | Deserialización y funciones inseguras: pickle.load sobre datos externos, yaml.load sin Loader, hashlib.md5 para contraseñas y random para generar tokens. | datos \= pickle.load(archivo\_externo)  | Evitar deserializar datos no confiables; utilizar un formato seguro apropiado para los datos.  | **Alta** Uso de funciones o mecanismos inseguros que pueden comprometer la aplicación. | **Bandit** Detecta patrones inseguros como pickle, yaml.load sin protección y ciertos usos criptográficos débiles. | OWASP Foundation (2021) MITRE (s. f.-f).  |
| **17**  | Dependencias con vulnerabilidades conocidas a partir de requirements.txt.  | paquete==version\_vulnerable  | paquete==version\_corregida  | **Alta** Dependencia con una vulnerabilidad conocida que representa un riesgo de seguridad. | **Herramienta de auditoría de dependencias \+ regla propia** Se necesita contrastar requirements.txt con una fuente de vulnerabilidades y reportar el CVE o GHSA correspondiente. | OWASP Foundation (2021).  |
| **18**  | Patrones ineficientes: concatenación de cadenas dentro de un bucle, range(len(x)) para recorrer, búsquedas in sobre listas donde conviene un conjunto, bucles anidados sobre las mismas colecciones y .append en bucle donde cabe una comprensión de listas. | resultado \= "" for parte in partes: resultado \+= parte  |  resultado \=  "".join(partes)  | **Baja**  Patrones de código ineficientes sin impacto medido, tratados como problemas de estilo. | **Regla propia \+ Ruff cuando aplique** Las reglas propias cubren los patrones de optimización concretos; Ruff puede detectar algunos patrones relacionados, pero no necesariamente todos los exigidos. | Python Software Foundation (s. f.-a, s. f.-b).  |

## 

## **Criterios de aplicación**

* **RF-07 a RF-12:** las reglas revisan buenas prácticas, legibilidad, documentación y mantenibilidad del código.  
* **RF-13 a RF-17:** las reglas revisan riesgos de seguridad en la ejecución de código, consultas SQL, secretos, deserialización y dependencias.  
* **RF-18:** la regla revisa patrones de código que pueden generar trabajo innecesario o reducir la eficiencia.

**Nota:**

* En RF-12, se debe comprobar qué reglas de Bandit cubren los casos solicitados antes de afirmar que los detecta todos automáticamente.  
* En RF-17, se requiere una herramienta específica para analizar las dependencias, ya que Bandit y las herramientas de estilo no sustituyen esta función.  Convendría que la regla determine la severidad según el riesgo concreto de la vulnerabilidad y la política del equipo. Pero si nuestro catálogo exige una única severidad fija por regla, alta es una propuesta inicial, pero deberíamos de documentar ese criterio y mantenerlo consistente.  
*  En RF-13, aunque cada hallazgo lleva una sola severidad, en este RF pueden tener severidades distintas. Por ejemplo, si el caso es eval() con un valor fijo y no explotable, debe clasificarse como baja, tal como indica el requisito. Si se trata de ejecución explotable con datos no confiables, será crítica.  
*  En RF-18, una optimización solo debe clasificarse como alta cuando su impacto haya sido medido; si únicamente se identifica un patrón potencialmente ineficiente sin medir sus efectos, se recomienda asignar severidad baja, conforme a RN-02.

   
**Referencias:**  
Goodger, D., & van Rossum, G. (2001). *PEP 257 – Docstring conventions*. Python Software Foundation. [https\://peps.python.org/pep-0257/](https://peps.python.org/pep-0257/)  
MITRE. (s. f.-a). *CWE-78: Improper neutralization of special elements used in an OS command*. [https\://cwe.mitre.org/data/definitions/78.html](https://cwe.mitre.org/data/definitions/78.html)  
MITRE. (s. f.-b). *CWE-94: Improper control of generation of code*. [https\://cwe.mitre.org/data/definitions/94.html](https://cwe.mitre.org/data/definitions/94.html)  
MITRE. (s. f.-c). *CWE-95: Improper neutralization of directives in dynamically evaluated code*. [https\://cwe.mitre.org/data/definitions/95.html](https://cwe.mitre.org/data/definitions/95.html)  
MITRE. (s. f.-d). *CWE-89: Improper neutralization of special elements used in an SQL command*. [https\://cwe.mitre.org/data/definitions/89.html](https://cwe.mitre.org/data/definitions/89.html)  
MITRE. (s. f.-e). *CWE-798: Use of hard-coded credentials*. [https\://cwe.mitre.org/data/definitions/798.html](https://cwe.mitre.org/data/definitions/798.html)  
MITRE. (s. f.-f). *CWE-502: Deserialization of untrusted data*. [https\://cwe.mitre.org/data/definitions/502.html](https://cwe.mitre.org/data/definitions/502.html)  
OWASP Foundation. (2021). *OWASP Top 10: 2021*. [https\://owasp.org/Top10/](https://owasp.org/Top10/)  
Python Software Foundation. (s. f.-a). *PEP 8 – Style guide for Python code*. [https\://peps.python.org/pep-0008/](https://peps.python.org/pep-0008/)  
Python Software Foundation. (s. f.-b). *PEP 20 – The Zen of Python*. [https\://peps.python.org/pep-0020/](https://peps.python.org/pep-0020/)