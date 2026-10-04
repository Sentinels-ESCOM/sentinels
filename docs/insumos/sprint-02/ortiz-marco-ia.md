**MARCO DE REFERENCIA DE IA**

La inteligencia artificial es un área de la computación que busca desarrollar sistemas capaces de realizar tareas que normalmente requieren capacidades asociadas con la inteligencia humana, como comprender información, reconocer patrones, tomar decisiones y generar contenido. Dentro de esta área han surgido diferentes tecnologías y enfoques, entre ellos los modelos de lenguaje, los agentes de inteligencia artificial y los sistemas de evaluación y seguridad para modelos generativos.

Debido al crecimiento de los modelos de lenguaje de gran escala, también han surgido nuevos retos relacionados con la confiabilidad de sus respuestas, las alucinaciones, la inyección de instrucciones y la evaluación de su desempeño. Por ello, es importante conocer tanto su funcionamiento como sus limitaciones y riesgos.

## **Modelos de lenguaje**

Los modelos de lenguaje son sistemas de inteligencia artificial diseñados para procesar y generar lenguaje natural. Estos modelos aprenden patrones a partir de grandes cantidades de información y pueden utilizarse para tareas como generación de texto, traducción, resumen, clasificación y respuesta a preguntas.

Una de las bases más importantes de los modelos de lenguaje actuales es la arquitectura Transformer. Esta arquitectura utiliza mecanismos de atención que permiten analizar las relaciones entre diferentes elementos de una secuencia. A diferencia de arquitecturas anteriores, permite procesar los elementos de una secuencia de manera más paralela, lo que facilita el entrenamiento de modelos de gran escala.

Los modelos de lenguaje de gran escala, conocidos como Large Language Models (LLM), utilizan grandes cantidades de parámetros y datos para aprender representaciones del lenguaje. Esto permite que puedan realizar diferentes tareas mediante instrucciones y ejemplos proporcionados como parte de la entrada.

Una característica importante de estos modelos es su capacidad para adaptarse a diferentes tareas sin necesidad de modificar directamente sus parámetros. Dependiendo de la forma en que se proporcione la información, pueden generar respuestas, realizar clasificaciones, resumir contenido, responder preguntas o transformar información de un formato a otro.

## **Agentes de inteligencia artificial**

Los agentes de inteligencia artificial son sistemas capaces de utilizar información disponible para realizar acciones orientadas hacia un objetivo. Dependiendo de su diseño, un agente puede recibir información de un entorno, procesarla, tomar decisiones y realizar acciones para alcanzar un resultado determinado.

En el contexto de los modelos de lenguaje, existen enfoques que combinan el razonamiento del modelo con acciones realizadas mediante herramientas externas. Esto permite que el sistema no dependa únicamente de la información almacenada en sus parámetros.

Un agente puede seguir una secuencia de pasos en la que primero analiza una situación, posteriormente determina qué acción debe realizar y finalmente utiliza una herramienta o fuente de información para obtener un resultado. Con base en este resultado puede continuar con el proceso hasta alcanzar el objetivo establecido.

Este tipo de sistemas puede utilizarse en aplicaciones que requieren realizar varias acciones, consultar información, utilizar herramientas externas o tomar decisiones de acuerdo con los resultados obtenidos durante el proceso.

## **Alucinaciones en modelos de lenguaje**

Las alucinaciones son uno de los principales problemas asociados con los modelos de lenguaje. Se presentan cuando un modelo genera información que parece coherente y correcta, pero que en realidad es falsa, incorrecta o no está respaldada por la información disponible.

Una característica importante de este problema es que una respuesta puede estar escrita de manera convincente aunque su contenido sea incorrecto. Por esta razón, la calidad de la redacción de una respuesta no garantiza que la información proporcionada sea verdadera.

Las alucinaciones pueden presentarse de diferentes formas. Por ejemplo, un modelo puede inventar información, proporcionar datos incorrectos, atribuir una afirmación a una fuente que no la contiene o generar una respuesta que no corresponde con la información proporcionada en la entrada.

Este problema representa un reto para las aplicaciones que utilizan modelos de lenguaje, ya que las respuestas generadas deben ser evaluadas y, cuando sea necesario, verificadas mediante fuentes o mecanismos externos.

## **Inyección de instrucciones**

La inyección de instrucciones, conocida como Prompt Injection, es un tipo de riesgo asociado con las aplicaciones que utilizan modelos de lenguaje. Este problema ocurre cuando una entrada puede modificar el comportamiento o la respuesta del modelo de una manera que no estaba prevista.

