# SP9-A25 · Capturas en Vercel de subir, analizar y el servidor dormido (arrastres de SP8-A18.3, A19.2 y A20.3)

- **Responsable:** Diego González Hernández (Plataforma)
- **Dónde:** `https://sentinels-web-phi.vercel.app`, con lo desplegado del Sprint 8 (`develop` `b553725` en adelante)
- **Cómo:** 20-nov, entre las 21:51 y las 22:33, Edge en ventana InPrivate, cuenta de prueba del equipo (el correo que
  se ve es el de esa cuenta, no uno personal). El tema se cambió en Ajustes. Cada captura muestra la barra de
  direcciones y va sin editar.
- **Datos:** zips de ejemplo hechos para esta prueba (15 y 60 archivos `.py` con código de inventario y una tabla de
  texto aleatorio para que la subida tarde); sin datos personales ni llaves.

| Sub | Estado | Evidencia |
|---|---|---|
| A25.1 | Hecha: las cuatro etapas y los botones, en claro y en oscuro | Sección 1 |
| A25.2 | Hecha: el aviso en dos páginas distintas (proyecto e inicio) | Sección 2 |

## 1. Etapas y botones (A25.1)

| Qué | Claro | Oscuro |
|---|---|---|
| **Subir** (`/proyectos/{id}`, zip de 60 archivos): «Subiendo» ya hecho y **«Revisando el archivo»** en curso, etapa 2 de 4; el botón «Validando y cargando…» queda deshabilitado con el ícono girando | ![subir claro](capturas-gonzalez/a25-subir-claro.png) | ![subir oscuro](capturas-gonzalez/a25-subir-oscuro.png) |
| **Subido:** «Archivo zip procesado correctamente» con el botón **«Analizar código»** | ![subido claro](capturas-gonzalez/a25-subido-claro.png) | ![subido oscuro](capturas-gonzalez/a25-subido-oscuro.png) |
| **Analizar** (tablero): **«Analizando 60 archivos»**, etapa 3 de 4; «Analizar código» deshabilitado con el ícono girando | ![analizar claro](capturas-gonzalez/a25-analizar-claro.png) | ![analizar oscuro](capturas-gonzalez/a25-analizar-oscuro.png) |
| **Listo** (tablero, zip de 15 archivos): las cuatro etapas con ✓, **«Etapa 4 de 4»**; botones **«Analizar código»** y **«Generar resumen»** | ![listo claro](capturas-gonzalez/a25-listo-claro.png) | ![listo oscuro](capturas-gonzalez/a25-listo-oscuro.png) |

Lo que se vio de más:

- En la captura oscura de «Analizando», debajo de las etapas aparece el estado vacío del tablero («Este proyecto todavía
  no se ha analizado… presiona «Analizar»»), porque era el primer análisis del proyecto. Ese texto todavía decía
  «Analizar»; se corrigió a «Analizar código» en `fix/plataforma/accesibilidad` (SP9-A21).
- En la captura clara de «Subir», el encabezado dice «No se pudo leer la cuota de IA»: en ese momento la API de Render
  respondió con error a `GET /cuota`. No afecta a las etapas.

## 2. Servidor despertando (A25.2)

| Página | Captura |
|---|---|
| Proyecto (`/proyectos/{id}`): «El servidor estaba en reposo y está despertando. Puede tardar hasta un minuto; no cierres la página.» sobre «Comprobando el proyecto…», 20-nov 22:22 | ![dormido proyecto](capturas-gonzalez/a25-dormido-proyecto.png) |
| Inicio (`/inicio`): el mismo aviso sobre el esqueleto de carga, 21-nov 13:40, después de más de 15 minutos sin usar la aplicación | ![dormido inicio](capturas-gonzalez/a25-dormido-inicio.png) |

La primera vez (20-nov 22:22) se abrieron dos pestañas a la vez, pero las dos quedaron en la página del proyecto, así que
la segunda página se tomó al día siguiente, con el servidor dormido otra vez.

## Qué hice, con mis palabras

Tomé en Vercel las capturas de lo que programé en el Sprint 8: las etapas al subir un zip y al analizarlo, los botones con sus nombres nuevos y el aviso de cuando el servidor está dormido. Para que las etapas duraran lo suficiente usé un zip con muchos archivos. El aviso del servidor dormido tuve que capturarlo dos veces, porque la primera vez las dos capturas salieron de la misma página.
