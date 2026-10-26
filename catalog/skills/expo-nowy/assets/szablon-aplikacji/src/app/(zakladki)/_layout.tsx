// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/(zakladki)/_layout.tsx
import { Tabs } from 'expo-router';
import { dotyk, krojNaglowka, odstepy, pismo } from '../../motyw/tokeny';
import { useKolory } from '../../motyw/uzyj-motywu';

export default function Zakladki() {
  const k = useKolory();
  return (
    <Tabs
      screenOptions={{
        headerStyle: { backgroundColor: k.tlo },
        headerTitleStyle: { color: k.tekst, fontFamily: krojNaglowka, fontSize: pismo.tytul.fontSize },
        headerShadowVisible: false,
        sceneStyle: { backgroundColor: k.tlo },
        tabBarActiveTintColor: k.akcent,
        tabBarInactiveTintColor: k.tekstDrugi,
        tabBarStyle: { backgroundColor: k.powierzchnia, borderTopColor: k.granica },
        tabBarLabelStyle: { fontSize: pismo.etykieta.fontSize, fontWeight: '600', paddingVertical: odstepy.m + odstepy.xs },
        tabBarIconStyle: { display: 'none' },
        tabBarItemStyle: { justifyContent: 'center', minHeight: dotyk.minimum },
      }}
    >
      <Tabs.Screen name="index" options={{ title: 'Zamówienia', tabBarAccessibilityLabel: 'Zamówienia' }} />
      <Tabs.Screen name="nowe" options={{ title: 'Nowe zamówienie', tabBarLabel: 'Dodaj', tabBarAccessibilityLabel: 'Dodaj zamówienie' }} />
    </Tabs>
  );
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/(zakladki)/_layout.tsx`
