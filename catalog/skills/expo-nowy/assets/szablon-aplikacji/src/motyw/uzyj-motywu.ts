// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/motyw/uzyj-motywu.ts
import { useColorScheme } from 'react-native';
import { kolory, type Kolory } from './tokeny';

export function useKolory(): Kolory {
  return useColorScheme() === 'dark' ? kolory.ciemny : kolory.jasny;
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/motyw/uzyj-motywu.ts`
