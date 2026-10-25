type ResultadoCerrarSesion = { error: unknown | null };

export async function cerrarSesion(
  signOut: () => Promise<ResultadoCerrarSesion>,
  redirigir: () => void,
) {
  const { error } = await signOut();
  if (error) throw new Error("No se pudo cerrar la sesión.");
  redirigir();
}
