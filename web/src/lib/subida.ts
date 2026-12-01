import {
  ErrorApi,
  leerRespuesta,
  MENSAJE_SIN_CONEXION,
  prepararCabeceras,
  revisarSesion,
  tokenDeSesion,
  urlApi,
} from "@/lib/api";

// SP8-A18: subir código pasa por dos etapas que la web sí puede ver. «Subiendo» dura mientras el
// navegador envía el cuerpo; cuando termina de enviarlo, la API ya lo está revisando («Revisando el
// archivo») hasta que responde. fetch no avisa cuándo terminó de enviar; XMLHttpRequest sí
// (upload.onload). Sin porcentaje: la API no dice cuánto le falta.

export type EtapaSubida = "subiendo" | "revisando";

/**
 * S042-P3 (l): tope de una subida. Sin él `ontimeout` nunca se disparaba y, con la API dormida o
 * caída a media subida, la etapa se quedaba girando para siempre. Dos minutos: lo que tarda en
 * despertar el servidor más revisar un zip o bajar un repositorio.
 */
export const TIEMPO_MAXIMO_SUBIDA_MS = 120_000;
export const MENSAJE_SUBIDA_SIN_RESPUESTA =
  "El servidor no respondió en 2 minutos. Revisa tu conexión e inténtalo de nuevo.";

/** Arma la petición; aparte para probar sin red. */
export type CrearPeticion = () => XMLHttpRequest;

export async function enviarConEtapas(
  path: string,
  cuerpo: FormData | string,
  alCambiarEtapa: (etapa: EtapaSubida) => void,
  crearPeticion: CrearPeticion = () => new XMLHttpRequest(),
): Promise<unknown> {
  const url = urlApi(path);
  const cabeceras = prepararCabeceras({ body: cuerpo }, await tokenDeSesion());

  return new Promise((resolve, reject) => {
    const peticion = crearPeticion();
    peticion.open("POST", url.toString());
    peticion.timeout = TIEMPO_MAXIMO_SUBIDA_MS;
    cabeceras.forEach((valor, nombre) => peticion.setRequestHeader(nombre, valor));
    alCambiarEtapa("subiendo");
    peticion.upload.onload = () => alCambiarEtapa("revisando");
    peticion.onerror = () => reject(new ErrorApi(MENSAJE_SIN_CONEXION, null));
    peticion.ontimeout = () => reject(new ErrorApi(MENSAJE_SUBIDA_SIN_RESPUESTA, null));
    peticion.onload = () => {
      const respuesta = new Response(peticion.status === 204 ? null : peticion.responseText, {
        status: peticion.status,
      });
      leerRespuesta(respuesta).then(resolve, (error: unknown) => {
        // S042-P3 (T02.5): si la sesión venció mientras se subía, se va a /entrar.
        if (error instanceof ErrorApi && error.status !== null) {
          revisarSesion(path, error.status, error.payload);
        }
        reject(error);
      });
    };
    peticion.send(cuerpo);
  });
}
