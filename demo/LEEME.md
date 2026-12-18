# demo/ · escenarios de demostración armados (S043-P4)

Cuatro proyectos Python pequeños, escritos para la presentación final. Código original, sin datos personales
y **sin credenciales reales**: los dos secretos de `d-farmacia/farmacia/configuracion.py` son falsos a propósito
y lo dicen en el propio archivo.

| Escenario | Qué demuestra | Zip | Hallazgos del motor |
|---|---|---|---|
| `a-inventario` | buenas prácticas; se corrige uno en vivo y el conteo baja | `a-inventario.zip` (6 archivos) | 12 → 11 |
| `b-estacionamiento` | un requerimiento funcional (RF-04) que el código no implementa; editar la documentación en vivo | `b-estacionamiento.zip` (5) | 2 |
| `c-cafeteria` | una regla de negocio (RN-01) ausente, probada con «Probar una regla ahora» | `c-cafeteria.zip` (5) | 3 |
| `d-farmacia` | seguridad: SQL armado, `eval` de entrada, secretos falsos, dependencia vulnerable | `d-farmacia.zip` (7) | 7 (3 críticas, 4 altas) |

En cada carpeta:
- `documentacion.md`: RF, RNF y RN en lenguaje natural; se sube como contexto («Subir .md / .txt»).
- `ESPERADO.md`: los hallazgos que debe dar el motor (escritos a mano) y lo que se espera de la IA.
- `a-inventario/correccion-en-vivo.json`: el cambio exacto de la corrección en vivo.

El motor **no** evalúa requerimientos ni reglas de negocio (RN-06): eso lo hace la IA con la documentación
(escenarios B y C), y por eso sus resultados están descritos de forma cualitativa.

Comandos (desde la raíz del repo, con el Python de `api/.venv`, que trae ruff):

```
api/.venv/Scripts/python herramientas/demo/empaquetar_escenarios.py   # rehace los .zip (reproducibles)
api/.venv/Scripts/python herramientas/demo/verificar_escenarios.py    # 0 = todo lo esperado aparece
```

El guion de la clase está en `GUION.md`. **No ejecutes** el código de estos proyectos (son código para analizar;
`d-farmacia` hace `eval` de lo que se teclea).
