# SP2-A14 · Búsqueda de secretos en el repositorio

Responsable: Juan José Valois Domínguez · Sprint 2 · RNF-06

Herramienta: gitleaks. Fecha: 3-oct-2026.

## 1. Búsqueda real (0 resultados)

Se revisa el repositorio completo y su historial de commits.

```
gitleaks detect --source . --redact -v
```

Resultado:

- 52 commits escaneados.
- Cerca de 852 927 bytes (852.93 KB) escaneados en 693 ms.
- `no leaks found`: 0 resultados.

Captura: `evidencialeaks1.jpg`.

## 2. Caso de control (sí se detecta)

Para comprobar que la herramienta detecta secretos, se crea una carpeta temporal con un token falso con formato de token de GitHub (no es una llave real) y se escanea solo esa carpeta, sin tocar el repositorio.

```
mkdir control-tmp
Set-Content control-tmp\prueba.txt "token = <token falso de GitHub>"
gitleaks detect --no-git --source .\control-tmp --redact -v
```

Resultado:

| Campo | Valor |
|---|---|
| Regla (`RuleID`) | `github-pat` |
| Archivo | `control-tmp/prueba.txt` |
| Línea | 1 |
| Secreto | enmascarado (`REDACTED`) |
| Entropía | 4.734184 |
| Huella | `control-tmp/prueba.txt:github-pat:1` |
| Escaneo | 50 bytes en 113 ms |
| Resultado | `leaks found: 1` |

Captura: la de la ejecución del caso de control (`control-tmp`).

## 3. Limpieza

La carpeta temporal se borró y no se subió al repositorio.

```
Remove-Item -Recurse -Force control-tmp
git status
```

`git status` ya no muestra `control-tmp`. Solo aparecen los archivos modificados de esta actividad (`docs/entornos.md`) y `web/.gitignore`.

Captura: `evidencialeaks3.jpg`.

## Conclusión

La búsqueda real no encontró secretos en el repositorio ni en su historial, y el caso de control demuestra que la herramienta sí detecta un secreto cuando existe.
