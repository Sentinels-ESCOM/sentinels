# ADR-0009 — Correo propio para la autenticación
 
- **Estado:** aceptada
- **Fecha:** 2026-10-16 · **Decide:** Juan José Valois Domínguez · **Consultado:** Luis Fernando Martínez González · **Informado:** equipo Sentinels
## Contexto y problema
El correo de fábrica de Supabase envía solo 2 correos por hora y solo a direcciones del equipo de Supabase. En el Sprint 3 la segunda cuenta de prueba no se pudo registrar y el enlace de recuperación de contraseña llevaba a `localhost:3000`, porque la dirección de la web de Vercel no estaba en la lista de direcciones permitidas (RF-01, RF-30). La confirmación por correo debe seguir activa para que no se registre cualquiera con un correo ajeno.
 
## Opciones consideradas
1. Dejar el correo de fábrica de Supabase.
2. Apagar «Confirm email».
3. Conectar el Gmail del equipo como servidor SMTP propio de Supabase.
## Decisión
Elegimos **el Gmail del equipo como SMTP propio** (`smtp.gmail.com`, puerto 465, contraseña de aplicación), con Site URL en `https://sentinels-web-phi.vercel.app`, Redirect URLs para Vercel y `localhost:3000`, y la confirmación por correo encendida, porque es la única opción que permite registrar y recuperar la contraseña de cuentas ajenas al equipo sin quitar la verificación del correo.
 
## Consecuencias
- Bueno: cualquier persona puede registrarse y recuperar su contraseña; costo $0; el enlace abre la web desplegada.
- Malo: aplican los límites de envío de una cuenta personal de Gmail, y Supabase advierte que la entrega puede verse afectada porque Gmail no es un proveedor transaccional.
- Neutro: la contraseña de aplicación vive solo en Supabase; si se expone, se revoca en Google, se crea otra y se carga de nuevo.
## Comprobación
Registrar una cuenta con un correo ajeno al equipo y recuperar su contraseña desde Vercel: el correo llega y el enlace abre la web de Vercel, no `localhost`. Capturas en docs/insumos/sprint-04/confirmarcorreonuevo.jpg-resetcontraseñalink-jpg-resetearcontraseña.jpg
 
## Evidencia
Configuración verificada el 2026-10-13 en Supabase PRUEBAS: SMTP personalizado activado, Site URL y Redirect URLs guardadas, 3 cuentas `example.com` borradas (de 8 a 5). Capturas sin contraseñas ni direcciones reales en `docs/insumos/sprint-04/valois-correo.md`.