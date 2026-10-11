// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/src/app/+not-found.tsx
import { Link } from 'expo-router';
import { Komunikat } from '../komponenty/StanyEkranu';

export default function NieZnaleziono() {
  return (
    <>
      <Komunikat tytul="Nie ma takiego ekranu" opis="Adres jest nieaktualny albo zawiera błąd." />
      <Link href="/" accessibilityRole="link" style={{ textAlign: 'center', padding: 16 }}>
        Wróć do zamówień
      </Link>
    </>
  );
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/src/app/+not-found.tsx`
