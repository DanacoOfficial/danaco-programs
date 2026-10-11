// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/zamowienie/[id].tsx
import { useLocalSearchParams } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { useZamowienia } from '../../dane/zamowienia';
import { Komunikat, Ladowanie } from '../../komponenty/StanyEkranu';
import { krojNaglowka, odstepy, pismo } from '../../motyw/tokeny';
import { useKolory } from '../../motyw/uzyj-motywu';

export default function SzczegolyZamowienia() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const k = useKolory();
  const { stan, odswiez } = useZamowienia();

  if (stan.rodzaj === 'ladowanie') return <Ladowanie opis="Wczytuję zamówienie" />;
  if (stan.rodzaj === 'blad') {
    return (
      <Komunikat
        tytul="Nie udało się wczytać zamówienia"
        opis="Spróbuj ponownie za chwilę."
        akcja={{ etykieta: 'Spróbuj ponownie', onPress: odswiez }}
      />
    );
  }
  const zamowienie = stan.rodzaj === 'dane' ? stan.zamowienia.find((z) => z.id === id) : undefined;
  if (!zamowienie) return <Komunikat tytul="Nie znaleziono zamówienia" opis="Mogło zostać usunięte albo adres jest błędny." />;

  const wiersze: [string, string][] = [
    ['Odbiorca', zamowienie.odbiorca],
    ['E-mail', zamowienie.email],
    ['Ilość', `${zamowienie.gramy} g`],
    ['Uwagi', zamowienie.uwagi || 'Brak'],
  ];
  return (
    <ScrollView contentContainerStyle={styl.tresc}>
      <Text accessibilityRole="header" style={[pismo.naglowek, { color: k.tekst, fontFamily: krojNaglowka }]}>
        {zamowienie.kawa}
      </Text>
      {wiersze.map(([etykieta, wartosc]) => (
        <View key={etykieta} style={styl.wiersz} accessible accessibilityLabel={`${etykieta}: ${wartosc}`}>
          <Text style={[pismo.drobne, { color: k.tekstDrugi }]}>{etykieta}</Text>
          <Text style={[pismo.tresc, { color: k.tekst }]}>{wartosc}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

const styl = StyleSheet.create({
  tresc: { padding: odstepy.l, gap: odstepy.l },
  wiersz: { gap: odstepy.xs },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/zamowienie/[id].tsx`
