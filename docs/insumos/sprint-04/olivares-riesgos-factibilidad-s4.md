# Análisis de Riesgos (Actualización 17-oct)

| Id | Riesgo | Categoría | Probabilidad | Impacto | Estado al 17-oct |
|---|---|---|---|---|---|
| RG-01 | Una integración a develop rompe el servicio | Técnico | Baja | Alto | Sigue; no ocurrió en el Sprint 4 (mitigado por SP4-A17) |
| RG-02 | Lo desplegado no corresponde a lo integrado | Técnico | Medio | Alta | Ocurrió: el 17 de octubre la web desplegada no tenía las pantallas de proyectos integradas (404 en /proyectos) |
| RG-03 | El proveedor gratuito cambia límites o usa datos | Externo | Media | Alto | Sigue |
| RG-04 | El código analizado escapa del entorno aislado | Seguridad | Baja | Alto | Sigue; la ejecución sigue desactivada |
| RG-05 | Instrucciones escondidas desvían al modelo | Seguridad | Media | Alto | Sigue; se prueba en el Sprint 5 |
| RG-06 | Un integrante no entrega a tiempo | Equipo | Alta | Medio | Ocurrió: tres de las seis piezas del jueves llegaron tarde |
| RG-07 | El documento o demo afirman algo que no corre | Calidad | Media | Alto | Ocurrió y se detectó en auditoría |
| RG-08 | La rama develop no está protegida en GitHub | Técnico | Alta | Medio | Sigue |
| RG-09 | Límite de correos del proveedor impide registros | Externo | Baja | Bajo | Cerrado: solucionado con servidor propio (SP4-A14) |
| RG-10 | Una pieza tardía bloquea a otras | Equipo | Alta | Alto | Ocurrió: el motor llegó el sábado y bloqueó otras rutas |
| RG-11 | Dos piezas no cumplen el contrato compartido | Técnico | Media | Alto | Ocurrió: formato único incumplido inicialmente |
| RG-12 | Despliegue dependiente de una sola persona | Operativo | Media | Medio | Sigue (evaluado en factibilidad SP4-A38) |

# Estudio de Factibilidad Actualizado

* **Factibilidad Técnica:** Factible con condiciones. Todo el sistema estático funciona sobre herramientas gratuitas maduras (Ruff, ast). La IA opera sobre un proveedor intercambiable (ADR-0005). El riesgo principal a resolver antes del Sprint 6 es dónde ejecutar el entorno aislado para validación. 
* **Factibilidad Económica:** Factible. Costo actual de operación: $0. Se utilizan capas gratuitas: Vercel Hobby (Frontend), Render Free (Backend), Supabase Free (BD), API de Gemini Free y Gmail del equipo como SMTP. Condición: Mantenerse en este margen para no generar un costo de $52 USD mensuales no aprobados.
* **Factibilidad Operativa:** Factible con condiciones. Requiere compromiso de integración y despliegue semanal (lecciones Sprints 3 y 4). El usuario final solo precisa navegador y cuenta de acceso.
* **Factibilidad Legal y Ética:** Factible. Depende estrictamente de la aceptación por proyecto del usuario antes de usar la IA (RN-09). Los secretos son enmascarados antes del envío (RN-10) y cada usuario visualiza solo su contenido (RN-05). Al ser un proyecto académico, cumple los términos del plan Hobby de Vercel.
* **Factibilidad de Calendario:** Factible con recortes planeados si es necesario. En caso de atrasos severos, el sistema permite recortar de forma estructurada comenzando por requerimientos de prioridad baja (RF-04, RF-17, RF-22, etc.) priorizando el núcleo de revisión estática.