# SP9-A15 · Pruebas Manuales en Sentinels — `olivares-inscripciones`

## Evidencia de ejecución local (A15.1)
- **Captura terminal (demostración + pytest):** `capturas/terminal-local.png` (ejecución de `py gestor.py` y `py -m pytest -v` con 6/6 pruebas en verde).

---

## Prueba 1: Clasificación del contexto (A15.3)
- **Capturas web desplegada:** `capturas/prueba1-contexto-1.png` a `capturas/prueba1-contexto-4.png`

| # | Elemento mostrado por Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien o mal? |
|---|---|---|---|---|---|
| E1 | Un grupo escolar no puede exceder su cupo máximo establecido de 30 estudiantes inscritos. | Regla de negocio | Regla de negocio | Sí | Bien |
| E2 | Un estudiante únicamente puede inscribir una materia si ha aprobado previamente todas las materias seriadas obligatorias. | Regla de negocio | Regla de negocio | Sí | Bien |
| E3 | Un estudiante no puede inscribir dos o más grupos cuyas sesiones se traslapen en el mismo día y bloque horario. | Regla de negocio | Regla de negocio | Sí | Bien |
| E4 | La carga académica total de un estudiante no debe superar los 45 créditos en un mismo periodo escolar. | Regla de negocio | Regla de negocio | Sí | Bien |
| E5 | Solo los estudiantes con estatus activo y sin adeudos administrativos pendientes pueden registrar inscripciones. | Regla de negocio | Regla de negocio | Sí | Bien |
| E6 | El sistema debe permitir inscribir a un estudiante en un grupo disponible validando automáticamente todas las reglas de negocio vigentes. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E7 | El sistema debe calcular y mostrar los lugares disponibles restantes en cada grupo ofertado. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E8 | El sistema debe rechazar la inscripción e informar el motivo exacto cuando exista falta de cupo, adeudo, seriación incompleta, exceso de créditos o cruce de horarios. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E9 | El sistema debe generar un comprobante textual con el resumen de materias inscritas, horarios y total de créditos acumulados por el estudiante. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E10 | El estudiante solicita su inscripción a un grupo específico; el sistema valida las reglas de negocio y confirma el registro o notifica el rechazo. | Caso de uso | Caso de uso | Sí | Bien |
| E11 | El estudiante solicita su comprobante de inscripción para verificar los grupos asignados, días, horas y carga total de créditos. | Caso de uso | Caso de uso | Sí | Bien |
| E12 | El coordinador registra los estudiantes y grupos con su materia, horario y cupo máximo antes de abrir el periodo de inscripciones. | Caso de uso | Caso de uso | Sí | Bien |

- **Totales:**
  - **Bien ÷ mostrados:** `12 / 12` (100 %)
  - **Esperados encontrados ÷ esperados:** `12 / 12` (100 %)

---

## Prueba 2: Regla que el código NO cumple (A15.4)
- **Captura web desplegada:** `capturas/prueba2-regla.png`
- **Regla escrita antes de probar:** «Los estudiantes no pueden inscribir más de dos materias en un mismo día de la semana.»
- **Resultado esperado:** Sentinels debe señalar que el código (`reglas.py` y `gestor.py`) valida cruces de horario (RN-03) y límite de créditos (RN-04), pero no cuenta ni restringe la cantidad de materias inscritas en un mismo día.
- **Resultado real de «Probar una regla»:** **No la señaló** («0 Sin coincidencias — La IA no encontró lugares donde la regla deje de cumplirse»). Al no existir lógica de conteo de materias por día en el código, el modelo no detectó la omisión de la regla.

---

## Prueba 3: Defecto sembrado y corrección aplicada (A15.5)
- **Capturas:** `capturas/prueba3-hallazgo.png` (propuesta en Sentinels) y `capturas/prueba3-correccion.png` (terminal tras aplicar corrección)
- **Defecto sembrado en copia local:** Se agregó `import os` sin utilizar en la línea 1 de `gestor.py`.
- **¿Sentinels lo encontró?:** **Sí.** El analizador reportó el hallazgo `ruff F401` (`'os' imported but unused` en `gestor.py:1`). Al solicitar alternativas, la IA (`gemini-3.5-flash-lite`) propuso `alt-1` eliminando `- import os`; aprobó las 3 revisiones sin ejecutar (`sintaxis`, `regla_resuelta`, `sin_hallazgos_nuevos`), aunque marcó «No se pudo validar» en pruebas ejecutadas por no haber entorno aislado en el servidor[cite: 28].
- **Corrección aplicada y re-ejecución:** Se eliminó manualmente la línea `import os` en la copia local de `gestor.py` y se ejecutó nuevamente `py gestor.py && py -m pytest -v`, confirmando que la demostración funciona correctamente y las 6 pruebas unitarias siguen pasando en verde.

## Qué hice, con mis palabras
Probé el proyecto de inscripciones escolares en la versión desplegada de Sentinels verificando tres flujos: la extracción de contexto, la validación de reglas faltantes y la detección de defectos. El sistema clasificó correctamente los doce elementos de la documentación de nivel A, pero no detectó una regla de negocio ausente en el código al probarla manualmente. Finalmente, sembré una importación sin usar en una copia, comprobé que el motor la detecta y sugiere el parche adecuado, y verifiqué en local que todas las pruebas siguieran en verde tras corregirla.