---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/formularze-i-walidacja.md
temat: "Formularze z walidacją: czysta funkcja, błędy przy polach, wysyłanie"
---

# Formularze z walidacją

## Kiedy czytać ten plik

Gdy aplikacja ma formularz: gdzie stoi walidacja, jak pokazać błędy, jak wysyłać i jak to testować.

Formularz jest miejscem, w którym aplikacja traci użytkowników. Model Claude robi pola i przycisk,
a walidację dokłada jako `Alert.alert('Błąd')`. Poniżej wersja, która nie irytuje.

## Zasady

1. **Walidacja to czysta funkcja** w `src/walidacja/`: `sprawdz(pola): Bledy`. Bez Reacta, testowana
   w 2 ms, ta sama dla ekranu i dla żądania do serwera.
2. **Błąd stoi przy polu**, pod nim, w kolorze `blad` i z rolą `alert`; obramowanie pola też zmienia
   kolor (kolor to nie jedyny sygnał — jest tekst). Żadnych `Alert.alert` ani toastów na błędy pól.
3. **Komunikat mówi, co poprawić**: „Wpisz adres e-mail w formie nazwa@domena.pl.” — nie „Niepoprawne dane”.
4. **Walidacja przy wysłaniu**, nie przy każdym znaku: błąd „za krótkie” w trakcie pisania to złośliwość.
   Po pierwszej próbie wysłania możesz sprawdzać na bieżąco, żeby błąd znikał przy poprawianiu.
5. **Typ klawiatury** zgodny z polem: `email-address`, `number-pad`, `autoCapitalize="none"` dla e-maila.
6. **Wysyłanie ma stan**: przycisk `zajety` (spinner, wyłączony) zapobiega dwukliku; błąd zapisu
   z sieci to osobny komunikat nad przyciskiem, z zachowaniem wpisanych danych.
7. **Wybór z krótkiej listy** (do 5 opcji) to pigułki z rolą `radio` i `checked`, nie lista rozwijana.

## Wzorzec (z szablonu)

```ts
export type Pola = { odbiorca: string; email: string; kawa: string; gramy: string; uwagi: string };
export type Bledy = Partial<Record<keyof Pola, string>>;

export function sprawdz(pola: Pola): Bledy {
  const bledy: Bledy = {};
  if (pola.odbiorca.trim().length < 2) bledy.odbiorca = 'Wpisz imię i nazwisko lub nazwę firmy (min. 2 znaki).';
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(pola.email.trim())) bledy.email = 'Wpisz adres e-mail w formie nazwa@domena.pl.';
  const gramy = Number(pola.gramy);
  if (!Number.isInteger(gramy) || gramy < 100 || gramy > 5000) bledy.gramy = 'Podaj całkowitą liczbę gramów od 100 do 5000.';
  return bledy;
}
```

Pola trzymaj jako **tekst** (`gramy: '250'`), konwersję robi `naZamowienie`. Liczba w `TextInput` to
zawsze string; `Number('')` daje 0 i przechodzi walidację „liczba”, więc sprawdzaj zakres.

## Ekran

```tsx
async function wyslij() {
  const znalezione = sprawdz(pola);
  ustawBledy(znalezione);
  if (Object.keys(znalezione).length) return;
  ustawWysylanie(true);
  try { router.push(... await zrodlo.dodaj(naZamowienie(pola)) ...); }
  catch { ustawBladZapisu(true); }
  finally { ustawWysylanie(false); }
}
```

`catch` nie jest pusty: ustawia stan widoczny dla użytkownika. Po sukcesie czyść pola, inaczej powrót
do formularza pokazuje stare dane.

## Co testować

- czysta funkcja: każde pole, wartości graniczne (99, 100, 5000, 5001), spacje, ułamki, tekst;
- ekran: pusty formularz nie woła `dodaj` i pokazuje błędy; poprawny woła `dodaj` z liczbą i przechodzi dalej;
  błąd zapisu daje komunikat. Kod w `assets/szablon-aplikacji/__tests__/`.

## Błędy typowe

| Błąd | Skutek |
|---|---|
| `onChangeText={(t) => setGramy(Number(t))}` | wpisanie „abc” daje `NaN`, pole się czyści |
| etykieta tylko jako `placeholder` | znika przy pisaniu, czytnik ekranu nie ma etykiety |
| przycisk aktywny podczas wysyłania | dwa zamówienia |
| walidacja tylko w interfejsie | serwer przyjmuje śmieci; ta sama funkcja po obu stronach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/formularze-i-walidacja.md`
