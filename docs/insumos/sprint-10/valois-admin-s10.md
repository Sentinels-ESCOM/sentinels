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
| A18.1 | `/admin` con la cuenta administradora, el 403 con otra cuenta, y el antes y después de apagar una regla | Hecho, salvo la captura del 403 con otra cuenta (pendiente) |
| A18.2 | «No medido» en modo claro, en Vercel | Pendiente: falta la captura |
| A18.3 | Prueba 3 del «Gimnasio» repetida, con resultado y conclusión en su `PRUEBA.md` | En curso: la IA no responde (ver A18.3) |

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
| `/admin` con la administradora | [`capturas-valois-a18/admin.jpg`](capturas-valois-a18/admin.jpg) | `/admin` en Vercel con «Reglas activas» (las 23, todas encendidas: «Todas las reglas están encendidas.»), «Modelo de IA» con Google Gemini elegido y «Guardar cambios» («No hay cambios por guardar.») |
| `/admin` con otra cuenta (403) | `capturas-valois-a18/admin-sin-permiso.jpg` | **Pendiente** |
| Tablero antes, con `ruff F401` | [`capturas-valois-a18/regla-antes.jpg`](capturas-valois-a18/regla-antes.jpg) | Tablero de HOTEL-COPIA, análisis del 28-nov-2026 a las 18:58, **23 reglas evaluadas**, 56 hallazgos. Con el filtro «Regla: ruff F401» queda 1: `hotel/cancelaciones.py:3`, Baja, «\`os\` imported but unused», RF-09, ruff 0.15.1, detectado por regla |
| Confirmación al apagar | [`capturas-valois-a18/regla-confirmacion.jpg`](capturas-valois-a18/regla-confirmacion.jpg) | `ruff F401` desmarcada y tachada («1 apagada») y el diálogo «¿Guardar la configuración? Aplica a todas las cuentas desde el siguiente análisis o consulta. Se apagan: ruff F401.» con «Cancelar» y «Sí, guardar» |
| Tablero después, sin `ruff F401` | [`capturas-valois-a18/regla-despues.jpg`](capturas-valois-a18/regla-despues.jpg) | Mismo proyecto analizado otra vez: **55 hallazgos** (uno menos) y «Reglas evaluadas (22)» **sin** `ruff F401`. «Por regla»: ruff D103 23, codigo-muerto 22, ruff E501 9, funcion-larga 1; ningún F401 |
| `/admin` con la regla encendida otra vez | [`capturas-valois-a18/regla-restaurada.jpg`](capturas-valois-a18/regla-restaurada.jpg) | `ruff F401` marcada otra vez, «Todas las reglas están encendidas.» y el diálogo «Se encienden: ruff F401.» antes de guardar |

**Resultado:** apagar `ruff F401` funciona como pide RF-28: el hallazgo de `hotel/cancelaciones.py:3`
desaparece en el siguiente análisis (56 → 55) y la regla deja de salir en «reglas evaluadas» (23 →
22). La regla se volvió a encender al terminar.

**Observación (cuota de IA en 0):** al abrir `/admin` en otro momento, la cuota de «Consultas por
día» estaba en **0** («Consultas de IA hoy: 0 de 0»), con «Última modificación:
2026-11-29T00:58:57Z» (28-nov, 18:58 en la Ciudad de México). Con la cuota global en 0, ninguna
cuenta puede consultar la IA. Esa captura no se sube porque muestra el correo de la cuenta en la
barra.

## A18.2 · «No medido» en modo claro

En un hallazgo de cualquier proyecto, «Proponer alternativas». Cuando una alternativa no tiene
tiempos medidos, la tabla dice «No medido» y su razón, sin números. Se captura en **modo claro**.

| Captura | Archivo | Qué se ve |
|---|---|---|
| «No medido», claro, Vercel | `capturas-valois-a18/no-medido-claro.jpg` | **Pendiente** |

## A18.3 · Prueba 3 del «Gimnasio», otra vez

El resultado y la conclusión van en
`docs/insumos/sprint-09/proyectos/valois-gimnasio/PRUEBA.md`, sección «3. Defecto sembrado:
repetida en el Sprint 10». Resumen aquí: en curso. El 28-nov por la tarde «Proponer alternativas»
no respondió; la cuota global de IA estaba en 0 (ver la observación de A18.1). ______

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
