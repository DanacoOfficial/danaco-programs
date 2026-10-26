// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/walidacja/zamowienie.ts
import type { NoweZamowienie } from '../dane/zamowienia';

export const GRAMY_MIN = 100;
export const GRAMY_MAX = 5000;
export const SORTY_KAWY = ['Etiopia Guji', 'Kolumbia Huila', 'Brazylia Cerrado'] as const;

export type Pola = { odbiorca: string; email: string; kawa: string; gramy: string; uwagi: string };
export type Bledy = Partial<Record<keyof Pola, string>>;

const WZORZEC_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export function sprawdz(pola: Pola): Bledy {
  const bledy: Bledy = {};
  if (pola.odbiorca.trim().length < 2) bledy.odbiorca = 'Wpisz imię i nazwisko lub nazwę firmy (min. 2 znaki).';
  if (!WZORZEC_EMAIL.test(pola.email.trim())) bledy.email = 'Wpisz adres e-mail w formie nazwa@domena.pl.';
  if (!pola.kawa) bledy.kawa = 'Wybierz rodzaj kawy.';
  const gramy = Number(pola.gramy);
  if (!Number.isInteger(gramy) || gramy < GRAMY_MIN || gramy > GRAMY_MAX) {
    bledy.gramy = `Podaj całkowitą liczbę gramów od ${GRAMY_MIN} do ${GRAMY_MAX}.`;
  }
  if (pola.uwagi.length > 200) bledy.uwagi = 'Uwagi mogą mieć najwyżej 200 znaków.';
  return bledy;
}

export function naZamowienie(pola: Pola): NoweZamowienie {
  return {
    odbiorca: pola.odbiorca.trim(),
    email: pola.email.trim(),
    kawa: pola.kawa,
    gramy: Number(pola.gramy),
    uwagi: pola.uwagi.trim(),
  };
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/walidacja/zamowienie.ts`
