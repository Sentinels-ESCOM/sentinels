# SP2-A05 — Base de pruebas en Supabase con autenticación y RLS

**Responsable:** Jorge Samuel Mendoza Domínguez (Plataforma)
**Sprint:** 2 (29 de septiembre – 6 de octubre de 2026)
**Requerimientos relacionados:** RF-01, RF-02, RN-05, RNF-06

## 1. Objetivo

Dejar en el proyecto de pruebas de Supabase el registro con correo y contraseña y una tabla `proyectos` con seguridad a nivel de fila (RLS) por dueño, de forma que una cuenta no vea los proyectos de otra.

## 2. Qué se hizo

- Se usó la autenticación con correo y contraseña de Supabase (proveedor Email).
- Se creó la migración `supabase/migrations/20261003201138_sp2_a05_proyectos_rls.sql`, aplicada al proyecto de pruebas con `supabase db push`.
- La migración crea la tabla `public.proyectos`:

| Columna | Tipo | Notas |
|---|---|---|
| `id` | `uuid` | llave primaria, `gen_random_uuid()` |
| `owner_id` | `uuid` | no nula, por defecto `auth.uid()`, referencia a `auth.users (id)` con borrado en cascada |
| `nombre` | `text` | no nulo, no vacío |
| `descripcion` | `text` | opcional |
| `created_at` | `timestamptz` | no nulo, por defecto `now()` |

- Se habilitó RLS sobre la tabla y se creó un índice sobre `owner_id`.
- Cuatro políticas para el rol `authenticated`, todas basadas en `(select auth.uid()) = owner_id`: lectura, inserción (`with check`), actualización (`using` y `with check`) y borrado.
- Permisos explícitos: se revoca todo a `anon`; `authenticated` y `service_role` reciben select, insert, update y delete. Supabase ya no concede estos permisos de forma automática a las tablas nuevas de `public`, por lo que deben declararse en la migración.

## 3. Cómo reproducirlo

Desde la raíz del repositorio, con acceso al proyecto de pruebas (cada comando por separado):

```
npx supabase login
npx supabase link --project-ref <ref del proyecto>
npx supabase db push --dry-run
npx supabase db push
```

El `--dry-run` debe listar únicamente la migración `20261003201138_sp2_a05_proyectos_rls.sql`.

## 4. Prueba con dos cuentas

Se crearon dos usuarios de prueba con correos ficticios y se probó con el cliente de Supabase usando solo la clave pública (nunca la `service_role`). Las cuentas aparecen como "Cuenta A" y "Cuenta B"; no se muestran correos, claves ni contraseñas.

| # | Prueba | Resultado |
|---|---|---|
| 1 | Cuenta A inserta un proyecto sin enviar `owner_id` | ✔ |
| 2 | Cuenta A ve su proyecto | ✔ |
| 3 | Cuenta B no ve el proyecto de Cuenta A | ✔ |
| 4 | Cuenta B no puede actualizar el proyecto de Cuenta A (0 filas afectadas) | ✔ |
| 5 | Cuenta B no puede borrar el proyecto de Cuenta A (0 filas afectadas) | ✔ |
| 6 | Cuenta B no puede insertar un proyecto con el `owner_id` de Cuenta A (error 42501) | ✔ |
| 7 | Un cliente sin sesión no puede leer proyectos | ✔ |
| 8 | Cuenta A elimina su proyecto de prueba | ✔ |

**Resultado: 8/8 pruebas correctas.**

![Prueba con dos cuentas: 8/8](mendoza-auth-prueba-dos-cuentas.png)

## 5. Seguridad

- No hay claves, contraseñas ni correos reales en el repositorio ni en la captura.
- La prueba usó únicamente la clave pública del proyecto; la clave `service_role` no se usó.
- Los usuarios y los datos de prueba pertenecen al proyecto de pruebas, no a uno de producción.

## 6. Limitaciones y pendientes

- El script de prueba se ejecutó de forma local y no forma parte del repositorio.
- Los dos usuarios se crearon desde el panel de Supabase, ya confirmados. El registro desde la interfaz web corresponde al Sprint 3 (cuentas).
- Aún no existe el rol de administrador que menciona RN-05; hoy solo el dueño accede a sus proyectos.