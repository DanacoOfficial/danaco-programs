// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/(zakladki)/index.tsx
import { useRouter } from 'expo-router';
import { FlatList, StyleSheet, View } from 'react-native';
import { useZamowienia } from '../../dane/zamowienia';
import { Komunikat, Ladowanie } from '../../komponenty/StanyEkranu';
import { WierszZamowienia } from '../../komponenty/WierszZamowienia';
import { odstepy } from '../../motyw/tokeny';

export default function ListaZamowien() {
  const router = useRouter();
  const { stan, odswiez } = useZamowienia();

  if (stan.rodzaj === 'ladowanie') return <Ladowanie opis="Wczytuję zamówienia" />;
  if (stan.rodzaj === 'blad') {
    return (
      <Komunikat
        tytul="Nie udało się wczytać zamówień"
        opis="Sprawdź połączenie z internetem i spróbuj ponownie."
        akcja={{ etykieta: 'Spróbuj ponownie', onPress: odswiez }}
      />
    );
  }
  if (stan.rodzaj === 'pusty') {
    return (
      <Komunikat
        tytul="Nie ma jeszcze zamówień"
        opis="Dodaj pierwsze zamówienie, a pojawi się tutaj."
        akcja={{ etykieta: 'Dodaj zamówienie', onPress: () => router.push('/nowe') }}
      />
    );
  }
  return (
    <FlatList
      data={stan.zamowienia}
      keyExtractor={(z) => z.id}
      contentContainerStyle={styl.lista}
      ItemSeparatorComponent={() => <View style={{ height: odstepy.m }} />}
      renderItem={({ item }) => <WierszZamowienia zamowienie={item} />}
      onRefresh={odswiez}
      refreshing={false}
    />
  );
}

const styl = StyleSheet.create({ lista: { padding: odstepy.l } });
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/(zakladki)/index.tsx`
