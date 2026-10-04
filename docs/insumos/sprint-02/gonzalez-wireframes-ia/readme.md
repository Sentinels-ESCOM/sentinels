# Wireframes de Baja Fidelidad — Capa de IA (SP2-A16)

## Pantalla 1: Consentimiento y Envío al Proveedor (RN-09, RN-10)
![Pantalla 1](pantalla-1-consentimiento-ia.png)
- **Aviso de privacidad (RN-09):** Informa al usuario que el proyecto usará Google Gemini Flash y explica las condiciones de uso de datos de la capa gratuita.
- **Enmascarado garantizado (RN-10):** Confirma que contraseñas, tokens y credenciales se enmascaran localmente antes del envío al proveedor.
- **Alcance acotado:** Informa que solo se transmiten fragmentos de funciones afectadas y no la totalidad del proyecto.
- **Botón de aceptación:** Habilita el enriquecimiento con IA para explicaciones y diffs.
- **Botón de rechazo:** Permite continuar el flujo ejecutando únicamente el análisis estático local.

---

## Pantalla 2: Revisión de Contexto Procesado por IA (RF-32, RN-08)
![Pantalla 2](pantalla-2-contexto-procesado.png)
- **Cabecera de estado:** Muestra el número de reglas de negocio, requerimientos y casos de uso extraídos del texto libre.
- **Identificador unívoco (ID):** Asigna claves formales (ej. RN-01, REQ-02, CU-03) a cada elemento extraído por el LLM.
- **Cita textual de origen:** Despliega la frase literal del texto original de la que se derivó la regla para evitar alucinaciones.
- **Controles de edición manual:** Permite corregir la redacción, eliminar reglas erróneas o añadir nuevas antes del análisis.
- **Confirmación final:** Bloquea y registra la lista estructurada que utilizará el motor durante el análisis.

---

## Pantalla 3: Detalle del Hallazgo con Explicación de IA (RF-21, RF-24, RF-33)
![Pantalla 3](pantalla-3-detalle-explicacion-ia.png)
- **Cabecera del hallazgo:** Ubicación exacta (archivo, número de línea) y severidad técnica.
- **Trazabilidad de instrumentos (RF-24):** Distingue el detector estático (`[Estático: bandit]`) del proveedor de IA (`[IA: Gemini Flash]`).
- **Estado de recomendación:** Indica si el cambio está pendiente de prueba (`Sin validar`) o verificado en sandbox.
- **Explicación contextual (RF-21):** Texto generado en español (menor a 120 palabras) explicando el defecto y citando la regla de negocio asociada (`[RN-01]`).
- **Propuesta de corrección en diff (RF-33):** Comparativa estilo Git con líneas eliminadas en rojo y adiciones propuestas en verde.
- **Métricas de consumo:** Reporte de tokens utilizados y tiempo de respuesta de la llamada al modelo.