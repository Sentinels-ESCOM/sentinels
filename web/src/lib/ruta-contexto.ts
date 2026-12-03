// S043-P8: «Editar contexto» lleva al EDITOR del contexto, que vive en la pantalla del proyecto
// (sección «Contexto de negocio (RF-06)»), no a /contexto: esa es la pantalla de PROCESAR el contexto
// con IA y no tiene dónde editar el texto.

/** El `id` de la sección «Contexto de negocio (RF-06)» en /proyectos/<id>. */
export const ANCLA_EDITOR_CONTEXTO = "contexto-de-negocio";

/** /proyectos/<id>#contexto-de-negocio: el navegador (y la pantalla, al cargar) bajan hasta el editor. */
export function rutaEditorDeContexto(proyectoId: string): string {
  return `/proyectos/${encodeURIComponent(proyectoId)}#${ANCLA_EDITOR_CONTEXTO}`;
}
