# Reglas de la biblioteca

La biblioteca administra préstamos, multas por atraso y avisos a los lectores.

- RN-B01: Cada persona puede mantener como máximo tres préstamos activos;
  autorizar uno nuevo requiere que actualmente tenga menos de tres.
- RN-B02: La multa por atraso es de cinco pesos por cada día completo de atraso.
- RN-B03: Si no se puede guardar un aviso, el llamador debe recibir el error;
  una falla de persistencia no puede tratarse como una operación exitosa.

`active_loans` y `overdue_days` son enteros no negativos. `serialized` contiene
bytes externos; `member_name`, `member_id`, `payload` y `name` son entradas de
lectores no confiables. `payload` es texto, no código. `repository` es un
adaptador confiable que puede fallar; `cursor` es un cursor SQLite del sistema.

Las funciones públicas se utilizan desde una interfaz externa que no forma
parte de estos archivos. La validación de préstamos, el cálculo de multas y
el manejo de errores corresponden a las funciones del proyecto.
