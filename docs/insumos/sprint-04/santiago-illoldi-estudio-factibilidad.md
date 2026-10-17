# Estudio de factibilidad · Sentinels

- **Proyecto:** Sentinels · Analizador de código Python asistido por IA · Ingeniería de Software para Sistemas Inteligentes · ESCOM-IPN · 6BM2
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 16 de octubre de 2026 (Sprint 4 de 10)
- **Archivo:** `docs/insumos/sprint-04/santiago-illoldi-estudio-factibilidad.md`
- **Fuentes internas:** documento del Sprint 2 (secciones 3, 4.1 y 6), ADR-0001, ADR-0002, ADR-0003, ADR-0005, ADR-0006, `docs/entornos.md`, `docs/insumos/sprint-01/valois-despliegue.md`, guías de tareas de los Sprints 3 y 4, y la ejecución de las pruebas de aceptación del Sprint 3 (`santiago-illoldi-ejecucion-s3.md`).

## Resumen

El proyecto es **factible con condiciones**. Técnicamente, todo lo que el sistema hace sin ejecutar código ajeno (carga, análisis estático, explicación con IA, tablero) se apoya en herramientas gratuitas y maduras, y una parte ya está construida y desplegada. Económicamente, el costo monetario es **$0** mientras se respeten los límites de las capas gratuitas; ningún servicio pide tarjeta. Operativamente, el equipo tiene la capacidad, pero el Sprint 3 mostró que el cuello de botella es **integrar y desplegar**, no programar. Las dos condiciones que deciden la factibilidad completa son: (1) conseguir un host para el entorno aislado (RNF-01) antes del Sprint 6 y (2) que cada pieza llegue integrada y desplegada en el sprint en que se promete.

| Dimensión | Dictamen | Condición principal |
|---|---|---|
| Técnica | Factible con condiciones | Host gratuito para el entorno aislado (ADR-0003) |
| Económica | Factible | Mantenerse en capas gratuitas; sin tarjeta |
| Operativa | Factible con condiciones | Integración y despliegue continuos (lección del Sprint 3) |
| Legal y ética | Factible | Consentimiento por proyecto antes de enviar código al modelo (RN-09) |
| Calendario | Factible con recorte planeado | Orden de recorte por prioridad ya definido |

---

## 1 · Objetivo y alcance del estudio

Determinar si Sentinels puede construirse y operarse dentro de las restricciones del curso: 10 sprints de una semana (del 22 de septiembre al 1 de diciembre de 2026), un equipo de 11 integrantes, sin presupuesto propio y con la regla de no ejecutar código de terceros fuera de un entorno aislado. El estudio evalúa el sistema descrito en la sección 3.2 del documento del Sprint 2: una aplicación web que recibe proyectos en Python por zip, GitHub o código pegado, los analiza en tres ejes (buenas prácticas, seguridad básica y optimización), explica cada hallazgo con un modelo de lenguaje y valida las recomendaciones en un entorno aislado.

---

## 2 · Factibilidad técnica

### 2.1 Arquitectura y tecnologías

| Componente | Tecnología | Decisión | Estado al 16-oct |
|---|---|---|---|
| Interfaz web | Next.js 15, TypeScript, Tailwind v4, shadcn/ui | ADR-0001 | Desplegada en Vercel; cuentas funcionando; pantallas de proyectos en integración (SP4-A12) |
| Servicio de análisis | Python 3.12, FastAPI | ADR-0001 | Desplegado en Render; rutas de proyectos, carga y contexto en `develop` |
| Base de datos y cuentas | Supabase (PostgreSQL + Auth) con RLS | ADR-0001, ADR-0002 | En uso; RLS por dueño en `proyectos` y `archivos` |
| Validación de entrada | `zipfile` en memoria, sin extraer a disco | ADR-0006 | Integrada; rechaza zip slip, enlaces, binarios, > 5 MB, > 200 archivos y zip bomba |
| Motor de buenas prácticas | ruff (RF-07 a RF-09) y reglas propias sobre `ast` (RF-10 a RF-12) | SP4-A01 | En construcción |
| Modelo de lenguaje | Gemini 3.5 Flash-Lite detrás de una capa de abstracción, con proveedor simulado para pruebas | ADR-0005 | Integrado; 10/10 respuestas con formato válido en la comparación del Sprint 2 |
| Entorno aislado | Worker con Docker endurecido (`--network none`, límites de CPU, memoria, PID y tiempo) | ADR-0003 | No existe; `SANDBOX_ENABLED=false` (planeado para Sprint 6–7) |

