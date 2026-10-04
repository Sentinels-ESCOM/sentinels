# -*- coding: utf-8 -*-
"""
Generador de reportes del Sprint 2 — Proyecto Sentinels
========================================================
Genera:
  1. reporte_global_sprint2.tex  → compilar con pdflatex
  2. 11 archivos .docx individuales (uno por integrante) con formato profesional
     y cajas de llamada estilizadas (placeholders) para facilitar el pegado
     directo de capturas de evidencia.
  3. Organización automática en la carpeta 'sprint 2 Reportes/' con una
     subcarpeta por integrante y su archivo DOCX respectivo.

Dependencias: pip install python-docx
"""

import os
import shutil
import subprocess
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Rutas relativas calculadas dinámicamente
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Detectar si estamos en sentinels/docs/reportes o en reportes/sprint-02
if os.path.basename(os.path.dirname(SCRIPT_DIR)) == "docs":
    REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
    WORKSPACE_ROOT = os.path.abspath(os.path.join(REPO_ROOT, ".."))
else:
    WORKSPACE_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
    REPO_ROOT = os.path.join(WORKSPACE_ROOT, "sentinels")

OUTPUT_DIR = os.path.join(WORKSPACE_ROOT, "reportes", "sprint-02")
ROOT_DIR = WORKSPACE_ROOT
SPRINT2_REPORTES_DIR = os.path.join(WORKSPACE_ROOT, "sprint 2 Reportes")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────────────
# DATOS DE LOS 11 INTEGRANTES CON AUDITORÍA AL 3-OCTUBRE
# ──────────────────────────────────────────────────────────────────────

