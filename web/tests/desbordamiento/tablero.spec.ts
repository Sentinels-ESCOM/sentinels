import http from "node:http";
import { expect, test, type Locator, type Page } from "@playwright/test";
import type { Hallazgo } from "../../src/lib/tipos-hallazgo";
import { crearMocksLocales } from "./mock-servers";
import {
  agregarCookieSesion,
  API_ORIGIN,
  medirDesbordamientoHorizontal,
  PROYECTO_ID,
} from "./playwright-helpers";

const RUTA_LARGA = `proyecto/${"directorio_subdirectorio_largo_".repeat(4)}archivo_analizado_${"con_nombre_extenso_".repeat(3)}modulo_principal.py`;
const REGLA_LARGA = `regla-propia-${"validacion-de-contexto-".repeat(6)}sin-desbordamiento`;
const MENSAJE_LARGO =
  "Diagnóstico de seguridad: revisar la validación antes de usar este valor. ".repeat(12);

const HALLAZGOS_TABLERO: Hallazgo[] = [
  {
    id: "hallazgo-tablero-largo",
    archivo: RUTA_LARGA,
    linea: 10,
    regla: REGLA_LARGA,
    rf: "RF-13",
    eje: "seguridad",
    severidad: "alta",
    mensaje: MENSAJE_LARGO,
    instrumento: { nombre: "regla propia", version: "1.0" },
    estado: "detectado por regla",
    version_motor: "1.0",
  },
  {
    id: "hallazgo-seguridad-baja",
    archivo: `${RUTA_LARGA}/segundo_archivo_con_nombre_extenso.py`,
    linea: 21,
    regla: "regla-propia-seguridad-adicional",
    rf: "RF-14",
    eje: "seguridad",
    severidad: "baja",
    mensaje: "Otro diagnóstico de seguridad.",
    instrumento: { nombre: "regla propia", version: "1.0" },
    estado: "detectado por regla",
    version_motor: "1.0",
  },
  {
    id: "hallazgo-practicas",
    archivo: `${RUTA_LARGA}/archivo_de_practicas.py`,
    linea: 30,
    regla: "regla-propia-practicas",
    rf: "RF-09",
    severidad: "media",
    mensaje: "Nombre poco descriptivo.",
    instrumento: { nombre: "regla propia", version: "1.0" },
    estado: "detectado por regla",
    version_motor: "1.0",
  },
  {
    id: "hallazgo-optimizacion",
    archivo: `${RUTA_LARGA}/archivo_de_optimizacion.py`,
    linea: 40,
    regla: "regla-propia-optimizacion",
    rf: "RF-18",
    severidad: "crítica",
    mensaje: "Optimización pendiente.",
    instrumento: { nombre: "regla propia", version: "1.0" },
    estado: "detectado por regla",
    version_motor: "1.0",
  },
];

const ANALISIS_TABLERO = {
  analisis_id: "aid-tablero-a01",
  total: HALLAZGOS_TABLERO.length,
  por_severidad: { crítica: 1, alta: 1, media: 1, baja: 1 },
  por_regla: {
    [REGLA_LARGA]: 1,
    "regla-propia-seguridad-adicional": 1,
    "regla-propia-practicas": 1,
    "regla-propia-optimizacion": 1,
  },
  reglas_evaluadas: [
    REGLA_LARGA,
    "regla-propia-seguridad-adicional",
    "regla-propia-practicas",
    "regla-propia-optimizacion",
  ],
  version_motor: "1.0",
  creado_en: "2026-11-18T18:00:00.000Z",
  hallazgos: HALLAZGOS_TABLERO,
};

let servidorSupabase: http.Server;
let servidorApi: http.Server;

test.beforeAll(async () => {
  const mocks = crearMocksLocales();
  servidorSupabase = mocks.serverSupabase;
  servidorApi = mocks.serverApi;
  await new Promise<void>((resolve) => servidorSupabase.listen(54321, resolve));
  await new Promise<void>((resolve) => servidorApi.listen(8000, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve) => servidorSupabase.close(() => resolve()));
  await new Promise<void>((resolve) => servidorApi.close(() => resolve()));
});

async function simularApiTablero(page: Page) {
  await page.route(`${API_ORIGIN}/**`, async (route) => {
    const ruta = new URL(route.request().url()).pathname;
    if (ruta === "/proyectos") {
      await route.fulfill({
        status: 200,
        json: [{ id: PROYECTO_ID, nombre: "Proyecto de prueba" }],
      });
      return;
    }
    if (ruta === `/proyectos/${PROYECTO_ID}/analisis/ultimo`) {
      await route.fulfill({ status: 200, json: ANALISIS_TABLERO });
      return;
    }
    await route.fulfill({ status: 200, json: {} });
  });
}