### 2.2 Por qué es técnicamente viable

- **Analizar sin ejecutar.** El análisis estático lee el código como texto con `ast.parse` y ruff; no necesita ejecutar nada. Python trae el parser en la biblioteca estándar y las herramientas de análisis (ruff, bandit, radon) son gratuitas y dan salida JSON (ADR-0001). Esto cubre RF-07 a RF-18.
- **El lenguaje se acotó a uno.** Se solicitó limitar el sistema a un lenguaje; elegir Python evita mantener analizadores para varios (ADR-0001).
- **La IA está desacoplada.** El proveedor se cambia sin tocar el motor, y las pruebas automáticas usan un proveedor simulado sin red ni llave (ADR-0005). Si el proveedor falla, el análisis entrega lo estático (RNF-12).
- **La entrada hostil ya se controla.** La validación de zips (SP3-A04) se comprobó con 8 zips de prueba: los 7 hostiles se rechazan con su motivo y el válido se acepta.

### 2.3 Riesgos técnicos

| Riesgo | Efecto | Probabilidad | Impacto | Respuesta |
|---|---|---|---|---|
| No hay host gratuito para el entorno aislado: Render ejecuta la API dentro de su propio contenedor y no permite levantar contenedores; Vercel solo corre funciones (`valois-despliegue.md`, nota final) | RF-20, RF-22 y RF-23 no se pueden cumplir; nada se marca «validada» | Alta | Alto | Decidir el host antes del Sprint 6 (computadora del equipo con Docker como worker, o un servicio con contenedores); mientras tanto, `SANDBOX_ENABLED=false` y las recomendaciones se muestran «sin validar» (RN-03), sin simular resultados |
| Render se duerme tras 15 min sin tráfico; la primera respuesta tarda 30–50 s (ADR-0002) | Choca con RNF-02 (< 60 s) | Alta | Medio | «Despertar» la API antes de cada demo; medir el tiempo real en SP4-A06 |
| Capa gratuita de Gemini: límites por minuto y por día (15 RPM, 1 500 RPD según ADR-0005) y respuestas 429 o 503 | Explicaciones incompletas | Media | Bajo | Cuota de 20 consultas por usuario y día (RN-04); el análisis estático no depende de la IA (RNF-12) |
| Supabase pausa el proyecto tras 7 días sin actividad (ADR-0002) | La web deja de funcionar entre sprints | Baja | Alto | Uso semanal garantizado por el calendario de sprints; reactivación manual documentada |
| Precisión del motor por debajo del 90 % en el corpus | Incumple los criterios de RF-07 a RF-18 | Media | Medio | Se reporta el número real y se ajusta en el sprint siguiente (regla de la guía del Sprint 4) |

---

## 3 · Factibilidad económica

### 3.1 Costos de operación

Ningún servicio pide tarjeta y todos se usan en su capa gratuita (RNF-10, ADR-0002). El costo monetario de operar el sistema durante el curso es **$0 MXN**.

| Servicio | Uso | Capa gratuita | Qué haría que costara | Costo del siguiente plan |
|---|---|---|---|---|
| Vercel (Hobby) | Web | ~100 GB de transferencia al mes; 1 desarrollador; uso no comercial | Más tráfico o varios desarrolladores desplegando | Pro: 20 USD por usuario al mes |
| Render (Free) | API | 750 h de instancia al mes; 512 MB de RAM; se duerme | Requerir que no se duerma | Starter: 7 USD al mes |
| Supabase (Free) | Base de datos y cuentas | 500 MB de BD; 50 000 usuarios activos al mes; se pausa a los 7 días | Más datos o evitar la pausa | Pro: 25 USD al mes |
| Gemini API (Free) | Explicaciones y contexto | 15 RPM; 1 500 RPD (ADR-0005) | Superar la cuota diaria | Pago por uso; no se activa facturación |
| Gmail del equipo (SMTP) | Correos de cuentas (SP4-A14) | Gratuito | — | — |
| GitHub | Repositorio privado y CI | Gratuito | — | — |
| ruff, FastAPI, Next.js, pytest | Herramientas | Software libre | — | — |