Los modelos de lenguaje reciben instrucciones junto con diferentes tipos de información. Cuando estas fuentes de información no están correctamente separadas, un texto que debería considerarse solamente como dato puede contener instrucciones que intenten influir en el comportamiento del modelo.

Por ejemplo, un documento analizado por una aplicación podría contener una frase que intente indicarle al modelo que ignore las instrucciones originales o que genere una respuesta determinada. Si el sistema no diferencia correctamente entre instrucciones y datos, el modelo podría seguir esa instrucción no deseada.

La inyección de instrucciones puede utilizarse para intentar obtener información que no debería revelarse, modificar el comportamiento de una aplicación o provocar que el modelo genere resultados diferentes a los esperados.

Por esta razón, las aplicaciones basadas en modelos de lenguaje necesitan mecanismos para controlar las entradas, delimitar correctamente las instrucciones y tratar la información externa como datos cuando corresponda.

El OWASP Top 10 para aplicaciones de LLM es una iniciativa enfocada en identificar los principales riesgos de seguridad relacionados con las aplicaciones que utilizan modelos de lenguaje de gran escala. Su objetivo es proporcionar una referencia para reconocer vulnerabilidades y establecer medidas que ayuden a reducir sus posibles impactos.

Dentro de los riesgos identificados se encuentra la inyección de instrucciones o Prompt Injection, que ocurre cuando una entrada modifica el comportamiento o la respuesta de un modelo de lenguaje de una manera que no estaba prevista. Este tipo de vulnerabilidad puede presentarse mediante instrucciones introducidas directamente por un usuario o mediante información externa que posteriormente es procesada por el modelo.

La inyección puede ser directa, cuando las instrucciones maliciosas son proporcionadas directamente al modelo, o indirecta, cuando se encuentran dentro de una fuente externa como un archivo, página web o documento que el modelo debe procesar.

Entre las posibles consecuencias se encuentran la generación de información incorrecta, la revelación de información sensible, la modificación de resultados y, dependiendo de las capacidades de la aplicación, el acceso no autorizado a determinadas funciones.

Para reducir estos riesgos se pueden utilizar medidas como delimitar claramente el contenido externo, validar las entradas y salidas, restringir los permisos disponibles para el modelo, realizar pruebas de seguridad y mantener supervisión humana para acciones de alto riesgo. 

## **Evaluación de modelos de lenguaje**

La evaluación de un modelo de lenguaje consiste en utilizar métodos, conjuntos de datos y métricas para determinar qué tan bien funciona en determinadas tareas.

La evaluación puede realizarse considerando diferentes capacidades y características del modelo. Entre ellas se encuentran la comprensión del lenguaje, generación de texto, razonamiento, conocimiento, capacidad para seguir instrucciones y desempeño en tareas específicas.

Evaluar un modelo únicamente mediante la impresión general que produce una respuesta no es suficiente. Es necesario definir previamente qué características se desean medir y utilizar criterios que permitan comparar los resultados.

Dependiendo de la aplicación, pueden evaluarse aspectos como exactitud, coherencia, capacidad de seguir instrucciones, razonamiento, robustez y seguridad.

La evaluación también puede realizarse mediante conjuntos de pruebas diseñados específicamente para una tarea. Estos conjuntos permiten analizar de forma repetible el comportamiento de un modelo y comparar diferentes configuraciones o modelos.

## **Evaluación holística de modelos**

La evaluación holística de modelos de lenguaje propone analizar diferentes características del comportamiento de un modelo en lugar de utilizar únicamente una métrica.

Una de las ideas principales de este enfoque es que no existe una única métrica capaz de describir completamente el funcionamiento de un modelo. Por ello, la evaluación debe considerar diferentes dimensiones.

Entre las dimensiones que pueden analizarse se encuentran la precisión, calibración, robustez, equidad, sesgo, toxicidad y eficiencia.

Este tipo de evaluación permite obtener una visión más completa del comportamiento de un modelo. Por ejemplo, un modelo puede obtener buenos resultados en una tarea de precisión, pero presentar problemas de robustez o seguridad en determinadas situaciones.

Por esta razón, una evaluación más completa considera diferentes métricas y escenarios de prueba en lugar de utilizar únicamente un resultado general.

## **Gestión de riesgos de inteligencia artificial generativa**

La inteligencia artificial generativa puede presentar diferentes tipos de riesgos relacionados con la seguridad, la confiabilidad, la privacidad y el uso de los datos.

La gestión de riesgos de inteligencia artificial consiste en identificar posibles problemas, analizar sus consecuencias y establecer medidas para reducirlos o controlarlos.

