# ADR-0002 — Despliegue de la web en Vercel, la API en Render y la base de datos en Supabase

- **Estado:** propuesta
- **Fecha:** 2026-10-03 · **Decide:** Sergio Alejandro Vera Martínez (redacta, SP2-A03) · **Consultado:** Juan José Valois Domínguez (investigación, SP1-A13), subequipo Plataforma · **Informado:** Luis Fernando Martínez González

## Contexto y problema

RNF-10 exige que la web, el servicio de análisis y la base de datos tengan direcciones públicas
funcionando antes del Sprint 3, en capas gratuitas o con costo aprobado por el equipo. RNF-13 exige
HTTPS en toda comunicación. El stack ya está decidido en ADR-0001 (Next.js + TypeScript + Tailwind
para la web, FastAPI para el servicio de análisis, Supabase para base de datos y autenticación), así
que falta elegir dónde se hospeda cada pieza, dentro de un proyecto escolar de 10 sprints sin
presupuesto propio.

## Opciones consideradas

1. **Web en Vercel.** Gratis sin tarjeta, pensado para Next.js, serverless (sin proceso persistente
   que "duerma"). Plan Hobby limita a un solo desarrollador y prohíbe uso comercial.
2. **API en Render.** 750 horas gratis al mes, sin tarjeta, acepta Dockerfile como soporte
   secundario. Se duerme tras 15 minutos sin tráfico (30–50 s la primera respuesta tras despertar).
3. **API en Railway (alternativa).** Soporte nativo de Docker, no se duerme, pero funciona por
   crédito ($5 inicial + $1/mes) que se agota según uso real; duración impredecible.
4. **API en Fly.io (alternativa).** El mejor soporte nativo de Docker de las tres, pero ya no tiene
   capa gratis permanente desde 2024 y pide tarjeta desde el registro.
5. **Base de datos y login en Supabase.** Ya definido en el stack; plan gratis alcanza para pruebas
   (500 MB de BD, 50,000 usuarios activos/mes), pero pausa el proyecto tras 7 días sin actividad.

## Decisión

Elegimos **Vercel para la web, Render para la API (capa gratuita) y Supabase para base de datos y
autenticación**, porque ninguna de las tres pide tarjeta, cumplen RNF-10 sin costo, y Render es la
única opción con soporte de Docker que no exige tarjeta desde el inicio (a diferencia de Fly.io) ni
depende de un crédito de duración impredecible (a diferencia de Railway).

## Consecuencias

- Bueno: despliegue completo sin costo y sin tarjeta; HTTPS incluido por defecto en Vercel y Render,
  así que RNF-13 se cumple sin configuración adicional de certificados.
- Malo: Render duerme el servicio tras 15 minutos sin tráfico — la primera petición después puede
  tardar 30–50 s, lo que choca con RNF-02 (análisis en menos de 60 s) si un análisis llega justo tras
  un reposo. Supabase pausa el proyecto tras 7 días sin actividad y hay que reactivarlo a mano desde
  el panel. El plan Hobby de Vercel limita el despliegue a un solo desarrollador y prohíbe uso
  comercial, así que debe desplegar una sola cuenta del equipo, no cada integrante por su cuenta.
- Neutro: Railway y Fly.io quedan como alternativas de respaldo si las pruebas de carga del Sprint 10
  (RNF-11) muestran que Render no alcanza; no se descartan de forma definitiva.

## Comprobación

Las tres direcciones públicas deben responder antes del cierre del Sprint 2 (SP2-A04: servicio de
análisis con punto de salud y web desplegada con HTTPS). Como prueba concreta: un endpoint de salud
en la API responde 200 incluso después de un periodo de reposo (se mide cuánto tarda esa primera
respuesta), y una petición por HTTP a cualquiera de las tres direcciones redirige a HTTPS.

## Evidencia

Comparativa de Valois (SP1-A13, docs/insumos/sprint-01/valois-despliegue.md) de Vercel, Render,
Railway, Fly.io y Supabase, con fuentes de precios oficiales de cada proveedor. Todavía no se ha
medido en la práctica el tiempo real de "despertar" de Render ni el comportamiento de Supabase tras
una pausa; esa medición queda pendiente para cuando el servicio esté desplegado (SP2-A04).
