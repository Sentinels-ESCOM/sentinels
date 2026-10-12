# Revisión del Documento: Sentinels_Sprint-03_Documento-BORRADOR.pdf

### 3. INTRODUCCIÓN
* **Sin hallazgos.** La introducción, la descripción y los objetivos generales reflejan correctamente el alcance del proyecto. (Páginas 3-4).

### 4. ANÁLISIS
* **Hallazgo:** En la sección "4.3 Descripción de actores", la justificación para la eliminación del actor "Revisor o profesora (ACT-6)" está redactada, pero se omite su impacto en el diagrama; dice que el caso CU-11 se eliminó, pero no se menciona explícitamente que la asociación del actor con la caja del sistema también desaparece visualmente, lo que puede causar confusión. *(Cita: "Revisor o profesora - eliminado en la revisión del 6 de octubre de 2026: no interactúa con la plataforma. Su identificador no se reutiliza; CU-11, el único caso de uso que lo tenía como actor, se eliminó con él", página 16).*

### 5. DISEÑO
* **Hallazgo:** En la "Pantalla 3: Tablero de hallazgos", la nota al pie del diseño de la pantalla dice explícitamente: "La versión del Sprint 3 del mockup (SP3-A14) ya muestra [Estático] en los tres hallazgos". Sin embargo, si se observa la imagen de la pantalla (Figura 4), el hallazgo de en medio ("[ALTA] RF-18") y el de abajo ("[MEDIA] RF-08") dicen claramente "[Estático]", pero la explicación generada por la IA arriba sigue diciendo "[IA]", lo que contradice la instrucción de que las reglas detectan y el modelo solo explica. *(Cita: "La versión del Sprint 3 del mockup (SP3-A14) ya muestra [Estático] en los tres hallazgos", página 38 vs. Figura 4, página 38).*

### 6. PLANEACIÓN
* **Hallazgo:** En la tabla del Sprint 3 (6.3), la actividad SP3-A33 "Herramienta de reportes individuales, reubicada" de Mauricio Santiago de Luis indica que el porcentaje es 60% y marca "x5" en sus subactividades completadas. Sin embargo, en el detalle de la actividad (6.3.1), la subactividad A33.4 y la A33.5 tienen la marca "X", lo que significa que el porcentaje real de subactividades hechas (3 de 5) sí da 60%, pero la tabla general debería decir "x4, x5" en lugar de solo "x5" para ser consistente con el desglose. *(Cita: Tabla 6.3, página 48 vs. Detalle SP3-A33, página 59).*

### 7. ANEXOS
* **Hallazgo:** En el catálogo de reglas del analizador (7.4), la referencia bibliográfica para el requerimiento RF-16 es "OWASP Foundation (2021); MITRE (s. f.), CWE-502". Sin embargo, en la lista de referencias (7.9), no hay ninguna entrada para "OWASP Foundation (2021)". Solo hay referencias al OWASP Top 10 general y al de IA, pero no al documento base de 2021 que se cita en el catálogo. *(Cita: Tabla 7.4, página 69 vs. Lista de Referencias 7.9, página 77).*