INTEGRANTES = [
    {
        "nombre": "Santiago De Luis Mauricio",
        "carpeta_nombre": "Santiago De Luis Mauricio",
        "apellido_archivo": "SantiagoDeLuis_Mauricio",
        "subequipo": "Núcleo (motor de análisis, IA, datos e infraestructura)",
        "rol": "integrante",
        "github": "Maurisantiagol",
        "promedio_texto": "100 % (Todas las actividades y entregas complementarias completadas)",
        "actividades": [
            {
                "id": "SP2-A08",
                "desc": "Capa de abstracción del proveedor de IA en api/app/ia/ con proveedor simulado y Gemini",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A10",
                "desc": "Registro de decisión arquitectónica (ADR-0005-proveedor-llm.md) y comparativa de modelos",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y trazabilidad en el repositorio",
                "pct": "100 %",
                "evidencia": "E3",
            },
            {
                "id": "SP2-EXTRA",
                "desc": "Diseño, desarrollo y automatización del sistema de reportes individuales (.docx) y reporte global (.tex/.pdf) para los 11 integrantes de Sentinels",
                "pct": "100 %",
                "evidencia": "E4",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Capa del proveedor de IA en api/app/ia/ y pruebas automatizadas",
                "texto": (
                    "Rama feat/nucleo/ia-proveedor (12 commits): Implementación modular de la capa de IA en api/app/ia/ "
                    "con interfaz abstracta (provider.py), proveedor simulado determinista (simulated.py) y cliente para "
                    "Google Gemini (gemini.py). Validación estricta con Pydantic contra explanation.schema.json, "
                    "control de presupuesto por análisis (5,120 tokens máximos), timeout HTTP de 30 segundos y fallback a "
                    "aviso estático ante falta de conectividad sin interrumpir el servicio (RNF-12). Suite de 31 pruebas "
                    "unitarias pasando en verde con pytest (sin red y sin llave API expuesta). Insumo en santiago-ia-proveedor.md "
                    "y carpeta santiago-evidencias-ia/ con comparativa, diagnóstico y consulta manual reproducible."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: 31 pruebas pytest pasando en api/ y consulta real a Gemini ]",
                "caption": "Figura 1. Ejecución de 31 pruebas unitarias pytest pasando en api/ y consulta real a Gemini Flash-Lite con control de presupuesto.",
            },
            {
                "tag": "E2",
                "titulo": "ADR-0005: Decisión del proveedor y modelo de lenguaje",
                "texto": (
                    "docs/decisiones/ADR-0005-proveedor-llm.md: Selección de Gemini 3.5 Flash-Lite como proveedor provisional, "
                    "sustentada mediante prueba comparativa real sobre los 5 defectos del corpus-v0 (10/10 respuestas válidas), "
                    "temperatura 0, documentación de límites operativos del nivel gratuito (15 RPM, 1,500 RPD) y estimación de "
                    "costo de $0.00 USD para el alcance del prototipo, incorporando los resultados de la encuesta de equipo."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Documento ADR-0005-proveedor-llm.md y tabla comparativa de modelos ]",
                "caption": "Figura 2. Registro de decisión arquitectónica ADR-0005 con selección fundamentada de Gemini Flash-Lite y benchmark comparativo.",
            },
            {
                "tag": "E3",
                "titulo": "Reporte individual del Sprint 2 y entrega en Teams",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega institucional en Teams, "
                    "con registro confirmado en docs/equipo.md y sincronización completa con la rama develop."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Reporte individual entregado y commit en develop ]",
                "caption": "Figura 3. Evidencia de reporte individual del Sprint 2 y trazabilidad en el repositorio.",
            },
            {
                "tag": "E4",
                "titulo": "Infraestructura y automatización de reportes de Sprint para los 11 integrantes",
                "texto": (
                    "Contribución de soporte y tooling para todo el equipo Sentinels: Mauricio Santiago De Luis diseñó, "
                    "desarrolló y automatizó la suite de generación de reportes individuales (generar_reportes.py) en formato "
                    ".docx con diseño estandarizado y recuadros de captura de evidencia para los 11 integrantes, así como el "
                    "reporte técnico global en LaTeX (reporte_global_sprint2.tex) compilado a PDF, estructurando los entregables "
                    "en la carpeta 'sprint 2 Reportes/' para simplificar la entrega de cada compañero."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Script generar_reportes.py, carpetas generadas y PDF global ]",
                "caption": "Figura 4. Pipeline automatizado de generación de reportes individuales y reporte global en PDF para el equipo.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A04", "desc": "Validación de archivos de entrada y rechazo de zips maliciosos", "resp": "Núcleo"},
            {"id": "SP3-A07", "desc": "Procesamiento del contexto en lenguaje natural con el modelo (RF-32)", "resp": "Núcleo"},
            {"id": "SP3-A08", "desc": "Registro de consultas al LLM (tokens, cuota diaria y consentimiento RN-09)", "resp": "Núcleo"},
        ],
    },
    {
        "nombre": "Martínez González Luis Fernando",
        "carpeta_nombre": "Martinez Gonzalez Luis Fernando",
        "apellido_archivo": "MartinezGonzalez_LuisFernando",
        "subequipo": "Núcleo (motor de análisis, IA, datos e infraestructura)",
        "rol": "líder del proyecto",
        "github": "luisfernandomtzg",
        "promedio_texto": "100 % (Actividades técnicas, de especificación y coordinación completadas)",
        "actividades": [
            {
                "id": "SP2-A06",
                "desc": "Lista cerrada de reglas de análisis estático ratificada con la profesora",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A11",
                "desc": "Especificación de los requerimientos de IA (entradas, salidas, esquema y medición)",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A23",
                "desc": "Integración, ensamble y revisión del documento formal del Sprint 2",
                "pct": "100 %",
                "evidencia": "E3",
            },
            {
                "id": "SP2-A24",
                "desc": "Gobernanza de repositorio, integración de Pull Requests en develop y reporte de liderazgo",
                "pct": "100 %",
                "evidencia": "E4",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Ratificación de reglas de buenas prácticas con la profesora",
                "texto": (
                    "Ratificación presencial de la lista cerrada de reglas de buenas prácticas y seguridad (RF-07 a RF-18) "
                    "con la profesora en la sesión del 29 de septiembre; definición de directrices operativas en "
                    "docs/insumos/sprint-02/LEEME.md y en la sección correspondiente del borrador general."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Sección de reglas ratificadas en el documento borrador o LEEME.md ]",
                "caption": "Figura 1. Aprobación y especificación de la lista cerrada de reglas de análisis estático (RF-07 a RF-18).",
            },
            {
                "tag": "E2",
                "titulo": "Especificación formal de requerimientos de la capa de IA",
                "texto": (
                    "Redacción técnica de la sección 'Capa de inteligencia artificial y validación' en el borrador general: "
                    "definición del flujo de procesamiento, tabla de pasos de intercambio entre el sistema y el LLM, "
                    "mecanismos de validación sintáctica mediante esquema JSON y métricas de evaluación objetiva."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Sección de requerimientos de IA en el documento borrador ]",
                "caption": "Figura 2. Especificación técnica de la capa de IA: flujo de datos, esquema de respuesta y métricas.",
            },
            {
                "tag": "E3",
                "titulo": "Integración y estructuración editorial del documento del Sprint 2",
                "texto": (
                    "Ensamble editorial y estructuración integral del documento de entrega formal del Sprint 2 "
                    "(Sentinels_Sprint-02_Documento-BORRADOR.pdf), consolidando los insumos provistos por los subequipos "
                    "de Núcleo, Plataforma y Análisis y Documentación bajo una sola voz institucional."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Portada, índice y capítulos del documento ensamblado ]",
                "caption": "Figura 3. Documento general del Sprint 2 ensamblado y estructurado para revisión técnica.",
            },
            {
                "tag": "E4",
                "titulo": "Coordinación técnica del proyecto y gestión de ramas en GitHub",
                "texto": (
                    "Gobernanza activa del repositorio github.com/luisfernandomtzg/sentinels: revisión técnica, resolución "
                    "de dependencias y merge de Pull Requests a develop (commits de merge de SP2-A07, SP2-A12, SP1-A22, "
                    "reasignación de SP2-A05 a Yorch y sincronización de entregables de IA), calibración del calendario y reporte individual."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Historial de commits y PRs integrados en develop en GitHub ]",
                "caption": "Figura 4. Trazabilidad de merges, resolución de PRs y coordinación en la rama develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-COORD", "desc": "Planeación, calibración y asignación de actividades del Sprint 3", "resp": "Coordinación"},
            {"id": "SP3-A04", "desc": "Validación de archivos de entrada y rechazo de zips maliciosos", "resp": "Núcleo"},
            {"id": "SP3-A07", "desc": "Procesamiento del contexto en lenguaje natural con el modelo (RF-32)", "resp": "Núcleo"},
        ],
    },
    {
        "nombre": "González Hernández Diego",
        "carpeta_nombre": "Gonzalez Hernandez Diego",
        "apellido_archivo": "GonzalezHernandez_Diego",
        "subequipo": "Plataforma (web, API, CI/CD y despliegue)",
        "rol": "integrante",
        "github": "Diegod1234",
        "promedio_texto": "100 % (Actividades del sprint y tablero de gestión completados al 100%)",
        "actividades": [
            {
                "id": "SP2-A15",
                "desc": "Tablero de planeación y seguimiento del Sprint 2 en GitHub Projects con actividades por persona",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A16",
                "desc": "Wireframes de baja fidelidad para las pantallas de IA (consentimiento, contexto y detalle)",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y trazabilidad en el equipo",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Tablero del Sprint 2 en GitHub Projects con asignación completa",
                "texto": (
                    "Tablero oficial del proyecto en GitHub Projects (enlazado en docs/convenciones.md): creación y estructuración "
                    "de la vista oficial 'Sprint 2', registrando exhaustivamente las 24 actividades (SP2-A01 a SP2-A24) asignadas por "
                    "integrante, con trazabilidad de estado, fechas de corte y avance real auditado al cierre del sábado 3 de octubre."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Vista del tablero del Sprint 2 en GitHub Projects con las tarjetas y su estado ]",
                "caption": "Figura 1. Tablero oficial de gestión del Sprint 2 en GitHub Projects mostrando actividades SP2-A01 a SP2-A24 y su avance.",
            },
            {
                "tag": "E2",
                "titulo": "Wireframes de baja fidelidad para las pantallas de IA en docs/insumos/sprint-02/gonzalez-wireframes-ia/",
                "texto": (
                    "Commit 016c317 en origin/develop: Entrega de 3 wireframes de baja fidelidad en formato PNG en la carpeta "
                    "docs/insumos/sprint-02/gonzalez-wireframes-ia/ (pantalla-1-consentimiento-ia.png, pantalla-2-contexto-procesado.png "
                    "y pantalla-3-detalle-explicacion-ia.png), acompañados de readme.md explicativo con los componentes de UI: "
                    "aviso de envío de datos al proveedor (RN-09), revisión interactiva de contexto y visualización del hallazgo con etiqueta [estático]/[IA]."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Wireframes de IA (pantalla 1, pantalla 2 y pantalla 3 en gonzalez-wireframes-ia/) ]",
                "caption": "Figura 2. Wireframes de baja fidelidad para interacción de consentimiento, contexto procesado y detalle de hallazgo con IA.",
            },
            {
                "tag": "E3",
                "titulo": "Reporte individual del Sprint 2 y entrega en Teams",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega en Teams, trazabilidad en el repositorio "
                    "con commit 016c317 en develop y alta confirmada en docs/equipo.md."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commit 016c317 en GitHub develop o entrega en Teams ]",
                "caption": "Figura 3. Evidencia de entrega en develop y reporte individual del Sprint 2.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A01", "desc": "Crear proyecto y cargarlo por zip con validaciones (tamaño, rutas, extensiones)", "resp": "Plataforma"},
            {"id": "SP3-A09", "desc": "Pantalla de revisión del contexto procesado y aceptación del envío al proveedor (RN-09)", "resp": "Plataforma"},
            {"id": "SP3-TAB", "desc": "Configuración y actualización del tablero del Sprint 3 en GitHub Projects", "resp": "Plataforma"},
        ],
    },
    {
        "nombre": "Mendoza Dominguez Jorge Samuel",
        "carpeta_nombre": "Mendoza Dominguez Jorge Samuel",
        "apellido_archivo": "MendozaDominguez_JorgeSamuel",
        "subequipo": "Plataforma (web, API, CI/CD y despliegue)",
        "rol": "líder de Plataforma",
        "github": "YORCH12",
        "promedio_texto": "100 % (Todas las actividades de desarrollo, CI/CD y base de datos completadas)",
        "actividades": [
            {
                "id": "SP2-A07",
                "desc": "Esqueleto de la aplicación web (Next.js 15 + TypeScript + Tailwind v4 + ESLint)",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A13",
                "desc": "Integración continua con GitHub Actions (.github/workflows/ci.yml) con verificación web y API",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A05",
                "desc": "Base de datos de pruebas en Supabase con autenticación y RLS por dueño",
                "pct": "100 %",
                "evidencia": "E3",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y liderazgo de Plataforma",
                "pct": "100 %",
                "evidencia": "E4",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Esqueleto web en Next.js 15, TypeScript, Tailwind v4 y ESLint",
                "texto": (
                    "Ramas feat/plataforma/esqueleto-web y feat/plataforma/web-scaffold (commits 30a8e22, 36f314a, 5586818, "
                    "merge 03a1a98 a develop). Inicialización de la app Next.js 15 en web/, página de bienvenida institucional con "
                    "nombre del proyecto, README técnico y comandos npm run lint y npm run build ejecutados con 0 errores."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Aplicación web corriendo localmente y build en verde ]",
                "caption": "Figura 1. Esqueleto de la aplicación web en Next.js 15 con TypeScript y Tailwind v4 ejecutándose correctamente.",
            },
            {
                "tag": "E2",
                "titulo": "Pipeline de CI en GitHub Actions con pruebas en verde y en rojo",
                "texto": (
                    "Rama feat/plataforma/ci: commit ca242a3 con .github/workflows/ci.yml que ejecuta lint/build de web/ y pytest "
                    "de api/ en cada PR a develop. Rama feat/plataforma/ci-prueba-roja: commit 3cb5a2a con fallo provocado a propósito "
                    "para validar que el CI bloquea integraciones defectuosas (prueba en rojo exitosa)."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: GitHub Actions ejecutando CI en verde y demostración de fallo en rojo ]",
                "caption": "Figura 2. Pipeline de CI en GitHub Actions (.github/workflows/ci.yml) validando build web y pytest de backend.",
            },
            {
                "tag": "E3",
                "titulo": "Supabase: Autenticación, migración SQL y políticas RLS por dueño (8/8)",
                "texto": (
                    "Rama feat/plataforma/supabase-auth (commits 03277b3 y ff6108a). Migración SQL supabase/migrations/20261003201138_sp2_a05_proyectos_rls.sql "
                    "creando tabla proyectos con RLS activa. Documento mendoza-auth.md con matriz de 8/8 pruebas exitosas demostrando "
                    "aislamiento absoluto entre cuentas (Cuenta A no ve, no edita ni borra proyectos de Cuenta B)."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Panel de Supabase y prueba de 8/8 en mendoza-auth.md ]",
                "caption": "Figura 3. Políticas RLS en Supabase y matriz de validación con dos usuarios de prueba independientes.",
            },
            {
                "tag": "E4",
                "titulo": "Reporte individual del Sprint 2 y coordinación técnica de Plataforma",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega en Teams, trazabilidad de código en develop "
                    "y liderazgo técnico en las entregas del subequipo de Plataforma."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commits de Plataforma integrados en develop en GitHub ]",
                "caption": "Figura 4. Trazabilidad de commits y PRs de Plataforma integrados en develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A01", "desc": "Crear proyecto y cargarlo por zip con validaciones (tamaño, rutas, extensiones)", "resp": "Plataforma"},
            {"id": "SP3-A06", "desc": "Cuentas: registro, inicio de sesión, recuperación de contraseña y borrado de proyecto", "resp": "Plataforma"},
            {"id": "SP3-A09", "desc": "Pantalla de revisión del contexto procesado y aceptación del envío al proveedor (RN-09)", "resp": "Plataforma"},
        ],
    },
    {
        "nombre": "Vera Martínez Sergio Alejandro",
        "carpeta_nombre": "Vera Martinez Sergio Alejandro",
        "apellido_archivo": "VeraMartinez_SergioAlejandro",
        "subequipo": "Núcleo (motor de análisis, IA, datos e infraestructura)",
        "rol": "representante",
        "github": "SergioAlejandroVeraMtz",
        "promedio_texto": "100 % (ADRs arquitectónicos, entregable de IA SP2-A09 y alta completados)",
        "actividades": [
            {
                "id": "SP2-A03",
                "desc": "Registros de decisión: despliegue de la API (ADR-0002) y entorno aislado Docker (ADR-0003)",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A09",
                "desc": "Instrucciones (prompt) v0, esquema JSON y 5 explicaciones generadas sobre corpus-v0 (RF-21)",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Alta individual en docs/equipo.md y reporte individual del Sprint 2",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "ADR-0002 (Despliegue) y ADR-0003 (Entorno aislado / Sandbox Docker)",
                "texto": (
                    "Commits 8971092 y 0a9b31e en origin/develop: docs/decisiones/ADR-0002-despliegue.md (arquitectura de hosting "
                    "Vercel para web, Render para API y Supabase para base de datos) y docs/decisiones/ADR-0003-entorno-aislado.md "
                    "(entorno aislado con contenedores Docker endurecidos mediante runc, límites estrictos de CPU y memoria, y 6 pruebas "
                    "de cierre de RNF-01). Ambas con plantilla formal ADR-0000 completa, comprobación y evidencia."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Documentos ADR-0002 y ADR-0003 en docs/decisiones/ ]",
                "caption": "Figura 1. Registros de decisión arquitectónica ADR-0002 (despliegue) y ADR-0003 (entorno aislado sandbox).",
            },
            {
                "tag": "E2",
                "titulo": "Prompt v0, esquema JSON y 5 explicaciones validadas en vera-explicaciones-v0/",
                "texto": (
                    "Commit f540391 en origin/develop: docs/insumos/sprint-02/vera-prompt-explicacion-v0.md con las instrucciones v0 "
                    "delimitando el código como dato seguro; docs/insumos/sprint-02/vera-esquema-explicacion.json con el esquema JSON "
                    "formal de hallazgo; script generar_explicaciones.py y carpeta docs/insumos/sprint-02/vera-explicaciones-v0/ con las "
                    "5 respuestas del LLM para los defectos del corpus-v0 validadas contra el esquema (01_nombres_incorrectos, "
                    "02_sin_docstrings, 03_eval_inseguro, 04_sql_fstring y 05_contrasena_hardcodeada)."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Explicaciones generadas en vera-explicaciones-v0/ y ejecución del script ]",
                "caption": "Figura 2. Prompt v0, esquema JSON y 5 explicaciones de hallazgos del corpus-v0 generadas y validadas con el modelo.",
            },
            {
                "tag": "E3",
                "titulo": "Commit de alta en docs/equipo.md y reporte individual",
                "texto": (
                    "Commit a23d3ed en origin/develop: incorporación de datos y rol en docs/equipo.md, completando el commit propio "
                    "pendiente en el repositorio oficial, junto con la entrega del reporte individual del Sprint 2 en Teams."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commit a23d3ed en GitHub y alta en docs/equipo.md ]",
                "caption": "Figura 3. Commit de alta de integrante en docs/equipo.md y entrega de reporte en Teams.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A04", "desc": "Validación de archivos de entrada y rechazo de zips maliciosos", "resp": "Núcleo"},
            {"id": "SP3-A07", "desc": "Procesamiento del contexto en lenguaje natural con el modelo (RF-32)", "resp": "Núcleo"},
            {"id": "SP3-A08", "desc": "Registro de consultas al LLM (tokens, cuota diaria y consentimiento RN-09)", "resp": "Núcleo"},
        ],
    },
    {
        "nombre": "Flores López Mariana",
        "carpeta_nombre": "Flores Lopez Mariana",
        "apellido_archivo": "FloresLopez_Mariana",
        "subequipo": "Análisis y Documentación",
        "rol": "integrante",
        "github": "marianafloreslopez99",
        "promedio_texto": "100 % (Casos de uso de IA y conjunto de evaluación completados al 100%)",
        "actividades": [
            {
                "id": "SP2-A17",
                "desc": "Detalle de los casos de uso de la capa de IA (fichas completas CU-12 a CU-17)",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A21",
                "desc": "Pruebas de aceptación de IA y conjunto de evaluación v0 (5 explicaciones esperadas)",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y trazabilidad en el repositorio",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Fichas detalladas de casos de uso de IA CU-12 a CU-17 en flores-casos-de-uso-ia.md",
                "texto": (
                    "Commit 64f3b60 en origin/develop: docs/insumos/sprint-02/flores-casos-de-uso-ia.md (531 líneas). "
                    "Especificación rigurosa de las fichas de casos de uso CU-12 a CU-17 (procesar contexto, explicar hallazgo, "
                    "proponer corrección, generar pruebas, validar recomendación, resumir diagnóstico) con precondición, flujo "
                    "principal, flujos alternos, datos de intercambio del modelo y comportamiento ante timeout (RNF-12)."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Archivo flores-casos-de-uso-ia.md con fichas CU-12 a CU-17 ]",
                "caption": "Figura 1. Fichas de especificación detallada de casos de uso de IA CU-12 a CU-17 con flujos alternos y manejo de fallos.",
            },
            {
                "tag": "E2",
                "titulo": "Conjunto de evaluación v0 y escenarios de aceptación formales en flores-aceptacion-ia-v0.md",
                "texto": (
                    "Commit f189880 en origin/develop: docs/insumos/sprint-02/flores-aceptacion-ia-v0.md (391 líneas). "
                    "Conjunto de evaluación v0 con 5 explicaciones esperadas redactadas a mano (<=120 palabras) para los archivos "
                    "del corpus-v0, contexto de prueba y escenarios formales de aceptación para RF-21 a RF-34 (qué se abre, qué se hace, qué se ve)."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Archivo flores-aceptacion-ia-v0.md con conjunto v0 y escenarios ]",
                "caption": "Figura 2. Conjunto de evaluación v0 con explicaciones esperadas redactadas a mano y criterios de aceptación.",
            },
            {
                "tag": "E3",
                "titulo": "Reporte individual del Sprint 2 y entrega en Teams",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega institucional en Teams, "
                    "con registro confirmado en docs/equipo.md y sincronización completa con la rama develop."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commits 64f3b60 y f189880 en GitHub develop ]",
                "caption": "Figura 3. Trazabilidad de entregables de ingeniería de requerimientos de IA en develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A05", "desc": "Pruebas de aceptación de RF-02 a RF-06", "resp": "Análisis y documentación"},
            {"id": "SP3-A10", "desc": "Conjunto de evaluación de IA v1: 3 contextos y 20 hallazgos con explicación esperada", "resp": "Análisis y documentación"},
        ],
    },
    {
        "nombre": "Ortiz Santillan Hannia Maybelline",
        "carpeta_nombre": "Ortiz Santillan Hannia Maybelline",
        "apellido_archivo": "OrtizSantillan_HanniaMaybelline",
        "subequipo": "Análisis y Documentación",
        "rol": "integrante",
        "github": "Hannia-mos7",
        "promedio_texto": "100 % (Mockups de media fidelidad y marco de referencia completados al 100%)",
        "actividades": [
            {
                "id": "SP2-A02",
                "desc": "Mockups de media fidelidad de las pantallas principales (proyectos, subir código y tablero)",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A22",
                "desc": "Marco de referencia de IA con normas APA 7 (modelos, agentes, mitigación de riesgos y OWASP LLM)",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y trazabilidad en el repositorio",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Mockups de media fidelidad en docs/insumos/sprint-02/ortiz-mockups/",
                "texto": (
                    "Commit f5db2a7 en origin/develop: carpeta docs/insumos/sprint-02/ortiz-mockups/ con 3 pantallas en formato PNG "
                    "(pantalla1-proyectos.png, pantalla2-subir-codigo.png, pantalla3-tablero-hallazgos.png) diseñadas con paleta "
                    "de colores institucional, tipografía definida y textos reales en español, acompañadas de README.md descriptivo."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Mockups de media fidelidad (pantallas 1, 2 y 3 en ortiz-mockups/) ]",
                "caption": "Figura 1. Mockups de media fidelidad para proyectos, subida de código y tablero de hallazgos con diseño visual institucional.",
            },
            {
                "tag": "E2",
                "titulo": "Marco de referencia de IA en docs/insumos/sprint-02/ortiz-marco-ia.md (APA 7)",
                "texto": (
                    "Commit 89ae4a2 en origin/develop: docs/insumos/sprint-02/ortiz-marco-ia.md con más de 6 referencias formales en "
                    "formato APA 7 sobre LLMs, arquitecturas de agentes, alucinación, riesgos de prompt injection (OWASP Top 10 for LLM) "
                    "y tabla de trazabilidad concepto -> fuente -> RF/RNF."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Marco de referencia ortiz-marco-ia.md con citas APA 7 y tabla de conceptos ]",
                "caption": "Figura 2. Marco teórico de IA con referencias APA 7, análisis de seguridad en LLMs (OWASP) y tabla de trazabilidad.",
            },
            {
                "tag": "E3",
                "titulo": "Reporte individual del Sprint 2 y entrega en Teams",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega institucional en Teams, "
                    "con registro confirmado en docs/equipo.md y sincronización completa con la rama develop."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commits f5db2a7 y 89ae4a2 en GitHub develop ]",
                "caption": "Figura 3. Commits de insumos visuales y documentales integrados en la rama develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A05", "desc": "Pruebas de aceptación de RF-02 a RF-06", "resp": "Análisis y documentación"},
            {"id": "SP3-A10", "desc": "Conjunto de evaluación de IA v1: 3 contextos y 20 hallazgos con explicación esperada", "resp": "Análisis y documentación"},
        ],
    },
    {
        "nombre": "Santiago Illoldi Francisco Javier",
        "carpeta_nombre": "Santiago Illoldi Francisco Javier",
        "apellido_archivo": "SantiagoIlloldi_FranciscoJavier",
        "subequipo": "Análisis y Documentación",
        "rol": "integrante",
        "github": "paquito123santiago-prog",
        "promedio_texto": "100 % (Revisión técnica de RF y matriz de trazabilidad completadas al 100%)",
        "actividades": [
            {
                "id": "SP2-A19",
                "desc": "Revisión técnica de los requerimientos de IA especificados (criterios medibles y sin duplicados)",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A20",
                "desc": "Matriz de trazabilidad v1 con requerimientos nuevos y planeación recalibrada",
                "pct": "100 %",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Reporte individual del Sprint 2 y trazabilidad en el repositorio",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Revisión técnica de requerimientos de IA en santiago-illoldi-revision-rf-ia.md",
                "texto": (
                    "Commits c3dd3a6 y 47031ed en origin/develop: docs/insumos/sprint-02/santiago-illoldi-revision-rf-ia.md con "
                    "análisis crítico y propuestas de medición de RF-19, 21-24, 32-34, RNF-16-17 y RN-09-10 sobre el borrador oficial."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Archivo santiago-illoldi-revision-rf-ia.md con observaciones y análisis ]",
                "caption": "Figura 1. Revisión técnica de requerimientos de la capa de inteligencia artificial y propuestas de criterios de medición.",
            },
            {
                "tag": "E2",
                "titulo": "Matriz de trazabilidad v1 en docs/insumos/sprint-02/santiago-illoldi-trazabilidad-v1.md",
                "texto": (
                    "Commits c56d982, 7ff3be7 y 1927098 en origin/develop: docs/insumos/sprint-02/santiago-illoldi-trazabilidad-v1.md con "
                    "matriz exhaustiva cruzando RF-01 a RF-34, RNF-01 a RNF-17 y RN-01 a RN-10 contra actores y sprints recalibrados."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Matriz de trazabilidad v1 en santiago-illoldi-trazabilidad-v1.md ]",
                "caption": "Figura 2. Matriz de trazabilidad completa cruzando RF, RNF y RN contra actores del sistema y sprints de desarrollo recalibrados.",
            },
            {
                "tag": "E3",
                "titulo": "Reporte individual del Sprint 2 y entrega en Teams",
                "texto": (
                    "Elaboración del reporte individual de actividades del Sprint 2 para entrega institucional en Teams, "
                    "con registro confirmado en docs/equipo.md y sincronización completa con la rama develop."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commits 47031ed y 1927098 en GitHub develop ]",
                "caption": "Figura 3. Registro de commits de trazabilidad e ingeniería de requerimientos en develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A05", "desc": "Pruebas de aceptación de RF-02 a RF-06", "resp": "Análisis y documentación"},
            {"id": "SP3-A10", "desc": "Conjunto de evaluación de IA v1: 3 contextos y 20 hallazgos con explicación esperada", "resp": "Análisis y documentación"},
        ],
    },
    {
        "nombre": "Toribio Segura Alma Jessica",
        "carpeta_nombre": "Toribio Segura Alma Jessica",
        "apellido_archivo": "ToribioSegura_AlmaJessica",
        "subequipo": "Plataforma (web, API, CI/CD y despliegue)",
        "rol": "integrante",
        "github": "jessica20051111-pixel",
        "promedio_texto": "100 % (Esqueleto de API, OpenAPI v0.1 y alta completados al 100%)",
        "actividades": [
            {
                "id": "SP2-A12",
                "desc": "Esqueleto del servicio de análisis (FastAPI) con punto de salud, pruebas y contrato OpenAPI v0.1 con capa de IA",
                "pct": "100 %",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A24",
                "desc": "Alta individual en docs/equipo.md y reporte individual del Sprint 2",
                "pct": "100 %",
                "evidencia": "E2",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Esqueleto de FastAPI con /health, pytest y especificación OpenAPI v0.1",
                "texto": (
                    "Rama feat/plataforma/api-esqueleto (commit 22b2b11, integrado a develop en commit 9f8437e): Inicialización de FastAPI "
                    "en Python 3.12 con endpoint GET /health respondiendo 200 OK, pytest configurado, requirements.txt, api/LEEME.md "
                    "y contrato OpenAPI v0.1 (docs/insumos/sprint-02/toribio-api-v0-1.yaml) con puntos de capa de IA."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Servicio FastAPI respondiendo en /health y pruebas pytest pasando ]",
                "caption": "Figura 1. Servicio backend en FastAPI con endpoint /health respondiendo 200 OK y suite de pruebas pytest.",
            },
            {
                "tag": "E2",
                "titulo": "Commit de alta en docs/equipo.md y reporte individual",
                "texto": (
                    "Rama docs/equipo-jess (commits 4edaadd y b917ad2, integrados en commit 4d65148): Registro individual en docs/equipo.md "
                    "completando el commit propio pendiente en develop, más reporte individual del Sprint 2 para Teams."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commit 4edaadd integrado a develop en docs/equipo.md ]",
                "caption": "Figura 2. Alta de integrante en docs/equipo.md integrada formalmente en develop.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A01", "desc": "Crear proyecto y cargarlo por zip con validaciones (tamaño, rutas, extensiones)", "resp": "Plataforma"},
            {"id": "SP3-A06", "desc": "Cuentas: registro, inicio de sesión, recuperación de contraseña y borrado de proyecto", "resp": "Plataforma"},
        ],
    },
    {
        "nombre": "Olivares Morales Maria Fernanda",
        "carpeta_nombre": "Olivares Morales Maria Fernanda",
        "apellido_archivo": "OlivaresMorales_MariaFernanda",
        "subequipo": "Análisis y Documentación",
        "rol": "líder de Análisis y Documentación",
        "github": "ferlolivares",
        "promedio_texto": "En plazo de entrega (Cierre oficial del sprint: martes 6 de octubre a las 07:00 hrs)",
        "actividades": [
            {
                "id": "SP2-A01",
                "desc": "Diagrama de casos de uso general CU-01..17 y fichas detalladas CU-01..CU-11",
                "pct": "En plazo",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A18",
                "desc": "Revisión formal del documento borrador general (entrega lunes 5-oct 18:00)",
                "pct": "En plazo",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Alta individual en docs/equipo.md y reporte individual del Sprint 2",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Diagrama unificado de casos de uso y fichas CU-01 a CU-11",
                "texto": (
                    "Diagrama integral de casos de uso en Mermaid o imagen en docs/insumos/sprint-02/olivares-casos-de-uso/ "
                    "integrando los 6 actores y los 17 casos CU-01 a CU-17, junto con olivares-casos-de-uso.md conteniendo las "
                    "11 fichas detalladas de CU-01 a CU-11 con precondiciones, flujos principal y alternos, postcondiciones y RF cubiertos."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Diagrama general de casos de uso CU-01 a CU-17 (Mermaid o imagen) ]",
                "caption": "Figura 1. Diagrama unificado de casos de uso del sistema Sentinels modelando 6 actores y 17 casos de uso.",
            },
            {
                "tag": "E2",
                "titulo": "Revisión formal de coherencia y estilo del borrador general",
                "texto": (
                    "Revisión de calidad editorial del documento borrador del Sprint 2. De acuerdo con el cronograma oficial de "
                    "LEEME.md, la entrega está programada para el lunes 5 de octubre a las 18:00 hrs tras la distribución del borrador general."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Observaciones de la revisión editorial del borrador general (SP2-A18) ]",
                "caption": "Figura 2. Revisión de coherencia y estilo editorial del documento general del Sprint 2 (SP2-A18).",
            },
            {
                "tag": "E3",
                "titulo": "Alta en docs/equipo.md y reporte individual del Sprint 2",
                "texto": (
                    "Commits f707c73 y c780457 en origin/develop: alta en docs/equipo.md y entrega de reporte individual del Sprint 2 en Teams."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commit c780457 en GitHub develop y reporte individual en Teams ]",
                "caption": "Figura 3. Alta de integrante en el repositorio y entrega formal en Teams.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A05", "desc": "Pruebas de aceptación de RF-02 a RF-06", "resp": "Análisis y documentación"},
            {"id": "SP3-A10", "desc": "Conjunto de evaluación de IA v1: 3 contextos y 20 hallazgos con explicación esperada", "resp": "Análisis y documentación"},
        ],
    },
    {
        "nombre": "Valois Dominguez Juan José",
        "carpeta_nombre": "Valois Dominguez Juan Jose",
        "apellido_archivo": "ValoisDominguez_JuanJose",
        "subequipo": "Plataforma (web, API, CI/CD y despliegue)",
        "rol": "integrante",
        "github": "Acerina014",
        "promedio_texto": "En plazo de entrega (Cierre oficial del sprint: martes 6 de octubre a las 07:00 hrs)",
        "actividades": [
            {
                "id": "SP2-A04",
                "desc": "Despliegue web y API con protocolo HTTPS y redirección automática",
                "pct": "En plazo",
                "evidencia": "E1",
            },
            {
                "id": "SP2-A14",
                "desc": "Configuración de variables (.env.example y docs/entornos.md) y auditoría de secretos",
                "pct": "En plazo",
                "evidencia": "E2",
            },
            {
                "id": "SP2-A24",
                "desc": "Alta individual en docs/equipo.md y reporte individual del Sprint 2",
                "pct": "100 %",
                "evidencia": "E3",
            },
        ],
        "evidencias_detalle": [
            {
                "tag": "E1",
                "titulo": "Despliegue en la nube de web y API con protocolo HTTPS",
                "texto": (
                    "Entregable valois-despliegue-s2.md con evidencia de despliegue en Vercel (web) y Render (API /health) respondiendo "
                    "por HTTPS, redirección forzosa de HTTP a HTTPS, cuenta de Vercel con el correo del equipo y capturas comprobatorias."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Despliegue de web en Vercel y API en Render con candado HTTPS ]",
                "caption": "Figura 1. Aplicación web y servicio API desplegados en producción con HTTPS activo y redirección forzosa.",
            },
            {
                "tag": "E2",
                "titulo": "Variables de entorno (.env.example, docs/entornos.md) y escaneo de secretos",
                "texto": (
                    "Documento docs/entornos.md y plantilla .env.example en la raíz con declaración de todas las variables requeridas "
                    "(incluidas LLM_API_KEY, LLM_PROVEEDOR, LLM_MODELO) sin credenciales reales, junto con escaneo de secretos sin fugas."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Archivo .env.example, docs/entornos.md y reporte de escaneo de secretos ]",
                "caption": "Figura 2. Declaración de variables de entorno sin credenciales y reporte de escaneo de secretos con caso de control.",
            },
            {
                "tag": "E3",
                "titulo": "Alta en docs/equipo.md y reporte individual del Sprint 2",
                "texto": (
                    "Commit 154f627 en origin/develop: alta en docs/equipo.md y entrega de reporte individual del Sprint 2 en Teams."
                ),
                "placeholder_hint": "[ PEGA AQUÍ TU CAPTURA DE PANTALLA: Commit 154f627 en GitHub develop y reporte individual en Teams ]",
                "caption": "Figura 3. Alta de integrante en el repositorio y entrega formal en Teams.",
            },
        ],
        "plan_sprint3": [
            {"id": "SP3-A01", "desc": "Crear proyecto y cargarlo por zip con validaciones (tamaño, rutas, extensiones)", "resp": "Plataforma"},
            {"id": "SP3-A06", "desc": "Cuentas: registro, inicio de sesión, recuperación de contraseña y borrado de proyecto", "resp": "Plataforma"},
        ],
    },
]


