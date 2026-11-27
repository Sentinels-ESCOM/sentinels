import { expect, test } from "@playwright/test";
import { HALLAZGO_ID, iniciarSesion, interceptarApi, PROYECTO_ID } from "./playwright-helpers";
import { crearServidorSupabase } from "./mock-servers";

// SP9-A21: Lighthouse pide una sola región principal (<main>) por página («landmark-one-main»).
// El tablero era un <div> y bajaba la accesibilidad a 98; aquí se comprueba en las tres pantallas
// que mide A21 y en el detalle del hallazgo.

const PAGINAS = [
  "/inicio",
  "/proyectos",
  `/proyectos/${PROYECTO_ID}`,
  `/proyectos/${PROYECTO_ID}/analisis`,
  `/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ID}`,
  // SP10-A20: las cuatro pantallas nuevas (administración, reporte para imprimir, editor y contexto).
  "/admin",
  `/proyectos/${PROYECTO_ID}/reporte`,
  `/proyectos/${PROYECTO_ID}/codigo`,
  `/proyectos/${PROYECTO_ID}/contexto`,
];

const servidorSupabase = crearServidorSupabase();

test.beforeAll(async () => {
  await new Promise<void>((resolve) => servidorSupabase.listen(54321, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve, reject) => {
    servidorSupabase.close((error) => (error ? reject(error) : resolve()));
  });
});

for (const ruta of PAGINAS) {
  test(`${ruta} tiene exactamente una región principal`, async ({ page }) => {
    await iniciarSesion(page);
    await interceptarApi(page, async (route) => {
      await route.fulfill({ status: 503, json: {} });
    });
    await page.goto(ruta);
    await expect(page.getByRole("heading", { level: 1 }).first()).toBeVisible();
    await expect(page.getByRole("main")).toHaveCount(1);
  });
}