async function tabularHasta(page: Page, destino: Locator) {
  for (let intento = 0; intento < 100; intento += 1) {
    if (await destino.evaluate((elemento) => elemento === document.activeElement)) return;
    await page.keyboard.press("Tab");
  }
  throw new Error("No se alcanzó el control con Tab.");
}

async function esperarFocoVisible(control: Locator) {
  await expect(control).toHaveCSS("outline-style", "solid");
  await expect(control).toHaveCSS("outline-width", "2px");
}

for (const tema of ["light", "dark"] as const) {
  for (const ancho of [390, 1366] as const) {
    test(`aplica filtros y no desborda a ${ancho}px en tema ${tema}`, async ({ page }) => {
      await page.setViewportSize({ width: ancho, height: 900 });
      await page.addInitScript((valorTema) => {
        localStorage.setItem("sentinels-tema", valorTema);
      }, tema);
      await agregarCookieSesion(page.context());
      await simularApiTablero(page);

      const consulta = new URLSearchParams({
        eje: "seguridad",
        severidad: "alta,baja",
        archivo: RUTA_LARGA,
        regla: REGLA_LARGA,
        q: "diagnostico",
        orden: "archivo",
      });
      await page.goto(
        `/proyectos/${PROYECTO_ID}/analisis?${consulta.toString()}`,
        { waitUntil: "domcontentloaded" },
      );

      const busqueda = page.getByRole("searchbox", { name: "Buscar por mensaje o archivo" });
      await expect(busqueda).toBeVisible();
      await expect(page.locator("html")).toHaveAttribute(
        "data-tema",
        tema === "dark" ? "oscuro" : "claro",
      );
      await expect(busqueda).toHaveValue("diagnostico");
      await expect(page.getByRole("combobox", { name: "Filtrar por archivo" })).toHaveValue(
        RUTA_LARGA,
      );
      await expect(page.getByRole("combobox", { name: "Filtrar por regla" })).toHaveValue(
        REGLA_LARGA,
      );
      await expect(page.getByRole("combobox", { name: "Ordenar hallazgos" })).toHaveValue(
        "archivo",
      );
      await expect(
        page.getByRole("group", { name: "Severidad" }).getByRole("button", { name: /Alta/ }),
      ).toHaveAttribute("aria-pressed", "true");
      await expect(
        page.getByRole("group", { name: "Eje" }).getByRole("button", { name: /Seguridad/ }),
      ).toHaveAttribute("aria-pressed", "true");
      await expect(
        page.getByText("Diagnóstico de seguridad:", { exact: false }).filter({ visible: true }),
      ).toBeVisible();

      if (ancho === 1366) {
        await expect(page.getByText("Mostrando 1 de 4", { exact: true })).toBeVisible();
      }

      const medidas = await medirDesbordamientoHorizontal(page);
      expect(medidas.documento.scrollWidth).toBeLessThanOrEqual(
        medidas.documento.clientWidth,
      );
      expect(medidas.cuerpo.scrollWidth).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);
    });
  }
}