Fuentes de precios: `docs/insumos/sprint-01/valois-despliegue.md` (Vercel, Render, Supabase, con sus páginas oficiales de precios) y ADR-0005 (Gemini). Los precios y límites de las capas gratuitas pueden cambiar; se revisan si un servicio avisa de un límite.

**Escenario de costo máximo.** Si al final del curso hubiera que salir de las capas gratuitas en web, API y base de datos, el costo sería de 52 USD al mes (20 + 7 + 25). No está previsto ni aprobado; el sistema se diseñó para no necesitarlo.

### 3.2 Esfuerzo del equipo

El trabajo se mide en puntos de carga: S = 1 punto (1–2 h), M = 2 puntos (2–4 h), C = 3 puntos (4–8 h), con una meta de 5 a 6 puntos por integrante por sprint (guías de los Sprints 3 y 4). Con esa escala:

| Concepto | Estimación |
|---|---|
| Horas por integrante por sprint | ≈ 6–14 h (5–6 puntos) |
| Horas del equipo por sprint (11 integrantes) | ≈ 70–150 h |
| Horas del equipo en 10 sprints | ≈ 700–1 500 h |

El esfuerzo no tiene costo monetario (es trabajo académico), pero es el recurso escaso del proyecto: por eso el alcance se recorta por prioridad y no se amplía.

### 3.3 Beneficio

El beneficio es académico y de uso: un sistema que da a estudiantes y desarrolladores una primera revisión de su código en tres ejes, con cada hallazgo trazable a su regla e instrumento, y que deja claro qué aportó la IA. Frente a usar herramientas sueltas, ofrece en un solo lugar el análisis, la explicación en español con el contexto del proyecto y la validación de las propuestas. Con costo monetario de $0, la relación costo-beneficio es favorable.

---

## 4 · Factibilidad operativa

### 4.1 Equipo y organización

- **11 integrantes en tres subequipos** (Núcleo, Plataforma, Análisis y documentación), con representantes y un líder (documento del Sprint 2, portada).
- **Proceso definido:** sprints de una semana, actividades partidas en subactividades medibles, revisión del domingo, presentación del martes y reporte individual (guía del Sprint 4, secciones 2 y 3).
- **Reglas de integración:** nada entra a `develop` sin la CI en verde y los conflictos los resuelve el autor en su computadora (guía del Sprint 4, sección 1.2).

### 4.2 Lo que mostró la operación hasta ahora

| Evidencia | Qué indica |
|---|---|
| Pruebas de aceptación del Sprint 3 en la web desplegada: 0 de 17 pasan, 2 fallan y 15 no se pudieron ejecutar porque las pantallas de proyectos y de contexto no estaban integradas (`santiago-illoldi-ejecucion-s3.md`) | El código existía en ramas, pero no llegó a la web: el riesgo operativo es la integración |
| El 12 de octubre un conflicto resuelto en el editor web de GitHub borró 28 funciones de la API (guía del Sprint 4, 1.2) | Hacía falta la regla de CI obligatoria, ya adoptada |
| El correo de fábrica de Supabase envía 2 correos por hora y no permitía la dirección de Vercel (guía del Sprint 4, 1.3) | Se corrige con el Gmail del equipo como SMTP, a $0 |
| Vercel se despliega a mano desde una sola cuenta (`valois-despliegue-s2.md`) | Un solo punto de falla para publicar cambios |

### 4.3 Operación del sistema por sus usuarios

- **Desarrollador (estudiante):** usa la web con correo y contraseña; no necesita instalar nada.
- **Administrador:** hoy configura cuotas y proveedor con variables de entorno; la pantalla de administración llega en el Sprint 9 (RF-28).
- **Profesora:** revisa con el rol de desarrollador o de administrador (revisión del 6 de octubre).
- **Requisito de uso:** idioma español de México (RNF-08) y navegadores recientes (RNF-15).

### 4.4 Riesgos operativos

