# SP4-A04 · Tablero básico de hallazgos en la web (RF-25)
 
Autor: Valois · Rama: `feat/plataforma/tablero` · Pantalla: `/proyectos/[id]/analisis`
 
La pantalla del tablero ya estaba integrada en `develop`. En esta actividad se verificó contra la guía
(botón «Analizar», conteos, lista de hallazgos, reglas evaluadas, mensajes en español y sistema de
diseño) usando las rutas `POST /proyectos/{id}/analisis` y `GET /proyectos/{id}/analisis/ultimo` de la
API (A19, contrato v0.3), y se documenta con capturas.
 
| Sub | Qué se comprobó | Evidencia |
|---|---|---|
| A04.1 | El botón «Analizar» llama a `POST …/analisis` y muestra que está trabajando | Captura 1 |
| A04.2 | Conteo por severidad y por regla, y lista con archivo:línea, severidad, regla e instrumento. Los conteos coinciden con la lista: 0 + 0 + 7 + 18 = 25 hallazgos, y por regla 15 + 3 + 3 + 1 + 1 + 1 + 1 = 25 | Captura 2 y captura 3 |
| A04.3 | Lista de reglas evaluadas (21, RN-06). Con la API apagada y sin análisis, mensaje en español | Capturas 4, 5 y 6 |
| A04.4 | Tokens y componentes del sistema de diseño e insignia de severidad; cero clases `dark:`; `npm run build` sin errores | Salidas de abajo y captura 7 (Vercel) |
 
## Capturas
 
1. Progreso al pulsar «Analizar»: ![Progreso](tablero-progreso.jpg)
2. Lista de hallazgos con archivo:línea, severidad, regla e instrumento: ![Conteos](tablero-conteos.jpg)
3. Conetos por severidad y por regla: ![Lista](tablero-lista.jpg)
4. Reglas evaluadas desplegadas: ![Reglas evaluadas](tablero-reglas.jpg)
5. Proyecto sin análisis: ![Sin análisis](tablero-sin-analisis.jpg)
6. API apagada: ![API apagada](tablero-api-apagada.jpg)
7. Tablero en Vercel, con la dirección visible: ![Vercel](tablero-vercel.jpg)


## Comprobaciones
 
```
git grep -nE --untracked "(zinc|slate|cyan|indigo|violet|emerald|amber)-[0-9]{2,3}" -- web/src
git grep -nE --untracked "dark:[a-z]" -- web/src
```
 
Resultado: (pegar; debe ser 0 líneas)
 
```
cd web
npm run lint
npm run build
```
 
Resultado: (pegar salida; `build` lista `/proyectos/[id]/analisis` sin errores)
npm run dev

> web@0.1.0 dev
> next dev --turbopack

   ▲ Next.js 15.5.27 (Turbopack)
   - Local:        http://localhost:3000
   - Network:      http://192.168.56.1:3000
   - Environments: .env.local

 ✓ Starting...
 ✓ Compiled middleware in 194ms
 ✓ Ready in 2.2s
 ○ Compiling /proyectos/[id]/analisis ...
 ✓ Compiled /proyectos/[id]/analisis in 2.6s
 
## No incluido
 
Detalle del hallazgo (A11) y exportar el reporte (Sprint 9).