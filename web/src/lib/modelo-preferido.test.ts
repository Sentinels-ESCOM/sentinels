import { describe, expect, it, beforeEach, afterEach } from "vitest";
import {
  activarModoPremium,
  CLAVE_LOCAL_STORAGE_MODELO,
  CLAVE_LOCAL_STORAGE_PREMIUM,
  desactivarModoPremium,
  esModoPremium,
  guardarModeloPreferido,
  obtenerModeloPreferido,
} from "./modelo-preferido";

function crearStorageMock(): Storage {
  let store: Record<string, string> = {};
  return {
    getItem: (key: string) => store[key] ?? null,
    setItem: (key: string, value: string) => {
      store[key] = String(value);
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
    key: (index: number) => Object.keys(store)[index] ?? null,
    get length() {
      return Object.keys(store).length;
    },
  };
}

describe("modelo-preferido", () => {
  const originalStorage = (globalThis as unknown as { localStorage?: Storage }).localStorage;
  let mockStorage: Storage;

  beforeEach(() => {
    mockStorage = crearStorageMock();
    Object.defineProperty(globalThis, "localStorage", {
      value: mockStorage,
      writable: true,
      configurable: true,
    });
  });

  afterEach(() => {
    Object.defineProperty(globalThis, "localStorage", {
      value: originalStorage,
      writable: true,
      configurable: true,
    });
  });

  it("devuelve false para esModoPremium si no está activado", () => {
    expect(esModoPremium()).toBe(false);
  });

  it("activa y desactiva modo premium correctamente", () => {
    activarModoPremium();
    expect(mockStorage.getItem(CLAVE_LOCAL_STORAGE_PREMIUM)).toBe("true");
    expect(esModoPremium()).toBe(true);

    guardarModeloPreferido("claude");
    expect(obtenerModeloPreferido()).toBe("claude");

    desactivarModoPremium();
    expect(esModoPremium()).toBe(false);
    expect(mockStorage.getItem(CLAVE_LOCAL_STORAGE_PREMIUM)).toBeNull();
    expect(mockStorage.getItem(CLAVE_LOCAL_STORAGE_MODELO)).toBeNull();
    expect(obtenerModeloPreferido()).toBe("gemini");
  });

  it("devuelve gemini por defecto si no hay modelo guardado", () => {
    expect(obtenerModeloPreferido()).toBe("gemini");
  });

  it("guarda y recupera el modelo preferido", () => {
    guardarModeloPreferido("claude");
    expect(obtenerModeloPreferido()).toBe("claude");

    guardarModeloPreferido("gemini");
    expect(obtenerModeloPreferido()).toBe("gemini");
  });

  it("ignora valores no válidos en localStorage", () => {
    mockStorage.setItem(CLAVE_LOCAL_STORAGE_MODELO, "modelo-inexistente");
    expect(obtenerModeloPreferido()).toBe("gemini");
  });
});
