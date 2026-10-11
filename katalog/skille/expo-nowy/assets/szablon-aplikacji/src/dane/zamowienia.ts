// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/dane/zamowienia.ts
import { createContext, useCallback, useContext, useEffect, useState } from 'react';

export type Zamowienie = {
  id: string;
  odbiorca: string;
  email: string;
  kawa: string;
  gramy: number;
  uwagi: string;
};

export type NoweZamowienie = Omit<Zamowienie, 'id'>;

export type ZrodloZamowien = {
  pobierz: () => Promise<Zamowienie[]>;
  dodaj: (nowe: NoweZamowienie) => Promise<Zamowienie>;
};

const OPOZNIENIE_MS = 350;
const tryb = process.env.EXPO_PUBLIC_TRYB_ZRODLA ?? 'dane';

let magazyn: Zamowienie[] =
  tryb === 'pusty'
    ? []
    : [
        { id: '1', odbiorca: 'Palarnia Krucza', email: 'zamowienia@krucza.example', kawa: 'Etiopia Guji', gramy: 1000, uwagi: 'Mielenie na drip' },
        { id: '2', odbiorca: 'Anna Wiśniewska', email: 'anna@example.com', kawa: 'Kolumbia Huila', gramy: 250, uwagi: '' },
      ];

const czekaj = () => new Promise<void>((koniec) => setTimeout(koniec, OPOZNIENIE_MS));

export const zrodloPamieciPodrecznej: ZrodloZamowien = {
  async pobierz() {
    await czekaj();
    if (tryb === 'ladowanie') return new Promise<Zamowienie[]>(() => undefined);
    if (tryb === 'blad') throw new Error('Źródło zamówień jest niedostępne');
    return [...magazyn];
  },
  async dodaj(nowe) {
    await czekaj();
    const zamowienie = { ...nowe, id: String(magazyn.length + 1) };
    magazyn = [zamowienie, ...magazyn];
    return zamowienie;
  },
};

export type StanListy =
  | { rodzaj: 'ladowanie' }
  | { rodzaj: 'blad' }
  | { rodzaj: 'pusty' }
  | { rodzaj: 'dane'; zamowienia: Zamowienie[] };

export const ZrodloKontekst = createContext<ZrodloZamowien>(zrodloPamieciPodrecznej);

export const useZrodlo = () => useContext(ZrodloKontekst);

export function useZamowienia() {
  const zrodlo = useZrodlo();
  const [stan, ustawStan] = useState<StanListy>({ rodzaj: 'ladowanie' });

  const odswiez = useCallback(() => {
    ustawStan({ rodzaj: 'ladowanie' });
    zrodlo.pobierz().then(
      (zamowienia) => ustawStan(zamowienia.length ? { rodzaj: 'dane', zamowienia } : { rodzaj: 'pusty' }),
      () => ustawStan({ rodzaj: 'blad' }),
    );
  }, [zrodlo]);

  useEffect(odswiez, [odswiez]);
  return { stan, odswiez };
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/dane/zamowienia.ts`
