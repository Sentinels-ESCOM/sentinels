# Glosario del dominio

> Un término por renglón, en el sentido en que lo usa **este** proyecto. Los nombres del código
> (identificadores en inglés) aparecen entre paréntesis cuando ya están decididos. Vivo: lo corrige el
> subequipo de Análisis y documentación (SP1-A17).

| Término | Significado en Sentinels |
|---|---|
| **Proyecto** | Conjunto de archivos Python que un usuario sube (zip, URL de GitHub público o código pegado) junto con su contexto opcional. Pertenece a un solo usuario (RN-05). |
| **Contexto** | Texto en lenguaje natural que acompaña a un proyecto: reglas de negocio, requerimientos, casos de uso. Es opcional (RN-08); el agente de IA lo usa para explicar hallazgos. |
| **Análisis** | Una ejecución del motor sobre un proyecto. Consume una unidad de la cuota diaria (RN-04) y produce una lista de hallazgos. |
| **Eje** | Una de las tres categorías cerradas que se evalúan: buenas prácticas, seguridad básica, optimización. |
| **Regla** | Una comprobación concreta y declarada dentro de un eje (p. ej. «nombre de función no `snake_case`»). Lo que no es una regla de la lista, no se evaluó (RN-06). |
| **Hallazgo** (`finding`) | Resultado de aplicar una regla: archivo, línea, regla, instrumento, severidad y mensaje. |
| **Instrumento** | Quién produjo el hallazgo: `estatico` (regla propia sobre el AST), `herramienta:<nombre>` (ruff, bandit, semgrep…) o `ia` (modelo de lenguaje). Se muestra siempre (RF-24). |
| **Severidad** | Crítica, alta, media o baja, según RN-02. Es la escala **del producto**; no se confunde con la escala S0–S3 que usa el equipo para auditar su propio trabajo. |
| **Recomendación** | Propuesta de cambio al código para resolver un hallazgo, presentada como diff. Nunca se aplica sola al proyecto del usuario (RN-03). |
| **Recomendación validada** | Recomendación cuyo diff se aplicó en el sandbox y cuyas pruebas pasaron. Si no se pudo ejecutar, se muestra como «sin validar» (RN-03, RF-23). |
| **Sandbox** | Contenedor desechable, sin red y con límites de CPU, memoria y tiempo, donde se ejecuta el código analizado. Fuera del sandbox el código del usuario nunca se ejecuta (RNF-01). |
| **Corpus** | Colección propia de archivos Python con defectos sembrados y etiquetados, más archivos limpios. Sirve para medir qué detecta cada regla y cuántos falsos positivos da (RNF-04). |
| **Falso positivo** | Hallazgo reportado sobre código que no tiene el defecto. Se mide sobre los archivos limpios del corpus. |
| **Tasa de detección** | Porcentaje de los defectos sembrados en el corpus que una regla sí reporta. |
| **Diagnóstico preliminar** | Lo que entrega el sistema: una revisión acotada y declarada, no una auditoría completa del código. |
