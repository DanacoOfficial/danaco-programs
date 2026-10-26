// skill: eslint
// danaco-id: danaco-id-0701
// program: eslint
// plik: assets/zamowienia.ts
// Moduł zamówień – kod przechodzi `tsc`, ale ma błędy, które łapią dopiero reguły ESLint.
interface Zamowienie { id: string; kwota: number; oplacone: boolean }

async function zapisz(z: Zamowienie): Promise<void> {
  await fetch("/api/zamowienia", { method: "POST", body: JSON.stringify(z) });
}

export async function przetworz(lista: Zamowienie[]) {
  for (const z of lista) {
    zapisz(z);                                   // obietnica bez await – błąd zapisu zginie po cichu
  }
  const czyJest = async (id: string) => lista.some((z) => z.id === id);
  if (czyJest("A1")) {                           // obietnica w warunku – zawsze prawda
    console.log("jest");
  }
  let suma = 0;
  lista.forEach(async (z) => { suma += z.kwota; });   // async w forEach – suma liczona „później”
  return suma;
}

export function zKonfiguracji(dane: any) {
  return dane.platnosci.limit * 2;               // any – brak kontroli, możliwy TypeError
}

export function porownaj(a: number, b: string) {
  var wynik = a == Number(b);                    // var, ==
  return wynik;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `eslint` · danaco-id-0701 · plik `assets/zamowienia.ts`
