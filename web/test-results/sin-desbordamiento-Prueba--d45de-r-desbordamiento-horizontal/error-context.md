# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: sin-desbordamiento.spec.ts >> Prueba automática: ninguna pantalla se sale de la ventana (SP6-A11) >> Ruta /proyectos/mock-proj-1234/analisis a 1366px no debe tener desbordamiento horizontal
- Location: tests/desbordamiento/sin-desbordamiento.spec.ts:57:11

# Error details

```
Error: /proyectos/mock-proj-1234/analisis redirigió: la sesión simulada no entró

expect(received).toBe(expected) // Object.is equality

Expected: "/proyectos/mock-proj-1234/analisis"
Received: "/entrar"
```

# Test source

```ts
  1  | import http from "node:http";
  2  | import { test, expect } from "@playwright/test";
  3  | import { crearMocksLocales } from "./mock-servers";
  4  | 
  5  | const ANCHOS = [390, 768, 1366, 1600] as const;
  6  | 
  7  | const RUTAS = [
  8  |   "/",
  9  |   "/entrar",
  10 |   "/registro",
  11 |   "/ajustes",
  12 |   "/diseno",
  13 |   "/proyectos",
  14 |   "/proyectos/mock-proj-1234",
  15 |   "/proyectos/mock-proj-1234/contexto",
  16 |   "/proyectos/mock-proj-1234/analisis",
  17 |   "/proyectos/mock-proj-1234/reglas"
  18 | ];
  19 | 
  20 | // Rutas que exigen sesión: si la cookie simulada no es válida, el middleware manda a /entrar y la
  21 | // prueba mediría la pantalla de inicio de sesión (verde gratis, hallazgo H5 de la S025).
  22 | const PUBLICAS = new Set(["/", "/entrar", "/registro", "/diseno"]);
  23 | 
  24 | // @supabase/ssr guarda la sesión completa en base64url con el prefijo «base64-».
  25 | function cookieDeSesion(): string {
  26 |   const sesion = {
  27 |     access_token: "token-falso-de-prueba-sin-secreto",
  28 |     refresh_token: "r",
  29 |     token_type: "bearer",
  30 |     expires_in: 3600,
  31 |     expires_at: Math.floor(Date.now() / 1000) + 3600,
  32 |     user: { id: "usr-mock-1234", aud: "authenticated", role: "authenticated", email: "prueba@sentinels.test" },
  33 |   };
  34 |   return JSON.stringify({ access_token: sesion.access_token, user: { id: "usr-mock-1234", email: "prueba@sentinels.test" } });
  35 | }
  36 | 
  37 | let serverSupabase: http.Server;
  38 | let serverApi: http.Server;
  39 | 
  40 | test.beforeAll(async () => {
  41 |   const mocks = crearMocksLocales();
  42 |   serverSupabase = mocks.serverSupabase;
  43 |   serverApi = mocks.serverApi;
  44 | 
  45 |   await new Promise<void>((resolve) => serverSupabase.listen(54321, resolve));
  46 |   await new Promise<void>((resolve) => serverApi.listen(8000, resolve));
  47 | });
  48 | 
  49 | test.afterAll(async () => {
  50 |   await new Promise<void>((resolve) => serverSupabase.close(() => resolve()));
  51 |   await new Promise<void>((resolve) => serverApi.close(() => resolve()));
  52 | });
  53 | 
  54 | test.describe("Prueba automática: ninguna pantalla se sale de la ventana (SP6-A11)", () => {
  55 |   for (const ruta of RUTAS) {
  56 |     for (const ancho of ANCHOS) {
  57 |       test(`Ruta ${ruta} a ${ancho}px no debe tener desbordamiento horizontal`, async ({ page, context }) => {
  58 |         await page.setViewportSize({ width: ancho, height: 900 });
  59 | 
  60 |         // Inyectar cookie de sesión simulada para rutas protegidas
  61 |         await context.addCookies([
  62 |           {
  63 |             name: "sb-localhost-auth-token",
  64 |             value: cookieDeSesion(),
  65 |             domain: "localhost",
  66 |             path: "/"
  67 |           }
  68 |         ]);
  69 | 
  70 |         await page.goto(`http://localhost:3000${ruta}`, { waitUntil: "networkidle" });
  71 | 
  72 |         if (!PUBLICAS.has(ruta)) {
> 73 |           expect(new URL(page.url()).pathname, `${ruta} redirigió: la sesión simulada no entró`).toBe(ruta);
     |                                                                                                  ^ Error: /proyectos/mock-proj-1234/analisis redirigió: la sesión simulada no entró
  74 |         }
  75 | 
  76 |         // Medir ancho de desplazamiento vs ancho de cliente
  77 |         const medidas = await page.evaluate(() => ({
  78 |           scrollWidth: document.documentElement.scrollWidth,
  79 |           clientWidth: document.documentElement.clientWidth
  80 |         }));
  81 | 
  82 |         expect(
  83 |           medidas.scrollWidth,
  84 |           `Desbordamiento detectado en ${ruta} a ${ancho}px: scrollWidth (${medidas.scrollWidth}px) > clientWidth (${medidas.clientWidth}px)`
  85 |         ).toBeLessThanOrEqual(medidas.clientWidth);
  86 |       });
  87 |     }
  88 |   }
  89 | });
  90 | 
```