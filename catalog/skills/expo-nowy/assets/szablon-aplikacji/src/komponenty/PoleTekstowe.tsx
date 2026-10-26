// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/komponenty/PoleTekstowe.tsx
import { StyleSheet, Text, TextInput, View, type TextInputProps } from 'react-native';
import { dotyk, odstepy, pismo, promienie } from '../motyw/tokeny';
import { useKolory } from '../motyw/uzyj-motywu';

type Props = Pick<TextInputProps, 'value' | 'onChangeText' | 'keyboardType' | 'autoCapitalize' | 'multiline' | 'placeholder'> & {
  etykieta: string;
  blad?: string;
};

export function PoleTekstowe({ etykieta, blad, multiline, ...reszta }: Props) {
  const k = useKolory();
  return (
    <View style={styl.grupa}>
      <Text style={[pismo.etykieta, { color: k.tekst }]}>{etykieta}</Text>
      <TextInput
        {...reszta}
        multiline={multiline}
        accessibilityLabel={etykieta}
        aria-invalid={blad ? true : undefined}
        placeholderTextColor={k.tekstDrugi}
        style={[
          styl.pole,
          pismo.tresc,
          {
            color: k.tekst,
            backgroundColor: k.powierzchnia,
            borderColor: blad ? k.blad : k.granica,
            minHeight: multiline ? dotyk.minimum * 2 : dotyk.minimum,
            textAlignVertical: multiline ? 'top' : 'center',
          },
        ]}
      />
      {blad ? (
        <Text accessibilityRole="alert" accessibilityLiveRegion="polite" style={[pismo.drobne, { color: k.blad }]}>
          {blad}
        </Text>
      ) : null}
    </View>
  );
}

const styl = StyleSheet.create({
  grupa: { gap: odstepy.xs },
  pole: { borderWidth: 1.5, borderRadius: promienie.pole, paddingHorizontal: odstepy.l, paddingVertical: odstepy.m },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/komponenty/PoleTekstowe.tsx`
