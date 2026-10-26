// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/komponenty/StanyEkranu.tsx
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';
import { krojNaglowka, odstepy, pismo } from '../motyw/tokeny';
import { useKolory } from '../motyw/uzyj-motywu';
import { Przycisk } from './Przycisk';

export function Ladowanie({ opis }: { opis: string }) {
  const k = useKolory();
  return (
    <View style={styl.srodek} accessibilityRole="progressbar" accessibilityLabel={opis} accessibilityLiveRegion="polite">
      <ActivityIndicator size="large" color={k.akcent} />
      <Text style={[pismo.tresc, { color: k.tekstDrugi }]}>{opis}</Text>
    </View>
  );
}

type KomunikatProps = { tytul: string; opis: string; akcja?: { etykieta: string; onPress: () => void } };

export function Komunikat({ tytul, opis, akcja }: KomunikatProps) {
  const k = useKolory();
  return (
    <View style={styl.srodek}>
      <Text accessibilityRole="header" style={[pismo.tytul, { color: k.tekst, fontFamily: krojNaglowka, textAlign: 'center' }]}>
        {tytul}
      </Text>
      <Text style={[pismo.tresc, { color: k.tekstDrugi, textAlign: 'center' }]}>{opis}</Text>
      {akcja ? <Przycisk etykieta={akcja.etykieta} onPress={akcja.onPress} /> : null}
    </View>
  );
}

const styl = StyleSheet.create({
  srodek: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: odstepy.l, padding: odstepy.xxl },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/komponenty/StanyEkranu.tsx`
