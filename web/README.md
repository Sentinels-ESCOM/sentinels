# Sentinels — aplicación web

Interfaz de usuario del analizador de código Python asistido por IA.

## Requisitos

- Node.js 20 o superior
- npm (incluido con Node)

## Configuración

```bash
cd web
npm install
```

## Scripts

| Comando | Descripción |
| --- | --- |
| `npm run dev` | Servidor de desarrollo en [http://localhost:3000](http://localhost:3000) |
| `npm run lint` | ESLint (0 errores y 0 warnings) |
| `npm run build` | Compilación de producción |
| `npm start` | Sirve la compilación de producción |

## Stack

Next.js 15 (App Router, `src/`), TypeScript estricto, Tailwind CSS v4 y ESLint (`eslint-config-next`).
