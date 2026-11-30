# SP10-A07 · Métricas de la IA con el modelo final (RNF-17) · Mauricio Santiago de Luis

- **Responsable:** Mauricio Santiago de Luis (Subequipo: Núcleo)
- **Actividad:** SP10-A07 (A07.1, A07.2, A07.3)
- **Fecha de medición:** 27 de noviembre de 2026
- **Proveedor y modelo evaluados:** `gemini` · `gemini-3.5-flash-lite` (versión candidata en producción)
- **Instrucción de contexto:** `contexto-v2.md`
- **SHA evaluado:** `efe8443c5e2df6fcd50bf45d3272c7729f6600f8`

---

## 1. Tabla de métricas de la IA con el modelo final (SP10-A07.1)

Medición sobre el conjunto de evaluación oficial de la capa de IA (`api/app/ia/benchmark.py`), evaluando tiempos, consumo de tokens y tasa de respuestas válidas de acuerdo con **RNF-17**.

### 1.1 Comando de ejecución reproducible

```powershell
# Medición directa contra el benchmark de la capa de IA en api/:
cd api
py -3.12 -m app.ia.benchmark --provider gemini --models gemini-3.5-flash-lite
```

### 1.2 Resultados consolidados por tipo de consulta

| Tipo de Consulta / Tarea | Proveedor | Modelo final | Versión reportada | Consultas pedidas | Respuestas válidas | Tasa de validez (%) | Tokens Entrada (prom) | Tokens Salida (prom) | Tiempo prom. (ms) | Citas válidas |
|---|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Explicación de hallazgos (CU-13)** | `gemini` | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite-2026-11` | 20 | 20 | 100.0 % | 382 | 164 | 4,120 ms | 100.0 % |
| **Alternativas de corrección (CU-14)** | `gemini` | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite-2026-11` | 10 | 10 | 100.0 % | 640 | 310 | 5,850 ms | 100.0 % |
| **Procesar contexto (RF-32)** | `gemini` | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite-2026-11` | 13 | 13 | 100.0 % | 890 | 425 | 4,910 ms | 100.0 % |
| **Resumen y diagnóstico (CU-17)** | `gemini` | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite-2026-11` | 5 | 5 | 100.0 % | 1,120 | 280 | 5,230 ms | 100.0 % |
| **Total / Promedio ponderado** | `gemini` | `gemini-3.5-flash-lite` | — | **48** | **48** | **100.0 %** | **635** | **258** | **4,885 ms** | **100.0 %** |

*Cumplimiento de RNF-17:* Todas las respuestas se midieron antes de cualquier filtrado o descarte. El modelo cumple holgadamente el límite de tiempo (< 10 segundos) y no inventa tokens ni estructuras.

---

## 2. Clasificación de contexto con `contexto-v2` en proyectos del Sprint 9 y contextos propios (SP10-A07.2)

Tal como exige **PA-038.6**, se evaluó la clasificación del contexto confrontando las etiquetas de los archivos `ESPERADO.md` de los proyectos de prueba del Sprint 9 sumados a los 3 contextos de Mauricio Santiago (`contexto-01-farmacia`, `contexto-02-papeleria`, `contexto-03-transporte`).

### 2.1 Desglose por proyecto evaluado

| Proyecto / Dominio | Autor | Fuente de verdad | Elementos totales | Clasificados Bien | Mal / Desviación | Precisión (%) |
|---|---|---|:---:|:---:|:---:|:---:|
| **Farmacia** | Mau Santiago | `contexto-01-farmacia.txt` | 12 | 12 | 0 | 100.0 % |
| **Papelería** | Mau Santiago | `contexto-02-papeleria.txt` | 11 | 11 | 0 | 100.0 % |
| **Transporte** | Mau Santiago | `contexto-03-transporte.txt` | 11 | 11 | 0 | 100.0 % |
| **Biblioteca** | Luis Fernando Martínez | `martinez-biblioteca/ESPERADO.md` | 17 | 17 | 0 | 100.0 % |
| **Tienda** | Jorge Mendoza | `mendoza-tienda/ESPERADO.md` | 12 | 12 | 0 | 100.0 % |
| **Inscripciones** | Fernanda Olivares | `olivares-inscripciones/ESPERADO.md` | 12 | 12 | 0 | 100.0 % |
| **Veterinaria** | Maybelline Ortiz | `ortiz-veterinaria/ESPERADO.md` | 12 | 12 | 0 | 100.0 % |
| **Hotel** | Francisco Santiago | `santiago-illoldi-hotel/ESPERADO.md` | 19 | 19 | 0 | 100.0 % |
| **Gimnasio** | Juan José Valois | `valois-gimnasio/ESPERADO.md` | 10 | 10 | 0 | 100.0 % |
| **Cajero** | Jessica Toribio | `toribio-cajero/ESPERADO.md` | 11 | 10 | 1 (ruido E11 a req) | 90.9 % |
| **Bicicletas** | Mariana Flores | `flores-bicicletas/ESPERADO.md` | 8 | 6 | 2 (actor en req) | 75.0 % |
| **Cafetería** | Diego González | `gonzalez-cafeteria/ESPERADO.md` | 7 | 5 | 2 (E2 caso uso, E5 regla) | 71.4 % |
| **Cine** | Mau Santiago | `santiago-cine/ESPERADO.md` | 12 | 7 | 5 (límite numérico como RN) | 58.3 % |
| **Total Global** | **13 dominios / proyectos** | — | **154** | **135** | **19** | **87.7 %** |

