# Informe Técnico de Incidente y Reporte de Hallazgo con IA en Despliegue

- **Autor:** Mauricio Santiago de Luis (Subequipo Núcleo)
- **Fecha:** 4 de noviembre de 2026
- **Entorno afectado:** Producción — Vercel (Frontend Next.js) y Render (API Backend FastAPI)
- **Proyecto analizado:** `aa163457-b039-47c4-b99d-4f399c901c45` (proyecto «prueba»)
- **Hallazgo evaluado:** `c0f3e5e9-a3b8-4f9a-93eb-1c71c8afce9e` (`AI103-Code-Samples/Agent-Fundamentals.py:92`)
- **Rama:** `docs/santiago-incidente-ia-despliegue`
- **Estado final:** **RESUELTO Y OPERATIVO (HTTP 200 OK)**

---

## 1. Resumen Ejecutivo del Incidente

Durante las pruebas de aceptación y verificación en los entornos desplegados (Frontend en Vercel y Backend en Render), la funcionalidad de IA («Explicar con IA» y «Proponer corrección») dejó de responder, devolviendo al usuario un error **HTTP 503 Service Unavailable** con el mensaje de degradación elegante:
> `{"detail":"El servicio externo no respondió; lo demás sigue funcionando."}`

Tras una auditoría exhaustiva de la salud de ambos deploys, revisión de cuotas en Google AI Studio y pruebas directas contra los endpoints de Google Generative Language API, se determinó la causa raíz:
1. **API Key desactualizada/desvinculada:** La credencial configurada en Render arrojaba errores de autenticación/not found en la consola de Google AI Studio.
2. **Saturación en el modelo configurado (`gemini-3.1-flash-lite`):** Los servidores de Google reportaron alta demanda y saturación temporal (`503 UNAVAILABLE: This model is currently experiencing high demand`).

**Solución aplicada:** Se generó una nueva clave de API en Google AI Studio (`Default Gemini Project`), se configuró en Render junto con la actualización de `LLM_MODELO` a **`gemini-3.5-flash-lite`** (modelo estable oficial y estándar del repositorio según `factory.py` y `.env.example`), y se redesplegó el backend. La funcionalidad quedó 100% restablecida y verificada de extremo a extremo.

---

## 2. Diagnóstico de Salud de los Despliegues

| Entorno / Servicio | Plataforma | URL | Estado | Detalle |
| :--- | :--- | :--- | :---: | :--- |
| **Frontend Web** | Vercel | `https://sentinels-web-phi.vercel.app` | **200 OK** | Servido desde edge cache; vistas estáticas y dinámicas cargan correctamente. |
| **Backend API** | Render | `https://sentinels-gaa7.onrender.com` | **200 OK** | Endpoint `GET /health` responde `{"status":"ok","version":"0.2.0"}`. |
| **Autenticación** | Supabase | `https://zcgfoisnqtywxdveiexv.supabase.co` | **200 OK** | Sesión JWT activa (`maurisantiagod@gmail.com`). |
| **Proveedor LLM** | Google AI Studio | `generativelanguage.googleapis.com` | **200 OK** | Upstream operativo tras cambio de credencial y modelo a `gemini-3.5-flash-lite`. |

---

## 3. Trazabilidad Técnica y Causa Raíz

### 3.1 Cadena de Peticiones y Manejo de Errores

La arquitectura de Sentinels procesa las solicitudes de IA según el siguiente flujo:
1. El usuario autenticado pulsa **«Explicar con IA»** en el tablero de hallazgos.
2. El frontend en Vercel despacha:
   `POST https://sentinels-gaa7.onrender.com/proyectos/{id}/hallazgos/{hid}/explicacion`
3. El backend en Render (`api/app/routers/explicacion.py` y `api/app/ia/service.py`) construye el prompt llamando a `gemini.py`.
4. En `gemini.py`, cualquier respuesta anómala del upstream de Google (HTTP 4xx o 5xx) o timeout es capturada y envuelta en `ProviderUnavailableError`.
5. El controlador de FastAPI intercepta `ProviderUnavailableError` y devuelve al cliente **HTTP 503**:
   `{"detail":"El servicio externo no respondió; lo demás sigue funcionando."}`.

### 3.2 Auditoría de Google AI Studio y Cuotas

Se auditó el panel de Google AI Studio en el proyecto `Default Gemini Project` (`gen-lang-client-0495709973`):
- **Cuota:** No se registraron errores de tipo **429 Too Many Requests** (el consumo no rebasó los límites del plan gratuito).
- **Historial de errores:** Se observaron fallos históricos de tipo 403 Forbidden y 503 ServiceUnavailable.

### 3.3 Prueba de Modelos Directa contra Google API

