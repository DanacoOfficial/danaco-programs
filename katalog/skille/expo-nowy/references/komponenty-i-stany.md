---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/komponenty-i-stany.md
temat: "Cztery stany ekranu, komponenty bazowe, układ odporny na skalę"
---

# Komponenty i cztery stany ekranu

## Kiedy czytać ten plik

Gdy piszesz ekran z danymi (lista, szczegóły) albo komponent bazowy: model zwykle pisze tylko stan „dane”, a pusty i błąd odkrywa dopiero użytkownik.

Ekran z danymi jest **funkcją stanu**, a stan ma cztery postaci. Model pisze zwykle jedną (dane)
i dokłada kółko ładowania; pusty i błąd odkrywa dopiero użytkownik.

## Model stanu

```ts
export type StanListy =
  | { rodzaj: 'ladowanie' }
  | { rodzaj: 'blad' }
  | { rodzaj: 'pusty' }
  | { rodzaj: 'dane'; zamowienia: Zamowienie[] };
```

Suma z polem `rodzaj` zamiast trzech osobnych `useState` (`laduje`, `blad`, `dane`) wyklucza stany
niemożliwe („ładuje i jest błąd”) i `switch` na `rodzaj` zmusza kompilator do obsłużenia każdego.
Hook `useZamowienia()` w `src/dane/zamowienia.ts` zwraca `{ stan, odswiez }`.

## Co pokazuje każdy stan

| Stan | Treść | Akcja | Dostępność |
|---|---|---|---|
| ładowanie | spinner w kolorze akcentu + zdanie „Wczytuję zamówienia” | brak | `accessibilityRole="progressbar"`, `accessibilityLiveRegion="polite"` |
| pusty | tytuł mówiący, co tu będzie; zdanie, co zrobić | przycisk wiodący do utworzenia pierwszego elementu | tytuł z rolą `header` |
| błąd | co się stało i co zrobić, bez żargonu i kodów | „Spróbuj ponownie” wywołuje `odswiez` | rola `alert` dla błędu pojawiającego się w trakcie |
| dane | lista | pociągnięcie do odświeżenia (`onRefresh`) | wiersz ma jedną etykietę z całą treścią |

Teksty: „Nie udało się wczytać zamówień. Sprawdź połączenie z internetem i spróbuj ponownie.” — tak;
„Error: Network request failed” — nie (surowy błąd systemu nie trafia do interfejsu). Pusty stan to
okazja do zaproszenia, nie „Brak danych”.

Błąd odświeżenia przy już widocznych danych: zostaw dane i pokaż pasek z komunikatem; nie zastępuj listy
ekranem błędu.

## Komponenty bazowe szablonu

| Komponent | Rola | Zasady |
|---|---|---|
| `Przycisk` | akcja główna i druga, stan `zajety` | `minHeight` 48, `accessibilityRole="button"`, `accessibilityState` `busy` i `disabled`, spinner zamiast etykiety |
| `PoleTekstowe` | etykieta nad polem, błąd pod polem | etykieta **widoczna** i w `accessibilityLabel`; `aria-invalid`; błąd z rolą `alert` |
| `Ladowanie`, `Komunikat` | stany ekranu | wyśrodkowane, jedna akcja |
| `WierszZamowienia` | wiersz listy w `Link asChild` | rola `link`, jedna etykieta, `numberOfLines={2}` |

Zasada: komponent bierze kolory z `useKolory()`, odstępy i rozmiary z tokenów, a zdarzenia i dane z propsów.
Nie kopiuj `Pressable` ze stylem na każdym ekranie — drugi taki sam to sygnał, że brakuje komponentu.
Przed dodaniem nowego sprawdź `src/komponenty/`.

## Układ odporny na zmianę rozmiaru

- `flex: 1` na tekście w wierszu, a liczba po prawej bez `flex` — długi tytuł się zawija, liczba nie ucieka.
- `flexWrap: 'wrap'` dla grup przycisków i pigułek.
- `minHeight`, nie `height`. Nigdy `width` w pikselach dla tekstu.
- `KeyboardAvoidingView` (`behavior="padding"` tylko na iOS) i `keyboardShouldPersistTaps="handled"`
  w `ScrollView` formularza, inaczej pierwszy dotyk zamyka klawiaturę zamiast naciskać przycisk.
- Listy dłuższe niż ekran: `FlatList`, nie `ScrollView` z `map`.

## Źródło danych bez atrapy w produkcji

Szablon ma `ZrodloZamowien` (interfejs `pobierz`, `dodaj`) i wartość domyślną w pamięci procesu:
rzeczywiste dane tymczasowe, nie symulacja sukcesu. Podmiana na API to nowa implementacja interfejsu
w `ZrodloKontekst.Provider`, bez zmian w ekranach. Testy podstawiają źródło, które zwraca błąd albo
nigdy nie odpowiada (`new Promise(() => undefined)`) — to jedyny sposób, by zobaczyć stan ładowania.

Do podglądu stanów bez zmiany kodu eksport czyta `EXPO_PUBLIC_TRYB_ZRODLA` (`dane`, `pusty`, `blad`,
`ladowanie`); zmienna jest wstawiana w czasie eksportu, więc po zmianie dodaj `--clear`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/komponenty-i-stany.md`
