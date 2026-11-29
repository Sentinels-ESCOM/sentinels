# SP10-A05 · Demostración controlada: guion, datos fijos y ensayo

Juan José Valois Domínguez · Plataforma · rama `docs/plataforma/valois-pruebas-s10` (sale de
`develop` en `206c98c`) · 28-nov-2026

La profesora pidió que en la presentación no pase «es que cambié la base de datos». Este guion dice
qué se muestra, en qué orden y con qué datos. Los datos viven en una cuenta de demostración que
nadie más usa. El ensayo del lunes comprueba que todo sale igual desde cero.

Web: `https://sentinels-web-phi.vercel.app` · API: `https://sentinels-gaa7.onrender.com`

**La API se duerme** tras 15 minutos sin uso. Cinco minutos antes de empezar, abre
`https://sentinels-gaa7.onrender.com/health` y espera a que responda.

## Qué se entregó

| Sub | Qué | Estado |
|---|---|---|
| A05.1 | Guion de 10 a 15 minutos, paso por paso | Hecho (abajo) |
| A05.2 | Cuenta de demostración y proyectos cargados en lo desplegado, con captura | Hecho (28-nov-2026) |
| A05.3 | Ensayo desde cero el lunes 30-nov, cronometrado | Lunes 30-nov (tabla abajo) |

## A05.1 · Guion (13 minutos)

Lo que **no** se muestra: el historial y la comparación de análisis (A12 no entró a la versión
candidata), el entorno aislado (no hay servidor) ni la administración de cuentas (fuera de alcance).

| # | Min | Qué se hace | Qué se abre | Qué debe verse |
|---|---|---|---|---|
| 1 | 0:00–1:00 | Presentar el problema: un analizador de Python que dice **qué** está mal, **dónde** y **por qué**, y propone cómo corregirlo | Portada `/` | La portada de Sentinels con «Iniciar sesión» y «Crear cuenta» |
| 2 | 1:00–1:30 | Entrar con la cuenta de demostración | `/entrar` | Tras iniciar sesión, la pantalla de inicio con los proyectos de la cuenta |
| 3 | 1:30–2:30 | Mostrar que el proyecto ya está cargado (zip), sin volver a subirlo | `/proyectos` → **Demo · Biblioteca** | La pantalla del proyecto con sus archivos `.py` |
| 4 | 2:30–4:00 | Contexto: la documentación del proyecto convertida en reglas de negocio | Proyecto → «Contexto del proyecto» → «Procesar con IA» | La lista de elementos con su tipo (regla de negocio, requerimiento, caso de uso), cada uno con su frase de origen y la marca [IA] |
| 5 | 4:00–5:30 | Lanzar el análisis | Proyecto → «Analizar código» | El progreso en la misma pantalla y, al terminar, el «Tablero de hallazgos» |
| 6 | 5:30–7:00 | Leer el tablero: conteos por eje y severidad, filtros y las reglas evaluadas | «Tablero de hallazgos» | Resumen con conteos; lista con severidad, regla, archivo y línea; las reglas que se evaluaron |
| 7 | 7:00–8:30 | Abrir un hallazgo y pedir la explicación | Un hallazgo → «Explicar con IA» (la primera vez, «Aceptar y explicar») | El hallazgo del motor a la vista y, aparte y marcada [IA], la explicación de máximo 120 palabras |
| 8 | 8:30–10:30 | Seguridad y alternativas: el proyecto con la contraseña escrita en el código | **Demo · Gimnasio copia** → tablero → hallazgo `password-literal` en `gimnasio/accesos.py:47` → «Proponer alternativas» | La contraseña oculta (`****`) y las alternativas con su diff y la recomendada |
| 9 | 10:30–11:30 | Una regla de negocio contra el código | **Demo · Gimnasio copia** → «Reglas de negocio» → «Probar una regla»: «Un congelamiento no puede durar más de 21 días.» | Los lugares donde la regla podría no cumplirse, con `gimnasio/congelamientos.py:8` entre ellos |
| 10 | 11:30–12:30 | Exportar el reporte | **Demo · Biblioteca** → «Reporte de análisis» | El reporte para imprimir o guardar en PDF, con los mismos hallazgos que el tablero |
| 11 | 12:30–13:00 | Cierre: qué es del motor (reglas, sin IA) y qué es de la IA (marcado [IA]); el código del usuario nunca se ejecuta | — | — |

