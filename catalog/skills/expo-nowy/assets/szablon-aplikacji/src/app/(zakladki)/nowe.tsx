// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/(zakladki)/nowe.tsx
import { useRouter } from 'expo-router';
import { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useZrodlo } from '../../dane/zamowienia';
import { PoleTekstowe } from '../../komponenty/PoleTekstowe';
import { Przycisk } from '../../komponenty/Przycisk';
import { dotyk, odstepy, pismo, promienie } from '../../motyw/tokeny';
import { useKolory } from '../../motyw/uzyj-motywu';
import { naZamowienie, sprawdz, SORTY_KAWY, type Bledy, type Pola } from '../../walidacja/zamowienie';

const PUSTE: Pola = { odbiorca: '', email: '', kawa: '', gramy: '', uwagi: '' };

export default function NoweZamowienie() {
  const k = useKolory();
  const router = useRouter();
  const zrodlo = useZrodlo();
  const [pola, ustawPola] = useState<Pola>(PUSTE);
  const [bledy, ustawBledy] = useState<Bledy>({});
  const [wysylanie, ustawWysylanie] = useState(false);
  const [bladZapisu, ustawBladZapisu] = useState(false);

  const zmien = (nazwa: keyof Pola) => (wartosc: string) => ustawPola((p) => ({ ...p, [nazwa]: wartosc }));

  async function wyslij() {
    const znalezione = sprawdz(pola);
    ustawBledy(znalezione);
    ustawBladZapisu(false);
    if (Object.keys(znalezione).length) return;
    ustawWysylanie(true);
    try {
      const zapisane = await zrodlo.dodaj(naZamowienie(pola));
      ustawPola(PUSTE);
      router.push({ pathname: '/zamowienie/[id]', params: { id: zapisane.id } });
    } catch {
      ustawBladZapisu(true);
    } finally {
      ustawWysylanie(false);
    }
  }

  return (
    <KeyboardAvoidingView style={styl.plynny} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styl.formularz} keyboardShouldPersistTaps="handled">
        <PoleTekstowe etykieta="Odbiorca" value={pola.odbiorca} onChangeText={zmien('odbiorca')} blad={bledy.odbiorca} />
        <PoleTekstowe
          etykieta="Adres e-mail"
          value={pola.email}
          onChangeText={zmien('email')}
          keyboardType="email-address"
          autoCapitalize="none"
          blad={bledy.email}
        />
        <View style={styl.grupa}>
          <Text style={[pismo.etykieta, { color: k.tekst }]}>Rodzaj kawy</Text>
          <View style={styl.pigulki} accessibilityRole="radiogroup">
            {SORTY_KAWY.map((sort) => {
              const wybrany = pola.kawa === sort;
              return (
                <Pressable
                  key={sort}
                  accessibilityRole="radio"
                  accessibilityLabel={sort}
                  accessibilityState={{ checked: wybrany }}
                  onPress={() => zmien('kawa')(sort)}
                  style={[
                    styl.pigulka,
                    { borderColor: wybrany ? k.akcent : k.granica, backgroundColor: wybrany ? k.akcent : k.powierzchnia },
                  ]}
                >
                  <Text style={[pismo.etykieta, { color: wybrany ? k.naAkcencie : k.tekst }]}>{sort}</Text>
                </Pressable>
              );
            })}
          </View>
          {bledy.kawa ? (
            <Text accessibilityRole="alert" style={[pismo.drobne, { color: k.blad }]}>
              {bledy.kawa}
            </Text>
          ) : null}
        </View>
        <PoleTekstowe etykieta="Ilość w gramach" value={pola.gramy} onChangeText={zmien('gramy')} keyboardType="number-pad" blad={bledy.gramy} />
        <PoleTekstowe etykieta="Uwagi (opcjonalnie)" value={pola.uwagi} onChangeText={zmien('uwagi')} multiline blad={bledy.uwagi} />
        {bladZapisu ? (
          <Text accessibilityRole="alert" style={[pismo.tresc, { color: k.blad }]}>
            Nie udało się zapisać zamówienia. Spróbuj ponownie za chwilę.
          </Text>
        ) : null}
        <Przycisk etykieta="Zapisz zamówienie" onPress={wyslij} zajety={wysylanie} />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styl = StyleSheet.create({
  plynny: { flex: 1 },
  formularz: { padding: odstepy.l, gap: odstepy.l, paddingBottom: odstepy.xxl },
  grupa: { gap: odstepy.s },
  pigulki: { flexDirection: 'row', flexWrap: 'wrap', gap: odstepy.s },
  pigulka: {
    minHeight: dotyk.minimum,
    justifyContent: 'center',
    paddingHorizontal: odstepy.l,
    borderRadius: promienie.pigulka,
    borderWidth: 1.5,
  },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/(zakladki)/nowe.tsx`
