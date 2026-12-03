// S043-P3: ¿está despertando el servidor? Un solo lugar que sabe qué peticiones a la API están en
// vuelo y si ya contestó alguna en esta carga de la página. Sin imports: lo usan `limite-api.ts`
// (lo alimenta), `servidor-dormido.ts` (los avisos de cada pantalla) y el aviso global.
//
// Regla (S043-P3 punto 3): si la primera petición de la sesión pasa de 5 s sin respuesta, se avisa;
// en cuanto la API contesta una vez, ya está despierta y no se vuelve a avisar en esta carga.

/** A partir de aquí se avisa que el servidor está despertando (la misma cifra de SP7-A21). */
export const ESPERA_AVISO_MS = 5_000;

type Oyente = () => void;

const enVuelo = new Map<number, number>(); // id de petición → instante en que salió (ms)
const oyentes = new Set<Oyente>();
let siguienteId = 1;
let yaContesto = false;
// Cuántas pantallas muestran ya su propio aviso «despertando»; con alguna, el global se calla.
let avisosDePantalla = 0;

function avisar() {
  oyentes.forEach((oyente) => oyente());
}

export function suscribirDespertando(oyente: Oyente): () => void {
  oyentes.add(oyente);
  return () => {
    oyentes.delete(oyente);
  };
}

/** Anota una petición que sale. Devuelve la función que se llama al terminar (con o sin respuesta). */
export function registrarPeticion(ahora: number = Date.now()): (contesto: boolean) => void {
  const id = siguienteId++;
  enVuelo.set(id, ahora);
  avisar();
  return (contesto: boolean) => {
    enVuelo.delete(id);
    if (contesto) yaContesto = true;
    avisar();
  };
}

/** Una pantalla que ya dibuja su propio aviso lo declara aquí para que no salgan dos. */
export function registrarAvisoDePantalla(): () => void {
  avisosDePantalla += 1;
  avisar();
  let activo = true;
  return () => {
    if (!activo) return;
    activo = false;
    avisosDePantalla -= 1;
    avisar();
  };
}

export type AvisoDespertando = { visible: false } | { visible: true; segundos: number };

/** Lo que debe mostrar el aviso global en el instante `ahora`. */
export function leerAvisoDespertando(ahora: number = Date.now()): AvisoDespertando {
  if (yaContesto || avisosDePantalla > 0 || enVuelo.size === 0) return { visible: false };
  const masVieja = Math.min(...enVuelo.values());
  const espera = ahora - masVieja;
  if (espera < ESPERA_AVISO_MS) return { visible: false };
  return { visible: true, segundos: Math.floor(espera / 1000) };
}

/** Solo para pruebas: deja el estado como al abrir la página. */
export function reiniciarEstadoDespertando(): void {
  enVuelo.clear();
  yaContesto = false;
  avisosDePantalla = 0;
  siguienteId = 1;
  avisar();
}