En los sistemas de inteligencia artificial generativa es importante considerar los riesgos durante diferentes etapas de su ciclo de vida. Esto incluye aspectos relacionados con los datos utilizados, el comportamiento del modelo, las entradas proporcionadas por los usuarios y los resultados generados.

Entre los aspectos que pueden considerarse se encuentran la seguridad, la privacidad, la confiabilidad, la transparencia y la capacidad de supervisar el comportamiento del sistema.

La gestión de riesgos permite establecer mecanismos de prevención, evaluación y seguimiento para reducir la posibilidad de que un sistema de inteligencia artificial produzca resultados perjudiciales o inesperados.

## **Cuadro de relación de los conceptos con el proyecto**

| Concepto | Fuente de donde se obtuvo | ¿Para qué parte de Sentinels sirve? |
| :---- | :---- | :---- |
| Modelos de lenguaje | Vaswani et al. (2017); Brown et al. (2020) | Para comprender la tecnología del modelo de lenguaje utilizado para generar explicaciones y propuestas. |
| Arquitectura Transformer | Vaswani et al. (2017) | Para comprender la base técnica de los modelos de lenguaje modernos. |
| Agentes de IA | Yao et al. (2023) | Para comprender el uso de razonamiento, acciones y herramientas dentro de un flujo de inteligencia artificial. |
| Alucinaciones | Huang et al. (2023) | Para identificar el riesgo de generar explicaciones o propuestas incorrectas y justificar su validación. |
| Inyección de instrucciones | OWASP Foundation (2025) | Para identificar y prevenir intentos de modificar el comportamiento del modelo mediante código, comentarios o contexto proporcionado al sistema. |
| Evaluación de modelos de lenguaje | Chang et al. (2023) | Para establecer métodos y métricas que permitan evaluar el desempeño del modelo. |
| Evaluación holística | Liang et al. (2022) | Para considerar diferentes métricas al evaluar el modelo y no únicamente la calidad aparente de sus respuestas. |
| Gestión de riesgos de IA generativa | Autio et al. (2024) | Para identificar y controlar riesgos relacionados con el uso de inteligencia artificial generativa dentro del sistema. |

## **Referencias**

Autio, C., Schwartz, R., Dunietz, J., Jain, S., Stanley, M., Tabassi, E., Hall, P., & Roberts, K. (2024). *Artificial intelligence risk management framework: Generative artificial intelligence profile* (NIST AI 600-1). National Institute of Standards and Technology. [https\://doi.org/10.6028/NIST.AI.600-1](https://doi.org/10.6028/NIST.AI.600-1)

Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J. D., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., Agarwal, S., Herbert-Voss, A., Krueger, G., Henighan, T., Child, R., Ramesh, A., Ziegler, D. M., Wu, J., Winter, C., ... Amodei, D. (2020). Language models are few-shot learners. *Advances in Neural Information Processing Systems, 33*. [https\://arxiv.org/abs/2005.14165](https://arxiv.org/abs/2005.14165)

Chang, Y., Wang, X., Wang, J., Wu, Y., Yang, L., Zhu, K., Chen, H., Yi, X., Wang, C., Ye, Y., Zhang, Y., Chang, Y., Yu, P. S., Yang, Q., & Xie, X. (2023). A survey on evaluation of large language models. *ACM Transactions on Intelligent Systems and Technology*. [https\://doi.org/10.1145/3641289](https://doi.org/10.1145/3641289)

Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. (2023). A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions. *ACM Transactions on Information Systems*. [https\://arxiv.org/abs/2311.05232](https://arxiv.org/abs/2311.05232)

Liang, P., Bommasani, R., Lee, T., Tsipras, D., Soylu, D., Yasunaga, M., Zhang, Y., Narayanan, D., Wu, Y., Kumar, A., Newman, B., Yuan, B., Yan, B., Zhang, C., Manning, C. D., Ré, C., Acosta-Navas, D., Hudson, D. A., Zelikman, E., ... Hashimoto, T. (2022). Holistic evaluation of language models. *Transactions on Machine Learning Research*. [https\://arxiv.org/abs/2211.09110](https://arxiv.org/abs/2211.09110)

OWASP Foundation. (2025). *OWASP Top 10 for LLM applications 2025*. OWASP Gen AI Security Project. [https\://genai.owasp.org/llm-top-10/](https://genai.owasp.org/llm-top-10/)

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems, 30*. [https\://arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)

Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. *International Conference on Learning Representations*. [https\://arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629)

