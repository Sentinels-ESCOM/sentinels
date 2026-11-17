export async function ejecutarConsultaUnaVez<T>(
  bloqueo: { current: boolean },
  consulta: () => Promise<T>,
): Promise<T | undefined> {
  if (bloqueo.current) return undefined;
  bloqueo.current = true;
  try {
    return await consulta();
  } finally {
    bloqueo.current = false;
  }
}