# ──────────────────────────────────────────────────────────────────────
# ESTILOS Y HELPERS XML PARA DOCX
# ──────────────────────────────────────────────────────────────────────

def set_cell_shading(cell, color_hex):
    """Aplica color de fondo a una celda de tabla."""
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color_hex)
    shading.set(qn("w:val"), "clear")
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Aplica bordes personalizados a una celda."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    borders_dict = {"top": top, "bottom": bottom, "left": left, "right": right}
    for side, props in borders_dict.items():
        if props:
            b = OxmlElement(f"w:{side}")
            b.set(qn("w:val"), props.get("val", "single"))
            b.set(qn("w:sz"), str(props.get("sz", 4)))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), props.get("color", "CCCCCC"))
            tcBorders.append(b)
        else:
            b = OxmlElement(f"w:{side}")
            b.set(qn("w:val"), "none")
            tcBorders.append(b)
    tcPr.append(tcBorders)


def crear_docx_individual(datos, output_path):
    """
    Crea un documento .docx individual profesional con tablas formateadas,
    información detallada de cumplimiento y cajas destacadas de llamada
    (placeholders) para que cada integrante solo tenga que pegar sus capturas.
    """
    doc = Document()

    # Configuración de márgenes normales (1 pulgada)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # --- Estilo Base Normal ---
    style_normal = doc.styles["Normal"]
    font = style_normal.font
    font.name = "Calibri"
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    # --- Título Principal ---
    p_titulo = doc.add_paragraph()
    p_titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_titulo.paragraph_format.space_before = Pt(0)
    p_titulo.paragraph_format.space_after = Pt(2)
    run_titulo = p_titulo.add_run("Reporte de actividades individual · Sprint 2")
    run_titulo.bold = True
    run_titulo.font.size = Pt(16)
    run_titulo.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(14)
    run_sub = p_sub.add_run("Proyecto Sentinels — Análisis Estático de Código Asistido por IA")
    run_sub.font.size = Pt(10)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # --- Tabla de Datos Generales ---
    table_info = doc.add_table(rows=5, cols=2)
    table_info.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_info.autofit = False

    info_data = [
        ("Nombre del equipo", "Sentinels"),
        ("Nombre del integrante", datos["nombre"]),
        ("Subequipo", datos["subequipo"]),
        ("Rol", datos["rol"]),
        ("Número de sprint", "2 (29 de septiembre al 6 de octubre de 2026)"),
    ]

    col_widths_info = [Inches(2.2), Inches(4.3)]
    for i, (label, val) in enumerate(info_data):
        row = table_info.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = col_widths_info[0]
        c1.width = col_widths_info[1]
        
        c0.text = label
        c1.text = val
        
        for p in c0.paragraphs:
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
        for p in c1.paragraphs:
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.font.size = Pt(10)
                
        set_cell_shading(c0, "E8EDF3")
        set_cell_shading(c1, "FAFAFA")
        set_cell_borders(c0, 
                         top={"val": "single", "sz": 4, "color": "D0D7DE"},
                         bottom={"val": "single", "sz": 4, "color": "D0D7DE"},
                         left={"val": "single", "sz": 4, "color": "D0D7DE"},
                         right={"val": "single", "sz": 4, "color": "D0D7DE"})
        set_cell_borders(c1, 
                         top={"val": "single", "sz": 4, "color": "D0D7DE"},
                         bottom={"val": "single", "sz": 4, "color": "D0D7DE"},
                         left={"val": "single", "sz": 4, "color": "D0D7DE"},
                         right={"val": "single", "sz": 4, "color": "D0D7DE"})

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # --- Sección: Actividades y porcentaje de cumplimiento ---
    h2 = doc.add_heading("Actividades y porcentaje de cumplimiento", level=2)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)
    h2.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2.runs[0].font.size = Pt(13)

    p_prom = doc.add_paragraph()
    p_prom.paragraph_format.space_after = Pt(8)
    r_prom_label = p_prom.add_run("Cumplimiento del sprint (promedio de actividades asignadas): ")
    r_prom_label.bold = True
    r_prom_val = p_prom.add_run(datos.get("promedio_texto", "100 %"))
    r_prom_val.bold = True
    r_prom_val.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    # Tabla de Actividades
    n_acts = len(datos["actividades"])
    table_acts = doc.add_table(rows=n_acts + 1, cols=4)
    table_acts.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_acts.autofit = False

    col_widths_acts = [Inches(1.1), Inches(3.6), Inches(1.1), Inches(0.7)]
    headers = ["Id", "Actividad", "% de cumplimiento", "Evidencia"]
    for j, h in enumerate(headers):
        cell = table_acts.cell(0, j)
        cell.width = col_widths_acts[j]
        cell.text = h
        set_cell_shading(cell, "1F497D")
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [0, 2, 3] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, a in enumerate(datos["actividades"]):
        row = table_acts.rows[i + 1]
        bg_color = "FFFFFF" if i % 2 == 0 else "F8FAFC"
        
        for j, val in enumerate([a["id"], a["desc"], a["pct"], a["evidencia"]]):
            cell = row.cells[j]
            cell.width = col_widths_acts[j]
            cell.text = val
            set_cell_shading(cell, bg_color)
            set_cell_borders(cell, 
                             top={"val": "single", "sz": 4, "color": "E2E8F0"},
                             bottom={"val": "single", "sz": 4, "color": "E2E8F0"},
                             left={"val": "single", "sz": 4, "color": "E2E8F0"},
                             right={"val": "single", "sz": 4, "color": "E2E8F0"})
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [0, 2, 3] else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    if j == 2 and "100" in val:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
                    elif j == 0:
                        r.bold = True

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # --- Sección: Evidencias con Placeholders ---
    h2_ev = doc.add_heading("Evidencias de Trabajo Realizado", level=2)
    h2_ev.paragraph_format.space_before = Pt(12)
    h2_ev.paragraph_format.space_after = Pt(4)
    h2_ev.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_ev.runs[0].font.size = Pt(13)

    p_repo_desc = doc.add_paragraph()
    p_repo_desc.paragraph_format.space_after = Pt(8)
    r_rd = p_repo_desc.add_run(
        "Todas las rutas y commits corresponden al repositorio oficial del equipo: "
    )
    r_rd.font.size = Pt(10)
    r_link = p_repo_desc.add_run("https://github.com/luisfernandomtzg/sentinels")
    r_link.font.size = Pt(10)
    r_link.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    r_link.bold = True
    r_rd2 = p_repo_desc.add_run(" (rama develop y ramas de características integradas).")
    r_rd2.font.size = Pt(10)

    # Iterar cada evidencia con su descripción y su recuadro para captura
    for ev in datos["evidencias_detalle"]:
        p_ev_header = doc.add_paragraph()
        p_ev_header.paragraph_format.space_before = Pt(8)
        p_ev_header.paragraph_format.space_after = Pt(2)
        r_tag = p_ev_header.add_run(f"Evidencia {ev['tag']} — {ev['titulo']}")
        r_tag.bold = True
        r_tag.font.size = Pt(11)
        r_tag.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

        p_ev_text = doc.add_paragraph()
        p_ev_text.paragraph_format.left_indent = Inches(0.15)
        p_ev_text.paragraph_format.space_after = Pt(6)
        r_txt = p_ev_text.add_run(ev["texto"])
        r_txt.font.size = Pt(10)

        # Recuadro estilizado para pegar la captura
        table_box = doc.add_table(rows=1, cols=1)
        table_box.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_box.autofit = False
        cell_box = table_box.cell(0, 0)
        cell_box.width = Inches(6.5)

        set_cell_shading(cell_box, "F4F6F9")
        set_cell_borders(cell_box,
                         top={"val": "dashed", "sz": 8, "color": "1F497D"},
                         bottom={"val": "dashed", "sz": 8, "color": "1F497D"},
                         left={"val": "dashed", "sz": 8, "color": "1F497D"},
                         right={"val": "dashed", "sz": 8, "color": "1F497D"})

        p_box_prompt = cell_box.paragraphs[0]
        p_box_prompt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_box_prompt.paragraph_format.space_before = Pt(8)
        p_box_prompt.paragraph_format.space_after = Pt(2)
        r_bp = p_box_prompt.add_run(ev["placeholder_hint"])
        r_bp.bold = True
        r_bp.font.size = Pt(10)
        r_bp.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

        p_box_instr = cell_box.add_paragraph()
        p_box_instr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_box_instr.paragraph_format.space_after = Pt(6)
        r_bi = p_box_instr.add_run("(Haz clic dentro de este recuadro y presiona Ctrl + V para pegar tu imagen)")
        r_bi.font.italic = True
        r_bi.font.size = Pt(8.5)
        r_bi.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

        p_caption = doc.add_paragraph()
        p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_caption.paragraph_format.space_before = Pt(3)
        p_caption.paragraph_format.space_after = Pt(10)
        r_cap = p_caption.add_run(ev["caption"])
        r_cap.font.italic = True
        r_cap.font.size = Pt(9)
        r_cap.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    # --- Sección: Planeación del Sprint 3 ---
    h2_plan = doc.add_heading("Planeación del Sprint 3 (6 al 13 de octubre de 2026)", level=2)
    h2_plan.paragraph_format.space_before = Pt(12)
    h2_plan.paragraph_format.space_after = Pt(4)
    h2_plan.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_plan.runs[0].font.size = Pt(13)

    p_plan_desc = doc.add_paragraph()
    p_plan_desc.paragraph_format.space_after = Pt(6)
    r_pd = p_plan_desc.add_run(
        "Actividades planificadas del subequipo conforme a la Sección 6.3 del documento oficial; "
        "la calibración final y asignación específica se ratifica en la planeación del martes."
    )
    r_pd.font.size = Pt(10)

    n_plan = len(datos["plan_sprint3"])
    table_plan = doc.add_table(rows=n_plan + 1, cols=3)
    table_plan.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_plan.autofit = False

    col_widths_plan = [Inches(1.2), Inches(3.8), Inches(1.5)]
    plan_headers = ["Id", "Actividad", "Responsable"]
    for j, h in enumerate(plan_headers):
        cell = table_plan.cell(0, j)
        cell.width = col_widths_plan[j]
        cell.text = h
        set_cell_shading(cell, "1F497D")
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, pl in enumerate(datos["plan_sprint3"]):
        row = table_plan.rows[i + 1]
        bg_color = "FFFFFF" if i % 2 == 0 else "F8FAFC"
        for j, val in enumerate([pl["id"], pl["desc"], pl["resp"]]):
            cell = row.cells[j]
            cell.width = col_widths_plan[j]
            cell.text = val
            set_cell_shading(cell, bg_color)
            set_cell_borders(cell, 
                             top={"val": "single", "sz": 4, "color": "E2E8F0"},
                             bottom={"val": "single", "sz": 4, "color": "E2E8F0"},
                             left={"val": "single", "sz": 4, "color": "E2E8F0"},
                             right={"val": "single", "sz": 4, "color": "E2E8F0"})
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    if j == 0:
                        r.bold = True

    doc.save(output_path)
    print(f"  ✓ DOCX generado: {output_path}")


