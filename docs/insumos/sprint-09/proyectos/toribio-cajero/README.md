# Cajero de banco: retiros, depósitos y límites diarios

Proyecto de prueba de Sentinels (SP9-A12, Alma Jessica Toribio Segura). Programa de terminal en Python 3.12 que modela la lógica operativa y de seguridad de un cajero automático bancario: retiros en efectivo con límites diarios y por operación, dispensación de billetes, depósitos y bloqueo automático de tarjeta tras intentos fallidos de NIP. Todo se ejecuta en memoria; no requiere red, base de datos ni interfaz gráfica externa.

**Origen:** Escrito específicamente para esta actividad, sin copiar código externo. Todos los nombres y cuentas son ficticios.

## Cómo se corre

Requiere Python 3.12 (o compatible), empleando únicamente biblioteca estándar y `pytest` para las pruebas:

```bash
python demo.py          # Demostración con casos válidos y rechazos por reglas de negocio
python -m pytest -v     # Suite de 19 pruebas unitarias
```

## Estructura del proyecto

| Archivo | Qué contiene |
|---|---|
| `cajero/excepciones.py` | Jerarquía de excepciones de dominio (`PinInvalidoError`, `LimiteDiarioExcedidoError`, etc.) |
| `cajero/cuenta.py` | Entidad `Cuenta`, saldo disponible, estados (`ACTIVA`, `BLOQUEADA`) y conteo de intentos de NIP |
| `cajero/operaciones.py` | `CajeroAutomatico`, cálculo de billetes (500, 200, 100), retiros con límites y depósitos |
| `demo.py` | Recorrido demostrativo en 6 pasos |
| `tests/` | 19 pruebas automatizadas con `pytest` (`test_cuenta.py` y `test_operaciones.py`) |

La documentación de **nivel B (solo reglas de negocio)** se encuentra en `DOCUMENTACION.md`. Los archivos `ESPERADO.md`, `PRUEBA.md` y la carpeta `capturas/` corresponden a la evidencia de evaluación en Sentinels.
