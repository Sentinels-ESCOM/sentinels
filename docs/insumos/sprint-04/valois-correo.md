# SP4-A14 · Correo de las cuentas en lo desplegado (RF-01, RF-30)

Autor: Juan José Valois Domínguez · Fecha: 16-oct-2026

## Subactividades

| Sub | Estado | Evidencia |
|---|---|---|
| A14.1 Supabase envía el correo por el Gmail del equipo (SMTP propio) | ✓ | `smtp.jpg`, `smtp2.jpg` |
| A14.2 Site URL y Redirect URLs | ✓ | `urls.jpg` |
| A14.3 Cuentas de prueba ajenas borradas | ✓ | Había 8, quedan 5 (`cuentasviejaseliminadas.jpg`, `cuentasquequedaron.jpg`) |
| A14.4 ADR-0009 completo | ✓ | `docs/decisiones/ADR-0009-correo-de-autenticacion.md` |

## Configuración

- SMTP personalizado activado en Supabase (Authentication → Emails → SMTP Settings).
- Host `smtp.gmail.com`, puerto `465`, usuario y remitente = Gmail del equipo, nombre del remitente «Sentinels».
- La contraseña de aplicación se tecleó directo en Supabase (aparece enmascarada en la captura) y no está en ningún archivo.
- Site URL: `https://sentinels-web-phi.vercel.app`
- Redirect URLs: `https://sentinels-web-phi.vercel.app/**`, `http://localhost:3000/**` y `http://localhost:3000/auth/callback`.
- «Confirm email» sigue encendido.
- Aviso de Supabase al guardar: Gmail está pensado para correo personal y la entrega puede verse afectada. Se acepta para el curso (costo $0).

![alt text](smtp.jpg)
![alt text](smtp2.jpg)
![alt text](urls.jpg)

## Limpieza de cuentas (A14.3)

- Antes: 8 cuentas.
- Borradas: 3, todas con dominio `example.com` (`cuenta-a`, `cuenta-b` y `valois-pruebas`), creadas por pruebas automáticas.
![alt text](cuentasviejaseliminadass.jpg)
- Después: 5 cuentas.
![alt text](cuentasquequedaronn.jpg)

## Comprobación (A14.4)


1. Se registró una cuenta con un correo ajeno al equipo desde https://sentinels-web-phi.vercel.app: llegó el correo de confirmación.
![alt text](confirmarcorreonuevo.jpg)
2. Se pidió recuperar contraseña: [llegó] el correo y el enlace abrió `https://sentinels-web-phi.vercel.app`, no `localhost`. El link marca que está vencido dado que se usa el link que llegó el martes al mismo correo.
![alt text](resetearcontrasena.jpg)
![alt text](resetcontrasenalink.jpg)
## Capturas

| Archivo | Qué muestra |
|---|---|
| `smtp.jpg` | SMTP personalizado activado, remitente «Sentinels» |
| `smtp2.jpg` | Host, puerto y usuario; contraseña enmascarada |
| `urls.jpg` | Site URL y Redirect URLs |
| `cuentasviejaseliminadas.jpg` | Lista de usuarios antes de borrar (8) |
| `cuentasquequedaron.jpg` | Lista de usuarios después (5) |

## Qué no incluye

Cambios al código de las pantallas de cuentas (A16, Jorge).
