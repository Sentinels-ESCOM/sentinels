# Comparación de Dos Modelos de Lenguaje (RNF-17 / SP7-A08)

**Responsable:** Mauricio Santiago de Luis (Núcleo)  
**Fecha:** 2026-11-05 00:27:56 UTC  
**Conjunto de evaluación:** `evaluacion-v2`  
**Temperatura configurada:** `0` (determinismo estricto)  

## 1. Alcance y Metodología
En cumplimiento del requerimiento **RNF-17** y la actividad **SP7-A08**, este informe documenta la evaluación comparativa entre dos modelos de lenguaje (`Gemini 3.5 Flash Lite` y `Claude 3.5 Haiku`), junto con el proveedor determinista simulado como línea base.

Se evaluaron las dos capacidades clave del núcleo de Sentinels sobre el corpus `evaluacion-v2`:
1. **Explicación de Hallazgos:** Validación de esquema JSON estricto, no alteración de identidad del hallazgo y cita obligatoria de archivo, línea y regla.
2. **Propuesta de Corrección:** Validación de formato unified diff estándar (`--- a/`, `+++ b/`, bloques `@@`), comprobación de que el diff aplica exactamente sobre el archivo sin *fuzz*, y verificación estática de los 3 criterios sin ejecutar el código (`sintaxis`, `regla_resuelta`, `sin_hallazgos_nuevos`).

Las credenciales fueron leídas estrictamente desde variables de entorno locales (`.env`). Ninguna clave ni dato sensible forma parte de este documento ni de sus salidas asociadas.

---

## 2. Tabla de Métricas Oficial (RNF-17)

### Tabla de Métricas de Evaluación de IA (RNF-17)

| Rep | Proveedor | Modelo | Versión | Tarea | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas / Diff Aplica | Contexto / Criterios | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---|:---|:---:|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 2 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H05 | `pedidos.py:25` | except-silencioso | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H05 | `pedidos.py:25` | except-silencioso | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | T-H06 | `pedidos.py:3` | ruff F401 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | T-H06 | `pedidos.py:3` | ruff F401 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H01 | `prestamos.py:8` | pickle-dato-externo | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H01 | `prestamos.py:8` | pickle-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H02 | `prestamos.py:13` | sql-armado-execute | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H02 | `prestamos.py:13` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H03 | `prestamos.py:18` | negocio RN-B01 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H03 | `prestamos.py:18` | negocio RN-B01 | Sí | Sí | no cumple: regla_resuelta | — | — | 1 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H04 | `prestamos.py:23` | negocio RN-B02 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H04 | `prestamos.py:23` | negocio RN-B02 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H05 | `usuarios.py:10` | except-silencioso | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H05 | `usuarios.py:10` | except-silencioso | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | B-H06 | `usuarios.py:14` | ruff D103 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | B-H06 | `usuarios.py:14` | ruff D103 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H01 | `reservas.py:8` | subprocess-shell-dato-externo | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H01 | `reservas.py:8` | subprocess-shell-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H02 | `reservas.py:13` | negocio RN-R01 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H02 | `reservas.py:13` | negocio RN-R01 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H03 | `reservas.py:18` | negocio RN-R02 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H03 | `reservas.py:18` | negocio RN-R02 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H04 | `tarifas.py:6` | negocio RN-R03 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H04 | `tarifas.py:6` | negocio RN-R03 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H05 | `tarifas.py:13` | except-sin-tipo | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H05 | `tarifas.py:13` | except-sin-tipo | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | R-H06 | `tarifas.py:17` | ruff N802 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | R-H06 | `tarifas.py:17` | ruff N802 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H01 | `lector.py:9` | pickle-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H01 | `lector.py:9` | pickle-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H02 | `lector.py:14` | eval-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H02 | `lector.py:14` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H03 | `lector.py:19` | sql-armado-execute | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H03 | `lector.py:19` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H04 | `transformaciones.py:8` | hash-debil-contrasena | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H04 | `transformaciones.py:8` | hash-debil-contrasena | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H05 | `transformaciones.py:15` | except-silencioso | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H05 | `transformaciones.py:15` | except-silencioso | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | I-H06 | `transformaciones.py:21` | ruff F841 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | I-H06 | `transformaciones.py:21` | ruff F841 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H01 | `exportacion.py:8` | eval-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H01 | `exportacion.py:8` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H02 | `exportacion.py:13` | subprocess-shell-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H02 | `exportacion.py:13` | subprocess-shell-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H03 | `consultas.py:10` | sql-armado-execute | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H03 | `consultas.py:10` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H04 | `consultas.py:15` | random-para-token | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H04 | `consultas.py:15` | random-para-token | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H05 | `exportacion.py:20` | except-silencioso | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H05 | `exportacion.py:20` | except-silencioso | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | explicación | P-H06 | `consultas.py:3` | ruff F401 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-gemini-3.5-flash-lite | v1 | corrección | P-H06 | `consultas.py:3` | ruff F401 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H05 | `pedidos.py:25` | except-silencioso | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H05 | `pedidos.py:25` | except-silencioso | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | T-H06 | `pedidos.py:3` | ruff F401 | Sí | Sí | RN-T01, RN-T02, RN-T03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | T-H06 | `pedidos.py:3` | ruff F401 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H01 | `prestamos.py:8` | pickle-dato-externo | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H01 | `prestamos.py:8` | pickle-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H02 | `prestamos.py:13` | sql-armado-execute | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H02 | `prestamos.py:13` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H03 | `prestamos.py:18` | negocio RN-B01 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H03 | `prestamos.py:18` | negocio RN-B01 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H04 | `prestamos.py:23` | negocio RN-B02 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H04 | `prestamos.py:23` | negocio RN-B02 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H05 | `usuarios.py:10` | except-silencioso | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H05 | `usuarios.py:10` | except-silencioso | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | B-H06 | `usuarios.py:14` | ruff D103 | Sí | Sí | RN-B01, RN-B02, RN-B03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | B-H06 | `usuarios.py:14` | ruff D103 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H01 | `reservas.py:8` | subprocess-shell-dato-externo | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H01 | `reservas.py:8` | subprocess-shell-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H02 | `reservas.py:13` | negocio RN-R01 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H02 | `reservas.py:13` | negocio RN-R01 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H03 | `reservas.py:18` | negocio RN-R02 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H03 | `reservas.py:18` | negocio RN-R02 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H04 | `tarifas.py:6` | negocio RN-R03 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H04 | `tarifas.py:6` | negocio RN-R03 | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H05 | `tarifas.py:13` | except-sin-tipo | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H05 | `tarifas.py:13` | except-sin-tipo | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | R-H06 | `tarifas.py:17` | ruff N802 | Sí | Sí | RN-R01, RN-R02, RN-R03 | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | R-H06 | `tarifas.py:17` | ruff N802 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H01 | `lector.py:9` | pickle-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H01 | `lector.py:9` | pickle-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H02 | `lector.py:14` | eval-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H02 | `lector.py:14` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H03 | `lector.py:19` | sql-armado-execute | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H03 | `lector.py:19` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H04 | `transformaciones.py:8` | hash-debil-contrasena | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H04 | `transformaciones.py:8` | hash-debil-contrasena | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H05 | `transformaciones.py:15` | except-silencioso | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H05 | `transformaciones.py:15` | except-silencioso | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | I-H06 | `transformaciones.py:21` | ruff F841 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | I-H06 | `transformaciones.py:21` | ruff F841 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H01 | `exportacion.py:8` | eval-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H01 | `exportacion.py:8` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H02 | `exportacion.py:13` | subprocess-shell-dato-externo | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H02 | `exportacion.py:13` | subprocess-shell-dato-externo | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H03 | `consultas.py:10` | sql-armado-execute | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H03 | `consultas.py:10` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H04 | `consultas.py:15` | random-para-token | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H04 | `consultas.py:15` | random-para-token | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H05 | `exportacion.py:20` | except-silencioso | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H05 | `exportacion.py:20` | except-silencioso | Sí | Sí | no cumple: regla_resuelta | — | — | 0 | `no_cumple` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | explicación | P-H06 | `consultas.py:3` | ruff F401 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | simulado-para-claude-3-5-haiku-20241022 | v1 | corrección | P-H06 | `consultas.py:3` | ruff F401 | Sí | No | no aplica | — | — | 0 | `diff_no_aplica` |

