# SP3-A05 · Pruebas de aceptación del Sprint 3

- **Actividad:** SP3-A05 · Pruebas de aceptación del Sprint 3 
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 9 de octubre de 2026 · entrega: sábado 10-oct 20:00
- **Fuente de los criterios:** `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1 (requerimientos funcionales, p. 4: RF-01 a RF-06, RF-29 y RF-30), tabla de RF-32 (p. 9) y sección 4.2 (reglas de negocio, p. 14: RN-09). Cada escenario refina la prueba v0 correspondiente (PA-01 a PA-06, sección 7.3, p. 31) cuando existe.
- **Archivo:** `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md`
- **Lo usa:** SP3-A30 (ejecución el lunes 12-oct en la web desplegada) y la demostración del martes 13-oct


## 1 · Escenarios por requerimiento funcional

### AC-S3-01 · Registro e inicio de sesión

| Campo | Contenido |
|---|---|
| Id | AC-S3-01 |
| RF/RN | RF-01 (RN-05, RNF-06) · refina PA-01 |
| Criterio citado | «Registro, inicio y cierre de sesión funcionan; un usuario no ve los proyectos de otro (prueba con dos cuentas).» |
| Precondición | Ventana de incógnito sin sesión. Correos de las cuentas **A** y **B** sin registrar. Se ejecuta en dos partes: pasos 1–6 al inicio y pasos 7–8 después de AC-S3-02 (cuando **A** ya tiene un proyecto). |
| Pasos | 1. Abrir `/proyectos` sin sesión.<br>2. Abrir `/registro`, escribir el correo y la contraseña de la cuenta **A** y enviar (si Supabase pide confirmar el correo, abrir el enlace).<br>3. Abrir `/entrar`, escribir correo y contraseña de **A** y enviar.<br>4. Cerrar sesión con el botón para salir.<br>5. Volver a abrir `/proyectos`.<br>6. Intentar entrar con **A** y una contraseña incorrecta.<br>7. Registrar la cuenta **B** y entrar con ella.<br>8. Revisar la lista de `/proyectos` de **B**. |
| Resultado esperado | Paso 1: redirige a `/entrar`. Paso 2: la cuenta se crea sin error. Paso 3: redirige a `/proyectos`. Pasos 4–5: la sesión se cierra y `/proyectos` vuelve a mandar a `/entrar`. Paso 6: no entra y muestra un mensaje en español, sin error interno. Paso 8: **B** no ve el proyecto `Prueba AC S3` de **A**. |
| Resultado | |

### AC-S3-02 · Crear proyecto

| Campo | Contenido |
|---|---|
| Id | AC-S3-02 |
| RF/RN | RF-02 · refina PA-02 |
| Criterio citado | «El proyecto aparece en su lista con su fecha de creación.» |
| Precondición | Sesión iniciada con la cuenta **A**. |
| Pasos | 1. Abrir `/proyectos`.<br>2. Dar clic en «Nuevo proyecto».<br>3. Escribir nombre `Prueba AC S3` y descripción `Proyecto de aceptación del Sprint 3`.<br>4. Guardar.<br>5. Recargar la página. |
| Resultado esperado | El proyecto aparece en la lista con su nombre y su fecha de creación, y sigue ahí después de recargar. Al abrirlo, se ve `/proyectos/[id]` con las pestañas Zip, GitHub y Pegar. |
| Resultado | |

### AC-S3-03 · Cargar código por zip

| Campo | Contenido |
|---|---|
| Id | AC-S3-03 |
| RF/RN | RF-03 (RN-01) · refina PA-03 |
| Criterio citado | «Un zip dentro del tamaño máximo se acepta y se listan sus archivos .py; un zip con rutas ../ o con binarios se rechaza con un mensaje claro.» (La parte de rechazo se prueba en AC-S3-10, AC-S3-12 y AC-S3-13.) |
| Precondición | Cuenta **A**, proyecto `Prueba AC S3` creado. `zip_valido.zip`, generado con `crear_zip_valido()` del script de Mauricio: trae `main.py` y `leeme.txt` (anexo A). |
| Pasos | 1. Abrir el proyecto.<br>2. Elegir la pestaña «Zip».<br>3. Seleccionar `zip_valido.zip` y enviar.<br>4. Observar el botón mientras carga.<br>5. Revisar la tabla de archivos. |
| Resultado esperado | Mientras carga, el botón se desactiva y se ve «Cargando…». Después, la tabla lista `main.py` con 1 línea (su contenido es `print('hello')`) y `leeme.txt` como «no analizado» (RN-01); es lo mismo que comprueba `test_zip_valido_aceptado`. No aparece ningún mensaje de rechazo. |
| Resultado | |

### AC-S3-04 · Cargar código desde un repositorio público de GitHub

| Campo | Contenido |
|---|---|
| Id | AC-S3-04 |
| RF/RN | RF-04 (RNF-12) · refina PA-04 |
| Criterio citado | «La URL de un repositorio público se descarga y se listan sus .py; una URL privada o inválida devuelve un error sin detener el sistema.» |
| Precondición | Cuenta **A**, un proyecto nuevo `Prueba GitHub`. URL de un repositorio público pequeño con código Python, de menos de 5 MB (anotar cuál se usó). |
| Pasos | 1. Abrir el proyecto.<br>2. Elegir la pestaña «GitHub».<br>3. Pegar `https://github.com/<dueño>/<repo>` y enviar.<br>4. Revisar la tabla de archivos.<br>5. Repetir con una URL que no sea de GitHub, por ejemplo `https://gitlab.com/x/y`.<br>6. Repetir con `https://github.com/<dueño>/<repo-que-no-existe>`.<br>7. Recargar `/proyectos`. |
| Resultado esperado | Paso 4: aparecen los archivos de la rama principal, con líneas en los `.py` y «no analizado» en los demás. Pasos 5 y 6: aparece en rojo, junto al formulario, el motivo en español (422) y la tabla no cambia. Paso 7: la web sigue respondiendo (el sistema no se detuvo). |
| Resultado | |