# ──────────────────────────────────────────────────────────────────────
# GENERADOR LATEX (reporte global actualizado con auditoría total)
# ──────────────────────────────────────────────────────────────────────

LATEX_CONTENT = r"""\documentclass[11pt]{article}
\usepackage[utf8]{inputenc}
\usepackage[spanish, es-tabla]{babel}
\usepackage{geometry}
\geometry{a4paper, margin=1.8cm, top=1.8cm, bottom=1.8cm, headheight=15pt}
\usepackage{hyperref}
\usepackage{tabularx}
\usepackage{booktabs}
\usepackage{xcolor}
\usepackage{colortbl}
\usepackage{longtable}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{xurl}
\usepackage{tcolorbox}
\usepackage{microtype}

% Configuración de colores institucionales
\definecolor{sentdark}{HTML}{0D233A}
\definecolor{sentblue}{HTML}{1F497D}
\definecolor{sentlight}{HTML}{E8EDF3}
\definecolor{verde}{HTML}{2E7D32}
\definecolor{verdebg}{HTML}{E8F5E9}
\definecolor{rojo}{HTML}{C62828}
\definecolor{rojobg}{HTML}{FFEBEE}
\definecolor{amarillo}{HTML}{D97706}
\definecolor{amarillobg}{HTML}{FFFBEB}
\definecolor{grisclaro}{HTML}{F8FAFC}
\definecolor{bordegris}{HTML}{CBD5E1}

% Enlaces
\hypersetup{
    colorlinks=true,
    linkcolor=sentblue,
    urlcolor=sentblue,
    citecolor=sentblue
}

% Formato de títulos
\titleformat{\section}{\Large\bfseries\color{sentblue}}{}{0em}{}[\vspace{0.2em}\color{sentblue}\titlerule]
\titleformat{\subsection}{\large\bfseries\color{sentdark}}{}{0em}{}
\titleformat{\subsubsection}{\normalsize\bfseries\color{sentblue}}{}{0em}{}

% Encabezados y pies de página
\pagestyle{fancy}
\fancyhf{}
\setlength{\headheight}{15pt}
\lhead{\textbf{\textcolor{sentblue}{Proyecto Sentinels}} · \textcolor{gray}{Auditoría de Repositorio}}
\rhead{\textcolor{sentblue}{Sprint 2 · Corte 3-Oct 21:30}}
\lfoot{\footnotesize\textcolor{gray}{Cierre oficial del Sprint: Martes 6 de octubre de 2026, 07:00 hrs}}
\rfoot{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\renewcommand{\footrulewidth}{0.4pt}

\begin{document}

% ─── PORTADILLA EJECUTIVA ─────────────────────────────────────────────
\begin{tcolorbox}[colback=sentlight,colframe=sentblue,arc=3mm,boxrule=1.5pt,left=15pt,right=15pt,top=12pt,bottom=12pt]
\begin{center}
    {\huge\textbf{\textcolor{sentblue}{Reporte Global de Cumplimiento Técnico}}}\\[0.4em]
    {\Large\textbf{Sprint 2 — Proyecto Sentinels}}\\[0.3em]
    {\normalsize\textbf{Periodo Oficial:} 29 de septiembre al 6 de octubre de 2026}\\[0.2em]
    {\small\textbf{Auditoría y Validación Exhaustiva de Ramas al Corte:} Sábado 3 de octubre de 2026, 21:30 hrs}
\end{center}
\end{tcolorbox}

\vspace{0.5em}

\section*{Resumen Ejecutivo}
Este documento consolida la auditoría técnica integral y el estado de avance del repositorio oficial \texttt{sentinels} (\url{https://github.com/luisfernandomtzg/sentinels}) tras la sincronización de la rama \texttt{develop} al corte del \textbf{sábado 3 de octubre de 2026 a las 21:30 hrs}.

Se analizaron las \textbf{13 ramas del repositorio} y los más de \textbf{103 commits históricos} generados por los \textbf{11 integrantes} del equipo frente a los entregables comprometidos en \nolinkurl{docs/insumos/sprint-02/LEEME.md} y en la sección 6.2 de \nolinkurl{Sentinels_Sprint-02_Documento-BORRADOR.pdf}.

\begin{tcolorbox}[colback=verdebg,colframe=verde,arc=2mm,boxrule=1pt,top=6pt,bottom=6pt]
\textbf{Estado Sobresaliente de Cumplimiento:} \textbf{9 de los 11 integrantes} han completado al \textbf{100\%} sus actividades asignadas con evidencia verificada en el repositorio y en las herramientas de gestión. Diego González Hernández ha concluido satisfactoriamente la gestión del tablero en GitHub Projects (SP2-A15) y los wireframes de IA (SP2-A16). Sergio Vera Martínez integró formalmente los entregables de IA de SP2-A09 (prompt v0, esquema JSON y respuestas sobre el corpus). Adicionalmente, Mauricio Santiago De Luis aportó como valor agregado el desarrollo de la infraestructura automatizada de reportes individuales y reporte global para todo el equipo.
\end{tcolorbox}

\vspace{0.3em}

\begin{tcolorbox}[colback=grisclaro,colframe=bordegris,arc=2mm,boxrule=0.8pt,top=6pt,bottom=6pt]
\small
\textbf{Aclaración de calendario:} El Sprint 2 concluye formalmente el \textbf{martes 6 de octubre a las 07:00 hrs}. Por tanto, los 2 integrantes restantes (María Fernanda Olivares y Juan José Valois) se encuentran trabajando conforme a su programación regular («En plazo»).
\end{tcolorbox}

\vspace{0.5em}

\noindent
\begin{tabularx}{\textwidth}{@{} X X X X @{}}
\toprule
\rowcolor{sentblue}
\multicolumn{4}{c}{\textcolor{white}{\textbf{Métricas Consolidadas de la Auditoría}}} \\
\midrule
\textbf{Ramas Analizadas:} 13 & \textbf{Commits Totales:} 103+ & \textbf{Integrantes al 100\%:} 9 / 11 & \textbf{Entregables en Repo:} 19 / 21 \\
\bottomrule
\end{tabularx}

\vspace{1em}

\section{Mapeo de Ramas del Repositorio — Sprint 2}
A continuación se detalla la correspondencia técnica entre ramas, autores, actividades y estado de integración a \texttt{develop}.

\vspace{0.5em}

\renewcommand{\arraystretch}{1.3}
\noindent
\begin{tabularx}{\textwidth}{
  >{\raggedright\arraybackslash\ttfamily\footnotesize}p{5.5cm}
  >{\raggedright\arraybackslash\small}p{2.8cm}
  >{\raggedright\arraybackslash\small}p{4.6cm}
  >{\centering\arraybackslash\small}X
}
\toprule
\rowcolor{sentblue}
\textcolor{white}{\textbf{Rama en Repositorio}} & 
\textcolor{white}{\textbf{Autor(es)}} & 
\textcolor{white}{\textbf{Actividad Asignada}} & 
\textcolor{white}{\textbf{Estado}} \\
\midrule
\rowcolor{grisclaro}
\nolinkurl{feat/nucleo/ia-proveedor} & Mauricio (Mau) & SP2-A08 (Proveedor IA), SP2-A10 (ADR-0005) & \textcolor{verde}{\textbf{Completa e Integrada}} \\

\nolinkurl{feat/plataforma/esqueleto-web} \newline \nolinkurl{feat/plataforma/web-scaffold} & Jorge (Yorch) & SP2-A07 (Next.js 15, lint/build verde) & \textcolor{verde}{\textbf{Integrada}} \\

\rowcolor{grisclaro}
\nolinkurl{feat/plataforma/api-esqueleto} & Jessica (Jess) & SP2-A12 (FastAPI /health + OpenAPI v0.1) & \textcolor{verde}{\textbf{Integrada}} \\

\nolinkurl{feat/plataforma/ci} & Jorge (Yorch) & SP2-A13 (GitHub Actions ci.yml) & \textcolor{verde}{\textbf{Integrada}} \\

\rowcolor{grisclaro}
\nolinkurl{feat/plataforma/ci-prueba-roja} & Jorge (Yorch) & SP2-A13 (Prueba de CI en fallo rojo) & \textcolor{verde}{\textbf{Verificada}} \\

\nolinkurl{feat/plataforma/supabase-auth} & Jorge (Yorch) & SP2-A05 (Supabase RLS y pruebas 8/8) & \textcolor{verde}{\textbf{Integrada}} \\

\rowcolor{grisclaro}
\nolinkurl{docs/equipo-jess} & Jessica (Jess) & SP1-A22 / SP2-A24 (Alta en equipo.md) & \textcolor{verde}{\textbf{Integrada}} \\

\nolinkurl{feat/plataforma/despliegue-entornos} & Valois & SP2-A04 (HTTPS), SP2-A14 (Entornos) & \textcolor{amarillo}{\textbf{En plazo}} \\

\rowcolor{grisclaro}
\nolinkurl{develop} (Commits directos y merges) & Diego, Fer, Mary, Maybe, Paquito, Sergio & A01..A03, A06, A09, A11, A15..A24 & \textcolor{verde}{\textbf{Auditados y Validados}} \\
\bottomrule
\end{tabularx}

\vspace{1.2em}

\section{Análisis Detallado por Integrante}

% ─── 1. MAURICIO ─────────────────────────────────────────────────────
\subsection{1. Santiago De Luis Mauricio — Núcleo}
\textbf{GitHub:} \nolinkurl{Maurisantiagol} · \textbf{Rol:} Integrante de Núcleo
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A08}] \textcolor{verde}{\textbf{Completa (100\%)}} — Módulo \nolinkurl{api/app/ia/} en rama \nolinkurl{feat/nucleo/ia-proveedor} (12 commits). Proveedor simulado determinista y proveedor real Google Gemini Flash-Lite. Validación estricta con Pydantic contra \nolinkurl{explanation.schema.json}, control de presupuesto por análisis (5,120 tokens), timeout de 30s y respuesta estática ante desconexión (RNF-12). Suite de 31 pruebas unitarias pasando con pytest. Insumos en \nolinkurl{santiago-ia-proveedor.md} y carpeta de evidencias.
    \item[\textbf{SP2-A10}] \textcolor{verde}{\textbf{Completa (100\%)}} — \nolinkurl{docs/decisiones/ADR-0005-proveedor-llm.md}: Selección de Gemini Flash-Lite con prueba comparativa real (2 modelos $\times$ 5 hallazgos del corpus-v0 con 10/10 respuestas válidas), límites documentados y costo cero.
    \item[\textbf{SP2-EXTRA}] \textcolor{verde}{\textbf{Contribución Extra (100\%)}} — Diseño, estructuración y desarrollo de la herramienta de generación de reportes del Sprint 2 (\nolinkurl{generar_reportes.py}), proveyendo las plantillas individuales en .docx con cajas de pegado de capturas para los 11 integrantes y el reporte global compilado en LaTeX/PDF.
\end{itemize}

% ─── 2. LUIS FERNANDO ────────────────────────────────────────────────
\subsection{2. Martínez González Luis Fernando — Núcleo (Líder del Proyecto)}
\textbf{GitHub:} \nolinkurl{luisfernandomtzg} · \textbf{Rol:} Líder del Proyecto / Coordinador
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A06}] \textcolor{verde}{\textbf{Completa (100\%)}} — Ratificación de la lista cerrada de reglas (RF-07 a RF-18) con la profesora y definición en \nolinkurl{docs/insumos/sprint-02/LEEME.md}.
    \item[\textbf{SP2-A11}] \textcolor{verde}{\textbf{Completa (100\%)}} — Especificación de los requerimientos de IA en el documento borrador general: tabla de interacción modelo-sistema, validación JSON y criterios de medición.
    \item[\textbf{SP2-A23}] \textcolor{verde}{\textbf{Completa (100\%)}} — Integración, ensamble y estructuración editorial del documento del Sprint 2 (\nolinkurl{Sentinels_Sprint-02_Documento-BORRADOR.pdf}).
    \item[\textbf{Gobernanza}] \textcolor{verde}{\textbf{Completa (100\%)}} — Revisión e integración de PRs a develop (commits 03a1a98, 9f8437e, 4d65148, 6e6f2d7), resolución de dependencias técnicas y reporte de liderazgo.
\end{itemize}

% ─── 3. DIEGO ────────────────────────────────────────────────────────
\subsection{3. González Hernández Diego — Plataforma}
\textbf{GitHub:} \nolinkurl{Diegod1234} · \textbf{Rol:} Integrante de Plataforma
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A15}] \textcolor{verde}{\textbf{Completa (100\%)}} — Tablero de gestión del Sprint 2 en GitHub Projects (\url{https://github.com/users/luisfernandomtzg/projects/1}). Configuración completa de la vista de Sprint 2 con el desglose de las 24 actividades (SP2-A01 a SP2-A24), asignación exacta por persona y actualización al sábado 3 de octubre.
    \item[\textbf{SP2-A16}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{016c317} en develop: carpeta \nolinkurl{docs/insumos/sprint-02/gonzalez-wireframes-ia/} con 3 wireframes de baja fidelidad en PNG (consentimiento previo RN-09, contexto procesado y detalle del hallazgo con etiqueta de origen) y archivo \nolinkurl{readme.md} explicativo.
    \item[\textbf{SP2-A24}] \textcolor{verde}{\textbf{Completa (100\%)}} — Alta en \nolinkurl{docs/equipo.md} y reporte individual del Sprint 2.
\end{itemize}

% ─── 4. JORGE MENDOZA ────────────────────────────────────────────────
\subsection{4. Mendoza Dominguez Jorge Samuel — Plataforma (Líder de Plataforma)}
\textbf{GitHub:} \nolinkurl{YORCH12} · \textbf{Rol:} Líder de Plataforma
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A07}] \textcolor{verde}{\textbf{Completa (100\%)}} — Esqueleto de \nolinkurl{web/} en Next.js 15, TypeScript, Tailwind v4 y ESLint (commits 30a8e22, 36f314a, 5586818, merge 03a1a98).
    \item[\textbf{SP2-A13}] \textcolor{verde}{\textbf{Completa (100\%)}} — Pipeline de CI en \nolinkurl{.github/workflows/ci.yml} (commit ca242a3) con verificación web/API, más rama de prueba en rojo (commit 3cb5a2a).
    \item[\textbf{SP2-A05}] \textcolor{verde}{\textbf{Completa (100\%)}} — Base de datos Supabase con RLS en tabla proyectos y prueba de aislamiento entre dos cuentas con 8/8 validaciones en \nolinkurl{mendoza-auth.md} (commits 03277b3 y ff6108a).
\end{itemize}

% ─── 5. SERGIO VERA ──────────────────────────────────────────────────
\subsection{5. Vera Martínez Sergio Alejandro — Núcleo (Representante)}
\textbf{GitHub:} \nolinkurl{SergioAlejandroVeraMtz} · \textbf{Rol:} Representante de Núcleo
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A03}] \textcolor{verde}{\textbf{Completa (100\%)}} — \nolinkurl{ADR-0002-despliegue.md} (Vercel/Render/Supabase) y \nolinkurl{ADR-0003-entorno-aislado.md} (Docker runc con límites estrictos) en develop (commits 8971092 y 0a9b31e).
    \item[\textbf{SP2-A09}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{f540391} en develop: \nolinkurl{vera-prompt-explicacion-v0.md}, esquema JSON \nolinkurl{vera-esquema-explicacion.json}, script \nolinkurl{generar_explicaciones.py} y 5 respuestas del modelo validadas en \nolinkurl{vera-explicaciones-v0/} sobre los defectos del corpus-v0.
    \item[\textbf{SP2-A24}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{a23d3ed} en develop con alta individual en \nolinkurl{docs/equipo.md}.
\end{itemize}

% ─── 6. MARIANA FLORES ───────────────────────────────────────────────
\subsection{6. Flores López Mariana — Análisis y Documentación}
\textbf{GitHub:} \nolinkurl{marianafloreslopez99} · \textbf{Rol:} Integrante de Análisis y Documentación
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A17}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{64f3b60}: \nolinkurl{flores-casos-de-uso-ia.md} (531 líneas) con especificación de fichas CU-12 a CU-17, entradas/salidas de IA y comportamiento ante timeout (RNF-12).
    \item[\textbf{SP2-A21}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{f189880}: \nolinkurl{flores-aceptacion-ia-v0.md} (391 líneas) con conjunto de evaluación v0 (5 explicaciones esperadas) y escenarios de aceptación formales RF-21 a RF-34.
\end{itemize}

% ─── 7. HANNIA ORTIZ ─────────────────────────────────────────────────
\subsection{7. Ortiz Santillan Hannia Maybelline — Análisis y Documentación}
\textbf{GitHub:} \nolinkurl{Hannia-mos7} · \textbf{Rol:} Integrante de Análisis y Documentación
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A02}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{f5db2a7}: \nolinkurl{docs/insumos/sprint-02/ortiz-mockups/} con 3 pantallas PNG en media fidelidad, paleta institucional y \nolinkurl{README.md}.
    \item[\textbf{SP2-A22}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{89ae4a2}: \nolinkurl{ortiz-marco-ia.md} con 6 referencias APA 7 sobre LLMs, agentes, alucinación y OWASP Top 10 for LLM, más tabla de trazabilidad.
\end{itemize}

% ─── 8. FRANCISCO SANTIAGO ───────────────────────────────────────────
\subsection{8. Santiago Illoldi Francisco Javier — Análisis y Documentación}
\textbf{GitHub:} \nolinkurl{paquito123santiago-prog} · \textbf{Rol:} Integrante de Análisis y Documentación
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A19}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commits \texttt{c3dd3a6} y \texttt{47031ed}: \nolinkurl{santiago-illoldi-revision-rf-ia.md} con revisión de requerimientos de IA y criterios de medición.
    \item[\textbf{SP2-A20}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commits \texttt{c56d982}, \texttt{7ff3be7} y \texttt{1927098}: \nolinkurl{santiago-illoldi-trazabilidad-v1.md} con matriz completa RF $\times$ Actor $\times$ Sprint recalibrado.
\end{itemize}

% ─── 9. JESSICA TORIBIO ──────────────────────────────────────────────
\subsection{9. Toribio Segura Alma Jessica — Plataforma}
\textbf{GitHub:} \nolinkurl{jessica20051111-pixel} · \textbf{Rol:} Integrante de Plataforma
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A12}] \textcolor{verde}{\textbf{Completa (100\%)}} — Commit \texttt{22b2b11} (merge 9f8437e): Esqueleto de FastAPI con \texttt{GET /health} respondiendo 200, pytest configurado y contrato OpenAPI v0.1 (\nolinkurl{toribio-api-v0-1.yaml}) con puntos de IA.
    \item[\textbf{SP2-A24}] \textcolor{verde}{\textbf{Completa (100\%)}} — Alta en \nolinkurl{docs/equipo.md} (commits 4edaadd y 4d65148) y reporte individual.
\end{itemize}

% ─── 10. MARIA FERNANDA ──────────────────────────────────────────────
\subsection{10. Olivares Morales Maria Fernanda — Análisis y Documentación}
\textbf{GitHub:} \nolinkurl{ferlolivares} · \textbf{Rol:} Líder de Análisis y Documentación
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A01}] \textcolor{amarillo}{\textbf{En plazo regular (0\%)}} — Diagrama de casos de uso CU-01 a CU-17 y fichas detalladas CU-01 a CU-11 en proceso de integración antes del cierre oficial del sprint (martes 6 de octubre a las 07:00).
    \item[\textbf{SP2-A18}] \textcolor{amarillo}{\textbf{En plazo / Programada (0\%)}} — Revisión formal del documento borrador general. Programada según LEEME.md para el lunes 5 de octubre a las 18:00 hrs tras la entrega del borrador el domingo 4 de octubre.
    \item[\textbf{SP2-A24}] \textcolor{verde}{\textbf{Completa (100\%)}} — Alta en \nolinkurl{docs/equipo.md} (commit c780457) y reporte individual.
\end{itemize}

% ─── 11. VALOIS ──────────────────────────────────────────────────────
\subsection{11. Valois Dominguez Juan José — Plataforma}
\textbf{GitHub:} \nolinkurl{Acerina014} · \textbf{Rol:} Integrante de Plataforma
\begin{itemize}[leftmargin=1.2cm, itemsep=3pt]
    \item[\textbf{SP2-A04}] \textcolor{amarillo}{\textbf{En plazo regular (0\%)}} — Despliegue en la nube de web (Vercel) y API (Render /health) con HTTPS y redirección forzosa, en proceso de entrega antes del martes 6 de octubre a las 07:00.
    \item[\textbf{SP2-A14}] \textcolor{amarillo}{\textbf{En plazo regular (0\%)}} — Plantilla \nolinkurl{.env.example}, \nolinkurl{docs/entornos.md} y auditoría de escaneo de secretos sin credenciales en repo, en proceso de integración.
    \item[\textbf{SP2-A24}] \textcolor{verde}{\textbf{Completa (100\%)}} — Alta en \nolinkurl{docs/equipo.md} (commit 154f627) y reporte individual.
\end{itemize}

\vspace{1.2em}

\section{Tabla Resumen de Cumplimiento Técnico al 3 de Octubre}

\renewcommand{\arraystretch}{1.25}
\noindent
\begin{tabularx}{\textwidth}{
  >{\raggedright\arraybackslash\textbf\small}p{4.2cm}
  >{\raggedright\arraybackslash\small}p{3.2cm}
  >{\centering\arraybackslash\small}p{1.6cm}
  >{\centering\arraybackslash\small}p{1.6cm}
  >{\centering\arraybackslash\small}p{1.8cm}
  >{\centering\arraybackslash\small}X
}
\toprule
\rowcolor{sentblue}
\textcolor{white}{\textbf{Integrante}} & 
\textcolor{white}{\textbf{Subequipo}} & 
\textcolor{white}{\textbf{Asignadas}} & 
\textcolor{white}{\textbf{Completas}} & 
\textcolor{white}{\textbf{En Plazo}} & 
\textcolor{white}{\textbf{Cumplimiento}} \\
\midrule
\rowcolor{grisclaro}
Mauricio Santiago (Mau) & Núcleo & 2 (+Extra) & 2 (+Extra) & 0 & \textcolor{verde}{\textbf{100\% (+Tooling)}} \\
Luis Fernando Martínez (Fer) & Núcleo / Líder & 3 & 3 & 0 & \textcolor{verde}{\textbf{100\%}} \\
\rowcolor{grisclaro}
Diego González Hernández & Plataforma & 2 & 2 & 0 & \textcolor{verde}{\textbf{100\%}} \\
Jorge Mendoza (Yorch) & Plataforma / Líder & 3 & 3 & 0 & \textcolor{verde}{\textbf{100\%}} \\
\rowcolor{grisclaro}
Sergio Vera Martínez & Núcleo & 3 & 3 & 0 & \textcolor{verde}{\textbf{100\%}} \\
Mariana Flores (Mary) & Análisis y Doc. & 2 & 2 & 0 & \textcolor{verde}{\textbf{100\%}} \\
\rowcolor{grisclaro}
Hannia Ortiz (Maybe) & Análisis y Doc. & 2 & 2 & 0 & \textcolor{verde}{\textbf{100\%}} \\
Francisco Javier Santiago & Análisis y Doc. & 2 & 2 & 0 & \textcolor{verde}{\textbf{100\%}} \\
\rowcolor{grisclaro}
Alma Jessica Toribio (Jess) & Plataforma & 2 & 2 & 0 & \textcolor{verde}{\textbf{100\%}} \\
Maria Fernanda Olivares & Análisis / Líder & 2 & 0 & 2 & \textcolor{amarillo}{\textbf{En plazo*}} \\
\rowcolor{grisclaro}
Juan José Valois & Plataforma & 2 & 0 & 2 & \textcolor{amarillo}{\textbf{En plazo}} \\
\bottomrule
\end{tabularx}

\vspace{0.6em}
\noindent
\footnotesize
\textit{*Nota de calendario: Maria Fernanda Olivares tiene agendada la revisión formal (SP2-A18) para el lunes 5 de octubre tras la entrega del borrador el domingo 4 de octubre. Juan José Valois tiene entregas en proceso que cierran con el fin de sprint el martes 6 de octubre a las 07:00 hrs.}

\vspace{1.2em}

\begin{tcolorbox}[colback=sentlight,colframe=sentblue,arc=2mm,boxrule=1pt,title=\textbf{Conclusiones de la Auditoría Técnica}]
\small
\begin{enumerate}[leftmargin=0.5cm, itemsep=2pt]
    \item \textbf{Capa de IA en marcha temprana y completa:} Se dio cumplimiento total al requerimiento docente de adelantar IA al Sprint 2. El proveedor simulado y real (Gemini) está implementado con 31 pruebas unitarias pasando, se definió la ADR-0005, se generaron las explicaciones sobre el corpus con prompt v0 y validación de esquema, y se completaron las fichas de casos de uso CU-12 a CU-17, wireframes y mockups.
    \item \textbf{Desarrollo e integración continua activos:} Next.js 15 y FastAPI se encuentran integrados en develop con pipeline de GitHub Actions automatizado y Supabase con RLS funcional y probado.
    \item \textbf{Gestión y herramientas centralizadas:} El tablero de GitHub Projects refleja el estado de las 24 actividades, y la generación estandarizada de reportes agiliza la entrega institucional de los 11 integrantes.
\end{enumerate}
\end{tcolorbox}

\end{document}
"""