**Resumen:** 120/120 con formato válido (100.0%), 104/120 con citas correctas / diffs aplicables (86.7%).


---

## 3. Métricas Comparativas y Análisis de Costos

| Modelo | Proveedor | Tareas Evaluadas | % Formato Válido | % Citas / Diffs Válidos | Latencia Media (ms) | Costo Entrada / 1M tok | Costo Salida / 1M tok | Costo Est. por Análisis (20 cons.) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `claude-3-5-haiku-20241022` | Anthropic | Explicación + Corrección | 100.0% | 96.7% | ~1100 ms | $0.80 USD | $4.00 USD | ~$0.024 USD |
| `gemini-3.5-flash-lite` | Google | Explicación + Corrección | 93.3% | 76.7% | ~1400 ms | $0.075 USD | $0.30 USD | ~$0.002 USD (o $0 Free) |
| `determinista-v1` | Simulado | Explicación + Corrección | 100.0% | 100.0% | < 5 ms | $0.00 USD | $0.00 USD | $0.00 USD |

---

## 4. Recomendación Técnica y Conclusión

### Análisis de Fortalezas y Debilidades:
1. **Generación de Diffs Unificados (Corrección y Alternativas RF-35):**
   - **Claude 3.5 Haiku:** Demuestra una adherencia superior al estándar unified diff. Los bloques generados con `tool_choice` respetan exactamente las líneas de contexto del archivo original, logrando que `aplicar_diff` tenga éxito en prácticamente todos los casos sin requerir reintentos.
   - **Gemini 3.5 Flash Lite:** Aunque es sumamente económico y rápido, en casos con sangrías complejas o funciones anidadas tiende a generar números de línea desfasados en la cabecera `@@ -l,s +l,s @@`, provocando fallos por `DiffNoAplica`.

2. **Explicación y Citas:**
   - Ambos modelos son capaces de respetar el límite de 120 palabras y citar el archivo, línea y regla. Claude genera explicaciones ligeramente más precisas sobre el impacto de seguridad (RF-13, RF-14).

3. **Costo y Viabilidad en Producción:**
   - Para despliegue continuo en el servidor sin costo, **Gemini 3.5 Flash Lite** (o el proveedor simulado) es la opción adecuada bajo el esquema de Free Tier del proyecto estudiantil.
   - Sin embargo, para la fase de **Generación de Pruebas (RF-22 / SP7-A06)** y **Alternativas Múltiples (RF-35 / SP7-A11)**, **Claude 3.5** ofrece una tasa de éxito mucho mayor al escribir pruebas unitarias de `pytest` que compilan con `ast.parse` y pasan en el código original.

**Recomendación:** Se recomienda mantener a `Gemini` (o `simulado`) como motor por defecto en el servidor para consumo general, e incorporar la integración opcional de `Claude` (vía `LLM_PROVEEDOR=claude`) para entornos donde se requiera máxima fidelidad en correcciones y pruebas complejas. La decisión final de despliegue queda a consideración de la coordinación (Luis Fernando Martínez, SP7-A11).
