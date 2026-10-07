// Moduł rozliczeń faktur – przykład do testów jednostkowych.
export type Stawka = 23 | 8 | 5 | 0 | 'zw';
export interface Pozycja { nazwa: string; ilosc: number; cenaNetto: number; stawka: Stawka }

/** Zaokrąglenie do grosza (połówki od zera), odporne na błędy binarne typu 1.005. */
export function grosze(kwota: number): number {
  return Math.sign(kwota) * Math.round(Math.abs(kwota) * 100 + 1e-9) / 100;
}

export function wartoscPozycji(p: Pozycja) {
  if (p.ilosc <= 0) throw new RangeError(`Ilość musi być dodatnia: ${p.nazwa}`);
  if (p.cenaNetto < 0) throw new RangeError(`Cena nie może być ujemna: ${p.nazwa}`);
  const netto = grosze(p.ilosc * p.cenaNetto);
  const vat = p.stawka === 'zw' ? 0 : grosze(netto * p.stawka / 100);
  return { netto, vat, brutto: grosze(netto + vat) };
}

export function podsumowanie(pozycje: Pozycja[], rabatProc = 0) {
  if (rabatProc < 0 || rabatProc > 100) throw new RangeError('Rabat poza zakresem 0–100');
  const wg = new Map<Stawka, { netto: number; vat: number }>();
  for (const p of pozycje) {
    const w = wartoscPozycji({ ...p, cenaNetto: p.cenaNetto * (1 - rabatProc / 100) });
    const s = wg.get(p.stawka) ?? { netto: 0, vat: 0 };
    wg.set(p.stawka, { netto: grosze(s.netto + w.netto), vat: grosze(s.vat + w.vat) });
  }
  let netto = 0, vat = 0;
  for (const s of wg.values()) { netto += s.netto; vat += s.vat; }
  return { stawki: Object.fromEntries(wg), netto: grosze(netto), vat: grosze(vat), brutto: grosze(netto + vat) };
}

/** Termin płatności: N dni od wystawienia; sobota/niedziela przesuwa na poniedziałek. */
export function terminPlatnosci(wystawiona: Date, dni: number): string {
  const d = new Date(Date.UTC(wystawiona.getUTCFullYear(), wystawiona.getUTCMonth(), wystawiona.getUTCDate() + dni));
  const dzien = d.getUTCDay();
  if (dzien === 6) d.setUTCDate(d.getUTCDate() + 2);
  if (dzien === 0) d.setUTCDate(d.getUTCDate() + 1);
  return d.toISOString().slice(0, 10);
}

export function przeterminowana(termin: string, teraz = new Date()): boolean {
  return teraz.toISOString().slice(0, 10) > termin;
}

/** Pobiera kurs NBP (tabela A) przez wstrzyknięty klient – łatwy do podmiany w teście. */
export async function przeliczNaPLN(kwota: number, waluta: string,
  pobierz: (url: string) => Promise<{ ok: boolean; status: number; json(): Promise<any> }> = fetch) {
  if (waluta === 'PLN') return kwota;
  const r = await pobierz(`https://api.nbp.pl/api/exchangerates/rates/a/${waluta.toLowerCase()}/?format=json`);
  if (!r.ok) throw new Error(`NBP: HTTP ${r.status} dla ${waluta}`);
  const d = await r.json();
  return grosze(kwota * d.rates[0].mid);
}
