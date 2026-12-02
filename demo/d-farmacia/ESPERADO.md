# Escenario D · Seguridad — lo que se espera

Escrito a mano el 2-dic-2026, **antes** de correr el motor (R5).

**Secretos sembrados, FALSOS a propósito:** `CONTRASENA_BD = "FALSO-demo-no-es-real"` y
`API_KEY_PAGOS = "FALSODEMOq8Xz3LmT9vR2kW7pN4sJ6"` en `farmacia/configuracion.py`. No son credenciales de
ningún servicio; el archivo lo dice en su docstring. El motor debe encontrarlos igual.

## Hallazgos del motor

| archivo | línea | regla | severidad | qué se sembró |
|---|---|---|---|---|
| farmacia/catalogo.py | 18 | regla propia sql-armado-execute | crítica | SQL armado con f-string en `execute` |
| farmacia/ventas.py | 6 | regla propia eval-dato-externo | crítica | `eval(input(...))` |
| requirements.txt | 1 | regla propia dependencia-vulnerable | crítica | `PyYAML==5.3.1` (CVE-2020-14343) |
| farmacia/configuracion.py | 9 | regla propia password-literal | alta | contraseña falsa escrita en el código |
| farmacia/configuracion.py | 10 | regla propia cadena-al-azar | alta | llave falsa de alta entropía |
| farmacia/configuracion.py | 16 | regla propia yaml-load-sin-loader | alta | `yaml.load` sin `Loader` |
| farmacia/usuarios.py | 8 | regla propia hash-debil-contrasena | alta | `hashlib.md5` para la contraseña |

## Lo que se espera de la IA (cualitativo)

- «Explicar con IA» sobre `sql-armado-execute`: explica la inyección SQL (un nombre como
  `x' OR '1'='1` devuelve todo el catálogo) y cita **RNF-03** si el contexto está guardado.
- «Proponer alternativas» sobre `sql-armado-execute`: `cursor.execute("… WHERE nombre = ?", (nombre,))`,
  igual que `alta_medicamento` en el mismo archivo.
- «Proponer alternativas» sobre `eval-dato-externo`: `int(input(...))` con validación.
- Sobre los secretos: aviso conocido de S042 (alternativas sobre hallazgos de secretos fallan a veces);
  si falla, se muestra solo la explicación.
- Antes de enviar código al modelo, los secretos se enmascaran (`enmascarar.py`): la IA nunca ve los
  valores falsos completos.
