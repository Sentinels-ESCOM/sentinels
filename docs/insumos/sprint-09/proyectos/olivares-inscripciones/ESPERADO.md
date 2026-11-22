# Resultados Esperados de Clasificación — `olivares-inscripciones`

*Escrito manualmente antes de subir el proyecto a Sentinels (Regla 9).*

## Elementos esperados (Total: 12)

| ID | Tipo esperado | Frase exacta en `DOCUMENTACION.md` |
|---|---|---|
| 1 | Regla de negocio | Un grupo escolar no puede exceder su cupo máximo establecido de 30 estudiantes inscritos. |
| 2 | Regla de negocio | Un estudiante únicamente puede inscribir una materia si ha aprobado previamente todas las materias seriadas obligatorias. |
| 3 | Regla de negocio | Un estudiante no puede inscribir dos o más grupos cuyas sesiones se traslapen en el mismo día y bloque horario. |
| 4 | Regla de negocio | La carga académica total de un estudiante no debe superar los 45 créditos en un mismo periodo escolar. |
| 5 | Regla de negocio | Solo los estudiantes con estatus activo y sin adeudos administrativos pendientes pueden registrar inscripciones. |
| 6 | Requerimiento funcional | El sistema debe permitir inscribir a un estudiante en un grupo disponible validando automáticamente todas las reglas de negocio vigentes. |
| 7 | Requerimiento funcional | El sistema debe calcular y mostrar los lugares disponibles restantes en cada grupo ofertado. |
| 8 | Requerimiento funcional | El sistema debe rechazar la inscripción e informar el motivo exacto cuando exista falta de cupo, adeudo, seriación incompleta, exceso de créditos o cruce de horarios. |
| 9 | Requerimiento funcional | El sistema debe generar un comprobante textual con el resumen de materias inscritas, horarios y total de créditos acumulados por el estudiante. |
| 10 | Caso de uso | El estudiante solicita su inscripción a un grupo específico; el sistema valida las reglas de negocio y confirma el registro o notifica el rechazo. |
| 11 | Caso de uso | El estudiante solicita su comprobante de inscripción para verificar los grupos asignados, días, horas y carga total de créditos. |
| 12 | Caso de uso | El coordinador registra los estudiantes y grupos con su materia, horario y cupo máximo antes de abrir el periodo de inscripciones. |

## Qué hice, con mis palabras
Definí de antemano la tabla con los doce elementos exactos que redacté en la documentación del proyecto, indicando el tipo al que pertenece cada frase. Esto servirá como línea base objetiva para medir cuántos elementos clasifica bien o mal el modelo de Sentinels durante la prueba manual.