### AC-S3-05 · Pegar código

| Campo | Contenido |
|---|---|
| Id | AC-S3-05 |
| RF/RN | RF-05 · refina PA-05 |
| Criterio citado | «Se crea un proyecto de un solo archivo y se puede analizar.» (Sprint 3: el archivo queda cargado como analizable; el análisis es del Sprint 4.) |
| Precondición | Cuenta **A**, un proyecto nuevo `Prueba pegado`. Fragmento del anexo B (10 líneas exactas). |
| Pasos | 1. Abrir el proyecto.<br>2. Elegir la pestaña «Pegar».<br>3. Escribir el nombre `ejemplo.py` y pegar el fragmento del anexo B.<br>4. Enviar.<br>5. Repetir con el área de texto vacía. |
| Resultado esperado | Paso 4: la tabla muestra `ejemplo.py` con 10 líneas, como analizable. Paso 5: aparece en rojo el motivo en español (422) y no se agrega ningún archivo. |
| Resultado | |

### AC-S3-06 · Adjuntar contexto en lenguaje natural

| Campo | Contenido |
|---|---|
| Id | AC-S3-06 |
| RF/RN | RF-06 (RN-08) · refina PA-06 |
| Criterio citado | «El contexto queda ligado al proyecto y el modelo de lenguaje lo recibe al explicar cada hallazgo.» (Sprint 3: el contexto queda ligado al proyecto; la explicación de hallazgos es del Sprint 4.) |
| Precondición | Cuenta **A**, proyecto `Prueba AC S3` con código cargado (AC-S3-03). Contexto corto de Mariana (SP3-A10.1) en un archivo `.txt` o `.md`. |
| Pasos | 1. Abrir el proyecto y revisar que funciona sin contexto (la tabla de archivos se ve).<br>2. En el cuadro de contexto, subir el archivo `.txt`/`.md` (o pegar su texto).<br>3. Guardar.<br>4. Recargar la página. |
| Resultado esperado | Paso 1: el proyecto funciona igual sin contexto (RN-08). Paso 3: se guarda sin error. Paso 4: el cuadro muestra el mismo texto que se guardó. Al abrir otro proyecto de **A**, su cuadro no muestra ese texto (el contexto está ligado a su proyecto). |
| Resultado | |

### AC-S3-07 · Borrar proyecto

