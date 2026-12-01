# SP7-A03.4 · Dónde correr el entorno aislado en un servidor

**Autor:** Sergio Vera · **Precios consultados:** 5-nov-2026

Nota: las páginas oficiales consultadas hoy no muestran fecha de vigencia del precio. Antes de contratar, el equipo debe confirmar el precio en la página del proveedor.

## Por qué hace falta un servidor

Render, donde corre la API, no puede ejecutar contenedores Docker (guía del Sprint 7, sección 7). El entorno aislado necesita Docker o un servicio que ejecute contenedores, y la API de Render debe poder llamarlo por HTTPS.

## Opciones medidas

| Opción | Dónde corre | Cómo lo llama Render | Costo mensual (USD) | Fuente y fecha |
|---|---|---|---|---|
| Fly.io Machines, shared-cpu-1x, 256 MB | Contenedor en Fly; se crea y se destruye por llamada | API de Fly Machines con token; Render pide arrancar una máquina con la imagen `sentinels-pytest` | $2.19 (256 MB); $3.69 (512 MB); volumen $0.15/GB | [docs.fly.io/about/pricing](https://docs.fly.io/about/pricing), 5-nov-2026 |
| DigitalOcean Droplet, 1 vCPU, 1 GB | VPS con Docker y un pequeño servicio que recibe la petición | HTTPS a la IP con un token; hay que proteger el endpoint | $6.00 ($0.00893/h) | [digitalocean.com/pricing/droplets](https://www.digitalocean.com/pricing/droplets), 5-nov-2026 |
| Hetzner CX22, 2 vCPU, 4 GB, 40 GB | VPS con Docker, igual que Droplet | Igual que Droplet | ~$4.26 (3.79 €) según la fuente; la página indica que el plan está descontinuado, hay que revisar su equivalente vigente | [vpsbenchmarks.com](https://vpsbenchmarks.com/hosters/hetzner/plans/cx22), 5-nov-2026 |
   Hetzner CX22 se descartó: su plan está descontinuado y el equipo debe confirmar el plan vigente antes de incluirlo.
| Google Cloud Run | No ejecuta Docker dentro del servicio; el pytest correría sin el aislamiento de Docker, lo que no cumple RNF-01 | No aplica para este entorno | Con 1000 llamadas de 10 s a 0.5 vCPU y 256 MiB, el uso cae dentro del nivel gratuito: $0 | [cloud.google.com/run/pricing](https://cloud.google.com/run/pricing), 5-nov-2026 |

## Análisis (mío, para que el equipo decida)

- Fly.io Machines es la opción más barata que sí ejecuta contenedores y no requiere mantener un servidor encendido. El costo depende de cuántas veces arranque y cuánto tiempo.
- Los VPS (Droplet, Hetzner) cobran aunque no se usen, pero no dependen de un arranque por llamada.
- Cloud Run queda descartado para este entorno porque no ejecuta Docker dentro del servicio.

## Pendiente antes de decidir

- Confirmar el precio vigente de cada proveedor.
- Medir el tiempo de arranque de cada opción (cold start).
- Definir quién protege el endpoint y con qué token.

**No se contrató ni se activó ningún servicio.** La decisión de pagar la toma el equipo.
