// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/_layout.tsx
import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { krojNaglowka } from '../motyw/tokeny';
import { useKolory } from '../motyw/uzyj-motywu';

export default function KorzenNawigacji() {
  const k = useKolory();
  return (
    <>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: k.tlo },
          headerTintColor: k.tekst,
          headerTitleStyle: { color: k.tekst, fontFamily: krojNaglowka },
          headerShadowVisible: false,
          contentStyle: { backgroundColor: k.tlo },
        }}
      >
        <Stack.Screen name="(zakladki)" options={{ headerShown: false }} />
        <Stack.Screen name="zamowienie/[id]" options={{ title: 'Zamówienie', headerBackTitle: 'Lista' }} />
      </Stack>
    </>
  );
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/_layout.tsx`