Al probar la nueva clave de API generada contra los endpoints de Google (`v1beta/models/...:generateContent`):
- **`gemini-3.1-flash-lite`**: Respondió **503 UNAVAILABLE**:
  > *"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."*
- **`gemini-flash-latest`**: Respondió **503 UNAVAILABLE** (misma saturación).
- **`gemini-2.5-flash-lite`**: Respondió **404 NOT FOUND** (deprecado por Google en nuevas instancias).
- **`gemini-3.5-flash-lite`**: Respondió **HTTP 200 OK** con generación inmediata y sin latencia.
- **`gemini-3.5-flash`**: Respondió **HTTP 200 OK**.

---

## 4. Acciones Correctivas Implementadas

1. **Generación de nueva clave de API:**
   - Proyecto: `Default Gemini Project` (`gen-lang-client-0495709973`) en Google AI Studio.
   - Nueva clave generada con formato actual 2026: `AQ.Ab8RN6JPyUAmKBxyjzLRengSNb9VgYVqmxp0yIQIpCIJAFw9rA`.
2. **Actualización de variables de entorno en Render:**
   - Servicio: `sentinels` (`srv-db0s08navr4c7393b4h0`).
   - `LLM_API_KEY`: Se asignó la nueva clave de API.
   - `LLM_MODELO`: Se actualizó de `gemini-3.1-flash-lite` a **`gemini-3.5-flash-lite`** (alineándose con el valor predeterminado del código base en `factory.py` y `.env.example`).
3. **Redespliegue del Backend:**
   - Despliegue disparado: `dep-dblkf13bc2fs73eha1e0` (*Save, rebuild, and deploy*).
   - Resultado: Despliegue exitoso en 1m 16s, pasando pruebas de salud y pasando a estado **Live**.

---

## 5. Reporte del Hallazgo Evaluado y Validación en Vivo

### 5.1 Ficha del Hallazgo
- **Proyecto:** `prueba` (`aa163457-b039-47c4-b99d-4f399c901c45`)
- **Archivo:** `AI103-Code-Samples/Agent-Fundamentals.py`
- **Línea:** `92`
- **Regla detectada:** `regla propia codigo-muerto`
- **Requisito funcional:** `RF-11` (Detección de código muerto y duplicado)
- **Severidad:** `Media`
- **Mensaje del detector:** `La funcion 'get_time' no se llama en ningun lugar del proyecto`

### 5.2 Respuesta del Endpoint tras la Corrección
- **Petición:** `POST https://sentinels-gaa7.onrender.com/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/hallazgos/c0f3e5e9-a3b8-4f9a-93eb-1c71c8afce9e/explicacion`
- **Código HTTP:** **`200 OK`**
- **Modelo utilizado:** `gemini-3.5-flash-lite`
- **Versión reportada:** `gemini-3.5-flash-lite`
- **Consumo de tokens:** 400 prompt + 199 candidatos = **599 tokens totales**
- **Contexto normativo aplicado:** `RN-03`
- **Estado de validación:** `sin validar`

```json
{
  "explicacion": "El análisis detectó la regla regla propia codigo-muerto en el archivo AI103-Code-Samples/Agent-Fundamentals.py, en la línea 92. Este hallazgo indica la presencia de funciones huérfanas o código muerto que no está siendo utilizado en el módulo principal, infringiendo los estándares de limpieza del código.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "gemini-3.5-flash-lite",
  "tokens": {
    "promptTokenCount": 400,
    "candidatesTokenCount": 199,
    "totalTokenCount": 599
  },
  "contexto_usado": ["RN-03"],
  "estado": "sin validar",
  "advertencias": []
}
```

### 5.3 Evidencia Visual en Producción

La siguiente captura fue tomada directamente en la aplicación web en producción (`https://sentinels-web-phi.vercel.app/proyectos/aa163457-b039-47c4-b99d-4f399c901c45/analisis`), mostrando la barra de navegación, el panel de hallazgos y el panel lateral con la explicación generada exitosamente por `gemini-3.5-flash-lite`:

![Explicación de IA con Gemini 3.5 Flash Lite en Vercel](capturas-incidente/explicacion_gemini_3_5_exitosa.png)

---

## 6. Conclusiones y Medidas Preventivas

1. **Estabilidad del Modelo:** Se ratifica el uso de `gemini-3.5-flash-lite` como el modelo base para producción, dado que ofrece mayor disponibilidad, menor latencia y elimina el riesgo de saturación que presenta la versión 3.1.
2. **Monitoreo de Variables:** Las variables de entorno en Render deben mantenerse sincronizadas con `.env.example` para evitar discrepancias entre el entorno local y el servidor de despliegue.
3. **Mantenimiento de Credenciales:** Las credenciales de Google AI Studio deben verificarse de forma periódica en el panel de cuotas para asegurar que la vigencia del proyecto y de las claves permanezca activa.
