# SP10-A30 · Pruebas de funcionalidad · Alma Jessica Toribio Segura

Casos de uso: CU-03 (Cargar código (RF-03, RF-04, RF-05, RN-01, RN-05, RNF-12)) · **13 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/toribio/` con el id de la trayectoria en el nombre (`T03.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T03.1 | P · Zip válido | 27-nov-2026 15:10 | Laptop Dell, Win 11, Chrome | Pasa | Se subió el archivo `cajero.zip` con los módulos Python del cajero bancario (`demo.py`, `cajero/cuenta.py`, `cajero/operaciones.py`, `cajero/excepciones.py`, `tests/...`). Sentinels aceptó el paquete y listó los archivos con su conteo de líneas correspondiente: [T03.1](capturas/toribio/T03.1.png) | Nadie (pasa) |
| T03.2 | A3 · Zip con texto que no es Python | 27-nov-2026 15:25 | Laptop Dell, Win 11, Chrome | Pasa | Se cargó el zip conteniendo el código junto con `README.md` y `DOCUMENTACION.md`. La plataforma aceptó el zip; los archivos Markdown se marcaron con el badge gris «no analizado» y los `.py` quedaron analizables: [T03.2](capturas/toribio/T03.2.png) | Nadie (pasa) |
| T03.3 | E1 · Zip Slip | 27-nov-2026 15:40 | Laptop Dell, Win 11, Chrome | Pasa | Al subir un zip con la entrada relativa `../fuera.py`, el validador del backend interceptó la anomalía y la web mostró en banner rojo: «El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).», rechazando la carga y sin guardar nada: [T03.3](capturas/toribio/T03.3.png) | Nadie (pasa) |
| T03.4 | E1 · Binario | 27-nov-2026 15:55 | Laptop Dell, Win 11, Chrome | Pasa | Se intentó cargar un zip con un binario `.png` / `.exe` junto a código Python. El sistema rechazó la carga arrojando HTTP 422 y mostró en la interfaz: «Se ha detectado contenido binario no permitido.»: [T03.4](capturas/toribio/T03.4.png) | Nadie (pasa) |
| T03.5 | E1 · Enlaces simbólicos | 27-nov-2026 16:10 | Laptop Dell, Win 11, Chrome | Pasa | Se subió un zip con enlaces simbólicos. La API detectó el atributo POSIX y la web mostró el mensaje exacto: «El ZIP contiene enlaces simbólicos.», bloqueando el guardado: [T03.5](capturas/toribio/T03.5.png) | Nadie (pasa) |
| T03.6 | E1 · Demasiados archivos | 27-nov-2026 16:25 | Laptop Dell, Win 11, Chrome | Pasa | Se subió un zip con 205 archivos pequeños. El sistema rechazó la carga correctamente y mostró el mensaje esperado: «Demasiados archivos en el ZIP (máximo 200).»: [T03.6](capturas/toribio/T03.6.png) | Nadie (pasa) |
| T03.7 | A2 · Pegar código | 27-nov-2026 16:45 | Laptop Dell, Win 11, Chrome | Pasa | En la pestaña «Pegar código» se introdujo `cajero/cuenta.py` con la definición de la clase `Cuenta`. Al dar clic en guardar, se almacenó en Supabase y se confirmó la creación del archivo con 71 líneas: [T03.7](capturas/toribio/T03.7.png) | Nadie (pasa) |
| T03.8 | A2/Paso 4 · Pegado vacío o enorme | 27-nov-2026 17:00 | Laptop Dell, Win 11, Chrome | Pasa | Al enviar el formulario vacío mostró el mensaje «El código está vacío.», y con texto mayor a 200 KB mostró «El archivo pesa más de 200 KB.» sin guardar cambios en el proyecto: [T03.8](capturas/toribio/T03.8.png) | Nadie (pasa) |
| T03.9 | A1 · Conectar GitHub | 28-nov-2026 10:15 | Laptop Dell, Win 11, Chrome | Pasa | En la pestaña «GitHub» se conectó la cuenta mediante la GitHub App. Listó únicamente los repositorios autorizados y descargó el zip de la rama principal; se confirmó la observación de que toma la sesión activa del navegador sin selector de cuenta: [T03.9](capturas/toribio/T03.9.png) | Nadie (pasa) |
| T03.10 | A1 · URL de un repositorio público | 28-nov-2026 10:35 | Laptop Dell, Win 11, Chrome | Pasa | Se ingresó la URL de un repositorio público con código Python. El sistema descargó el tarball de la rama principal y listó los archivos `.py` analizables con sus líneas calculadas: [T03.10](capturas/toribio/T03.10.png) | Nadie (pasa) |
| T03.11 | E2 · URL inválida | 28-nov-2026 10:50 | Laptop Dell, Win 11, Chrome | Pasa | Se ingresó la URL `https://ejemplo.test/repo`. El validador la rechazó con el mensaje textual: «La URL debe tener la forma https://github.com/<dueño>/<repo>.»: [T03.11](capturas/toribio/T03.11.png) | Nadie (pasa) |
| T03.12 | E3 · Repositorio inexistente o privado | 28-nov-2026 11:05 | Laptop Dell, Win 11, Chrome | Pasa | Al enviar `https://github.com/usuario-inventado/no-existe`, la API recibió 404 de GitHub y la interfaz desplegó el mensaje esperado: «El repositorio no existe o no es público.»: [T03.12](capturas/toribio/T03.12.png) | Nadie (pasa) |
| T03.13 | E6 · Sin sesión | 28-nov-2026 11:20 | Laptop Dell, Win 11, Chrome | Pasa | En ventana de incógnito sin sesión, al navegar directamente a la URL de carga de proyecto, el middleware redirigió de inmediato a `/entrar` mostrando «Inicia sesión para continuar.»: [T03.13](capturas/toribio/T03.13.png) | Nadie (pasa) |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

Ninguna falló.

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
| — | — | — | Ninguna falló (13 de 13 pasaron en la primera prueba) |

## Qué hice, con mis palabras

Ejecuté las 13 trayectorias de prueba del caso de uso CU-03 sobre la versión candidata desplegada en Vercel, evaluando la carga de código mediante archivos zip, vinculación con GitHub y pegado manual en el editor. Tomé captura de pantalla con la barra de direcciones visible de cada una de las pruebas para verificar que el sistema procesara correctamente los archivos de Python válidos, ignorara la documentación complementaria y bloqueara de forma segura los paquetes maliciosos como Zip Slip, binarios, symlinks o exceso de archivos. Comprobé que las 13 trayectorias pasaron satisfactoriamente (13 de 13 Pasa, 100%), cumpliendo con los criterios de aceptación y las reglas de negocio establecidas.
