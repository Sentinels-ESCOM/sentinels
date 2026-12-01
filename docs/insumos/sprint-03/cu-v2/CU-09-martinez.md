# SP3-A25 · Ficha v2 de CU-09 «Administrar cuotas, reglas y proveedor del modelo»

> Borrador del mié 7-oct pasado a la **plantilla final** (vie 9-oct 16:49) el sáb 10-oct. Lo que la profesora sacó de la ficha
> («qué implementa el Sprint 3», «cambios respecto a la v1») se conserva al pie, fuera de la ficha, para la planeación del documento.

**Autor del caso de uso:** Luis Fernando Martínez González
**Objetivo del caso de uso:** Que el administrador fije las cuotas, las reglas activas con sus umbrales y el proveedor del modelo de lenguaje que el sistema hace cumplir en cada análisis y en cada consulta a la IA, sin que un cambio deje consultas a medias ni aceptaciones que ya no valen.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Administrador. |
| **Precondiciones** | El administrador inició sesión con su rol (CU-01). |
| **Flujos alternos** | **[A] Cancelar (paso 3):** el administrador selecciona «Cancelar»; el sistema descarta los cambios y no guarda nada. **[B] Cuota en 0 (paso 5):** un 0 es válido; el sistema advierte *"Con 0, nadie podrá usar la IA; los análisis darán solo el resultado estático"* (RNF-05) y continúa en el paso 6. Cuando un usuario agota su cuota, la API responde 429 con el texto único *"Llegaste al límite de hoy; intenta mañana."* (SP4-A24.2; `api/app/rutas/explicacion.py` y `api/app/rutas/contexto_ia.py`, `MENSAJE_CUOTA_AGOTADA`; contrato v0.3, `CuotaAgotada`). **[C] Cambio de proveedor (paso 6):** las aceptaciones otorgadas para el proveedor anterior dejan de valer (RN-09: el usuario aceptó después de ver qué proveedor se usa); a cada usuario se le vuelve a pedir la aceptación antes de su siguiente consulta. Si el administrador no confirma, continúa en el paso 3. |
| **Excepciones** | **[E1] Valor inválido (paso 5):** si una cuota o un tope es negativo o no es un número entero, el sistema no guarda y muestra: *"La cuota debe ser un número entero mayor o igual a 0."* Continúa en el paso 3. **[E2] Proveedor sin llave (paso 5):** si el servidor no tiene la llave del proveedor elegido, el sistema no cambia el proveedor y muestra: *"El servidor no tiene una llave para este proveedor; el proveedor no se cambió."* Continúa en el paso 3. **[E3] Al desarrollador que agota su cuota de consultas (lo hacen cumplir CU-12 y CU-13):** *"Llegaste al límite de consultas a la IA de hoy; el análisis estático sigue disponible. El límite se renueva a las 00:00, hora del centro de México."* |
| **Postcondición** | La configuración nueva queda guardada y se aplica desde el siguiente análisis o consulta; los que ya estaban en curso terminan con la anterior. Si cambió el proveedor, ninguna consulta se hace con él hasta que el usuario lo acepte. |
| **RF/RN que cubre** | RF-28; RN-04, RN-09; RNF-05. (Se propone precisar RF-28 para que nombre las dos cuotas: análisis por día y consultas al modelo por día.) |
| **Pantalla o mockup** | Pantalla de administración «Cuotas y modelo» — sin mockup todavía (la pantalla es del Sprint 9); la **tarjeta de cuota** de la Pantalla 3: Tablero de hallazgos (mockup de Maybe) muestra al desarrollador lo que aquí se fija. |

### Flujo Principal
1. El administrador abre la sección de administración y elige «Cuotas y modelo» (**Pantalla de administración**).
2. El sistema muestra la configuración vigente: tamaño máximo de proyecto, análisis por día por usuario, consultas al modelo por día por usuario, tope de tokens por análisis, reglas activas con sus umbrales, y el proveedor del modelo con la indicación de si puede usar los datos enviados.
3. El administrador modifica uno o más valores. [A]
4. El administrador selecciona «Guardar».
5. El sistema valida cada valor. [B] [E1] [E2]
6. Si cambió el proveedor, el sistema muestra cuántas aceptaciones de envío dejarán de valer y pide confirmar. [C]
7. El sistema guarda la configuración y la aplica a los análisis y consultas que empiecen después.
8. El sistema muestra en la misma **Pantalla de administración**: *"Configuración guardada. Se aplica a partir del siguiente análisis."*

---

*Fuera de la ficha (para la planeación del documento del Sprint 3):*
- **Qué implementa el Sprint 3 (SP3-A08, Luis):** la regla, no la pantalla — la cuota de consultas al modelo por usuario y día como variable del servidor `LLM_CUOTA_DIARIA_POR_USUARIO` (20, provisional); el candado que se revisa antes de cada consulta (sin aceptación vigente → no consulta; cuota agotada → no consulta); y el registro de cada consulta (proveedor, modelo, tokens, costo estimado, duración, resultado). **No incluye:** la pantalla de administración (Sprint 9), reglas y umbrales configurables desde la aplicación, ni el cambio de proveedor desde la aplicación.
- **Cambios respecto a la v1:** (1) de 3 pasos y «Ninguno» alterno a 8 pasos, 3 alternos y 3 excepciones; (2) se separan dos cuotas que la v1 llamaba igual (análisis por día, RN-04, y consultas al modelo por día); (3) cambiar de proveedor deja sin efecto las aceptaciones anteriores (consecuencia de RN-09).
