import http from "node:http";
import { test, expect } from "@playwright/test";
import { tresAlternativasLargas } from "../../src/lib/__fixtures__/alternativas";
import { crearMocksLocales } from "./mock-servers";

// SP8-A15: las alternativas largas traen también `tiempos` (contrato v0.8) con cifras grandes y un
// motivo largo, para que la tarjeta y la columna «Tiempo» entren en la prueba de desbordamiento.
const TIEMPOS_LARGOS = [
  { estado: "medido", original_ms: 123456.7, optimizada_ms: 98765.4, mejora_pct: 20, corridas: 15, motivo: null },
  { estado: "medido", original_ms: 98765.4, optimizada_ms: 123456.7, mejora_pct: -25, corridas: 15, motivo: null },
  {
    estado: "no medido",
    original_ms: null,
    optimizada_ms: null,
    mejora_pct: null,
    corridas: null,
    motivo:
      "El entorno aislado no está disponible en el servidor y por eso no se pudo correr la función original ni la optimizada con la misma entrada fija.",
  },
];
const ALTERNATIVAS_LARGAS_CON_TIEMPOS = {
  ...tresAlternativasLargas,
  alternativas: tresAlternativasLargas.alternativas.map((alternativa, i) => ({ ...alternativa, tiempos: TIEMPOS_LARGOS[i] })),
};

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

