# Documentación del Sistema — Nivel A (Completa)

- **Proyecto:** Sistema de Inscripciones Escolares
- **Nivel de documentación:** Nivel A (Reglas de negocio, Requerimientos funcionales y Casos de uso)

## 1. Reglas de Negocio
- **RN-01 (Cupo máximo):** Un grupo escolar no puede exceder su cupo máximo establecido de 30 estudiantes inscritos.
- **RN-02 (Requisitos previos):** Un estudiante únicamente puede inscribir una materia si ha aprobado previamente todas las materias seriadas obligatorias.
- **RN-03 (Cruce de horarios):** Un estudiante no puede inscribir dos o más grupos cuyas sesiones se traslapen en el mismo día y bloque horario.
- **RN-04 (Carga máxima de créditos):** La carga académica total de un estudiante no debe superar los 45 créditos en un mismo periodo escolar.
- **RN-05 (Estatus académico y financiero):** Solo los estudiantes con estatus activo y sin adeudos administrativos pendientes pueden registrar inscripciones.

## 2. Requerimientos Funcionales
- **RF-01 (Registro de inscripción):** El sistema debe permitir inscribir a un estudiante en un grupo disponible validando automáticamente todas las reglas de negocio vigentes.
- **RF-02 (Consulta de disponibilidad):** El sistema debe calcular y mostrar los lugares disponibles restantes en cada grupo ofertado.
- **RF-03 (Detección de conflictos):** El sistema debe rechazar la inscripción e informar el motivo exacto cuando exista falta de cupo, adeudo, seriación incompleta, exceso de créditos o cruce de horarios.
- **RF-04 (Emisión de comprobante):** El sistema debe generar un comprobante textual con el resumen de materias inscritas, horarios y total de créditos acumulados por el estudiante.

## 3. Casos de Uso
- **CU-01 (Inscribir materia):** El estudiante solicita su inscripción a un grupo específico; el sistema valida las reglas de negocio y confirma el registro o notifica el rechazo.
- **CU-02 (Consultar horario y comprobante):** El estudiante solicita su comprobante de inscripción para verificar los grupos asignados, días, horas y carga total de créditos.
- **CU-03 (Dar de alta oferta académica):** El coordinador registra los estudiantes y grupos con su materia, horario y cupo máximo antes de abrir el periodo de inscripciones.

## Qué hice, con mis palabras
Redacté la especificación completa de nivel A del proyecto separando claramente las cinco reglas de negocio, los cuatro requerimientos funcionales y los tres casos de uso principales. Cada elemento tiene su identificador y una redacción directa para que Sentinels pueda extraer y clasificar el contexto sin ambigüedades.