| Campo | Contenido |
|---|---|
| Id | AC-S3-07 |
| RF/RN | RF-29 (RN-07, RN-05) |
| Criterio citado | «Al borrarlo desaparecen su código y sus reportes (RN-07); otro usuario no puede borrarlo (prueba con dos cuentas).» |
| Precondición | Cuenta **A** con los proyectos `Prueba pegado` (AC-S3-05) y `Prueba AC S3`. Copiar la dirección `/proyectos/[id]` de ambos. Cuenta **B** creada (AC-S3-01). |
| Pasos | 1. En `/proyectos`, dar clic en «Borrar proyecto» de `Prueba pegado`.<br>2. En el diálogo de confirmación, cancelar.<br>3. Repetir y confirmar.<br>4. Recargar `/proyectos`.<br>5. Abrir la dirección copiada de `Prueba pegado`.<br>6. Cerrar sesión, entrar con **B** y abrir la dirección copiada de `Prueba AC S3` (proyecto de **A**). |
| Resultado esperado | Paso 2: la confirmación es un diálogo de la página (no una ventana `alert` del navegador) y al cancelar el proyecto sigue. Paso 3–4: el proyecto desaparece y no regresa al recargar. Paso 5: «No encontramos ese proyecto.»; ni el proyecto ni su código se ven. Paso 6: **B** ve «No encontramos ese proyecto.» y no tiene forma de borrarlo; al volver a entrar con **A**, `Prueba AC S3` sigue en su lista. |
| Resultado | |

### AC-S3-08 · Recuperar contraseña

| Campo | Contenido |
|---|---|
| Id | AC-S3-08 |
| RF/RN | RF-30 |
| Criterio citado | «Llega un enlace al correo registrado; el enlace deja de funcionar después de usarse una vez.» |
| Precondición | Cuenta **A** creada, sin sesión. Acceso al buzón de la cuenta **A**. |
| Pasos | 1. Abrir `/entrar` y seguir el enlace a `/recuperar`.<br>2. Escribir el correo de **A** y enviar.<br>3. Abrir el enlace del correo recibido.<br>4. Escribir una contraseña nueva y guardar.<br>5. Entrar en `/entrar` con la contraseña nueva.<br>6. Abrir otra vez el mismo enlace del correo. |
| Resultado esperado | Paso 3: el enlace lleva a la página de la web desplegada (no a `localhost`). Paso 5: entra y llega a `/proyectos`. Paso 6: el enlace ya no sirve (solo funciona una vez). La captura del correo no muestra la dirección. |
| Resultado | |

### AC-S3-09 · Procesar el contexto con IA

| Campo | Contenido |
|---|---|
| Id | AC-S3-09 |
| RF/RN | RF-32 (RN-09, RNF-12) |
| Criterio citado | «Con 3 contextos de prueba y su lista esperada escrita a mano: el sistema recupera al menos 8 de cada 10 elementos esperados; a lo más 2 de cada 10 elementos que muestra no están en la lista esperada; todo elemento mostrado cita una frase que existe en el texto (se compara sin distinguir espacios, mayúsculas ni acentos; los demás se descartan y se reporta cuántos fueron).» |
| Precondición | Cuenta **A**, proyecto `Prueba AC S3` con el contexto corto guardado (AC-S3-06). Cuota del día disponible. |
| Pasos | 1. Abrir `/proyectos/[id]/contexto`.<br>2. Revisar el bloque de aceptación y dar clic en «Aceptar».<br>3. Dar clic en «Procesar con IA».<br>4. Revisar la lista de elementos.<br>5. Editar el texto de un elemento, borrar otro, marcar uno como aceptado y dar clic en «Guardar».<br>6. Recargar la página. |
| Resultado esperado | Paso 2: antes de aceptar se ven el proveedor y el uso de datos. Paso 3: mientras espera se ve «Procesando…». Paso 4: cada elemento muestra su tipo (regla de negocio, requerimiento o caso de uso), su texto y su frase de origen en cita con otro color; cada frase de origen está escrita tal cual en el contexto; si el sistema descartó elementos, la página dice cuántos (advertencias). Paso 6: se conservan los cambios guardados. Si el proveedor no responde: aparece el aviso «El servicio externo no respondió; lo demás sigue funcionando.» y la página sigue funcionando (anotar como «No se pudo», no como «Falla» del escenario). |
| Resultado | |

## 2 · Escenarios de rechazo de archivos (SP3-A04)