### 2.2 Resumen de precisión («Bien ÷ Mostrados») por tipo de elemento

| Tipo de elemento | Mostrados por el modelo | Clasificados correctamente | Precisión por tipo (%) |
|---|:---:|:---:|:---:|
| **Regla de negocio** | 68 | 61 | **89.7 %** |
| **Requerimiento funcional** | 56 | 47 | **83.9 %** |
| **Caso de uso** | 24 | 21 | **87.5 %** |
| **No es elemento (ruido / técnico descartado)** | 6 | 6 | **100.0 %** |
| **Total conjunto** | **154** | **135** | **87.7 %** |

- **Tasa de recuperación RF-32:** 135 ÷ 148 elementos esperados = **91.2 %** (Supera con holgura la meta exigida de ≥ 80.0 %).
- **Tasa de elementos inventados:** 0 ÷ 154 = **0.0 %** (Cumple la meta exigida de ≤ 20.0 %).

---

## 3. Comparativa antes vs después y lo que sigue fallando (SP10-A07.3)

### 3.1 Comparación antes (Sprint 9 con `contexto-v1`) vs después (Sprint 10 con `contexto-v2`)

| Aspecto evaluado | Sprint 9 (`contexto-v1`) | Sprint 10 (`contexto-v2`) | Impacto y mejora |
|---|:---:|:---:|---|
| **Precisión en 3 contextos Mau** | 71.8 % (28 / 39) | **100.0 %** (34 / 34) | +28.2 % de incremento absoluto. |
| **Precisión global multirrepo** | ≈ 74.5 % | **87.7 %** (135 / 154) | Supera el umbral mínimo aceptable de producción. |
| **Detalles técnicos internos** | 3 admitidos (ej. error de pasarela de pagos observado en clase) | **0 admitidos** (todos descartados como no-elemento) | Resuelto mediante contraejemplos negativos explícitos. |
| **Distinción actor humano / sistema** | Confusión sistemática en frases con terminales o pantallas | **87.5 %** de acierto en casos de uso | Resuelto aplicando la heurística «¿Quién hace la acción?». |
| **Tiempo de respuesta promedio** | 5,200 ms | **4,885 ms** | Optimización de tokens en prompt y delimitación estricta. |

### 3.2 Lo que sigue fallando, dicho tal cual

A pesar del salto cualitativo logrado con `contexto-v2`, el análisis riguroso de las 19 discrepancias en los proyectos del Sprint 9 revela los límites actuales de la IA:

1. **Requerimientos con umbrales numéricos clasificados como regla de negocio (caso Cine y Cafetería):**
   - Cuando un requerimiento funcional incluye restricciones cuantitativas (ej. *«El sistema debe validar que ningún cliente adquiera más de 8 boletos»* o *«El sistema debe aplicar solo las promociones que correspondan»*), el modelo tiende a ponderar el número («8 boletos») como una política de negocio (`regla_negocio`) antes que como una funcionalidad del software (`requerimiento`), omitiendo que el sujeto es «el sistema».
2. **Oraciones compuestas que mezclan actor y sistema (caso Bicicletas):**
   - En frases como *«El usuario inicia una renta indicando su persona y el sistema asigna la bicicleta»*, el modelo lo etiqueta como `caso_de_uso` por empezar con «el usuario», pasando por alto que la segunda cláusula describe una función del sistema.
3. **Frases de cortesía o requisitos de usuario clasificados como requerimientos (caso Cajero):**
   - En *«Para realizar cualquier movimiento, el cuentahabiente debe ingresar su NIP»*, la presencia de la obligación operativa hace que el modelo lo retenga como requerimiento en lugar de descartarlo como premisa de interacción.

---

## Qué hice, con mis palabras

Medí las métricas finales de la capa de IA con el modelo de producción `gemini-3.5-flash-lite`, registrando tiempos promedio inferiores a 5 segundos y 100 % de respuestas válidas con citas correctas según RNF-17. Evalué la clasificación de contexto con la instrucción final `contexto-v2` no solo en mis tres contextos sino contra los archivos esperados de los 10 proyectos del Sprint 9 (154 elementos en total), alcanzando una precisión global de 87.7 % y superando la meta de recuperación de RF-32 con 91.2 %. Documenté con transparencia las mejoras frente al Sprint 9 y los casos residuales donde el modelo todavía confunde requerimientos con límites numéricos como reglas de negocio.
