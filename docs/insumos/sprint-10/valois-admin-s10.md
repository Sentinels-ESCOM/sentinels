# SP10-A18 · Administración con capturas, «no medido» en claro y la prueba 3 del «Gimnasio»

Juan José Valois Domínguez · Plataforma · rama `docs/plataforma/valois-pruebas-s10` (sale de
`develop` en `206c98c`) · 28-nov-2026

Arrastres del Sprint 9:

- **SP9-A04.4:** las capturas de `/admin` no se pudieron tomar porque la migración no estaba
  aplicada (`docs/insumos/sprint-09/valois-admin-s9.md`, «Capturas»). Ya está aplicada y desplegada.
- **SP9-A24.1:** faltaba la captura de «No medido» en modo claro.
- **SP9-A13.5:** la prueba 3 del «Gimnasio» quedó sin alternativa porque el proveedor de IA no
  respondió.

Todo se toma en la web desplegada (`https://sentinels-web-phi.vercel.app`), con la barra de
direcciones visible y sin editar. Las capturas van en `docs/insumos/sprint-10/capturas-valois-a18/`.

## Qué se entregó

| Sub | Qué | Estado |
|---|---|---|
| A18.1 | `/admin` con la cuenta administradora, el 403 con otra cuenta, y el antes y después de apagar una regla | ______ |
| A18.2 | «No medido» en modo claro, en Vercel | ______ |
| A18.3 | Prueba 3 del «Gimnasio» repetida, con resultado y conclusión en su `PRUEBA.md` | ______ |

## A18.1 · `/admin` con dos cuentas y una regla apagada

Pasos:

1. **Cuenta administradora** (la que te dio Luis Fernando): entra, abre `/admin` y captura la
   página con la cuota, las reglas y el proveedor.
2. **Otra cuenta** (otro navegador o ventana privada): abre `/admin` a mano y captura «Sin permiso».
3. **Antes:** con la cuenta administradora, analiza **HOTEL-COPIA** (`pruebas/datos-valois/hotel-copia.zip`)
   y captura el tablero con el hallazgo `ruff F401` en `hotel/cancelaciones.py`, línea 3.
4. En `/admin`, apaga **`ruff F401`**, confirma y captura el diálogo de confirmación.
5. **Después:** analiza HOTEL-COPIA otra vez y captura el tablero: el hallazgo ya no sale y la regla
   no aparece entre las «reglas evaluadas».
6. **Vuelve a encender `ruff F401`** y captura `/admin` como quedó. Otros compañeros están
   probando: no se deja ninguna regla apagada.

| Captura | Archivo | Qué se ve |
|---|---|---|
| `/admin` con la administradora | `capturas-valois-a18/admin.png` | ______ |
| `/admin` con otra cuenta (403) | `capturas-valois-a18/admin-sin-permiso.png` | ______ |
| Tablero antes, con `ruff F401` | `capturas-valois-a18/regla-antes.png` | ______ |
| Confirmación al apagar | `capturas-valois-a18/regla-confirmacion.png` | ______ |
| Tablero después, sin `ruff F401` | `capturas-valois-a18/regla-despues.png` | ______ |
| `/admin` con la regla encendida otra vez | `capturas-valois-a18/regla-restaurada.png` | ______ |

## A18.2 · «No medido» en modo claro

En un hallazgo de cualquier proyecto, «Proponer alternativas». Cuando una alternativa no tiene
tiempos medidos, la tabla dice «No medido» y su razón, sin números. Se captura en **modo claro**.

| Captura | Archivo | Qué se ve |
|---|---|---|
| «No medido», claro, Vercel | `capturas-valois-a18/no-medido-claro.png` | ______ |

## A18.3 · Prueba 3 del «Gimnasio», otra vez

El resultado y la conclusión van en
`docs/insumos/sprint-09/proyectos/valois-gimnasio/PRUEBA.md`, sección «3. Defecto sembrado:
repetida en el Sprint 10». Resumen aquí: ______

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
