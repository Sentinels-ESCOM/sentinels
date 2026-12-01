# SP10-A34 · Pruebas de funcionalidad · Francisco Javier Santiago Illoldi

Casos de uso: CU-09 (Administrar cuotas, reglas y proveedor (RF-28, RN-04, RN-09, RNF-05)) · **9 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/santiago-illoldi/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T09.1 | P · Ver y guardar | 30-nov 13:00 | laptop Windows 11, Edge | Pasa | La pantalla solo tiene tres bloques: «Cuota de consultas de IA» (consultas por día = 20), «Reglas activas» (23 casillas, sin umbrales) y «Modelo de IA» (Google Gemini). No aparecen «Tamaño máximo», «Análisis por día», «Tope de tokens» ni los umbrales de las reglas (capturas [T09.1-1](capturas/santiago-illoldi/T09.1-1.jpeg), [T09.1-2](capturas/santiago-illoldi/T09.1-2.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.2 | A · Cancelar | 30-nov 13:03 | laptop Windows 11, Chrome | Pasa | Con 21 en «Consultas por día» y «Guardar cambios» sale «¿Guardar la configuración?» (20 → 21) con «Cancelar» y «Sí, guardar». Al cancelar, el campo vuelve a 20 y «Última modificación» sigue en las 2026-11-30T18:59:59: el valor es el de antes. El «Cancelar» solo existe en ese diálogo; el formulario no tiene uno propio (capturas [T09.2-1](capturas/santiago-illoldi/T09.2-1.jpeg), [T09.2-2](capturas/santiago-illoldi/T09.2-2.jpeg), [T09.2-3](capturas/santiago-illoldi/T09.2-3.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.3 | B · Cuota en 0 | 30-nov 13:10 | laptop Windows 11, Edge | Pasa | Aparece la advertencia «¿Guardar la configuración?», que indica que aplica a todas las cuentas y el cambio de 20 a 0 (capturas [T09.3-1](capturas/santiago-illoldi/T09.3-1.jpeg), [T09.3-2](capturas/santiago-illoldi/T09.3-2.jpeg)) | Luis Fernando lo asigna |
| T09.4 | C · Cambio de proveedor | 30-nov 13:14 | laptop Windows 11, Edge y Chrome | Pasa | Pide confirmar y dice que cada persona tendrá que aceptar otra vez, pero sin decir cuántas aceptaciones dejan de valer; al usuario le sale la aceptación de IA con la información del otro proveedor (capturas [T09.4-1](capturas/santiago-illoldi/T09.4-1.jpeg), [T09.4-2](capturas/santiago-illoldi/T09.4-2.jpeg)) | Francisco (ficha de CU-09, A23) |
| T09.5 | E1 · Valor inválido | 30-nov 13:16 (el `2.5` a las 13:16) | laptop Windows 11, Edge | Pasa | Con `-1000` y con `2.5` no guarda y marca el campo en rojo, pero el mensaje es «La cuota debe ser un número entero de 0 a 1000.», no «…mayor o igual a 0.»: mismo sentido, otro texto (capturas [T09.5-1](capturas/santiago-illoldi/T09.5-1.jpeg), [T09.5-2](capturas/santiago-illoldi/T09.5-2.jpeg)) | Francisco (ficha de CU-09, A23) |
| T09.6 | E2 · Proveedor sin llave | 30-nov 10:34 | laptop Windows 11, Edge | No se pudo | Los dos proveedores tienen llave en el servidor, así que no hay uno sin llave que elegir; el cambio entre los dos sí se acepta. Se repite el sábado 28-nov (mismas capturas que T09.4) | — |
| T09.7 | E3 · Usuario agota su cuota de consultas | 30-nov 13:22 | laptop Windows 11, Edge y Chrome | Pasa | Con el límite global en 1 (el encabezado pasa de «1 de 1» a «0 de 1»), al gastar la única consulta dice «Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.»: mismo significado que lo esperado, con otro texto, y el «20» no coincide con el límite configurado; el texto «Usa 1 de las 20 consultas de IA del día» también dice 20 (capturas [T09.7-1](capturas/santiago-illoldi/T09.7-1.jpg), [T09.7-2](capturas/santiago-illoldi/T09.7-2.jpg), [T09.7-3](capturas/santiago-illoldi/T09.7-3.jpg), [T09.7-4](capturas/santiago-illoldi/T09.7-4.jpg), [T09.7-5](capturas/santiago-illoldi/T09.7-5.jpg)) | Francisco (ficha de CU-09, A23) |
| T09.8 | Criterio de RF-28 · Apagar una regla | 30-nov 13:34 | laptop Windows 11, Edge y Chrome | Pasa | Al apagar `ruff F401` el diálogo dice «Se apagan: ruff F401». El análisis de las 11:49 marca «22 reglas evaluadas», la lista «Reglas evaluadas (22)» no incluye `ruff F401`, no hay hallazgos de esa regla (55 hallazgos, ninguno de F401) y la búsqueda de «F401» en la página da 0 resultados. La regla se volvió a encender: «Se encienden: ruff F401» y «Todas las reglas están encendidas» (capturas [T09.8-1](capturas/santiago-illoldi/T09.8-1.jpeg), [T09.8-2](capturas/santiago-illoldi/T09.8-2.jpeg), [T09.8-3](capturas/santiago-illoldi/T09.8-3.jpeg) [T09.8-4](capturas/santiago-illoldi/T09.8-4.jpeg)) | — |
| T09.9 | Criterio de RF-28 · Cuenta normal | 30-nov 13:42 | laptop Windows 11, Edge y Chrome | Pasa | La cuenta B abre `/admin` y el resultado coincide con lo esperado: «sin permiso» y sin datos de administración (captura [T09.9](capturas/santiago-illoldi/T09.9.jpeg)) | — |



**Cambios globales que hice y cómo los devolví**

| Qué cambié | Valor original | Cuándo lo cambié | Cuándo lo devolví | Captura |
|---|---|---|---|---|
| Consultas por día en 0 (T09.3) | 20 | 11:04 (la pantalla marca «Última modificación» 17:04 UTC = 11:04) | pasó a 1 antes de las 11:56 | [T09.7-3-1](capturas/santiago-illoldi/T09.7-3-1.jpeg) · [T09.5-2](capturas/santiago-illoldi/T09.5-2.jpeg) |
| Consultas por día en 1 (T09.7) | 0 | entre las 11:36 y las 11:56 (sin captura del cambio) | 12:02 (la pantalla marca «Última modificación» 18:02 UTC = 12:02; captura a las 12:09) | [T09.7-1](capturas/santiago-illoldi/T09.7-1.jpeg) · [T09.7-3-2](capturas/santiago-illoldi/T09.7-3-2.jpeg) · [T09.2-3](capturas/santiago-illoldi/T09.2-3.jpeg) (15:04, sigue en 20) |
| Regla `ruff F401` apagada (T09.8) | encendida | 11:47 | 11:52 | [T09.8-1](capturas/santiago-illoldi/T09.8-1.jpeg) · [T09.8-6](capturas/santiago-illoldi/T09.8-6.jpeg) · [T09.8-7](capturas/santiago-illoldi/T09.8-7.jpeg) · [T09.2-1](capturas/santiago-illoldi/T09.2-1.jpeg) (15:04, F401 encendida) |
| Proveedor (T09.4, T09.6) | Google Gemini | 10:34 | 10:36 | [T09.4-1](capturas/santiago-illoldi/T09.4-1.jpeg) · [T09.4-3](capturas/santiago-illoldi/T09.4-3.jpeg) |


## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T09.6 | E2 · Proveedor sin llave | 30-nov 10:34 | laptop Windows 11, Edge | No se pudo | Los dos proveedores tienen llave en el servidor, así que no hay uno sin llave que elegir; el cambio entre los dos sí se acepta. Se repite el sábado 28-nov (mismas capturas que T09.4) | — |

Pasaron 8 de 9 falla T09.6 


## Qué hice, con mis palabras

Realicé mis pruebas de funcionabilidad del CU-09, en las cuales se hizo uso del servidor desplegado con sus respectivas mejoras para verificar que las rutas principales y alternativas sean las correctas y no difieran con el texto ya planteado en mi documento `santiago-illoldi-plan-funcionalidad-s9.md`, después de realizar mis pruebas, realizaba su respectiva captura de pantalla y el día 30 de noviembre realicé las re-pruebas del sistema para verificar que ahora coincidieran las pruebas que fallaron el domingo 28 de noviembre.
