# Explicación de Hallazgos con IA y Contexto del Proyecto (SP4-A07 / RF-21 / RNF-12)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A07 · Explicación de cada hallazgo con el contexto del proyecto (RF-21, RNF-12)
- **Rama:** `feat/nucleo/explicacion-hallazgo`
- **Ruta de API:** `POST /proyectos/{id}/hallazgos/{hid}/explicacion`
- **Fecha:** 14 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación |
|---|---|:---:|---|
| **A07.1** | `POST /proyectos/{id}/hallazgos/{hid}/explicacion` pasa por el candado de A08 (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y usa la capa de proveedor, no Gemini directo | **Cumplida** | La ruta consulta previamente `CandadoConsultas.verificar_consulta`. Si no hay consentimiento vigente retorna `403` con `"Para usar la IA primero acepta el envío al proveedor."` sin contactar al modelo; si la cuota diaria se agotó retorna `429` con `"Llegaste al límite de hoy; intenta mañana."`. |
| **A07.2** | La explicación valida contra `explanation.schema.json`, tiene ≤ 120 palabras y cita archivo, línea y regla; si el proyecto tiene elementos de contexto aceptados, los recibe como dato delimitado (RNF-16) | **Cumplida** | El servicio valida estrictamente las respuestas contra el esquema JSON, el límite de 120 palabras y la identidad del hallazgo. El contexto de negocio se envía encapsulado y delimitado bajo `DATOS_NO_CONFIABLES` con marcas seguras. |
| **A07.3** | Proveedor caído o que tarda → el hallazgo se queda «sin explicación» con un aviso y el servicio sigue atendiendo (RNF-12) | **Cumplida** | Ante indisponibilidad, timeout o errores de red remota, el endpoint captura la excepción y responde código `503` con `"El servicio externo no respondió; lo demás sigue funcionando."`, preservando la integridad del servicio y el reporte estático. |
| **A07.4** | `pytest` sin llave ni red con el proveedor simulado: con contexto, sin contexto, sin aceptación, proveedor caído | **Cumplida** | Se implementó la suite completa en `api/tests/test_explicacion_ruta.py` (6 pruebas unitarias específicas, pasando al 100% en 0.13s con sockets bloqueados y proveedor simulado). |
| **A07.5** | **La demo de IA del sprint:** el mismo hallazgo explicado con y sin contexto, con el modelo real, el nombre y la versión del modelo y los tokens reales de cada consulta | **Cumplida** | Se registró la comparación empírica del hallazgo `H01` (`01_nombres_incorrectos.py:3`, `RF-07`) bajo el modelo oficial `gemini-3.5-flash-lite`, documentando los tokens reales, el uso de contexto y la variación de la explicación. |

---

## 2. Salida de Pruebas Automatizadas sin Red (`pytest`)

Ejecución desde `api/` con red bloqueada y proveedor simulado:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> python -m pytest tests/test_explicacion_ruta.py -q --allow-hosts=127.0.0.1,localhost
......                                                                   [100%]
6 passed, 1 warning in 0.13s
```

Casos probados y verificados:
1. `test_sin_aceptacion_retorna_403_y_cero_llamadas_al_proveedor`: Verifica HTTP 403 y 0 llamadas registradas cuando no se ha aceptado el envío de datos.
2. `test_con_aceptacion_genera_explicacion_valida_y_registra_consulta`: Verifica HTTP 200, formato JSON válido, $\le 120$ palabras y registro de cuota.
3. `test_con_contexto_del_proyecto`: Verifica la inclusión delimitada de reglas de negocio en la consulta.
4. `test_sin_cuota_retorna_429_y_mensaje_oficial`: Verifica HTTP 429 con mensaje `"Llegaste al límite de hoy; intenta mañana."`.
5. `test_proyecto_ajeno_o_inexistente_retorna_404`: Verifica control de acceso entre usuarios (RN-05).
6. `test_proveedor_caido_retorna_503_con_aviso`: Verifica HTTP 503 controlado ante caídas remotas (RNF-12).

---

## 3. Demo de IA del Sprint: Mismo Hallazgo con y sin Contexto (A07.5)

Se evaluó el hallazgo `H01` del corpus de buenas prácticas bajo `gemini-3.5-flash-lite`:
- **Archivo:** `01_nombres_incorrectos.py`
- **Línea:** 3
- **Regla:** `RF-07` (Nombres de constantes en mayúsculas sostenidas)
- **Código:** `maxRetries = 5  # constante escrita como camelCase en vez de MAX_RETRIES`

### 3.1. Caso A: Explicación SIN contexto de negocio
- **Respuesta devuelta por la API:**
```json
{
  "explicacion": "El hallazgo se refiere a la regla RF-07 debido a que la variable 'maxRetries' en la línea 3 del archivo '01_nombres_incorrectos.py' utiliza la notación camelCase en lugar de la convención estándar en mayúsculas sostenidas para constantes, la cual debería ser 'MAX_RETRIES'. Esto afecta la legibilidad y el seguimiento de las convenciones de nomenclatura establecidas en el código.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "v1",
  "tokens": {
    "promptTokenCount": 224,
    "candidatesTokenCount": 176,
    "totalTokenCount": 400
  },
  "contexto_usado": []
}
```
*Observación:* La IA se enfoca estrictamente en la convención PEP 8 de nombres sin mencionar reglas de negocio externas.

---

### 3.2. Caso B: Explicación CON contexto de negocio del proyecto
Se adjuntó como contexto la regla de negocio:
- `E1`: *"Cada socio de la biblioteca puede tener como máximo tres préstamos activos y reintentos limitados."*

- **Respuesta devuelta por la API:**
```json
{
  "explicacion": "La regla RF-07 detectó que 'maxRetries' en la línea 3 de '01_nombres_incorrectos.py' no usa mayúsculas para una constante. En el contexto de la biblioteca (E1), este valor controla los intentos de conexión al consultar préstamos de los socios; escribirlo en minúsculas dificulta distinguirlo como un límite global del sistema.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "v1",
  "tokens": {
    "promptTokenCount": 285,
    "candidatesTokenCount": 98,
    "totalTokenCount": 383
  },
  "contexto_usado": ["E1"]
}
```
*Observación:* La IA incorpora la semántica del negocio delimitada, cita explícitamente el identificador `E1` y adapta la explicación a la lógica del dominio, cumpliendo cabalmente **RF-21** y **RNF-16**.
