// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/komponenty/WierszZamowienia.tsx
import { Link } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { Zamowienie } from '../dane/zamowienia';
import { dotyk, krojNaglowka, odstepy, pismo, promienie } from '../motyw/tokeny';
import { useKolory } from '../motyw/uzyj-motywu';

export function WierszZamowienia({ zamowienie }: { zamowienie: Zamowienie }) {
  const k = useKolory();
  const opis = `${zamowienie.odbiorca}, ${zamowienie.kawa}, ${zamowienie.gramy} gramów`;
  return (
    <Link href={{ pathname: '/zamowienie/[id]', params: { id: zamowienie.id } }} asChild>
      <Pressable
        accessibilityRole="link"
        accessibilityLabel={opis}
        style={StyleSheet.flatten([styl.wiersz, { backgroundColor: k.powierzchnia, borderColor: k.granica }])}
      >
        <View style={styl.tekst}>
          <Text style={[pismo.tytul, { color: k.tekst, fontFamily: krojNaglowka }]} numberOfLines={2}>
            {zamowienie.kawa}
          </Text>
          <Text style={[pismo.tresc, { color: k.tekstDrugi }]} numberOfLines={2}>
            {zamowienie.odbiorca}
          </Text>
        </View>
        <Text style={[pismo.tytul, { color: k.akcent }]}>{zamowienie.gramy} g</Text>
      </Pressable>
    </Link>
  );
}

const styl = StyleSheet.create({
  wiersz: {
    minHeight: dotyk.minimum + odstepy.xl,
    flexDirection: 'row',
    alignItems: 'center',
    gap: odstepy.l,
    padding: odstepy.l,
    borderRadius: promienie.karta,
    borderWidth: StyleSheet.hairlineWidth,
  },
  tekst: { flex: 1, gap: odstepy.xs },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/komponenty/WierszZamowienia.tsx`