Precondición común: cuenta **A**, un proyecto `Prueba rechazos` sin archivos, pestaña «Zip». En todos, el resultado esperado incluye: el motivo en español aparece en rojo junto al formulario (422), la tabla de archivos **no cambia** y no se ve ningún error interno del servidor.

**Archivos de prueba.** Los zips salen de las funciones del script de Mauricio (SP3-A04.4): `crear_zip_valido()`, `crear_zip_slip()`, `crear_zip_ejecutable()`, `crear_zip_binario_nulo()`, `crear_zip_symlink()` y `crear_zip_exceso_archivos()`. Están en el archivo de pruebas de Mauricio junto con 6 pruebas pytest (`test_zip_valido_aceptado`, `test_zip_slip_rechazado`, `test_extension_prohibida_rechazada`, `test_binario_rechazado`, `test_symlink_rechazado`, `test_exceso_archivos_rechazado`); los motivos exactos salen de `sentinels/api/test_validacion_zip.py`. Esas funciones arman el zip en memoria para pytest; para subirlos en la web hay que guardar cada resultado como archivo `.zip` (anexo A). El script no tiene función ni prueba para **más de 5 MB** ni para **zip bomba**, que la guía pide en este punto (y que A04.2 y A04.4 incluyen): el anexo A agrega `crear_zip_grande()` y `crear_zip_bomba()` con el mismo estilo. Esas dos funciones, con su prueba pytest cada una (y una tercera para el límite de 20 MB descomprimido), se entregaron a Mauricio en `test_zips_faltantes.py` para completar su A04.4; las tres pasan con `validacion.py` y fallan si se quita la regla que prueban.

### AC-S3-10 · Zip slip (`../`)

| Campo | Contenido |
|---|---|
| Id | AC-S3-10 |
| RF/RN | RF-03 · SP3-A04 (zip slip) |
| Criterio citado | RF-03: «Un zip dentro del tamaño máximo se acepta y se listan sus archivos .py; un zip con rutas ../ o con binarios se rechaza con un mensaje claro.» · Motivo de A04: «El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).» |
| Precondición | Común + `zip_slip.zip`: generado con `crear_zip_slip()`, trae la entrada `../escape.py`. Palabra clave de la prueba: «Slip». |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_slip.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).»; `escape.py` no aparece en la tabla. |
| Resultado | |

### AC-S3-11 · Enlace simbólico

| Campo | Contenido |
|---|---|
| Id | AC-S3-11 |
| RF/RN | RF-03 · SP3-A04 (enlace simbólico) |
| Criterio citado | El documento del Sprint 2 no menciona el enlace simbólico; el motivo sale de SP3-A04.2 · Motivo de A04: «El ZIP contiene enlaces simbólicos.» |
| Precondición | Común + `zip_symlink.zip`: generado con `crear_zip_symlink()`, la entrada `enlace` con `external_attr = 0o120000 << 16` (enlace simbólico de Linux). Palabra clave de la prueba: «simbólico». |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_symlink.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «El ZIP contiene enlaces simbólicos.»; la tabla no cambia. |
| Resultado | |

### AC-S3-12 · Archivo binario (byte nulo)

| Campo | Contenido |
|---|---|
| Id | AC-S3-12 |
| RF/RN | RF-03 · SP3-A04 (binario) |
| Criterio citado | RF-03: «Un zip dentro del tamaño máximo se acepta y se listan sus archivos .py; un zip con rutas ../ o con binarios se rechaza con un mensaje claro.» · Motivo de A04: «Se ha detectado contenido binario no permitido.» |
| Precondición | Común + `zip_binario_nulo.zip`: generado con `crear_zip_binario_nulo()`, `archivo.txt` con el contenido `inicio\x00fin`. Palabra clave de la prueba: «binario». |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_binario_nulo.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «Se ha detectado contenido binario no permitido.»; la tabla no cambia. |
| Resultado | |

### AC-S3-13 · Archivo ejecutable (`.exe`)

