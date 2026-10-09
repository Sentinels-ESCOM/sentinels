import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-zinc-950 px-6 text-zinc-50">
      <h1 className="text-5xl font-semibold tracking-tight sm:text-6xl">
        Sentinels
      </h1>
      <p className="mt-4 max-w-xl text-center text-lg text-zinc-300">
        Analizador de código Python asistido por IA
      </p>
      <nav aria-label="Acceso a la cuenta" className="mt-8 flex gap-4">
        <Link
          className="rounded-lg border border-zinc-700 px-4 py-2 font-medium hover:border-cyan-300 hover:text-cyan-200"
          href="/entrar"
        >
          Iniciar sesión
        </Link>
        <Link
          className="rounded-lg bg-cyan-400 px-4 py-2 font-semibold text-zinc-950 hover:bg-cyan-300"
          href="/registro"
        >
          Crear cuenta
        </Link>
      </nav>
    </main>
  );
}