const ANALISIS_ALTERNATIVAS = {
  analisis_id: "aid-alternativas-largas",
  total: 1,
  por_severidad: { crítica: 0, alta: 0, media: 1, baja: 0 },
  por_regla: { "ruff E501": 1 },
  reglas_evaluadas: ["ruff E501"],
  version_motor: "0.1.0",
  creado_en: "2026-11-07T12:00:00.000Z",
  hallazgos: [
    {
      id: "hallazgo-alternativas-largas",
      archivo: "api/tests/corpus/ejemplo.py",
      linea: 3,
      regla: "ruff E501",
      rf: "RF-09",
      severidad: "media",
      mensaje: "La línea supera la longitud recomendada.",
      instrumento: { nombre: "ruff", version: "0.15.1" },
      estado: "detectado por regla",
      version_motor: "0.1.0",
    },
  ],
};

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

  for (const ancho of [390, 1366] as const) {
    test(`Alternativas largas a ${ancho}px no desbordan el documento`, async ({ page, context }) => {
      await page.setViewportSize({ width: ancho, height: 900 });

      await context.addCookies([
        {
          name: "sb-localhost-auth-token",
          value: cookieDeSesion(),
          domain: "localhost",
          path: "/",
        },
      ]);

      await page.route(
        "http://localhost:8000/proyectos/mock-proj-1234/analisis/ultimo",
        async (route) => {
          await route.fulfill({
            status: 200,
            contentType: "application/json",
            body: JSON.stringify(ANALISIS_ALTERNATIVAS),
          });
        },
      );

      await page.route(
        /^http:\/\/localhost:8000\/proyectos\/mock-proj-1234\/hallazgos\/[^/]+\/alternativas$/,
        async (route) => {
          if (route.request().method() !== "POST") {
            await route.continue();
            return;
          }
          await route.fulfill({
            status: 200,
            contentType: "application/json",
            body: JSON.stringify(ALTERNATIVAS_LARGAS_CON_TIEMPOS),
          });
        },
      );

      await page.goto("/proyectos/mock-proj-1234/analisis", { waitUntil: "domcontentloaded" });
      const hallazgo = page.getByRole("region", { name: "Hallazgos" }).getByRole("button").first();
      await expect(hallazgo).toBeVisible();
      await hallazgo.click();
      await expect(page.getByText("Detalle del hallazgo", { exact: true })).toBeVisible();

      await page.getByRole("button", { name: "Proponer alternativas", exact: true }).click();
      const dialogo = page.getByRole("dialog");
      await expect(dialogo.getByRole("heading", { name: "Correcciones propuestas" })).toBeVisible();
      await expect(dialogo.getByText("La IA propuso 3 alternativas")).toBeVisible();
      await expect(dialogo.getByRole("region", { name: "Tiempos antes y después" }).first()).toBeVisible();

      const medidas = await page.evaluate(() => ({
        documento: {
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth,
        },
        cuerpo: {
          scrollWidth: document.body.scrollWidth,
          clientWidth: document.body.clientWidth,
        },
      }));

      expect(
        medidas.documento.scrollWidth,
        `Desbordamiento de document en alternativas a ${ancho}px: scrollWidth (${medidas.documento.scrollWidth}px) > clientWidth (${medidas.documento.clientWidth}px)`,
      ).toBeLessThanOrEqual(medidas.documento.clientWidth);
      expect(
        medidas.cuerpo.scrollWidth,
        `Desbordamiento de body en alternativas a ${ancho}px: scrollWidth (${medidas.cuerpo.scrollWidth}px) > clientWidth (${medidas.cuerpo.clientWidth}px)`,
      ).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);

      const idsAlternativas = ["alt-larga-1", "alt-larga-2", "alt-larga-3"] as const;
      const pestañas = idsAlternativas.map((id) =>
        dialogo.getByRole("tab", { name: new RegExp(`^${id}`) }),
      );

      if (ancho === 390) {
        const tarjetas = dialogo.locator('[class~="sm:hidden"]');
        await expect(tarjetas).toBeVisible();
        await expect(dialogo.locator("table")).toBeHidden();
        const botonesTarjeta = tarjetas.getByRole("button");
        await expect(botonesTarjeta).toHaveCount(idsAlternativas.length);
        for (let indice = 0; indice < idsAlternativas.length; indice += 1) {
          await expect(botonesTarjeta.nth(indice)).toBeVisible();
        }
      } else {
        const contenedorTabla = dialogo.locator("table").locator("..");
        await expect(contenedorTabla).toBeVisible();
        await expect(contenedorTabla).toHaveCSS("overflow-x", "auto");
      }

      for (let indice = 0; indice < idsAlternativas.length; indice += 1) {
        const pestaña = pestañas[indice];
        if (ancho === 390) {
          await dialogo.locator('[class~="sm:hidden"]').getByRole("button").nth(indice).click();
        } else {
          await pestaña.click();
        }
        await expect(pestaña).toHaveAttribute("aria-selected", "true");

        const bloqueDiff = dialogo.locator('pre[aria-label^="Diff de "]');
        await expect(bloqueDiff).toHaveCount(1);
        await expect(bloqueDiff).toBeVisible();
        await expect(bloqueDiff).toHaveCSS("overflow-x", "auto");

        const medidasAlternativa = await page.evaluate(() => ({
          documento: {
            scrollWidth: document.documentElement.scrollWidth,
            clientWidth: document.documentElement.clientWidth,
          },
          cuerpo: {
            scrollWidth: document.body.scrollWidth,
            clientWidth: document.body.clientWidth,
          },
        }));

        expect(
          medidasAlternativa.documento.scrollWidth,
          `Desbordamiento de document en ${idsAlternativas[indice]} a ${ancho}px: scrollWidth (${medidasAlternativa.documento.scrollWidth}px) > clientWidth (${medidasAlternativa.documento.clientWidth}px)`,
        ).toBeLessThanOrEqual(medidasAlternativa.documento.clientWidth);
        expect(
          medidasAlternativa.cuerpo.scrollWidth,
          `Desbordamiento de body en ${idsAlternativas[indice]} a ${ancho}px: scrollWidth (${medidasAlternativa.cuerpo.scrollWidth}px) > clientWidth (${medidasAlternativa.cuerpo.clientWidth}px)`,
        ).toBeLessThanOrEqual(medidasAlternativa.cuerpo.clientWidth);
      }
    });
  }
});