| Campo | Contenido |
|---|---|
| Id | AC-S3-13 |
| RF/RN | RF-03 · SP3-A04 (extensión prohibida) |
| Criterio citado | RF-03: «Un zip dentro del tamaño máximo se acepta y se listan sus archivos .py; un zip con rutas ../ o con binarios se rechaza con un mensaje claro.» · Motivo de A04: «Extensión prohibida encontrada: .exe.» |
| Precondición | Común + `zip_ejecutable.zip`: generado con `crear_zip_ejecutable()`, el archivo ficticio `malicioso.exe`. Palabra clave de la prueba: «.exe» o «prohibida». |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_ejecutable.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «Extensión prohibida encontrada: .exe.»; la tabla no cambia. |
| Resultado | |

### AC-S3-14 · Más de 200 archivos

| Campo | Contenido |
|---|---|
| Id | AC-S3-14 |
| RF/RN | RF-03 · SP3-A04 (> 200 archivos, ADR-0006) |
| Criterio citado | El documento del Sprint 2 no fija el número de archivos; el límite de 200 sale de SP3-A04.2 y ADR-0006 · Motivo de A04: «Demasiados archivos en el ZIP.» |
| Precondición | Común + `zip_exceso_archivos.zip`: generado con `crear_zip_exceso_archivos()`, 201 archivos `archivo_0.txt` … `archivo_200.txt`. Palabra clave de la prueba: «demasiados archivos». |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_exceso_archivos.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «Demasiados archivos en el ZIP.» (límite 200); no se guarda ninguno de los 201. |
| Resultado | |

### AC-S3-15 · Zip de más de 5 MB

| Campo | Contenido |
|---|---|
| Id | AC-S3-15 |
| RF/RN | RF-03 · SP3-A04 (> 5 MB, ADR-0006) |
| Criterio citado | RF-03: «Un zip dentro del tamaño máximo se acepta…» (el tamaño máximo es 5 MB, ADR-0006) · Motivo de A04: «El archivo supera el límite de 5242880 bytes.» |
| Precondición | Común + `zip_grande.zip`: generado con `crear_zip_grande()` del anexo A (propuesto a Mauricio en `test_zips_faltantes.py`), unos 6 MB comprimido; anotar su tamaño exacto. |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_grande.zip` y enviar.<br>3. Revisar el mensaje y la tabla. |
| Resultado esperado | Rechazo con «El archivo supera el límite de 5242880 bytes.» (5 MB); la tabla no cambia. Si en su lugar aparece un error genérico de red o de la plataforma (por ejemplo, del límite de Render o Vercel), anotarlo como «Falla» con lo que se vio. |
| Resultado | |

### AC-S3-16 · Zip bomba

| Campo | Contenido |
|---|---|
| Id | AC-S3-16 |
| RF/RN | RF-03 · SP3-A04 (> 100 : 1 o > 20 MB descomprimido) |
| Criterio citado | El documento del Sprint 2 no menciona el zip bomba; los límites (20 MB descomprimido, 100 : 1) salen de SP3-A04.2 y ADR-0006 · Motivo de A04: «El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).» |
| Precondición | Común + `zip_bomba.zip`: generado con `crear_zip_bomba()` del anexo A (propuesto a Mauricio en `test_zips_faltantes.py`): 10 MB de ceros comprimidos en unos 10 KB (proporción ≈ 1000 : 1). Se usan 10 MB y no 25 MB a propósito: con más de 20 MB descomprimido, `validar_zip` rechaza antes por tamaño («El tamaño descomprimido supera el límite permitido.») y no llega a mostrar el motivo de zip bomba. |
| Pasos | 1. Abrir `Prueba rechazos`, pestaña «Zip».<br>2. Seleccionar `zip_bomba.zip` y enviar.<br>3. Revisar el mensaje y la tabla.<br>4. Recargar `/proyectos` para comprobar que el servicio sigue respondiendo. |
| Resultado esperado | Rechazo con «El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).»; la tabla no cambia; la web y la API siguen funcionando después. |
| Resultado | |

---

## 3 · Escenario de la regla de negocio RN-09

### AC-S3-17 · Sin aceptación, «Procesar con IA» no consulta

| Campo | Contenido |
|---|---|
| Id | AC-S3-17 |
| RF/RN | RN-09 (RF-32) |
| Criterio citado | RN-09: «El código de un proyecto se envía al proveedor del modelo de lenguaje solo si el usuario lo aceptó para ese proyecto, después de ver qué proveedor se usa y si ese proveedor puede usar los datos enviados para mejorar sus productos; sin aceptación, el análisis entrega solo el resultado estático y lo indica.» |
| Precondición | Cuenta **B** (sin ninguna aceptación previa), un proyecto con contexto guardado. Herramientas de desarrollador del navegador abiertas en la pestaña «Red» (Network). |
| Pasos | 1. Abrir `/proyectos/[id]/contexto` sin aceptar.<br>2. Dar clic en «Procesar con IA».<br>3. Revisar el mensaje y la pestaña «Red».<br>4. Dar clic en «Aceptar» y luego en «Revocar».<br>5. Dar clic otra vez en «Procesar con IA». |
| Resultado esperado | Pasos 2 y 5: no aparece ninguna lista de elementos y se muestra «Para usar la IA primero acepta el envío al proveedor.». En «Red» no hay llamada a `…/contexto/procesar`, o la hay y responde 403. Paso 4: el bloque muestra que la aceptación ya no está vigente. |
| Resultado | |


## Anexo A · Guardar los zips de prueba como archivos para la web

Las seis primeras funciones producen los mismos zips que las del archivo de pruebas de Mauricio (mismos nombres, mismo contenido); no se importan las suyas porque su archivo importa `app.ingesta.validacion` y solo corre dentro de `api/`. Las dos últimas (`crear_zip_grande()` y `crear_zip_bomba()`) cubren los motivos de más de 5 MB y zip bomba; son las mismas de `test_zips_faltantes.py`. Cada función devuelve los bytes del zip; el final del script los guarda en la carpeta `zips-aceptacion/` para subirlos desde la pestaña «Zip». Nada se descomprime ni se ejecuta.

```python
import io, os, zipfile


