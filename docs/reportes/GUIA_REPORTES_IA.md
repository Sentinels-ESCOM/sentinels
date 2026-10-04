# Protocolo Operativo y Reglas para la IA — Reportes de Sprint

Este documento define las **reglas deterministas, el flujo de auditoría y los criterios de evaluación** que cualquier agente de inteligencia artificial (Claude, Antigravity, etc.) o desarrollador debe seguir para auditar el repositorio y generar los reportes individuales y globales del proyecto **Sentinels**.

---

## 1. Reglas Fundamentales y Filosofía del Proyecto

1. **Prioridad de la Verdad Técnica sobre el 100% Artificial:**
   * La profesora titular lo ratificó el 29 de septiembre: *«Prefiero ver un 0 % en una asignación que un 100 % que no es real»*.
   * La IA **nunca** debe inventar commits, pruebas ni fingir que una actividad está terminada si no hay evidencia verificable en el repositorio o en las herramientas oficiales del equipo (GitHub Projects).
2. **Criterio de Plazos y Fechas:**
   * Los sprints van formalmente de **martes a martes** (cierre a las 07:00 hrs).
   * Si una actividad asignada para el sábado a las 20:00 no está en `develop`, pero el sprint no ha concluido, su estado es **«En plazo»** o **«Pendiente en plazo»**, **NUNCA** «reprobada» ni «fuera de plazo».
3. **Privacidad y Seguridad Estricta (Tolerancia Cero):**
   * **NUNCA** incluir llaves API (`LLM_API_KEY`, Gemini, OpenAI, etc.), contraseñas de bases de datos, tokens de acceso ni correos personales reales en ningún reporte, código o captura.
   * La llave de Google AI Studio es gratuita, vive únicamente en el `.env` local de los encargados de IA (Mau y Sergio) y en las variables de entorno de producción administradas por DevOps (Valois/Fer).

---

## 2. Protocolo de Auditoría en 4 Pasos para la IA

Cuando el usuario pida auditar o generar reportes de un sprint $N$:

### Paso 1: Sincronización del Repositorio
```powershell
cd C:\Users\mauri\Desktop\Sentinel\sentinels
git fetch --all
git checkout develop
git pull origin develop
```

### Paso 2: Análisis de Ramas y Commits por Integrante
La IA debe ejecutar e inspeccionar:
1. Las ramas activas:
   ```powershell
   git branch -a
   ```
2. Los commits del sprint:
   ```powershell
   git log --all --oneline --since="<fecha_inicio>" --name-status
   ```
3. Los commits de cada autor buscando por nombre o usuario de GitHub (referenciados en `config/equipo.json`).

### Paso 3: Validación contra Entregables en Insumos
Verificar la existencia física y contenido de los entregables en:
* `docs/insumos/sprint-{NN}/`
* `docs/decisiones/` (para los ADRs arquitectónicos)
* `api/` y `web/` (para código ejecutable y pruebas)
* GitHub Projects (enlace en `docs/convenciones.md` para gestión de tableros)

### Paso 4: Determinación de Estados de Cumplimiento
* **`100 % (Completa)`**: Cumple con el archivo exacto solicitado, pasa pruebas o está integrado en `develop`.
* **`En plazo`**: Actividad en desarrollo antes del martes a las 07:00 hrs.
* **`0 % (No entregada)`**: Transcurrido el cierre del sprint sin insumo comprobable.

---

## 3. Estructura Obligatoria de los Documentos Generados

### A. Reportes Individuales (`.docx`)
Cada integrante requiere un archivo nombrado: `Sentinels_Sprint-{NN}_{ApellidoNombre}.docx`
1. **Encabezado y Metadatos:** Nombre del equipo, Nombre del integrante, Subequipo, Rol y Número de Sprint.
2. **Tabla de Actividades Asignadas:** Id de la tarea (ej. SP2-A08), Descripción formal, % de cumplimiento y Tag de evidencia (E1, E2...).
3. **Sección de Evidencias:**
   * Descripción técnica detallada citando commits, ramas, archivos y métricas.
   * **Recuadro formateado de llamada (Callout Placeholder):** Celda con fondo gris claro (`#F4F6F9`) y borde punteado en azul (`#1F497D`), con la instrucción:
     `[ PEGA AQUÍ TU CAPTURA DE PANTALLA: <TÍTULO DE LA EVIDENCIA> ]`
   * **Pie de figura sugerido:** *Figura X. <Explicación formal>*.
4. **Tabla de Planeación del Siguiente Sprint ($N+1$):**
   * Extraída directamente de la sección correspondiente en `config/sprints_catalogo.json` para el subequipo del integrante.

### B. Reporte Global (`.docx` y `.pdf`)
Nombrado: `reporte_global_sprint{NN}.docx` y `reporte_global_sprint{NN}.pdf`
1. **Portadilla Ejecutiva y Metadatos:** Corte de auditoría, enlace a repo y fecha límite.
2. **Resumen Ejecutivo:** Cuadro destacado resumiendo el estado del equipo y los hitos alcanzados.
3. **Métricas Consolidadas:** Ramas activas, total de commits, integrantes al 100% y entregables verificados.
4. **Mapeo de Ramas:** Tabla de correspondencia rama ➔ autor ➔ actividad ➔ estado.
5. **Análisis Detallado por Integrante (1 a 11):** Desglose individual de los 11 compañeros.
6. **Tabla Resumen de Cumplimiento Técnico:** Matriz comparativa con colores institucionales (Verde / Amarillo).
7. **Conclusiones de la Auditoría Técnica.**

---

## 4. Distribución Física de Archivos Generados

Los archivos de reporte generados para entrega del equipo deben ubicarse en:
```text
C:\Users\mauri\Desktop\Sentinel\sprint {N} Reportes/
├── reporte_global_sprint{N}.docx
├── reporte_global_sprint{N}.pdf
├── Sentinels_Sprint-{N}_Reporte_Global.docx
├── Flores Lopez Mariana/
│   └── Sentinels_Sprint-{N}_FloresLopez_Mariana.docx
├── Gonzalez Hernandez Diego/
│   └── Sentinels_Sprint-{N}_GonzalezHernandez_Diego.docx
├── Martinez Gonzalez Luis Fernando/
│   └── Sentinels_Sprint-{N}_MartinezGonzalez_LuisFernando.docx
... [y así para los 11 integrantes]
```

---

## 5. Instrucciones de Ejecución del Generador

El motor modular se ejecuta desde la raíz de `sentinels/` o `Sentinel/`:

```powershell
# Ejecución completa para un sprint (genera carpetas, DOCX individual, DOCX global y compila PDF)
python docs/reportes/generador_reportes.py --sprint 2

# Ejecución solo para un integrante
python docs/reportes/generador_reportes.py --sprint 2 --usuario "Santiago De Luis Mauricio"

# Ejecución solo del reporte global
python docs/reportes/generador_reportes.py --sprint 2 --solo-global
```
