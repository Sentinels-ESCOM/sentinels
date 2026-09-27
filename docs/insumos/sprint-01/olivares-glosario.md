**Glosario del Proyecto**

* Agente de IA: Entidad de inteligencia artificial capaz de recibir instrucciones, razonar sobre un contexto (en este caso, código Python) y tomar decisiones o ejecutar acciones utilizando herramientas externas para cumplir un objetivo.  
* Análisis estático: Evaluación del código fuente que se realiza sin llegar a ejecutar el programa, utilizando herramientas (como ruff, bandit o semgrep) para encontrar vulnerabilidades, errores de sintaxis o violaciones a las buenas prácticas.  
* API (Application Programming Interface): Interfaz que permite la comunicación entre el frontend (interfaz web) y el backend (motor de análisis). En este proyecto, se documenta mediante un contrato OpenAPI generado por FastAPI.  
* AST (Abstract Syntax Tree / Árbol de Sintaxis Abstracta): Representación en forma de árbol de la estructura sintáctica del código fuente. Se utiliza para que el sistema entienda y parsee el código Python ingresado por el usuario.  
* Monorepo: Estrategia de control de versiones donde el código de múltiples componentes del sistema (en este caso, web/ para el frontend y api/ para el backend) reside en un único repositorio de GitHub.  
* RLS (Row Level Security): Política de seguridad en bases de datos (utilizada en Supabase/PostgreSQL) que restringe el acceso a los registros a nivel de fila, asegurando que cada usuario solo pueda ver e interactuar con sus propios proyectos y reportes.  
* Sandbox (Entorno aislado): Contenedor cerrado (basado en Docker) que carece de conexión a la red y cuenta con límites estrictos de CPU, memoria y tiempo. Su propósito es ejecutar el código Python de terceros de manera segura, evitando que comprometa el sistema principal.  
* Sprint: Período de tiempo corto y fijo (de una semana en este proyecto) en el que el equipo de desarrollo trabaja para completar una cantidad determinada de tareas o entregables.

