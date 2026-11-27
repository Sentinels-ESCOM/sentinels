# SP9-A23 · Capturas de estados (SP8-A08)

- **Responsable:** Jorge Samuel Mendoza Domínguez
- **Rama:** `docs/mendoza-capturas-s8`
- **PR a develop:** PENDIENTE
- **Fecha:** PENDIENTE
- **SHA:** PENDIENTE
- **Cómo se provocó:** PENDIENTE

## A23.1 · Estados capturados en Vercel

### Cargando

- [x] Claro

  ![Cargando claro en Vercel](capturas-mendoza/01-cargando-claro-vercel.png)

  Qué muestra: estado “Cargando…” en tema claro en Vercel.

- [x] Oscuro

  ![Cargando oscuro en Vercel](capturas-mendoza/02-cargando-oscuro-vercel.png)

  Qué muestra: estado “Cargando…” en tema oscuro en Vercel.

- **Imagen de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png)

### Procesando con etapa

- [x] Claro

  ![Procesando con etapa claro en Vercel](capturas-mendoza/03-procesando-etapa-claro-vercel.png)

  Qué muestra: una etapa del procesamiento en tema claro, con el estado “Subiendo”, “Revisando el archivo”, “Analizando N archivos” o “Listo”.

- [x] Oscuro

  ![Procesando con etapa oscuro en Vercel](capturas-mendoza/04-procesando-etapa-oscuro-vercel.png)

  Qué muestra: una etapa del procesamiento en tema oscuro, con el estado “Subiendo”, “Revisando el archivo”, “Analizando N archivos” o “Listo”.

- **Imágenes de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png) · [Estados en pantallas](../../../design/pantallas/sp08/imagenes/estados-en-pantallas.png)

### Consultando a la IA

- [x] Claro

  ![Consultando a la IA claro en Vercel](capturas-mendoza/05-consultando-ia-claro-vercel.png)

  Qué muestra: “Consultando a la IA…” y “Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor.” en tema claro.

- [x] Oscuro

  ![Consultando a la IA oscuro en Vercel](capturas-mendoza/06-consultando-ia-oscuro-vercel.png)

  Qué muestra: “Consultando a la IA…” y “Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor.” en tema oscuro.

- **Imágenes de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png) · [Estados en pantallas](../../../design/pantallas/sp08/imagenes/estados-en-pantallas.png)

### No se conectó con Reintentar

- [x] Claro

  ![No se conectó claro en Vercel](capturas-mendoza/09-no-se-conecto-claro-vercel.png)

  Qué muestra: “No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.” con “Reintentar” en tema claro.

- [x] Oscuro

  ![No se conectó oscuro en Vercel](capturas-mendoza/10-no-se-conecto-oscuro-vercel.png)

  Qué muestra: “No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.” con “Reintentar” en tema oscuro.

- **Imágenes de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png) · [Códigos de error](../../../design/pantallas/sp08/imagenes/codigos-de-error.png) · [Estados en pantallas](../../../design/pantallas/sp08/imagenes/estados-en-pantallas.png)

## A23.2 · Estados capturados en localhost

La captura 08 se hizo en localhost con API simulada. Las capturas 07, 11, 12, 13 y 14 se hicieron en localhost usando el muestrario local `/diseno`; el nombre de archivo lo declara con `localhost-diseno`.

### Intentando conectar

- [x] Claro

  ![Intentando conectar claro en localhost](capturas-mendoza/07-intentando-conectar-claro-localhost-diseno.png)

  Qué muestra: “Se está intentando conectar con el servicio…” y “Intento 2 de 3” en el muestrario local, tema claro.

- [x] Oscuro

  ![Intentando conectar oscuro en localhost con API simulada](capturas-mendoza/08-intentando-conectar-oscuro-localhost-api-simulada.png)

  Qué muestra: “Se está intentando conectar con el servicio…” y “Intento 2 de 3” en localhost con API simulada, tema oscuro.

- **Imagen de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png)

### Entorno aislado no disponible

- [x] Claro

  ![Entorno aislado no disponible claro en localhost](capturas-mendoza/11-entorno-aislado-claro-localhost-diseno.png)

  Qué muestra: “Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.” en el muestrario local, tema claro.

- [x] Oscuro

  ![Entorno aislado no disponible oscuro en localhost](capturas-mendoza/12-entorno-aislado-oscuro-localhost-diseno.png)

  Qué muestra: “Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.” en el muestrario local, tema oscuro.

- **Imágenes de diseño:** [Estados del catálogo](../../../design/pantallas/sp08/imagenes/estados-catalogo.png) · [Códigos de error](../../../design/pantallas/sp08/imagenes/codigos-de-error.png)

### Sin cuota

- [x] Claro

  ![Sin cuota claro en localhost](capturas-mendoza/13-sin-cuota-claro-localhost-diseno.png)

  Qué muestra: “Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.” en el muestrario local, tema claro.

- [x] Oscuro

  ![Sin cuota oscuro en localhost](capturas-mendoza/14-sin-cuota-oscuro-localhost-diseno.png)

  Qué muestra: “Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.” en el muestrario local, tema oscuro.

- **Imagen de diseño:** [Códigos de error](../../../design/pantallas/sp08/imagenes/codigos-de-error.png)

## Qué hice, con mis palabras

