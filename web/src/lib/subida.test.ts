import { beforeEach, describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import { resolverEstadoError } from "@/lib/estado-api";
import { enviarConEtapas, type EtapaSubida } from "@/lib/subida";

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: {
      getSession: async () => ({ data: { session: { access_token: "t" } }, error: null }),
    },
  }),
}));

// La API simulada: una petición que la prueba controla paso a paso.
class PeticionSimulada {
  metodo = "";
  url = "";
  cabeceras: Record<string, string> = {};
  enviado: unknown = undefined;
  status = 0;
  responseText = "";
  upload: { onload: (() => void) | null } = { onload: null };
  onload: (() => void) | null = null;
  onerror: (() => void) | null = null;
  ontimeout: (() => void) | null = null;
  timeout = 0;
  open(metodo: string, url: string) {
    this.metodo = metodo;
    this.url = url;
  }
  setRequestHeader(nombre: string, valor: string) {
    this.cabeceras[nombre] = valor;
  }
  send(cuerpo: unknown) {
    this.enviado = cuerpo;
  }
  terminarDeEnviar() {
    this.upload.onload?.();
  }
  responder(status: number, cuerpo: unknown) {
    this.status = status;
    this.responseText = JSON.stringify(cuerpo);
    this.onload?.();
  }
}

async function iniciar(cuerpo: FormData | string) {
  const peticion = new PeticionSimulada();
  const etapas: EtapaSubida[] = [];
  const promesa = enviarConEtapas("/proyectos/p-1/pegado", cuerpo, (e) => etapas.push(e), () =>
    peticion as unknown as XMLHttpRequest,
  );
  // tokenDeSesion es asíncrono: se espera a que la petición salga
  await vi.waitFor(() => expect(peticion.enviado).toBeDefined());
  return { peticion, etapas, promesa };
}

describe("enviarConEtapas (SP8-A18)", () => {
  beforeEach(() => {
    vi.stubEnv("NEXT_PUBLIC_API_URL", "http://api.local");
  });

  it("API lenta: «Subiendo» mientras envía, «Revisando el archivo» mientras la API responde", async () => {
    const { peticion, etapas, promesa } = await iniciar(JSON.stringify({ codigo: "x = 1" }));

    expect(peticion.metodo).toBe("POST");
    expect(peticion.url).toBe("http://api.local/proyectos/p-1/pegado");
    expect(peticion.cabeceras.Authorization ?? peticion.cabeceras.authorization).toBe("Bearer t");
    expect(etapas).toEqual(["subiendo"]);

    peticion.terminarDeEnviar();
    expect(etapas).toEqual(["subiendo", "revisando"]);

    peticion.responder(200, { archivos: [{ ruta: "main.py", lineas: 1, analizable: true }] });
    await expect(promesa).resolves.toEqual({
      archivos: [{ ruta: "main.py", lineas: 1, analizable: true }],
    });
  });

  it("un zip va como FormData, sin forzar el tipo JSON", async () => {
    const datos = new FormData();
    datos.append("archivo", new Blob(["PK"]), "tienda.zip");
    const { peticion } = await iniciar(datos);
    expect(peticion.enviado).toBe(datos);
    expect(peticion.cabeceras["content-type"]).toBeUndefined();
  });

  it("error con código: lo conserva para elegir el texto (v0.8) y no sigue a otra etapa", async () => {
    const { peticion, etapas, promesa } = await iniciar(JSON.stringify({ codigo: "x" }));
    peticion.terminarDeEnviar();
    peticion.responder(422, { codigo: "entrada_invalida", mensaje: "El zip trae un binario." });

    const error = await promesa.catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ErrorApi);
    expect(resolverEstadoError(error)).toEqual({
      codigo: "entrada_invalida",
      mensajeRespaldo: "El zip trae un binario.",
    });
    expect(etapas).toEqual(["subiendo", "revisando"]);
  });

  it("API apagada: se corta en «Subiendo» con el mensaje de sin conexión", async () => {
    const { peticion, etapas, promesa } = await iniciar(JSON.stringify({ codigo: "x" }));
    peticion.onerror?.();

    const error = await promesa.catch((e: unknown) => e);
    expect(error).toEqual(
      new ErrorApi(
        "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
        null,
      ),
    );
    expect(resolverEstadoError(error).codigo).toBe("sin_respuesta");
    expect(etapas).toEqual(["subiendo"]);
  });

  // S042-P3 (l): sin un tope, `ontimeout` nunca se disparaba y la etapa giraba para siempre.
  it("la subida tiene un tope de 2 minutos y, al vencer, se corta con su mensaje", async () => {
    const { peticion, etapas, promesa } = await iniciar(JSON.stringify({ codigo: "x" }));
    expect(peticion.timeout).toBe(120_000);

    peticion.terminarDeEnviar();
    peticion.ontimeout?.();

    const error = await promesa.catch((e: unknown) => e);
    expect(error).toEqual(
      new ErrorApi("El servidor no respondió en 2 minutos. Revisa tu conexión e inténtalo de nuevo.", null),
    );
    expect(resolverEstadoError(error).codigo).toBe("sin_respuesta");
    expect(etapas).toEqual(["subiendo", "revisando"]);
  });
});
