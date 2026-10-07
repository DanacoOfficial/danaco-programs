// Moduł zamówień – po poprawkach wskazanych przez ESLint z regułami typów.
interface Zamowienie { id: string; kwota: number; oplacone: boolean }
interface KonfiguracjaPlatnosci { platnosci: { limit: number } }

async function zapisz(z: Zamowienie): Promise<void> {
  const r = await fetch("/api/zamowienia", { method: "POST", body: JSON.stringify(z) });
  if (!r.ok) throw new Error(`Zapis zamówienia ${z.id}: HTTP ${r.status}`);
}

export async function przetworz(lista: Zamowienie[]): Promise<number> {
  await Promise.all(lista.map((z) => zapisz(z)));     // równolegle, błędy nie giną
  const czyJest = (id: string) => lista.some((z) => z.id === id);
  if (czyJest("A1")) {
    console.warn("zamówienie A1 w partii");
  }
  return lista.reduce((suma, z) => suma + z.kwota, 0); // synchronicznie, bez async w forEach
}

function czyKonfiguracja(d: unknown): d is KonfiguracjaPlatnosci {
  return typeof d === "object" && d !== null && "platnosci" in d &&
    typeof (d as KonfiguracjaPlatnosci).platnosci?.limit === "number";
}

export function zKonfiguracji(dane: unknown): number {
  if (!czyKonfiguracja(dane)) throw new TypeError("Brak platnosci.limit w konfiguracji");
  return dane.platnosci.limit * 2;
}

export function porownaj(a: number, b: string): boolean {
  return a === Number(b);
}
