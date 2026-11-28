# SP10-A34 · Pruebas de funcionalidad · Francisco Javier Santiago Illoldi

Casos de uso: CU-09 (Administrar cuotas, reglas y proveedor (RF-28, RN-04, RN-09, RNF-05)) · **9 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/santiago-illoldi/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T09.1 | P · Ver y guardar | 27-nov 10:06 | laptop Windows 11, Edge | Falla | La pantalla solo tiene tres bloques: «Cuota de consultas de IA» (consultas por día = 20), «Reglas activas» (23 casillas, sin umbrales) y «Modelo de IA» (Google Gemini). No aparecen «Tamaño máximo», «Análisis por día», «Tope de tokens» ni los umbrales de las reglas (capturas [T09.1-1](capturas/santiago-illoldi/T09.1-1.jpeg), [T09.1-2](capturas/santiago-illoldi/T09.1-2.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.2 | A · Cancelar | 27-nov 15:04 | laptop Windows 11, Chrome | Cambió la ficha | Con 21 en «Consultas por día» y «Guardar cambios» sale «¿Guardar la configuración?» (20 → 21) con «Cancelar» y «Sí, guardar». Al cancelar, el campo vuelve a 20 y «Última modificación» sigue en las 12:02: el valor es el de antes. El «Cancelar» solo existe en ese diálogo; el formulario no tiene uno propio (capturas [T09.2-1](capturas/santiago-illoldi/T09.2-1.jpeg), [T09.2-2](capturas/santiago-illoldi/T09.2-2.jpeg), [T09.2-3](capturas/santiago-illoldi/T09.2-3.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.3 | B · Cuota en 0 | 27-nov 11:03 | laptop Windows 11, Edge | Falla | No aparece la advertencia «Con 0, nadie podrá usar la IA…»; solo sale «¿Guardar la configuración?», que indica que aplica a todas las cuentas y el cambio de 20 a 0 (capturas [T09.3-1](capturas/santiago-illoldi/T09.3-1.jpeg), [T09.3-2](capturas/santiago-illoldi/T09.3-2.jpeg)) | Luis Fernando lo asigna |
| T09.4 | C · Cambio de proveedor | 27-nov 10:34 | laptop Windows 11, Edge y Chrome | Cambió la ficha | Pide confirmar y dice que cada persona tendrá que aceptar otra vez, pero sin decir cuántas aceptaciones dejan de valer; al usuario le sale la aceptación de IA con la información del otro proveedor (capturas [T09.4-1](capturas/santiago-illoldi/T09.4-1.jpeg), [T09.4-2](capturas/santiago-illoldi/T09.4-2.jpeg)) | Francisco (ficha de CU-09, A23) |
| T09.5 | E1 · Valor inválido | 27-nov 10:32 (el `2.5` a las 11:36) | laptop Windows 11, Edge | Cambió la ficha | Con `-1000` y con `2.5` no guarda y marca el campo en rojo, pero el mensaje es «La cuota debe ser un número entero de 0 a 1000.», no «…mayor o igual a 0.»: mismo sentido, otro texto (capturas [T09.5-1](capturas/santiago-illoldi/T09.5-1.jpeg), [T09.5-2](capturas/santiago-illoldi/T09.5-2.jpeg)) | Francisco (ficha de CU-09, A23) |
| T09.6 | E2 · Proveedor sin llave | 27-nov 10:34 | laptop Windows 11, Edge | No se pudo | Los dos proveedores tienen llave en el servidor, así que no hay uno sin llave que elegir; el cambio entre los dos sí se acepta. Se repite el sábado 28-nov (mismas capturas que T09.4) | — |
| T09.7 | E3 · Usuario agota su cuota de consultas | 27-nov 11:56 | laptop Windows 11, Edge y Chrome | Cambió la ficha | Con el límite global en 1 (el encabezado pasa de «1 de 1» a «0 de 1»), al gastar la única consulta dice «Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.»: mismo significado que lo esperado, con otro texto, y el «20» no coincide con el límite configurado; el texto «Usa 1 de las 20 consultas de IA del día» también dice 20 (capturas [T09.7-1](capturas/santiago-illoldi/T09.7-1.jpeg), [T09.7-2](capturas/santiago-illoldi/T09.7-2.jpeg), [T09.7-3](capturas/santiago-illoldi/T09.7-3.jpeg), [T09.7-4](capturas/santiago-illoldi/T09.7-4.jpeg), [T09.7-5](capturas/santiago-illoldi/T09.7-5.jpeg)) | Francisco (ficha de CU-09, A23) |
| T09.8 | Criterio de RF-28 · Apagar una regla | 27-nov 11:47 | laptop Windows 11, Edge y Chrome | Pasa | Al apagar `ruff F401` el diálogo dice «Se apagan: ruff F401». El análisis de las 11:49 marca «22 reglas evaluadas», la lista «Reglas evaluadas (22)» no incluye `ruff F401`, no hay hallazgos de esa regla (55 hallazgos, ninguno de F401) y la búsqueda de «F401» en la página da 0 resultados. La regla se volvió a encender: «Se encienden: ruff F401» y «Todas las reglas están encendidas» (capturas [T09.8-1](capturas/santiago-illoldi/T09.8-1.jpeg) a [T09.8-7](capturas/santiago-illoldi/T09.8-7.jpeg)) | — |
| T09.9 | Criterio de RF-28 · Cuenta normal | 27-nov 11:38 | laptop Windows 11, Edge y Chrome | Pasa | La cuenta B abre `/admin` y el resultado coincide con lo esperado: «sin permiso» y sin datos de administración (captura [T09.9](capturas/santiago-illoldi/T09.9.jpeg)) | — |

**Nota sobre las cuotas.** Luis Fernando revisó la base el jueves 26-nov: el límite de consultas de IA es uno solo para todas las cuentas y el límite de análisis por día no existe (la pantalla dice «Aplica a todas las cuentas»). Por eso no se crearon cuentas de prueba para T05.5, T12.6 y T13.5: en T09.3 puse el límite en 0, para T09.7 lo puse en 1 y después lo regresé a 20 (horas en la tabla de abajo). Es **Cambió la ficha** en la parte de cuentas de prueba: el plan habla de una cuota por cuenta y de una cuota de análisis por día, y el sistema aplica una sola cuota de consultas a todas las cuentas.

**Cambios globales que hice y cómo los devolví**

| Qué cambié | Valor original | Cuándo lo cambié | Cuándo lo devolví | Captura |
|---|---|---|---|---|
| Consultas por día en 0 (T09.3) | 20 | 11:04 (la pantalla marca «Última modificación» 17:04 UTC = 11:04) | pasó a 1 antes de las 11:56 | [T09.7-3-1](capturas/santiago-illoldi/T09.7-3-1.jpeg) · [T09.5-2](capturas/santiago-illoldi/T09.5-2.jpeg) |
| Consultas por día en 1 (T09.7) | 0 | entre las 11:36 y las 11:56 (sin captura del cambio) | 12:02 (la pantalla marca «Última modificación» 18:02 UTC = 12:02; captura a las 12:09) | [T09.7-1](capturas/santiago-illoldi/T09.7-1.jpeg) · [T09.7-3-2](capturas/santiago-illoldi/T09.7-3-2.jpeg) · [T09.2-3](capturas/santiago-illoldi/T09.2-3.jpeg) (15:04, sigue en 20) |
| Regla `ruff F401` apagada (T09.8) | encendida | 11:47 | 11:52 | [T09.8-1](capturas/santiago-illoldi/T09.8-1.jpeg) · [T09.8-6](capturas/santiago-illoldi/T09.8-6.jpeg) · [T09.8-7](capturas/santiago-illoldi/T09.8-7.jpeg) · [T09.2-1](capturas/santiago-illoldi/T09.2-1.jpeg) (15:04, F401 encendida) |
| Proveedor (T09.4, T09.6) | Google Gemini | 10:34 | 10:36 | [T09.4-1](capturas/santiago-illoldi/T09.4-1.jpeg) · [T09.4-3](capturas/santiago-illoldi/T09.4-3.jpeg) |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
| T09.1 |  |  |  |
| T09.2 |  |  |  |
| T09.3 |  |  |  |
| T09.4 |  |  |  |
| T09.7 |  |  |  |

T09.6 (No se pudo) se repite una vez el sábado 28-nov; si sigue igual, se queda como «No se pudo». Resultado del segundo intento: ______.

## Qué hice, con mis palabras

(3 a 5 líneas tuyas)
