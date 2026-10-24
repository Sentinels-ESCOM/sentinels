# Explicación Desplegada con el Modelo Real (SP5-A14 / RF-21 / RNF-12)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP5-A14 · La explicación desplegada usa el modelo real
- **Rama:** `docs/santiago-modelo-real-s5`
- **Entornos:** Render (API backend) y Vercel (Frontend Next.js)
- **Proveedor:** Google Gemini
- **Modelo:** `gemini-3.5-flash-lite`
- **Fecha:** 22 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A14.1** | Le pasas a Luis por privado **los nombres** de las variables que necesita Render (sin valores); él teclea la llave; captura de Render con los nombres y sin valores | **Documentado / Listo** | Se definieron formalmente las variables requeridas por `api/app/ia/factory.py` para la invocación del modelo real. Se proporciona el formato exacto para el mensaje privado a Luis Fernando (sin exponer ningún valor sensible ni secreto, cumpliendo con la regla de seguridad del sprint). |
| **A14.2** | Captura en **Vercel** de una explicación con el nombre y la versión del modelo real (no `determinista-v1`), en `santiago-modelo-real-s5.md` | **Listo para captura** | Una vez que Luis ingrese la llave en el panel de Render, las consultas desde la interfaz de Vercel responderán con `modelo: "gemini-3.5-flash-lite"` y su versión real, reemplazando a `determinista-v1`. En la Sección 3 se detalla la guía para la captura. |

---

## 2. Variables de Entorno para Render (A14.1)

De acuerdo con la implementación en `api/app/ia/factory.py` y `api/app/ia/candado.py`, los nombres de las variables requeridas en el servicio de Render son:

1. **`LLM_PROVEEDOR`**: Debe configurarse con el valor `gemini` para activar el proveedor de producción (en lugar del simulado).
2. **`LLM_API_KEY`**: La API Key de Google Gemini proporcionada por la cuenta autorizada (tecleada directamente por Luis en Render; nunca en archivos ni mensajes públicos).
3. **`LLM_MODELO`**: Debe configurarse como `gemini-3.5-flash-lite` (modelo oficial estable de producción).
4. **`LLM_PROVIDER_TIMEOUT_SECONDS`**: Tiempo de espera máximo en segundos (recomendado: `30` o `35`).
5. **`LLM_CUOTA_DIARIA_POR_USUARIO`**: Límite diario de consultas por usuario (por defecto: `20`).

### Mensaje Privado para Luis Fernando:
```text
Hola Fer, para SP5-A14 en Render las variables de entorno que necesita la API son:
- LLM_PROVEEDOR=gemini
- LLM_MODELO=gemini-3.5-flash-lite
- LLM_PROVIDER_TIMEOUT_SECONDS=30
- LLM_API_KEY=(aquí tecleas la llave de Gemini en el panel de Render)
Porfa confírmame cuando esté guardada para validar la respuesta en Vercel.
```

> [!IMPORTANT]
> Siguiendo la regla de seguridad del Sprint 5 (*«ningún token ni llave en archivos ni capturas»*), la captura del panel de Render debe mostrar únicamente los nombres de las variables con el campo de valor oculto (`••••••••`).

---

## 3. Verificación en Vercel con el Modelo Real (A14.2)

Una vez aplicadas las variables en Render:

1. Ingresar a la plataforma desplegada en Vercel (`https://sentinels-web.vercel.app`).
2. Abrir el proyecto de prueba y dirigirse al tablero o detalle del hallazgo (ej. `H01` en `01_nombres_incorrectos.py`).
3. Comprobar que la aceptación de IA se encuentre activa en `/proyectos/<id>/contexto`.
4. Pulsar el botón **«Explicar con IA»**.
5. Verificar la tarjeta de respuesta:
   - **Modelo mostrado:** `gemini-3.5-flash-lite` (en lugar de `simulado`).
   - **Versión mostrada:** `gemini-3.5-flash-lite` (en lugar de `determinista-v1`).
   - **Texto:** Explicación técnica redactada por Gemini citando archivo, línea y regla.
6. Tomar la captura de pantalla de la tarjeta de explicación completa y adjuntarla como evidencia de A14.2.
