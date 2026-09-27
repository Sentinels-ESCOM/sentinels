**Introducción**

En el desarrollo de software moderno, la calidad y seguridad del código son imprescindibles para el ciclo de vida de cualquier sistema. Con el auge de la inteligencia artificial, han surgido nuevas oportunidades para automatizar y mejorar los procesos de revisión. Este proyecto desarrollado para la unidad de aprendizaje Ingeniería de Software para Sistemas Inteligentes aborda la necesidad de contar con una herramienta automatizada que no solo analice código fuente en busca de errores, sino que también proponga y valide mejoras utilizando agentes de IA. Al centrarse exclusivamente en el lenguaje Python, el sistema busca ofrecer un análisis profundo y especializado, mitigando al mismo tiempo los riesgos de seguridad inherentes a la ejecución de código de terceros mediante entornos controlados.

**Descripción general del proyecto**

El sistema consiste en una aplicación web asistida por inteligencia artificial diseñada para recibir y analizar proyectos de software escritos en Python. Los usuarios pueden ingresar su código a través de tres vías: subiendo un archivo .zip, proporcionando la URL de un repositorio público de GitHub, o pegando el código directamente. Además, el sistema permite incluir contexto en lenguaje natural para guiar a la IA.

Una vez recibido, el motor del sistema (construido con FastAPI) procesa el código utilizando herramientas de análisis estático en Python y un modelo de lenguaje manejado mediante agentes. El resultado es un diagnóstico detallado entregado a través de una interfaz web (construida con Next.js) que evalúa el proyecto en tres ejes cerrados:

1\. Buenas prácticas: Adherencia a estándares de codificación.  
2\. Seguridad básica: Detección de vulnerabilidades comunes.  
3\. Optimización: Propuestas de mejora en el rendimiento.

Para garantizar la viabilidad y seguridad de cada propuesta, el sistema valida los cambios de forma automatizada (por ejemplo, ejecutando pruebas con pytest) dentro de un entorno aislado (Sandbox) antes de presentar la recomendación final al usuario. Toda la gestión de cuentas y proyectos se maneja de forma segura a través de Supabase.

**Objetivo general**

Desarrollar una aplicación web asistida por inteligencia artificial que reciba proyectos en Python y proporcione un diagnóstico validado en los ejes de buenas prácticas, seguridad básica y optimización, garantizando la ejecución segura del código analizado mediante un entorno aislado (sandbox).  
