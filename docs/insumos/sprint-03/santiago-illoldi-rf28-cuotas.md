# Precisión de RF-28 y RN-04: las dos cuotas diarias

> Recibido por WhatsApp el sáb 10-oct 12:48 como `RF-28_RN-04_cuotas_SantiagoIlloldi.docx` (Francisco Javier Santiago Illoldi) y subido por Fer a
> su nombre en Markdown, sin cambiar el texto. El original `.docx` queda en el espejo local de insumos del coordinador.

- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 10 de octubre de 2026 · Sprint 3
- **Fuente:** `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1 (RF-28, «Reporte y administración»), sección 4.2 (RN-04) y descripción de ACT-2 · Administrador.

## 1 · Motivo del cambio
RF-28 menciona solo la cuota de «análisis por día» y RN-04 dice que «cada análisis consume una unidad de la cuota diaria del usuario». En el Sprint 3, SP3-A08 implementa otra cuota: el número de consultas al modelo de lenguaje por usuario y por día (20, provisional), con respuesta 429 al agotarse. Sin este cambio, el documento contradice lo que se programa. Se precisan RF-28 y RN-04 para que nombren las dos cuotas, y se ajusta la descripción del administrador.

## 2 · RF-28

**Redacción actual (Sprint 2)**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-28 | El administrador configura cuotas y reglas activas: tamaño máximo, análisis por día, umbrales, reglas encendidas o apagadas y proveedor del modelo de lenguaje. | Cambiar un umbral cambia el resultado del siguiente análisis. | Propuesta | Media |

**Redacción propuesta**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-28 | El administrador configura las cuotas y las reglas activas: tamaño máximo del proyecto, análisis por día por usuario, consultas al modelo de lenguaje por día por usuario, umbrales, reglas encendidas o apagadas y proveedor del modelo de lenguaje. | Cambiar un umbral cambia el resultado del siguiente análisis. Con la cuota de análisis en N, el análisis N + 1 del mismo día no se inicia y el sistema lo indica. Con la cuota de consultas en M, la consulta M + 1 del mismo día no llega al proveedor y el usuario ve «Llegaste al límite de hoy; intenta mañana.». Al día siguiente, las dos cuotas vuelven a estar disponibles. | Propuesta | Media |

## 3 · RN-04

| Versión | Texto |
|---|---|
| Actual (Sprint 2) | Cada análisis consume una unidad de la cuota diaria del usuario; el administrador fija la cuota. |
| Propuesta | Cada usuario tiene dos cuotas diarias que fija el administrador: análisis por día y consultas al modelo de lenguaje por día. Cada análisis iniciado consume una unidad de la primera. Cada consulta que llega al proveedor consume una unidad de la segunda; las que el sistema niega antes de enviarlas (sin aceptación, RN-09) no consumen. Si la cuota de consultas se agota durante un análisis, el análisis termina solo con el resultado estático y lo indica. |

## 4 · ACT-2 · Administrador (línea de responsabilidades)

| Versión | Texto |
|---|---|
| Actual (Sprint 2) | Gestionar usuarios; fijar cuotas (tamaño de proyecto, análisis por día); encender o apagar reglas y ajustar umbrales; elegir el proveedor del modelo de lenguaje y su tope de consumo. |
| Propuesta | Gestionar usuarios; fijar cuotas (tamaño de proyecto, análisis por día y consultas al modelo por día); encender o apagar reglas y ajustar umbrales; elegir el proveedor del modelo de lenguaje y su tope de consumo. |

## 5 · Justificación de la redacción
- **Criterio medible sin fijar valores.** Se prueba con N y M porque los valores los fija el administrador. En el Sprint 3 viven en variables de entorno; la pantalla de administración es del Sprint 9 (SP9-A04).
- **Mismo mensaje que el contrato de la API.** El texto del 429 es el de la tabla de códigos de error del contrato del Sprint 3, para que la ficha v2 de CU-09 y la pantalla digan lo mismo.
- **Las consultas negadas no consumen cuota.** Coincide con SP3-A08.4: sin aceptación vigente hay 0 llamadas al proveedor, por lo que no se descuenta nada.
- **Comportamiento consistente sin IA.** La última frase de RN-04 alinea la cuota de consultas con RNF-05 (tope de tokens) y RN-09 (aceptación): cuando no se puede usar el modelo, el análisis entrega lo estático y lo indica.
- **Sin traslape con RNF-05.** RNF-05 es un tope de tokens por análisis; la cuota de consultas es un límite por usuario y por día.