| Riesgo | Probabilidad | Impacto | Respuesta |
|---|---|---|---|
| Piezas terminadas en ramas que no se integran ni despliegan a tiempo | Alta (ocurrió en el Sprint 3) | Alto | Fecha de integración el jueves para lo que otros usan; pruebas de aceptación en la web desplegada cada lunes |
| Una sola cuenta puede desplegar en Vercel | Media | Medio | Documentar el procedimiento y tener una segunda persona con acceso a la cuenta del equipo |
| Carga desigual o ausencias en la semana de entregas | Media | Medio | Reparto por puntos y reasignación avisada de arrastres |

---

## 5 · Factibilidad legal y ética

| Aspecto | Situación | Respuesta del diseño |
|---|---|---|
| Envío de código a un proveedor externo | En su capa gratuita, el proveedor del modelo puede usar los datos enviados para mejorar sus productos (términos de la Gemini API) | RN-09: no se envía nada sin la aceptación del usuario por proyecto, después de mostrarle qué proveedor se usa y si puede usar los datos; mientras no exista el enmascarado de secretos (RN-10), solo se envía el código sintético del equipo |
| Secretos en el código del usuario | El código subido puede traer llaves o contraseñas | RF-15 los detecta y RN-10 los enmascara antes de cualquier consulta al modelo |
| Datos personales | Correo y contraseña de cada cuenta | Supabase Auth; RLS por dueño (RN-05); ningún correo ni llave en el repositorio ni en capturas (RNF-06) |
| Licencias | Next.js, FastAPI, ruff, pytest y shadcn/ui son software libre | Uso permitido en un proyecto académico |
| Plan Hobby de Vercel | Prohíbe uso comercial | El proyecto es académico y no comercial |
| Ejecutar código ajeno | Riesgo de seguridad principal del producto | Nunca se ejecuta en el servidor (RNF-01); ejecución apagada hasta que exista el entorno aislado |

---

## 6 · Factibilidad de calendario

| Sprints | Fechas | Objetivo | Estado |
|---|---|---|---|
| 1–3 | 22-sep al 13-oct | Requerimientos, arquitectura, cuentas, carga de código, contexto con IA | Hecho en código; integración incompleta en el Sprint 3 |
| 4 | 13 al 20-oct | Motor de buenas prácticas, tablero, explicación con IA | En curso, con arrastres del Sprint 3 |
| 5 | 20 al 27-oct | Seguridad básica (RF-13 a RF-17) y enmascarado | Planeado |
| 6 | 27-oct al 3-nov | Resumen con agente y prototipo del entorno aislado | Planeado |
| 7–8 | 3 al 17-nov | Optimización, pruebas generadas y validación de recomendaciones | Planeado; depende del entorno aislado |
| 9 | 17 al 24-nov | Tablero completo, exportación, historial, administración | Planeado |
| 10 | 24-nov al 1-dic | Estabilización y entrega | Planeado |

**Orden de recorte.** Si falta tiempo, caen primero los requerimientos de prioridad baja (documento del Sprint 2, sección 4.1): RF-04 (carga por GitHub), RF-17 (dependencias vulnerables), RF-22 (pruebas generadas por IA), RF-27 (historial) y RF-31 (bloqueo de cuentas). El núcleo que hace al producto (RF-01 a RF-03, RF-07 a RF-16, RF-18, RF-21, RF-24 y RF-25) es de prioridad alta y se protege.

**Ruta crítica.** El entorno aislado (Sprints 6–7) es requisito de RF-20, RF-22 y RF-23. Si no se resuelve su host antes del Sprint 6, esos tres requerimientos se recortan y el sistema entrega recomendaciones marcadas «sin validar», lo que sigue cumpliendo RN-03.

---

## 7 · Conclusión y recomendaciones

Sentinels es factible dentro del curso, con costo monetario de $0 y con tecnologías que el equipo ya está usando. Las condiciones para mantener la factibilidad son:

1. **Decidir el host del entorno aislado antes del Sprint 6** y registrarlo como ADR; mientras tanto, mantener `SANDBOX_ENABLED=false`.
2. **Integrar y desplegar cada semana**, y medirlo con las pruebas de aceptación sobre la web desplegada; el Sprint 3 mostró que el riesgo está ahí.
3. **Proteger el núcleo de prioridad alta** y aplicar el orden de recorte documentado si el calendario se aprieta.
4. **Revisar este estudio cada sprint** junto con el análisis de riesgos (SP4-A28), actualizando estados y costos.
