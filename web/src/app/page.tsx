import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-fondo px-6 text-texto">
      <h1 className="text-5xl font-semibold tracking-tight text-marca sm:text-6xl">
        Sentinels
      </h1>
      <p className="mt-4 max-w-xl text-center text-lg text-texto-suave">
        Analizador de código Python asistido por IA
      </p>
      <nav aria-label="Acceso a la cuenta" className="mt-8 flex gap-4">
        <Link
          className="rounded-lg border border-borde px-4 py-2 font-medium text-marca underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:border-marca"
          href="/entrar"
        >
          Iniciar sesión
        </Link>
        <Link
          className="rounded-lg bg-acento px-4 py-2 font-semibold text-marca focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:brightness-95"
          href="/registro"
        >
          Crear cuenta
        </Link>
      </nav>
    </main>
  );
}
