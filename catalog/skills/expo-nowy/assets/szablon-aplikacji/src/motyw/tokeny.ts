// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/motyw/tokeny.ts
export const odstepy = { xs: 4, s: 8, m: 12, l: 16, xl: 24, xxl: 32 } as const;

export const promienie = { pole: 12, karta: 16, przycisk: 14, pigulka: 999 } as const;

export const dotyk = { minimum: 48 } as const;

export const pismo = {
  naglowek: { fontSize: 30, lineHeight: 36, fontWeight: '700' as const },
  tytul: { fontSize: 20, lineHeight: 26, fontWeight: '700' as const },
  tresc: { fontSize: 16, lineHeight: 24, fontWeight: '400' as const },
  etykieta: { fontSize: 14, lineHeight: 20, fontWeight: '600' as const },
  drobne: { fontSize: 13, lineHeight: 18, fontWeight: '400' as const },
};

export const krojNaglowka = 'Georgia';

export type Kolory = {
  tlo: string;
  powierzchnia: string;
  tekst: string;
  tekstDrugi: string;
  granica: string;
  akcent: string;
  naAkcencie: string;
  blad: string;
  sukces: string;
};

export const kolory: { jasny: Kolory; ciemny: Kolory } = {
  jasny: {
    tlo: '#F6F0E6',
    powierzchnia: '#FFFBF4',
    tekst: '#231A14',
    tekstDrugi: '#65564A',
    granica: '#8F7F70',
    akcent: '#B3301B',
    naAkcencie: '#FFFBF4',
    blad: '#A3261A',
    sukces: '#2D6A3B',
  },
  ciemny: {
    tlo: '#17110D',
    powierzchnia: '#231B15',
    tekst: '#F3E9DB',
    tekstDrugi: '#BBA995',
    granica: '#7C6B5B',
    akcent: '#EE7B63',
    naAkcencie: '#17110D',
    blad: '#FF8E7F',
    sukces: '#7FCB92',
  },
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/motyw/tokeny.ts`