def _zip(llenar, metodo=zipfile.ZIP_DEFLATED):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", metodo) as z:
        llenar(z)
    return buf.getvalue()


def crear_zip_valido():
    def llenar(z):
        z.writestr("main.py", "print('hello')\n")
        z.writestr("leeme.txt", "texto de prueba\n")
    return _zip(llenar, zipfile.ZIP_STORED)


def crear_zip_slip():
    return _zip(lambda z: z.writestr("../escape.py", "print('escape')"), zipfile.ZIP_STORED)


def crear_zip_ejecutable():
    return _zip(lambda z: z.writestr("malicioso.exe", "MZ..."), zipfile.ZIP_STORED)


def crear_zip_binario_nulo():
    return _zip(lambda z: z.writestr("archivo.txt", b"inicio\x00fin"), zipfile.ZIP_STORED)


def crear_zip_symlink():
    def llenar(z):
        info = zipfile.ZipInfo("enlace")
        info.external_attr = 0o120000 << 16
        z.writestr(info, "destino.txt")
    return _zip(llenar, zipfile.ZIP_STORED)


def crear_zip_exceso_archivos():
    def llenar(z):
        for i in range(201):
            z.writestr(f"archivo_{i}.txt", "datos")
    return _zip(llenar, zipfile.ZIP_STORED)


def crear_zip_grande():  # > 5 MB comprimido; no está en el script de Mauricio
    return _zip(lambda z: z.writestr("grande.txt", os.urandom(6 * 1024 * 1024)),
                zipfile.ZIP_STORED)


def crear_zip_bomba():  # 10 MB de ceros en ~10 KB (≈ 1000 : 1); no está en el script de Mauricio
    return _zip(lambda z: z.writestr("ceros.txt", b"0" * (10 * 1024 * 1024)))


if __name__ == "__main__":
    os.makedirs("zips-aceptacion", exist_ok=True)
    for f in (crear_zip_valido, crear_zip_slip, crear_zip_ejecutable,
              crear_zip_binario_nulo, crear_zip_symlink, crear_zip_exceso_archivos,
              crear_zip_grande, crear_zip_bomba):
        nombre = f.__name__.replace("crear_", "") + ".zip"
        with open(os.path.join("zips-aceptacion", nombre), "wb") as salida:
            salida.write(f())
        print(nombre)
```

## Anexo B · Fragmento para AC-S3-05 (10 líneas)

```python
def promedio(valores):
    if not valores:
        return 0
    return sum(valores) / len(valores)


def mayor(valores):
    return max(valores)

print(promedio([1, 2, 3]), mayor([1, 2, 3]))
```