**Si algo falla en vivo:** la explicación, las alternativas y la prueba de una regla dependen del
proveedor de IA. Si responde «El proveedor del modelo no contestó», se dice tal cual y se sigue con
el siguiente paso: lo del motor (pasos 5, 6 y 10) no depende de la IA.

## A05.2 · Datos fijos

**Nadie más entra a esta cuenta ni toca estos proyectos hasta el 11 de diciembre.** La contraseña la
guarda Luis Fernando; **no** va en el repositorio ni en este archivo.

| Dato | Valor | ¿Cargado en lo desplegado? |
|---|---|---|
| Cuenta de demostración | La que da Luis Fernando (correo y contraseña los guarda él) | Sí |
| Proyecto **Demo · Biblioteca** | `docs/insumos/sprint-10/pruebas/datos-valois/biblioteca.zip` (Biblioteca de SP9, nivel A), con el texto de su `DOCUMENTACION.md` como contexto | Sí: «Demo Biblioteca», `biblioteca.zip`, analizado, sin críticos ni altos |
| Proyecto **Demo · Gimnasio copia** | `docs/insumos/sprint-10/pruebas/datos-valois/gimnasio-copia.zip` | Sí: «Demo Gimnasio copia», `gimnasio-copia.zip`, analizado, 0 críticos y 1 alto |
| Consultas de IA | Cuota suficiente para unas 8 consultas por ensayo (pasos 4, 7, 8 y 9) | 20 de 20 disponibles al cargar |

Captura de la cuenta lista, 28-nov-2026 en Vercel, sin el correo de la cuenta:
[`capturas-demo/a05-2-cuenta-lista.jpg`](capturas-demo/a05-2-cuenta-lista.jpg). Se ve `/inicio` con
«2 proyectos · último análisis hace un momento»: **Demo Gimnasio copia** (`gimnasio-copia.zip`,
Analizado, 0 crít. · 1 alta) y **Demo Biblioteca** (`biblioteca.zip`, Analizado, sin críticos ni
altos). También se ve «Consultas de IA hoy: 20 de 20», el asistente de IA `claude-haiku-5-5`, el aviso
«Entorno aislado no disponible» y «Historial de análisis (próximamente)», que confirma que el guion
no lo usa.

En el guion los proyectos se llaman «Demo · Biblioteca» y «Demo · Gimnasio copia»; en la web se
llaman **Demo Biblioteca** y **Demo Gimnasio copia**. El proveedor desplegado es Claude
(`claude-haiku-5-5`): lo usan los pasos 4, 7, 8 y 9.

## A05.3 · Ensayo desde cero (lunes 30-nov, 16:00 a 20:00)

Computadora que no es de Núcleo: ______ · Navegador: ______ · Inicio: ______ · Fin: ______

| # | Paso | Minuto real | ¿Salió? (sí / no) | Si no, qué pasó, a quién se avisó y a qué hora |
|---|---|---|---|---|
| 1 | Portada |  |  |  |
| 2 | Entrar |  |  |  |
| 3 | Proyecto cargado |  |  |  |
| 4 | Contexto con IA |  |  |  |
| 5 | Analizar |  |  |  |
| 6 | Tablero |  |  |  |
| 7 | Explicación con IA |  |  |  |
| 8 | Seguridad y alternativas |  |  |  |
| 9 | Probar una regla |  |  |  |
| 10 | Reporte |  |  |  |
| 11 | Cierre |  |  |  |

Duración total: ______ (meta: de 10 a 15 minutos)

## Qué hice, con mis palabras

Un guión para poder hacer la demostración en clase de los proyectos en la web, con todos los pasos a seguir, un estimado de tiempos para cada actividad y los 2 proyectos en la cuenta de demostración la cual Luis ya tiene acceso y ambos estan ya analizados
