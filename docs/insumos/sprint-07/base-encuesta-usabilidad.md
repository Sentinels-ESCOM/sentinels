# Base de la encuesta de usabilidad de Sentinels (borrador para la sesión en línea del viernes 6-nov)

**Hecha por:** el coordinador, a petición de Luis Fernando Martínez González (5-nov). **La continúa:** Hannia Maybelline
Ortiz Santillán (SP7-A10). **Fuente:** lo que pidió la profesora en clase (`requerimientos/enunciado-de-la-maestra.md` §12.2)
y su ejemplo de comercio electrónico, adaptado a Sentinels. Es un **borrador**: la profesora lo revisa antes de aplicarlo.

## 1 · Qué mide y qué no

- Mide **la percepción** de quien usa Sentinels por primera vez: si le fue fácil, si entendió, si confía en lo que le dice.
- **No** mide si el análisis es correcto: eso lo mide el guion de pruebas de aceptación (funcionalidad), que hacemos nosotros.

## 2 · Quién responde y cómo se aplica

| Regla | Valor |
|---|---|
| Perfil | Programa en Python y sabe usar GitHub. No tiene que saber nada de usabilidad. |
| Cuántos | **Mínimo 2 por integrante** (la profesora sugiere 3): 22 a 33 en total para los 11. |
| Sin repetir | Cada persona evalúa una sola vez; no puede ser del equipo ni repetirse entre integrantes. |
| Sobre qué | La aplicación **desplegada** (Vercel), con una cuenta de prueba que le da el integrante. |
| Cuánto dura | 15 a 20 minutos: 10 de tareas y 5 a 10 de encuesta. |
| Sin instrucciones de uso | Se le dicen las tareas, **no** cómo hacerlas. Si se atora, se anota y no se le ayuda en ese momento. |
| Datos personales | Ninguno con nombre. Solo los datos de perfil de la sección A. |
| Cuándo | Se aplica en el **Sprint 11**, con la versión final. Ahora solo se prepara. |

## 3 · Indicaciones para el participante (se leen o se entregan al inicio)

> Sentinels revisa proyectos de Python y te dice qué problemas de buenas prácticas, seguridad y rendimiento encuentra, y te
> propone cómo corregirlos con ayuda de inteligencia artificial. Te vamos a pedir que hagas unas tareas cortas y después
> contestes una encuesta. No estamos evaluándote a ti: estamos evaluando la aplicación. No hay respuestas buenas ni malas.

**Tareas (sin decir cómo):**
1. Crea un proyecto y sube el código del archivo `.zip` que te damos.
2. Sube el mismo código **pegándolo** y, si tienes cuenta de GitHub, **desde un repositorio tuyo**.
3. Analiza el proyecto y encuentra el problema de seguridad más grave.
4. Pide que la IA te explique ese problema y te proponga cómo corregirlo; elige la alternativa que usarías.
5. Pide el resumen del diagnóstico y di qué atenderías primero.
6. (Opcional) Escribe una regla de tu negocio y pruébala.

El integrante anota por tarea: la terminó sí/no, cuánto tardó y dónde se atoró.

## 4 · Encuesta (21 preguntas)

Escala de las afirmaciones: **1 Totalmente en desacuerdo · 2 En desacuerdo · 3 Neutral · 4 De acuerdo · 5 Totalmente de acuerdo**.

**A · Tu perfil (opcional, 3)**
1. ¿Cuántos años llevas programando en Python? (menos de 1 · 1 a 2 · 3 a 5 · más de 5)
2. ¿Con qué frecuencia usas herramientas que revisan código (linters, SonarQube, Copilot, etc.)? (nunca · a veces · seguido · diario)
3. ¿Ocupación? (estudiante · desarrollador · otra)

**B · Uso general (5)**
4. En general, Sentinels fue fácil de usar.
5. Encontré dónde hacer cada cosa sin que me explicaran.
6. **Mientras esperaba, siempre supe qué estaba haciendo el sistema** (cargando, analizando, consultando a la IA).
7. Cuando algo falló, el mensaje me dijo qué pasó y qué podía hacer.
8. Pude terminar las tareas sin ayuda.

**C · Subir el código (2)**
9. Subir mi código fue sencillo (zip, pegado o GitHub).
10. Conectar mi cuenta de GitHub y elegir un repositorio fue claro. (Si no lo usaste, marca «no aplica».)

**D · Hallazgos y explicación (3)**
11. Entendí por qué cada hallazgo es un problema.
12. La severidad y el orden de los hallazgos me ayudaron a decidir qué revisar primero.
13. Confío en que los hallazgos que mostró son problemas reales de mi código.

**E · Propuestas de corrección (4)**
14. Las alternativas de corrección me ayudaron a decidir cómo arreglar el problema.
15. Entendí la explicación de por qué la corrección funciona.
16. Saber si la corrección pasó sus revisiones y pruebas me dio confianza.
17. Usaría en mi proyecto la alternativa marcada como recomendada.

**F · Resumen y reglas (2)**
18. El resumen del diagnóstico me dijo, en pocas líneas, qué atender primero.
19. Probar una regla escrita por mí fue útil. (Si no lo usaste, marca «no aplica».)

**G · Experiencia general (2 + comentario)**
20. Del 1 al 10, ¿cómo calificas tu experiencia con Sentinels?
21. ¿Qué tan probable es que vuelvas a usar Sentinels en un proyecto tuyo? (1 nada probable · 5 muy probable)
- Comentario libre: ¿qué te confundió o qué cambiarías?

## 5 · Cómo se reportan los resultados (para el documento del Sprint 11)

- Por afirmación: promedio y cuántos respondieron 4 o 5, sobre el total de participantes.
- Por sección: promedio de sus afirmaciones; por tarea: % que la terminó y tiempo mediano.
- Lo que se corrige: toda afirmación con promedio menor a 3,5 o toda tarea que menos del 80 % terminó.

## 6 · Dudas para la sesión del viernes con la profesora

1. ¿Conservamos el SUS de 10 preguntas del piloto del Sprint 6 (SP6-A33) o lo sustituimos por la sección B?
2. ¿La sección A cuenta dentro de las ~20 preguntas?
3. ¿Puede evaluar alguien de otro equipo del grupo si cumple el perfil?
4. ¿Las tareas se dan por escrito o las lee el integrante?