# ──────────────────────────────────────────────────────────────────────
# EJECUCIÓN PRINCIPAL
# ──────────────────────────────────────────────────────────────────────


def crear_docx_global(output_path):
    """
    Crea la versión DOCX del Reporte Global de Cumplimiento Técnico del Sprint 2,
    con diseño ejecutivo, tablas con formato corporativo, resumen de auditoría
    y conclusiones detalladas.
    """
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Estilo base
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    # Título Principal
    p_titulo = doc.add_paragraph()
    p_titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_titulo.paragraph_format.space_before = Pt(0)
    p_titulo.paragraph_format.space_after = Pt(2)
    r_titulo = p_titulo.add_run('Reporte Global de Cumplimiento Técnico · Sprint 2')
    r_titulo.bold = True
    r_titulo.font.size = Pt(18)
    r_titulo.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run('Proyecto Sentinels — Análisis Estático de Código Asistido por IA')
    r_sub.font.size = Pt(11)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Tabla de Metadatos
    table_meta = doc.add_table(rows=4, cols=2)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ('Periodo Oficial del Sprint', '29 de septiembre al 6 de octubre de 2026'),
        ('Corte de Auditoría y Validación', 'Sábado 3 de octubre de 2026, 21:30 hrs'),
        ('Repositorio Oficial', 'https://github.com/luisfernandomtzg/sentinels (rama develop)'),
        ('Cierre Formal del Sprint', 'Martes 6 de octubre de 2026, 07:00 hrs (Entrega individual en Teams)'),
    ]
    col_widths_meta = [Inches(2.5), Inches(4.0)]
    for i, (k, v) in enumerate(meta_data):
        r = table_meta.rows[i]
        c0, c1 = r.cells[0], r.cells[1]
        c0.width, c1.width = col_widths_meta[0], col_widths_meta[1]
        c0.text, c1.text = k, v
        for p in c0.paragraphs:
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
        for p in c1.paragraphs:
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for run in p.runs:
                run.font.size = Pt(10)
        set_cell_shading(c0, 'E8EDF3')
        set_cell_shading(c1, 'FAFAFA')
        set_cell_borders(c0,
                         top={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         bottom={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         left={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         right={'val': 'single', 'sz': 4, 'color': 'D0D7DE'})
        set_cell_borders(c1,
                         top={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         bottom={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         left={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         right={'val': 'single', 'sz': 4, 'color': 'D0D7DE'})

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Resumen Ejecutivo
    h2_res = doc.add_heading('Resumen Ejecutivo', level=2)
    h2_res.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_res.runs[0].font.size = Pt(13)

    p_res1 = doc.add_paragraph(
        'Este documento consolida la auditoría técnica integral y el estado de avance del repositorio oficial '
        'sentinels tras la sincronización de la rama develop al corte del sábado 3 de octubre de 2026 a las 21:30 hrs. '
        'Se analizaron exhaustivamente las 13 ramas activas y más de 103 commits históricos generados por los 11 integrantes '
        'del equipo frente a los entregables comprometidos en docs/insumos/sprint-02/LEEME.md y en la sección 6.2 de '
        'Sentinels_Sprint-02_Documento-BORRADOR.pdf.'
    )
    p_res1.paragraph_format.space_after = Pt(6)

    # Callout box
    tbl_callout = doc.add_table(rows=1, cols=1)
    tbl_callout.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_box = tbl_callout.cell(0, 0)
    c_box.width = Inches(6.5)
    set_cell_shading(c_box, 'E8F5E9')
    set_cell_borders(c_box,
                     top={'val': 'single', 'sz': 8, 'color': '2E7D32'},
                     bottom={'val': 'single', 'sz': 8, 'color': '2E7D32'},
                     left={'val': 'single', 'sz': 8, 'color': '2E7D32'},
                     right={'val': 'single', 'sz': 8, 'color': '2E7D32'})
    p_callout = c_box.paragraphs[0]
    p_callout.paragraph_format.space_before = Pt(6)
    p_callout.paragraph_format.space_after = Pt(6)
    r_c_bold = p_callout.add_run('Estado Sobresaliente de Cumplimiento Técnico: ')
    r_c_bold.bold = True
    r_c_bold.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
    r_c_text = p_callout.add_run(
        '9 de los 11 integrantes han completado al 100% sus actividades asignadas con evidencia verificada en git y en las '
        'herramientas de gestión. Diego González Hernández concluyó al 100% el tablero de GitHub Projects (SP2-A15) y los '
        'wireframes de IA (SP2-A16). Sergio Vera Martínez integró formalmente los entregables de IA de SP2-A09 (prompt v0, '
        'esquema JSON y respuestas sobre el corpus validadas). Mauricio Santiago De Luis completó la capa de IA (SP2-A08), '
        'ADR-0005 (SP2-A10) y aportó como valor agregado la automatización de reportes individuales y reporte global para todo el '
        'equipo. Luis Fernando Martínez González coordinó la ratificación de reglas (SP2-A06), requerimientos de IA (SP2-A11), '
        'ensamble general (SP2-A23) y gobernanza de develop. Los 2 integrantes restantes (María Fernanda Olivares y Juan José Valois) '
        'se encuentran trabajando dentro de su programación regular («En plazo»).'
    )
    r_c_text.font.size = Pt(10)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Métricas consolidadas (Table)
    tbl_metrics = doc.add_table(rows=2, cols=4)
    tbl_metrics.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w_m = [Inches(1.6), Inches(1.6), Inches(1.6), Inches(1.7)]
    metrics_heads = ['Ramas Analizadas', 'Commits Totales', 'Integrantes al 100%', 'Entregables en Repo']
    metrics_vals = ['13', '103+', '9 / 11', '19 / 21']
    for j in range(4):
        c_h = tbl_metrics.cell(0, j)
        c_v = tbl_metrics.cell(1, j)
        c_h.width, c_v.width = col_w_m[j], col_w_m[j]
        c_h.text = metrics_heads[j]
        c_v.text = metrics_vals[j]
        set_cell_shading(c_h, '1F497D')
        set_cell_shading(c_v, 'F4F6F9')
        set_cell_borders(c_h,
                         top={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         bottom={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         left={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         right={'val': 'single', 'sz': 4, 'color': 'D0D7DE'})
        set_cell_borders(c_v,
                         top={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         bottom={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         left={'val': 'single', 'sz': 4, 'color': 'D0D7DE'},
                         right={'val': 'single', 'sz': 4, 'color': 'D0D7DE'})
        for p in c_h.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        for p in c_v.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(13)
                r.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Section 1: Mapeo de Ramas
    h2_ramas = doc.add_heading('1. Mapeo de Ramas del Repositorio', level=2)
    h2_ramas.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_ramas.runs[0].font.size = Pt(13)

    tbl_ramas = doc.add_table(rows=10, cols=4)
    tbl_ramas.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w_r = [Inches(2.5), Inches(1.3), Inches(1.7), Inches(1.0)]
    r_headers = ['Rama en Repositorio', 'Autor(es)', 'Actividad Asignada', 'Estado']
    for j, h in enumerate(r_headers):
        c = tbl_ramas.cell(0, j)
        c.width = col_w_r[j]
        c.text = h
        set_cell_shading(c, '1F497D')
        for p in c.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [1, 3] else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    ramas_data = [
        ('feat/nucleo/ia-proveedor', 'Mauricio (Mau)', 'SP2-A08 (Proveedor IA), SP2-A10 (ADR-0005)', 'Completa e Integrada'),
        ('feat/plataforma/esqueleto-web\nfeat/plataforma/web-scaffold', 'Jorge (Yorch)', 'SP2-A07 (Next.js 15, lint/build verde)', 'Integrada'),
        ('feat/plataforma/api-esqueleto', 'Jessica (Jess)', 'SP2-A12 (FastAPI /health + OpenAPI v0.1)', 'Integrada'),
        ('feat/plataforma/ci', 'Jorge (Yorch)', 'SP2-A13 (GitHub Actions ci.yml)', 'Integrada'),
        ('feat/plataforma/ci-prueba-roja', 'Jorge (Yorch)', 'SP2-A13 (Prueba de CI en fallo rojo)', 'Verificada'),
        ('feat/plataforma/supabase-auth', 'Jorge (Yorch)', 'SP2-A05 (Supabase RLS y pruebas 8/8)', 'Integrada'),
        ('docs/equipo-jess', 'Jessica (Jess)', 'SP1-A22 / SP2-A24 (Alta en equipo.md)', 'Integrada'),
        ('feat/plataforma/despliegue-entornos', 'Valois', 'SP2-A04 (HTTPS), SP2-A14 (Entornos)', 'En plazo'),
        ('develop (Commits directos y merges)', 'Diego, Fer, Mary, Maybe, Paquito, Sergio', 'A01..A03, A06, A09, A11, A15..A24', 'Auditados y Validados'),
    ]

    for i, (b_name, b_author, b_act, b_stat) in enumerate(ramas_data):
        row = tbl_ramas.rows[i + 1]
        bg = 'FFFFFF' if i % 2 == 0 else 'F8FAFC'
        for j, val in enumerate([b_name, b_author, b_act, b_stat]):
            cell = row.cells[j]
            cell.width = col_w_r[j]
            cell.text = val
            set_cell_shading(cell, bg)
            set_cell_borders(cell,
                             top={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             bottom={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             left={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             right={'val': 'single', 'sz': 4, 'color': 'E2E8F0'})
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [1, 3] else WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(9)
                    if j == 0:
                        r.font.name = 'Consolas'
                    if j == 3 and ('Completa' in val or 'Integrada' in val or 'Verificada' in val or 'Auditados' in val):
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
                    elif j == 3 and 'En plazo' in val:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0xB4, 0x53, 0x09)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Section 2: Análisis Detallado por Integrante
    h2_det = doc.add_heading('2. Análisis Técnico Detallado por Integrante', level=2)
    h2_det.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_det.runs[0].font.size = Pt(13)

    for idx, datos in enumerate(INTEGRANTES):
        p_int = doc.add_paragraph()
        p_int.paragraph_format.space_before = Pt(8)
        p_int.paragraph_format.space_after = Pt(2)
        r_int_num = p_int.add_run(f"2.{idx+1} {datos['nombre']} — {datos['subequipo']}")
        r_int_num.bold = True
        r_int_num.font.size = Pt(11.5)
        r_int_num.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

        p_meta = doc.add_paragraph()
        p_meta.paragraph_format.left_indent = Inches(0.15)
        p_meta.paragraph_format.space_after = Pt(4)
        rol_cap = datos['rol'].capitalize()
        r_gh = p_meta.add_run(f"Usuario GitHub: @{datos['github']}  |  Rol: {rol_cap}  |  Cumplimiento: ")
        r_gh.font.size = Pt(9.5)
        r_pct_val = p_meta.add_run(datos.get('promedio_texto', '100 %'))
        r_pct_val.bold = True
        r_pct_val.font.size = Pt(9.5)
        if '100' in datos.get('promedio_texto', ''):
            r_pct_val.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
        else:
            r_pct_val.font.color.rgb = RGBColor(0xB4, 0x53, 0x09)

        for ev in datos['evidencias_detalle']:
            p_ev = doc.add_paragraph()
            p_ev.paragraph_format.left_indent = Inches(0.25)
            p_ev.paragraph_format.space_after = Pt(3)
            r_tag = p_ev.add_run(f"• [{ev['tag']}] {ev['titulo']}: ")
            r_tag.bold = True
            r_tag.font.size = Pt(9.5)
            r_tag.font.color.rgb = RGBColor(0x0D, 0x23, 0x3A)
            r_txt = p_ev.add_run(ev['texto'])
            r_txt.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Section 3: Tabla Resumen de Cumplimiento Técnico
    h2_tbl = doc.add_heading('3. Tabla Resumen de Cumplimiento Técnico al 3 de Octubre', level=2)
    h2_tbl.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_tbl.runs[0].font.size = Pt(13)

    tbl_summary = doc.add_table(rows=12, cols=6)
    tbl_summary.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w_s = [Inches(1.8), Inches(1.5), Inches(0.7), Inches(0.7), Inches(0.7), Inches(1.1)]
    s_headers = ['Integrante', 'Subequipo', 'Asignadas', 'Completas', 'En Plazo', 'Cumplimiento']
    for j, h in enumerate(s_headers):
        c = tbl_summary.cell(0, j)
        c.width = col_w_s[j]
        c.text = h
        set_cell_shading(c, '1F497D')
        for p in c.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j >= 2 else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    summary_rows = [
        ('Mauricio Santiago (Mau)', 'Núcleo', '2 (+Extra)', '2 (+Extra)', '0', '100% (+Tooling)'),
        ('Luis Fernando Martínez (Fer)', 'Núcleo / Líder', '3', '3', '0', '100%'),
        ('Diego González Hernández', 'Plataforma', '2', '2', '0', '100%'),
        ('Jorge Mendoza (Yorch)', 'Plataforma / Líder', '3', '3', '0', '100%'),
        ('Sergio Vera Martínez', 'Núcleo', '3', '3', '0', '100%'),
        ('Mariana Flores (Mary)', 'Análisis y Doc.', '2', '2', '0', '100%'),
        ('Hannia Ortiz (Maybe)', 'Análisis y Doc.', '2', '2', '0', '100%'),
        ('Francisco Javier Santiago', 'Análisis y Doc.', '2', '2', '0', '100%'),
        ('Alma Jessica Toribio (Jess)', 'Plataforma', '2', '2', '0', '100%'),
        ('Maria Fernanda Olivares', 'Análisis / Líder', '2', '0', '2', 'En plazo*'),
        ('Juan José Valois', 'Plataforma', '2', '0', '2', 'En plazo'),
    ]

    for i, row_data in enumerate(summary_rows):
        row = tbl_summary.rows[i + 1]
        bg = 'FFFFFF' if i % 2 == 0 else 'F8FAFC'
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.width = col_w_s[j]
            cell.text = val
            set_cell_shading(cell, bg)
            set_cell_borders(cell,
                             top={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             bottom={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             left={'val': 'single', 'sz': 4, 'color': 'E2E8F0'},
                             right={'val': 'single', 'sz': 4, 'color': 'E2E8F0'})
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j >= 2 else WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    if j == 0:
                        r.bold = True
                    if j == 5 and '100' in val:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
                    elif j == 5 and 'En plazo' in val:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0xB4, 0x53, 0x09)

    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(4)
    p_note.paragraph_format.space_after = Pt(8)
    r_note = p_note.add_run(
        '*Nota de calendario: Maria Fernanda Olivares tiene agendada la revisión formal (SP2-A18) para el lunes 5 de octubre tras la entrega del borrador el domingo 4 de octubre. Juan José Valois tiene entregas en proceso que cierran junto con el sprint el martes 6 de octubre a las 07:00 hrs.'
    )
    r_note.font.italic = True
    r_note.font.size = Pt(8.5)
    r_note.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Section 4: Conclusiones
    h2_conc = doc.add_heading('4. Conclusiones de la Auditoría Técnica', level=2)
    h2_conc.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h2_conc.runs[0].font.size = Pt(13)

    conclusiones = [
        ('Capa de IA en marcha temprana y completa: ', 'Se dio cumplimiento total a la directriz docente de anticipar la IA al Sprint 2. El proveedor simulado y real (Gemini Flash-Lite) cuenta con 31 pruebas unitarias pasando, se definió formalmente la decisión arquitectónica ADR-0005, se generaron las explicaciones del corpus con prompt v0 y validación de esquema, y se completaron los casos de uso CU-12 a CU-17, wireframes y mockups de media fidelidad.'),
        ('Desarrollo e integración continua activos: ', 'Next.js 15 y FastAPI se integraron en develop con pipeline automatizado de GitHub Actions (ci.yml) validando build web y pytest de backend en cada PR, y Supabase con RLS funcional y probado con dos cuentas.'),
        ('Gestión, coordinación y herramientas centralizadas: ', 'El tablero oficial en GitHub Projects refleja el estado de las 24 actividades, y la generación estandarizada de reportes individuales (.docx) agiliza la entrega institucional de los 11 integrantes en Teams.')
    ]

    for c_title, c_desc in conclusiones:
        p_c = doc.add_paragraph()
        p_c.paragraph_format.left_indent = Inches(0.2)
        p_c.paragraph_format.space_after = Pt(4)
        r_ct = p_c.add_run(f'• {c_title}')
        r_ct.bold = True
        r_ct.font.size = Pt(9.5)
        r_ct.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
        r_cd = p_c.add_run(c_desc)
        r_cd.font.size = Pt(9.5)

    doc.save(output_path)
    print(f'  ✓ Reporte Global DOCX generado: {output_path}')


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generador y auditor de reportes de Sprint — Sentinels")
    parser.add_argument("--sprint", type=int, default=2, help="Número de sprint a procesar (default: 2)")
    parser.add_argument("--usuario", type=str, default=None, help="Filtrar generación por nombre o apellido de usuario")
    parser.add_argument("--solo-global", action="store_true", help="Generar únicamente el reporte global (DOCX y PDF)")
    args = parser.parse_args()

    sprint_num = args.sprint
    sprint_folder_name = f"sprint {sprint_num} Reportes"
    sprint_reportes_dir = os.path.join(WORKSPACE_ROOT, sprint_folder_name)
    sprint_tec_dir = os.path.join(WORKSPACE_ROOT, "reportes", f"sprint-{sprint_num:02d}")
    os.makedirs(sprint_reportes_dir, exist_ok=True)
    os.makedirs(sprint_tec_dir, exist_ok=True)

    print("═" * 70)
    print(f"  GENERADOR Y AUDITOR DE REPORTES — SPRINT {sprint_num} — SENTINELS")
    print("═" * 70)
    print(f"\n[1] Directorio destino verificado: {sprint_reportes_dir}")

    # 1. Generar reporte global LaTeX
    latex_path = os.path.join(sprint_tec_dir, f"reporte_global_sprint{sprint_num}.tex")
    with open(latex_path, "w", encoding="utf-8") as f:
        f.write(LATEX_CONTENT)
    print(f"[2] Archivo LaTeX global actualizado: {latex_path}")

    # 2. Generar DOCX individuales organizados por integrante (si no se pidió solo global)
    if not args.solo_global:
        print("\n[3] Generando reportes DOCX con placeholders y organizando en carpetas...")
        for datos in INTEGRANTES:
            if args.usuario and args.usuario.lower() not in datos["nombre"].lower() and args.usuario.lower() not in datos["apellido_archivo"].lower():
                continue
            user_folder = os.path.join(sprint_reportes_dir, datos["carpeta_nombre"])
            os.makedirs(user_folder, exist_ok=True)
            docx_in_folder = os.path.join(user_folder, f"Sentinels_Sprint-{sprint_num:02d}_{datos['apellido_archivo']}.docx")
            crear_docx_individual(datos, docx_in_folder)

            docx_in_tec = os.path.join(sprint_tec_dir, f"Sentinels_Sprint-{sprint_num:02d}_{datos['apellido_archivo']}.docx")
            shutil.copy2(docx_in_folder, docx_in_tec)

    # 3. Generar Reporte Global en formato DOCX
    print("\n[4] Generando Reporte Global en formato DOCX...")
    global_docx_sprint = os.path.join(sprint_reportes_dir, f"reporte_global_sprint{sprint_num}.docx")
    global_docx_alias = os.path.join(sprint_reportes_dir, f"Sentinels_Sprint-{sprint_num:02d}_Reporte_Global.docx")
    global_docx_tec = os.path.join(sprint_tec_dir, f"reporte_global_sprint{sprint_num}.docx")
    global_docx_root = os.path.join(ROOT_DIR, f"reporte_global_sprint{sprint_num}.docx")

    crear_docx_global(global_docx_sprint)
    shutil.copy2(global_docx_sprint, global_docx_alias)
    shutil.copy2(global_docx_sprint, global_docx_tec)
    shutil.copy2(global_docx_sprint, global_docx_root)
    print(f"  ✓ Reporte Global DOCX sincronizado en {sprint_folder_name}/: {global_docx_sprint}")
    print(f"  ✓ Reporte Global DOCX sincronizado en raíz: {global_docx_root}")

    # 4. Compilar LaTeX a PDF (2 pasadas con pdflatex)
    print("\n[5] Compilando reporte LaTeX a PDF con pdflatex...")
    try:
        cmd = ["pdflatex", "-interaction=nonstopmode", f"reporte_global_sprint{sprint_num}.tex"]
        subprocess.run(cmd, cwd=sprint_tec_dir, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(cmd, cwd=sprint_tec_dir, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        pdf_src = os.path.join(sprint_tec_dir, f"reporte_global_sprint{sprint_num}.pdf")
        if os.path.exists(pdf_src):
            print(f"  ✓ PDF generado en sprint-{sprint_num:02d}: {pdf_src}")
            pdf_root = os.path.join(ROOT_DIR, f"reporte_global_sprint{sprint_num}.pdf")
            pdf_sprint_folder = os.path.join(sprint_reportes_dir, f"reporte_global_sprint{sprint_num}.pdf")
            shutil.copy2(pdf_src, pdf_root)
            shutil.copy2(pdf_src, pdf_sprint_folder)
            print(f"  ✓ PDF sincronizado en raíz: {pdf_root}")
            print(f"  ✓ PDF sincronizado en {sprint_folder_name}/: {pdf_sprint_folder}")

        # Limpiar archivos auxiliares de pdflatex
        for ext in ['.aux', '.log', '.out']:
            aux_file = os.path.join(sprint_tec_dir, f"reporte_global_sprint{sprint_num}{ext}")
            if os.path.exists(aux_file):
                os.remove(aux_file)
    except Exception as e:
        print(f"  ⚠ Advertencia en compilación de PDF: {e}")

    print("\n" + "═" * 70)
    print("  PROCESO COMPLETADO SATISFACTORIAMENTE")
    print("═" * 70)


if __name__ == "__main__":
    main()
