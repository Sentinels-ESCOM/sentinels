# Comparativa de plataformas de despliegue — Sentinels

**Actividad:** SP1-A13 — Investigación de plataformas de despliegue
**Responsable:** Juan José Valois Domínguez — Subequipo Plataforma
**Sprint:** 1


---

## Vercel (web)

- **Para qué la usaríamos:** hosting del frontend (Next.js + TypeScript, ya definido en SP1-A09).
- **Límites de la capa gratis (Hobby):** ~100 GB de transferencia (bandwidth) al mes, ~1,000,000 invocaciones de funciones, ~4 horas de CPU activo al mes, ~6,000 minutos de build, 1 solo desarrollador (no permite equipo en el plan gratis), y uso restringido a proyectos no comerciales.
- **¿Se duerme?** No hay un "sleep" como en un servidor tradicional: es serverless, así que no se mantiene un proceso corriendo todo el tiempo, pero eso también significa que no sirve para correr una API persistente.
- **¿Corre nuestra API en Docker?** No. Vercel no acepta contenedores Docker de larga duración; solo funciones serverless/edge con su propio runtime.
- **¿Pide tarjeta?** No, para el plan Hobby.
- **Costo si nos pasamos:** al llegar al límite del plan gratis, el propio Vercel bloquea el uso adicional en vez de cobrar automáticamente; para levantar el límite hay que pasar al plan Pro ($20 USD por usuario al mes), que sí cobra excedentes: aprox. $0.15 USD por GB extra de transferencia y $2 USD por cada 1M de requests extra.

## Render (API)

- **Para qué la usaríamos:** hosting de la API (el motor de análisis).
- **Límites de la capa gratis:** 750 horas de instancia al mes, 512 MB de RAM, CPU compartida; incluye una base de datos PostgreSQL gratis, pero solo por 90 días.
- **¿Se duerme?** Sí. El servicio entra en reposo tras 15 minutos sin recibir tráfico; la primera petición después del reposo puede tardar entre 30 y 50 segundos en responder.
- **¿Corre nuestra API en Docker?** Sí acepta un Dockerfile, pero es soporte secundario: el flujo principal de Render intenta detectar el stack automáticamente (buildpacks) en vez de partir de una imagen Docker.
- **¿Pide tarjeta?** No, para el plan gratis.
- **Costo si nos pasamos:** el siguiente escalón (Starter, que ya no se duerme) cuesta $7 USD al mes por servicio.

## Railway (API)

- **Para qué la usaríamos:** alternativa a Render para la API.
- **Límites de la capa gratis:** ya no maneja un tier fijo de horas; da $5 USD de crédito único al registrarse más $1 USD de crédito cada mes, que se consume según el uso real (hasta 8 GB de RAM y 8 vCPU disponibles si el crédito alcanza).
- **¿Se duerme?** No funciona por reposo; el modelo es de crédito que se agota, así que el servicio puede seguir activo mientras haya saldo.
- **¿Corre nuestra API en Docker?** Sí, de forma nativa: acepta un Dockerfile directo o su propio sistema de build (Nixpacks) sin mucha configuración extra.
- **¿Pide tarjeta?** No, para usar el crédito de prueba.
- **Costo si nos pasamos:** todo es facturación por uso; con un servicio activo todo el tiempo el crédito puede agotarse en cuestión de días, y después se cobra según consumo real (no hay una cifra fija de "cuánto cuesta pasarse").

## Fly.io (API)

- **Para qué la usaríamos:** otra alternativa a Render para la API.
- **Límites de la capa gratis:** desde 2024 ya no existe un tier gratis permanente. Lo que queda es una prueba mínima, de aproximadamente 2 horas de VM o 7 días, lo que ocurra primero.
- **¿Se duerme?** Se puede configurar auto-stop/auto-start por inactividad, pero es una opción de configuración, no un límite del plan gratis como en Render.
- **¿Corre nuestra API en Docker?** Sí, es de las plataformas con mejor soporte nativo de Docker: se despliega directo desde un Dockerfile o una imagen ya construida.
- **¿Pide tarjeta?** Sí, se pide desde el inicio para poder usar la plataforma.
- **Costo si nos pasamos:** todo es pago por uso desde el principio; una instancia compartida pequeña ronda los $2 USD al mes, pero ya se necesita tarjeta registrada desde el primer momento, incluso para la prueba.

## Supabase (base de datos y login)

- **Para qué la usaríamos:** base de datos (PostgreSQL) y autenticación de usuarios — ya definido como parte del stack.
- **Límites de la capa gratis:** 2 proyectos activos, 500 MB de base de datos por proyecto, 1 GB de almacenamiento de archivos, 50,000 usuarios activos mensuales (MAU) para autenticación, alrededor de 5 GB de egreso/ancho de banda al mes y 500,000 invocaciones de Edge Functions.
- **¿Se duerme?** Sí: un proyecto se pausa automáticamente tras 7 días sin actividad. Se puede reactivar manualmente desde el panel, pero mientras está pausado no responde a nada.
- **¿Corre nuestra API en Docker?** No aplica directo — Supabase es un servicio administrado, no un lugar donde correríamos nuestro propio contenedor de la API.
- **¿Pide tarjeta?** No, para el plan gratis.
- **Costo si nos pasamos:** el siguiente plan (Pro) cuesta $25 USD al mes por organización, más excedentes por cada GB extra de base de datos, almacenamiento, egreso o usuario activo adicional.

---

## Recomendación

- **Web → Vercel.** Es gratis, no pide tarjeta y no depende de "despertar" nada, ideal para el frontend en Next.js. Riesgo: el plan gratis limita el despliegue a un solo desarrollador y prohíbe uso comercial; si varios integrantes quieren desplegar por su cuenta, puede ser un cuello de botella (conviene que despliegue una sola cuenta del equipo).

- **API → Render, para empezar.** No pide tarjeta y las 750 horas gratis alcanzan para todo el mes con un solo servicio corriendo. Riesgo real: se duerme a los 15 minutos sin tráfico y la primera petición puede tardar 30–50 segundos, lo cual choca directamente con RNF-02 (respuesta del análisis en menos de 60 segundos) si el análisis llega justo después de un reposo. Si el equipo decide que ese riesgo no es aceptable, Railway es la alternativa con más recursos, pero su modelo de crédito hace difícil predecir cuánto va a durar gratis; Fly.io queda descartado para "gratis" porque ya pide tarjeta desde el inicio.

- **Base de datos y login → Supabase.** Ya estaba definido para el proyecto y el plan gratis alcanza sin problema para pruebas. Riesgo principal: se pausa a los 7 días sin actividad, así que si el equipo deja quieto el proyecto de pruebas una semana (por ejemplo entre sprints), hay que entrar al panel y reactivarlo manualmente antes de que alguien lo necesite.

- **Nota aparte (le toca a Mau, SP1-A07):** para correr el código del usuario en el entorno aislado (sandbox) sin red y con límites de tiempo/memoria, ninguna de estas plataformas de hosting sirve tal cual — eso normalmente se resuelve con contenedores efímeros propios (por ejemplo Docker levantado y destruido por el propio motor de análisis), no con el hosting donde vive la API.

## Fuentes

- Vercel — Pricing: https://vercel.com/pricing
- Render — Pricing: https://render.com/pricing · comportamiento de reposo: https://render.com/free#spinning-down-on-idle
- Railway — Pricing: https://railway.app/pricing
- Fly.io — Pricing: https://fly.io/pricing
- Supabase — Pricing: https://supabase.com/pricing


