"use client";

import { PantallaError } from "@/components/sentinels/pantalla-error";

type ErrorBoundaryProps = {
  error: Error & { digest?: string };
  reset: () => void;
};

export default function ErrorBoundary({ reset }: ErrorBoundaryProps) {
  return <PantallaError reset={reset} />;
}
