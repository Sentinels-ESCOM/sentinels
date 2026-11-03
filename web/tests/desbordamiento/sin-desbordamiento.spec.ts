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
  "/proyectos/mock-proj-1234/analisis",
  "/proyectos/mock-proj-1234/reglas"
];

// Rutas que exigen sesión: si la cookie simulada no es válida, el middleware manda a /entrar y la
// prueba mediría la pantalla de inicio de sesión (verde gratis, hallazgo H5 de la S025).
const PUBLICAS = new Set(["/", "/entrar", "/registro", "/diseno"]);

// @supabase/ssr guarda la sesión completa en base64url con el prefijo «base64-».
function cookieDeSesion(): string {
  const sesion = {
    access_token: "token-falso-de-prueba-sin-secreto",
    refresh_token: "r",
    token_type: "bearer",
    expires_in: 3600,
    expires_at: Math.floor(Date.now() / 1000) + 3600,
    user: { id: "usr-mock-1234", aud: "authenticated", role: "authenticated", email: "prueba@sentinels.test" },
  };
  return "base64-" + Buffer.from(JSON.stringify(sesion)).toString("base64url");
}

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
            value: cookieDeSesion(),
            domain: "localhost",
            path: "/"
          }
        ]);

        await page.goto(`http://localhost:3000${ruta}`, { waitUntil: "networkidle" });

        if (!PUBLICAS.has(ruta)) {
          expect(new URL(page.url()).pathname, `${ruta} redirigió: la sesión simulada no entró`).toBe(ruta);
        }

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
