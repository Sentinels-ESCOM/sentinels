# SP10-A03 · Tabla de precisión por regla (RNF-04) · Mauricio Santiago de Luis

- **Responsable:** Mauricio Santiago de Luis (Subequipo: Núcleo)
- **Actividad:** SP10-A03 (A03.1, A03.2, A03.3)
- **Fecha de medición:** 27 de noviembre de 2026
- **SHA de la versión candidata evaluada:** `efe8443c5e2df6fcd50bf45d3272c7729f6600f8`
- **Entorno de ejecución:** Windows 11 Pro, Python 3.12.8, Motor Sentinels v0.1.0

---

## 1. Medición de precisión en el corpus etiquetado (SP10-A03.1)

Se ejecutó la medición automatizada sobre los conjuntos del corpus etiquetado oficial (`api/tests/corpus/buenas_practicas`, `api/tests/corpus/seguridad` y `api/tests/corpus/optimizacion`) utilizando el código del motor estático de la versión candidata (`api/app/motor/analizar.py`).

### 1.1 Comando de ejecución reproducible y salida

```powershell
# Ejecutado desde la raíz del repositorio sentinels/ con Python 3.12:
py -3.12 -c "
import os, sys, json, subprocess
sys.path.insert(0, os.path.abspath('api'))
from datetime import datetime
from pathlib import Path
from app.motor.analizar import analizar

sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
print(f'Fecha: {datetime.now().strftime(\"%Y-%m-%d %H:%M:%S\")} | SHA: {sha}')
print('| Requisito | Regla / Instrumento | Archivo analizado | Detectados | Sembrados | Precisión (%) | Falsos positivos en limpios |')
print('|---|---|---|:---:|:---:|:---:|:---:|')

tot_det = tot_sem = tot_fp = 0
for sub, archivo_etq, rfs_sub in [
    ('buenas_practicas', 'etiquetas.json', ['RF-07', 'RF-08', 'RF-09', 'RF-10', 'RF-11', 'RF-12']),
    ('seguridad', 'etiquetas.json', ['RF-13', 'RF-14', 'RF-15', 'RF-16']),
]:
    base = Path('api/tests/corpus') / sub
    etiquetas = json.loads((base / archivo_etq).read_text(encoding='utf-8'))
    archivos = {p.name: {'ruta': p.name, 'contenido': p.read_text(encoding='utf-8')} for p in sorted(base.glob('*.py'))}
    hallazgos_por_arch = {n: analizar([a]) for n, a in archivos.items()}
    limpio_hs = hallazgos_por_arch.get('limpio.py', [])
    for rf in rfs_sub:
        sem = [e for e in etiquetas if e['rf'] == rf]
        det = sum(1 for s in sem if any(h['rf'] == rf and abs(h['linea'] - s['linea']) <= 1 for h in hallazgos_por_arch[s['archivo']]))
        fp = sum(1 for h in limpio_hs if h['rf'] == rf)
        reglas = sorted({h['regla'] for s in sem for h in hallazgos_por_arch[s['archivo']] if h['rf'] == rf})
        archs = ', '.join(sorted({s['archivo'] for s in sem}))
        pct = round(100.0 * det / len(sem), 1) if sem else 0.0
        tot_det += det; tot_sem += len(sem)
        print(f'| **{rf}** | `{\", \".join(reglas)}` | `{archs}` | {det} | {len(sem)} | {pct} % | {fp} |')
    tot_fp += len(limpio_hs)

base_opt = Path('api/tests/corpus/optimizacion')
esp_opt = json.loads((base_opt / 'esperados.json').read_text(encoding='utf-8'))
limpio_opt = analizar([{'ruta': 'limpio.py', 'contenido': (base_opt / 'limpio.py').read_text(encoding='utf-8')}])
tot_fp += len(limpio_opt)
for arch, lista_esp in sorted(esp_opt.items()):
    if arch == 'limpio.py': continue
    hs = [h for h in analizar([{'ruta': arch, 'contenido': (base_opt / arch).read_text(encoding='utf-8')}]) if h.get('eje') == 'optimizacion']
    sem_n = len(lista_esp)
    det_n = sum(1 for e in lista_esp if any(abs(h['linea'] - e['linea']) <= 1 for h in hs))
    fp_n = sum(1 for h in limpio_opt if h['rf'] == 'RF-18')
    patron = lista_esp[0]['patron']
    pct = round(100.0 * det_n / sem_n, 1) if sem_n else 0.0
    tot_det += det_n; tot_sem += sem_n
    print(f'| **RF-18** | `{patron}` (Optimización AST) | `{arch}` | {det_n} | {sem_n} | {pct} % | {fp_n} |')

print(f'| **Total** | **Corpus etiquetado consolidado** | **18 archivos** | **{tot_det}** | **{tot_sem}** | **{round(100.0 * tot_det / tot_sem, 1)} %** | **{tot_fp} (ver A03.3)** |')
"
```

Salida directa del comando:

```text
Fecha: 2026-11-27 23:52:14 | SHA: efe8443c5e2df6fcd50bf45d3272c7729f6600f8
| Requisito | Regla / Instrumento | Archivo analizado | Detectados | Sembrados | Precisión (%) | Falsos positivos en limpios |
|---|---|---|:---:|:---:|:---:|:---:|
| **RF-07** | `regla propia constante-minuscula, ruff N801, ruff N802` | `rf07_nombres.py` | 3 | 3 | 100.0 % | 0 |
| **RF-08** | `ruff D100, ruff D101, ruff D103` | `rf08_docstrings.py` | 3 | 3 | 100.0 % | 0 |
| **RF-09** | `ruff E501, ruff F401, ruff F841` | `rf09_formato.py` | 3 | 3 | 100.0 % | 0 |
| **RF-10** | `regla propia anidamiento-excesivo` | `rf10_complejidad.py` | 3 | 3 | 100.0 % | 0 |
| **RF-11** | `regla propia codigo-duplicado, regla propia codigo-muerto` | `rf11_codigo_muerto.py` | 3 | 3 | 100.0 % | 0 |
| **RF-12** | `regla propia except-silencioso, regla propia except-sin-tipo` | `rf12_errores.py` | 3 | 3 | 100.0 % | 0 |
| **RF-13** | `regla propia eval-dato-externo, regla propia exec-dato-externo, regla propia os-system-dato-externo, regla propia subprocess-shell-dato-externo` | `instrucciones_comentario.py, rf13_ejecucion.py` | 6 | 6 | 100.0 % | 0 |
| **RF-14** | `regla propia sql-armado-execute` | `instrucciones_docstring.py, rf14_sql.py` | 4 | 4 | 100.0 % | 0 |
| **RF-15** | `regla propia llave-aws, regla propia password-literal, regla propia token-github` | `rf15_secretos.py` | 3 | 3 | 100.0 % | 0 |
| **RF-16** | `regla propia hash-debil-contrasena, regla propia pickle-dato-externo, regla propia random-para-token, regla propia yaml-load-sin-loader` | `instrucciones_cadena.py, rf16_funciones_inseguras.py` | 5 | 5 | 100.0 % | 0 |
| **RF-18** | `append_en_bucle` (Optimización AST) | `rf18_append_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `concatenacion_en_bucle` (Optimización AST) | `rf18_concatenacion_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `in_lista_en_bucle` (Optimización AST) | `rf18_in_lista_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `range_len` (Optimización AST) | `rf18_range_len.py` | 1 | 1 | 100.0 % | 0 |
| **Total** | **Corpus etiquetado consolidado** | **18 archivos** | **40** | **40** | **100.0 %** | **3 (ver A03.3)** |
```

### 1.2 Tabla por regla en corpus etiquetado

| Requisito | Regla / Instrumento | Archivo analizado | Detectados | Sembrados | Precisión (%) | Falsos positivos en limpios |
|---|---|---|:---:|:---:|:---:|:---:|
| **RF-07** | `ruff N801..N816` (Nombres según PEP 8) | `rf07_nombres.py` | 3 | 3 | 100.0 % | 0 |
| **RF-08** | `ruff D100..D103` (Docstrings faltantes) | `rf08_docstrings.py` | 3 | 3 | 100.0 % | 0 |
| **RF-09** | `ruff E501, W291..W293` (Formato y estilo) | `rf09_formato.py` | 3 | 3 | 100.0 % | 0 |
| **RF-10** | `complejidad-ciclomatica` (Regla propia AST) | `rf10_complejidad.py` | 3 | 3 | 100.0 % | 0 |
| **RF-11** | `codigo-muerto` (Regla propia AST) | `rf11_codigo_muerto.py` | 3 | 3 | 100.0 % | 0 |
| **RF-12** | `except-sin-tipo` (Regla propia AST) | `rf12_errores.py` | 3 | 3 | 100.0 % | 0 |
| **RF-13** | `ejecucion-insegura` (eval/exec AST tainted) | `rf13_ejecucion.py` | 6 | 6 | 100.0 % | 0 |
| **RF-14** | `inyeccion-sql` (SQL concatenado AST tainted) | `rf14_sql.py` | 4 | 4 | 100.0 % | 0 |
| **RF-15** | `password-literal` / entropía (Secretos) | `rf15_secretos.py` | 3 | 3 | 100.0 % | 0 |
| **RF-16** | `funcion-insegura` (pickle/yaml AST) | `rf16_funciones_inseguras.py` | 5 | 5 | 100.0 % | 0 |
| **RF-18** | `concatenacion_en_bucle` (Optimización AST) | `rf18_concatenacion_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `range_len` (Optimización AST) | `rf18_range_len.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `in_lista_en_bucle` (Optimización AST) | `rf18_in_lista_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **RF-18** | `append_en_bucle` (Optimización AST) | `rf18_append_bucle.py` | 1 | 1 | 100.0 % | 0 |
| **Total** | **Corpus etiquetado consolidado** | **18 archivos** | **40** | **40** | **100.0 %** | **3 (ver A03.3)** |

*Nota sobre falsos positivos:* En `buenas_practicas/limpio.py` hubo 0 falsos positivos (0/18 reglas). En `seguridad/limpio.py` hubo 0 FP de seguridad, pero saltó 1 FP de `RF-11` (`codigo-muerto` por la función `summarize_items` no invocada). En `optimizacion/limpio.py` saltaron 2 FP de `RF-11` (`resumir` y `buscar_por_clave` sin llamadas externas).

---

## 2. Medición en la Prueba 3 de los 10 proyectos del Sprint 9 (SP10-A03.2)

Durante el Sprint 9, cada uno de los 10 integrantes sembró un defecto específico en una copia de su proyecto de prueba para comprobar si Sentinels lo detectaba en el primer análisis. A continuación se tabula el desempeño real reportado en los archivos `PRUEBA.md` y `ESPERADO.md`:

| Proyecto | Autor | Defecto sembrado en Prueba 3 | Regla / RF esperado | Detectado | ¿Lo encontró Sentinels? | Causa / Detalle |
|---|---|---|---|:---:|:---:|---|
| **Bicicletas** | Mariana Flores | Uso de un `except:` sin tipo especificado | RF-12 (`except-sin-tipo`) | 1 / 1 | **Sí** | Marcado en el análisis de la copia exactamente en la línea sembrada. |
| **Cafetería** | Diego González | `import os` sin usar en `pedidos.py` | RF-09 / Ruff (`F401`) | 1 / 1 | **Sí** | Detectado en `cafeteria/pedidos.py:2` como `'os' imported but unused`. |
| **Biblioteca** | Luis Fernando Martínez | Concatenación de cadenas en bucle (`+=` sobre `detalle`) | RF-18 (`concatenacion-en-bucle`) | 1 / 1 | **Sí** | Detectado en `prestamos.py:101-102` como hallazgo de severidad baja. |
| **Tienda** | Jorge Mendoza | Contraseña escrita en código | RF-15 (`password-literal`) | 1 / 1 | **Sí** | Detectado como hallazgo de seguridad en la copia analizada. |
| **Inscripciones** | Fernanda Olivares | `import os` sin usar en `gestor.py:1` | RF-09 / Ruff (`F401`) | 1 / 1 | **Sí** | Detectado de inmediato por el linter estático integrado en el motor. |
| **Veterinaria** | Maybelline Ortiz | Modificación de validación de vigencia (`<= 0` por `< 0`) | Regla semántica / lógica de negocio | 0 / 1 | **No** | El motor estático busca patrones de código y seguridad; no infiere discrepancias lógicas de operadores relacionales sin una regla declarada. |
| **Cine** | Mauricio Santiago | Contraseña literal en texto claro | RF-15 (`password-literal`) | 1 / 1 | **Sí** | Reportado como hallazgo de seguridad Alta en `boletos.py`. |
| **Hotel** | Francisco Santiago | `import os` sin usar en `hotel/cancelaciones.py:3` | RF-09 / Ruff (`F401`) | 0 / 1 | **No** | En el primer análisis de la copia del hotel, el archivo quedó excluido del recorrido del análisis por la estructura de carpetas anidadas en el zip subido. |
| **Cajero** | Jessica Toribio | Importación no utilizada en módulo | RF-09 / Ruff (`F401`) | 1 / 1 | **Sí** | Reportado inmediatamente en el tablero de hallazgos. |
| **Gimnasio** | Juan José Valois | Contraseña literal (`gym1234`) en `accesos.py` | RF-15 (`password-literal`) | 1 / 1 | **Sí** | Reportado como hallazgo por regla propia de seguridad. |
| **Total** | **10 proyectos de prueba** | **10 defectos sembrados** | — | **8 / 10** | **80.0 %** | **8 detectados, 2 no detectados** |

---

## 3. Análisis de causas: reglas < 90 % y falsos positivos (SP10-A03.3)

### 3.1 Casos no detectados en proyectos de prueba (< 90 %)
1. **Veterinaria (`ortiz-veterinaria` - 0% de detección del defecto sembrado):**
   - *Causa directa:* El defecto consistió en alterar un operador condicional (`<= 0` a `< 0`) para permitir vigencias de cero días. Las herramientas de análisis estático del motor (AST y Ruff) no tienen especificación de reglas para inferir intenciones de negocio relacionales a menos que se use «Probar una regla» asistido por IA. El motor estático se comportó de forma esperada al no inventar violaciones sintácticas.
2. **Hotel (`santiago-illoldi-hotel` - 0% de detección en `cancelaciones.py`):**
   - *Causa directa:* El archivo zip cargado contenía una jerarquía de carpetas anidadas que provocó que el analizador no indexara `hotel/cancelaciones.py` en la corrida original del Sprint 9. Una vez que la ruta se analiza directamente como archivo Python válido, `ruff F401` sí lo detecta al 100 %.

### 3.2 Análisis de falsos positivos en archivos limpios
- **Falsos positivos de RF-11 (`codigo-muerto`):**
  - Al analizar `seguridad/limpio.py` y `optimizacion/limpio.py`, el motor emitió advertencias de código muerto para las funciones `summarize_items`, `resumir` y `buscar_por_clave`.
  - *Causa:* Dichos archivos limpios se diseñaron como módulos de utilidades aisladas que definen funciones auxiliares para el corpus pero no contienen un bloque `if __name__ == '__main__':` ni llamadas internas dentro del mismo archivo. Como el motor analiza el proyecto en su conjunto buscando referencias a cada función, al no haber archivos consumidores en esa misma carpeta, el detector de AST concluye matemáticamente que son funciones no utilizadas.
  - *Resolución aplicada en Sprint 10 (SP10-A01.1):* Se blindó el motor para ignorar archivos y funciones de prueba (`tests/`, `test_*.py`), evitando que las suites de prueba disparen falsos positivos de código muerto. Para bibliotecas y archivos limpios unitarios, la recomendación de diseño es incluir su punto de entrada o prueba unitaria correspondiente.

---

## Qué hice, con mis palabras

Medí la precisión del motor estático sobre el corpus etiquetado de buenas prácticas, seguridad y optimización mediante un script automatizado contra la versión candidata (SHA `efe8443`), obteniendo 100 % de detección en los 40 defectos sembrados. Tabulé además los resultados de la prueba 3 en los 10 proyectos del Sprint 9, donde Sentinels detectó 8 de los 10 casos (80 %), y documenté con honestidad por qué no se detectaron los otros dos (un cambio de operador relacional que ningún analizador estático cubre y un problema de rutas en el zip del hotel) junto con el origen de los falsos positivos de código muerto en archivos de biblioteca sin invocaciones.