test("filtros, búsqueda y orden se manejan con teclado y actualizan la URL", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 900 });
  await page.addInitScript(() => localStorage.setItem("sentinels-tema", "light"));
  await agregarCookieSesion(page.context());
  await simularApiTablero(page);
  await page.goto(
    `/proyectos/${PROYECTO_ID}/analisis?origen=teclado#ancla-conservada`,
    { waitUntil: "domcontentloaded" },
  );

  const grupoSeveridad = page.getByRole("group", { name: "Severidad" });
  const alta = grupoSeveridad.getByRole("button", { name: /Alta/ });
  await expect(alta).toBeVisible();
  await tabularHasta(page, alta);
  await esperarFocoVisible(alta);
  await page.keyboard.press("Space");
  await expect.poll(() => new URL(page.url()).searchParams.get("severidad")).toBe("alta");

  const baja = grupoSeveridad.getByRole("button", { name: /Baja/ });
  await tabularHasta(page, baja);
  await esperarFocoVisible(baja);
  await page.keyboard.press("Space");
  await expect.poll(() => new URL(page.url()).searchParams.get("severidad")).toBe("alta,baja");

  const seguridad = page
    .getByRole("group", { name: "Eje" })
    .getByRole("button", { name: /Seguridad/ });
  await tabularHasta(page, seguridad);
  await esperarFocoVisible(seguridad);
  await page.keyboard.press("Space");
  await expect.poll(() => new URL(page.url()).searchParams.get("eje")).toBe("seguridad");

  const busqueda = page.getByRole("searchbox", { name: "Buscar por mensaje o archivo" });
  await tabularHasta(page, busqueda);
  await esperarFocoVisible(busqueda);
  await busqueda.pressSequentially("diagnostico", { delay: 10 });
  await expect(busqueda).toHaveValue("diagnostico");
  await expect
    .poll(() => new URL(page.url()).searchParams.get("q"), { timeout: 5000 })
    .toBe("diagnostico");

  const orden = page.getByRole("combobox", { name: "Ordenar hallazgos" });
  await tabularHasta(page, orden);
  await esperarFocoVisible(orden);
  // Las flechas abren el menú nativo en macOS; selectOption evita depender de ese comportamiento.
  await orden.selectOption("archivo");
  await expect.poll(() => {
    const url = new URL(page.url());
    return {
      orden: url.searchParams.get("orden"),
      eje: url.searchParams.get("eje"),
      severidad: url.searchParams.get("severidad"),
      q: url.searchParams.get("q"),
      origen: url.searchParams.get("origen"),
      hash: url.hash,
    };
  }).toEqual({
    orden: "archivo",
    eje: "seguridad",
    severidad: "alta,baja",
    q: "diagnostico",
    origen: "teclado",
    hash: "#ancla-conservada",
  });
  await expect(orden).toHaveValue("archivo");
  const normalizar = (texto: string) =>
    texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("es-MX");
  const consultaNormalizada = normalizar("diagnostico");
  const hallazgosEsperados = HALLAZGOS_TABLERO.filter(
    (hallazgo) =>
      ["alta", "baja"].includes(hallazgo.severidad) &&
      hallazgo.eje === "seguridad" &&
      [hallazgo.mensaje, hallazgo.archivo].some((texto) =>
        normalizar(texto).includes(consultaNormalizada),
      ),
  );
  const filas = page.getByRole("region", { name: "Hallazgos" }).locator("tbody tr");
  await expect(filas).toHaveCount(hallazgosEsperados.length);
  const textoMostrando = page.getByText(/^Mostrando \d+ de \d+$/);
  await expect(textoMostrando).toHaveText(
    `Mostrando ${hallazgosEsperados.length} de ${HALLAZGOS_TABLERO.length}`,
  );
  const cantidadMostrando = Number(
    (await textoMostrando.textContent())?.match(/^Mostrando (\d+) de \d+$/)?.[1],
  );
  expect(await filas.count()).toBe(cantidadMostrando);
  await expect(filas.nth(0)).toContainText("modulo_principal.py");
  await expect(filas.nth(1)).toContainText("segundo_archivo_con_nombre_extenso.py");

  await busqueda.fill("sin-coincidencias");
  await expect(
    page.getByText("Ningún hallazgo coincide con los filtros y la búsqueda.", { exact: true }),
  ).toBeVisible();
  const quitarFiltros = page.getByRole("button", { name: "Quitar filtros", exact: true });
  await tabularHasta(page, quitarFiltros);
  await esperarFocoVisible(quitarFiltros);
  await page.keyboard.press("Enter");
  await expect.poll(() => {
    const parametros = new URL(page.url()).searchParams;
    return {
      eje: parametros.get("eje"),
      severidad: parametros.get("severidad"),
      archivo: parametros.get("archivo"),
      regla: parametros.get("regla"),
      busqueda: parametros.get("q"),
      orden: parametros.get("orden"),
    };
  }).toEqual({
    eje: null,
    severidad: null,
    archivo: null,
    regla: null,
    busqueda: null,
    orden: "archivo",
  });
  await expect(busqueda).toHaveValue("");
  await expect(orden).toHaveValue("archivo");
});

test("la escritura rápida conserva completa la búsqueda en la URL", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 900 });
  await agregarCookieSesion(page.context());
  await simularApiTablero(page);
  await page.goto(`/proyectos/${PROYECTO_ID}/analisis?origen=escritura-rapida`, {
    waitUntil: "domcontentloaded",
  });

  const busqueda = page.getByRole("searchbox", { name: "Buscar por mensaje o archivo" });
  await expect(busqueda).toBeVisible();
  await busqueda.pressSequentially("diagnostico", { delay: 10 });
  await expect(busqueda).toHaveValue("diagnostico");
  await expect
    .poll(() => new URL(page.url()).searchParams.get("q"), { timeout: 5000 })
    .toBe("diagnostico");
});
