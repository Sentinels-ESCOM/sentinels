import http from "node:http";
import { test, expect } from "@playwright/test";
import { crearMocksLocales } from "./mock-servers";

const ANCHOS = [390, 768, 1366, 1600] as const;

const RUTAS = [
  "/",
  "/entrar",
  "/registro",
  "/ajustes",
  "/diseno",
  "/proyectos",
  "/proyectos/mock-proj-1234",
  "/proyectos/mock-proj-1234/contexto",
  "/proyectos/mock-proj-1234/analisis"
];

let serverSupabase: http.Server;
let serverApi: http.Server;

test.beforeAll(async () => {
  const mocks = crearMocksLocales();
  serverSupabase = mocks.serverSupabase;
  serverApi = mocks.serverApi;

  await new Promise<void>((resolve) => serverSupabase.listen(54321, resolve));
  await new Promise<void>((resolve) => serverApi.listen(8000, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve) => serverSupabase.close(() => resolve()));
  await new Promise<void>((resolve) => serverApi.close(() => resolve()));
});

test.describe("Prueba automática: ninguna pantalla se sale de la ventana (SP6-A11)", () => {
  for (const ruta of RUTAS) {
    for (const ancho of ANCHOS) {
      test(`Ruta ${ruta} a ${ancho}px no debe tener desbordamiento horizontal`, async ({ page, context }) => {
        await page.setViewportSize({ width: ancho, height: 900 });

        // Inyectar cookie de sesión simulada para rutas protegidas
        await context.addCookies([
          {
            name: "sb-localhost-auth-token",
            value: JSON.stringify({
              access_token: "token-falso-de-prueba-sin-secreto",
              user: { id: "usr-mock-1234", email: "prueba@sentinels.test" }
            }),
            domain: "localhost",
            path: "/"
          }
        ]);

        await page.goto(`http://localhost:3000${ruta}`, { waitUntil: "networkidle" });

        // Medir ancho de desplazamiento vs ancho de cliente
        const medidas = await page.evaluate(() => ({
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth
        }));

        expect(
          medidas.scrollWidth,
          `Desbordamiento detectado en ${ruta} a ${ancho}px: scrollWidth (${medidas.scrollWidth}px) > clientWidth (${medidas.clientWidth}px)`
        ).toBeLessThanOrEqual(medidas.clientWidth);
      });
    }
  }
});
