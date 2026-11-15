import { expect, test, type Page, type Route } from "@playwright/test";
import { MENSAJE_SIN_RESPUESTA, TEXTO_DESPERTANDO } from "../../src/lib/servidor-dormido";
import {
  ANALISIS_ESTADOS,
  API_ORIGIN,
  HALLAZGO_ESTADOS,
  iniciarSesion,
  PROYECTO_ID,
  RESPUESTA_INICIO_ESTADOS,
} from "./playwright-helpers";
import { crearServidorSupabase } from "./mock-servers";

// SP8-A20.2: en cada página, la API simulada lenta (responde a los 30 s) muestra el aviso del
// servidor despertando a los 5 s y lo quita al responder; la API que no responde da, a los 90 s,
// el error con «Reintentar», y «Reintentar» vuelve a pedir y carga la página.

type Pagina = {
  nombre: string;
  ruta: string;
  /** La petición que decide si la página carga; las demás responden de inmediato. */
  peticion: string;
  respuesta: unknown;
  /** Algo que solo se ve cuando la página ya cargó. */
  listo: (page: Page) => ReturnType<Page["getByText"]>;
};

const PAGINAS: Pagina[] = [
  {
    nombre: "inicio",
    ruta: "/inicio",
    peticion: "/inicio",
    respuesta: RESPUESTA_INICIO_ESTADOS,
    listo: (page) => page.getByRole("heading", { name: "Inicio" }),
  },
  {
    nombre: "lista de proyectos",
    ruta: "/proyectos",
    peticion: "/proyectos",
    respuesta: { proyectos: [] },
    listo: (page) => page.getByText("No tienes proyectos registrados aún."),
  },
  {
    nombre: "proyecto",
    ruta: `/proyectos/${PROYECTO_ID}`,
    peticion: `/proyectos/${PROYECTO_ID}/archivos`,
    respuesta: { archivos: [] },
    listo: (page) => page.getByRole("heading", { name: "Cargar código y contexto" }),
  },
  {
    nombre: "detalle del hallazgo",
    ruta: `/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ESTADOS.id}`,
    peticion: `/proyectos/${PROYECTO_ID}/analisis/ultimo`,
    respuesta: ANALISIS_ESTADOS,
    listo: (page) => page.getByText("Detalle del hallazgo", { exact: true }),
  },
];

/**
 * Detiene la petición principal hasta que la prueba la suelte; todo lo demás responde ya.
 * Devuelve cuándo llegó la petición y cómo soltarla.
 */
async function apiConPeticionDetenida(page: Page, pagina: Pagina) {
  let soltar!: () => void;
  let detenida = new Promise<void>((resolve) => (soltar = resolve));
  let avisarLlegada!: () => void;
  let llego = new Promise<void>((resolve) => (avisarLlegada = resolve));
  let peticiones = 0;

  await page.route(`${API_ORIGIN}/**`, async (route: Route) => {
    const { pathname } = new URL(route.request().url());
    if (pathname === pagina.peticion) {
      peticiones += 1;
      avisarLlegada();
      await detenida;
      // La web pudo cancelarla a los 90 s; entonces ya no hay a quién responder
      await route.fulfill({ status: 200, json: pagina.respuesta }).catch(() => undefined);
      return;
    }
    if (pathname === "/cuota") {
      await route.fulfill({ status: 200, json: { usadas: 0, limite: 20, restantes: 20 } });
      return;
    }
    if (pathname === "/proyectos") {
      await route.fulfill({ status: 200, json: [{ id: PROYECTO_ID, nombre: "Proyecto de prueba" }] });
      return;
    }
    await route.fulfill({ status: 200, json: {} });
  });

  return {
    llego: () => llego,
    soltar: () => soltar(),
    /** La siguiente petición vuelve a detenerse hasta `soltar()`. */
    rearmar: () => {
      detenida = new Promise<void>((resolve) => (soltar = resolve));
      llego = new Promise<void>((resolve) => (avisarLlegada = resolve));
    },
    peticiones: () => peticiones,
  };
}

const servidorSupabase = crearServidorSupabase();

test.beforeAll(async () => {
  await new Promise<void>((resolve) => servidorSupabase.listen(54321, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve, reject) => {
    servidorSupabase.close((error) => (error ? reject(error) : resolve()));
  });
});

for (const pagina of PAGINAS) {
  test.describe(`Servidor dormido en ${pagina.nombre} (SP8-A20)`, () => {
    test("API lenta: el aviso sale a los 5 s, no antes, y se quita al responder", async ({ page }) => {
      await page.clock.install();
      await iniciarSesion(page);
      const api = await apiConPeticionDetenida(page, pagina);

      await page.goto(pagina.ruta, { waitUntil: "domcontentloaded" });
      await api.llego();
      const aviso = page.getByText(TEXTO_DESPERTANDO, { exact: true });

      await page.clock.fastForward(4_000);
      await expect(aviso).toBeHidden();
      await page.clock.fastForward(1_000);
      await expect(aviso).toBeVisible();

      await page.clock.fastForward(25_000);
      api.soltar();
      await expect(pagina.listo(page)).toBeVisible();
      await expect(aviso).toBeHidden();
    });

    test("API que no responde: a los 90 s el error con «Reintentar», que vuelve a pedir", async ({
      page,
    }) => {
      await page.clock.install();
      await iniciarSesion(page);
      const api = await apiConPeticionDetenida(page, pagina);

      await page.goto(pagina.ruta, { waitUntil: "domcontentloaded" });
      await api.llego();
      await page.clock.fastForward(90_000);

      await expect(page.getByText(MENSAJE_SIN_RESPUESTA, { exact: false })).toBeVisible();
      await expect(page.getByText(TEXTO_DESPERTANDO, { exact: true })).toBeHidden();
      const reintentar = page.getByRole("button", { name: "Reintentar" });
      await expect(reintentar).toBeVisible();

      // La petición cancelada se suelta sin efecto; la de «Reintentar» responde al momento
      api.soltar();
      api.rearmar();
      await reintentar.click();
      await api.llego();
      api.soltar();
      await expect(pagina.listo(page)).toBeVisible();
      expect(api.peticiones()).toBeGreaterThanOrEqual(2);
    });
  });
}
