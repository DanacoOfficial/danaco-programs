// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/komponenty/Przycisk.tsx
import { ActivityIndicator, Pressable, StyleSheet, Text } from 'react-native';
import { dotyk, odstepy, pismo, promienie } from '../motyw/tokeny';
import { useKolory } from '../motyw/uzyj-motywu';

type Props = {
  etykieta: string;
  onPress: () => void;
  wariant?: 'glowny' | 'drugi';
  zajety?: boolean;
};

export function Przycisk({ etykieta, onPress, wariant = 'glowny', zajety = false }: Props) {
  const k = useKolory();
  const glowny = wariant === 'glowny';
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={etykieta}
      accessibilityState={{ disabled: zajety, busy: zajety }}
      disabled={zajety}
      onPress={onPress}
      style={({ pressed }) => [
        styl.baza,
        glowny
          ? { backgroundColor: k.akcent }
          : { backgroundColor: 'transparent', borderWidth: 1.5, borderColor: k.granica },
        pressed && { opacity: 0.85 },
      ]}
    >
      {zajety ? (
        <ActivityIndicator color={glowny ? k.naAkcencie : k.tekst} />
      ) : (
        <Text style={[pismo.etykieta, { color: glowny ? k.naAkcencie : k.tekst }]}>{etykieta}</Text>
      )}
    </Pressable>
  );
}

const styl = StyleSheet.create({
  baza: {
    minHeight: dotyk.minimum,
    paddingHorizontal: odstepy.xl,
    borderRadius: promienie.przycisk,
    alignItems: 'center',
    justifyContent: 'center',
  },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/komponenty/Przycisk.tsx`
