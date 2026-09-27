# SP1-A11 — Borrador del contrato de API (OpenAPI v0)

**Responsable:** Alma Jessica Toribio Segura  

## 1. Objetivo

Definir de manera preliminar las direcciones de la API que utilizará la aplicación web para comunicarse con el backend, indicando el método HTTP, los datos principales de entrada y salida y el requerimiento funcional relacionado.

Esta propuesta corresponde a la versión OpenAPI v0 y podrá ajustarse durante los siguientes sprints.

## 2. Endpoints propuestos

| Método | Endpoint | Descripción | RF |
|---|---|---|---|
| POST | `/auth/register` | Registrar usuario | RF-01 |
| POST | `/auth/login` | Iniciar sesión | RF-01 |
| GET | `/projects` | Obtener proyectos del usuario | RF-02 |
| POST | `/projects` | Crear proyecto | RF-02 |
| GET | `/projects/{projectId}` | Consultar proyecto | RF-02 |
| DELETE | `/projects/{projectId}` | Eliminar proyecto | RN-07 |
| POST | `/projects/{projectId}/upload` | Cargar proyecto mediante ZIP | RF-03 |
| POST | `/projects/{projectId}/github` | Cargar repositorio público de GitHub | RF-04 |
| POST | `/projects/{projectId}/code` | Cargar código Python directamente | RF-05 |
| POST | `/projects/{projectId}/context` | Agregar contexto al proyecto | RF-06 |
| POST | `/projects/{projectId}/analyses` | Solicitar análisis | RF-25 |
| GET | `/analyses/{analysisId}/status` | Consultar estado del análisis | RF-25 |
| GET | `/analyses/{analysisId}/findings` | Consultar hallazgos | RF-25 |
| GET | `/analyses/{analysisId}/recommendations` | Consultar recomendaciones | RF-19 / RF-23 |
| GET | `/projects/{projectId}/history` | Consultar historial | RF-27 |
| GET | `/projects/{projectId}/report/json` | Exportar reporte en JSON | RF-26 |
| GET | `/projects/{projectId}/report/pdf` | Exportar reporte en PDF | RF-26 |

## 3. Datos de entrada y salida

| Operación | Datos de entrada | Respuesta principal |
|---|---|---|
| Registro | Correo y contraseña | Identificador y correo del usuario |
| Inicio de sesión | Correo y contraseña | Token de acceso |
| Crear proyecto | Nombre y descripción | Datos del proyecto creado |
| Cargar ZIP | Archivo ZIP | Lista de archivos Python o error de validación |
| Cargar GitHub | URL del repositorio público | Lista de archivos Python o error |
| Pegar código | Nombre del archivo y contenido | Confirmación de código agregado |
| Agregar contexto | Contenido y formato | Confirmación de contexto agregado |
| Solicitar análisis | Identificador del proyecto | Identificador del análisis y estado |
| Consultar hallazgos | Identificador del análisis | Lista de hallazgos |
| Consultar recomendaciones | Identificador del análisis | Lista de recomendaciones |

## 4. Estructura propuesta de hallazgo

Para que Plataforma pueda mostrar los resultados del motor de análisis, se propone que cada hallazgo contenga los siguientes campos:

| Campo | Descripción |
|---|---|
| `id` | Identificador del hallazgo. |
| `file` | Archivo donde se encontró el problema. |
| `line` | Línea relacionada con el hallazgo. |
| `rule` | Regla que originó el hallazgo. |
| `severity` | Severidad del hallazgo. |
| `instrument` | Origen: regla estática, herramienta externa o IA. |
| `message` | Descripción del hallazgo. |
| `confidence` | Nivel de confianza del resultado. |

## 5. Ejemplos

### 5.1 Crear proyecto

**POST `/projects`**

Solicitud:

```json
{
  "name": "Mi proyecto Python",
  "description": "Proyecto para analizar"
}
```

Respuesta:

```json
{
  "id": "proj_001",
  "name": "Mi proyecto Python",
  "description": "Proyecto para analizar",
  "created_at": "2026-09-29T12:00:00Z"
}
```

### 5.2 Solicitar análisis

**POST `/projects/{projectId}/analyses`**

Solicitud:

```json
{
  "include_context": true
}
```

Respuesta:

```json
{
  "analysis_id": "analysis_001",
  "project_id": "proj_001",
  "status": "queued"
}
```

## 6. Errores principales

| HTTP | Código | Descripción |
|---|---|---|
| 400 | `BAD_REQUEST` | Datos de entrada inválidos. |
| 401 | `UNAUTHORIZED` | Usuario no autenticado. |
| 403 | `FORBIDDEN` | Usuario sin permisos. |
| 404 | `NOT_FOUND` | Recurso inexistente. |
| 413 | `FILE_TOO_LARGE` | Archivo demasiado grande. |
| 422 | `VALIDATION_ERROR` | Datos que no cumplen las validaciones. |
| 500 | `INTERNAL_ERROR` | Error interno del servidor. |

## 7. Observaciones

El contrato es una propuesta inicial para coordinar la comunicación entre la aplicación web y el backend.

Los nombres de endpoints, campos y respuestas deberán validarse con el resto del subequipo Plataforma y con Núcleo, especialmente en las operaciones relacionadas con análisis, hallazgos y recomendaciones.
