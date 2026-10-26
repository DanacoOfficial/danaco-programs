---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/testy.md
temat: "Testy jest-expo i @testing-library/react-native 14, renderRouter, błędy testów"
---

# Testy: jest-expo i @testing-library/react-native

## Kiedy czytać ten plik

Gdy dokładasz testy `jest` do projektu Expo, test pada na `ERESOLVE`, `Slot`, stanie ładowania albo `tsc` nie zna `describe`; wersja RNTL 14 jest asynchroniczna i to zmienia sposób pisania testów.

Zestaw sprawdzony na SDK 57 (10.10.2026): `jest ~29.7`, `jest-expo ~57.0.5`,
`@testing-library/react-native ^14.1`, `react-test-renderer` **równe wersji reacta** (19.2.3), `@types/jest`.
Instalacja jednym poleceniem (wersje dobiera Expo):

```bash
npx expo install --dev jest-expo jest @types/jest @testing-library/react-native react-test-renderer@19.2.3
```

`scripts/szkielet-aplikacji.sh` robi to i ustawia w `package.json`
`"jest": { "preset": "jest-expo", "testMatch": ["**/__tests__/**/*.test.ts?(x)"] }`,
`"test": "jest"` i w `tsconfig.json` `"types": ["jest"]`.

## Pułapka instalacji: ERESOLVE

`npx expo install --dev ... react-test-renderer` bez wersji ściąga najnowszy (19.3), a ten wymaga
`react@^19.3`; npm kończy `ERESOLVE unable to resolve dependency tree … peer react@"^19.3.0"`. Podaj
dokładną wersję reacta z projektu (`node -p "require('react/package.json').version"`).

## RNTL 14 jest asynchroniczne

Zmiana względem wersji 12 i 13, którą model pomija: `render`, `fireEvent`, `userEvent`
zwracają obietnice — **trzeba `await`**. `await render(...)` kończy się dopiero po opróżnieniu
oczekujących obietnic, więc stan „ładowanie” znika, zanim zdążysz go zobaczyć.

| Chcesz sprawdzić | Jak |
|---|---|
| stan ładowania | źródło, które nigdy nie odpowiada: `pobierz: () => new Promise(() => undefined)` |
| stan po odpowiedzi | `await screen.findByText(...)` |
| stan błędu | `pobierz: async () => { throw new Error('sieć'); }` |
| ponowienie | `jest.fn().mockRejectedValueOnce(...).mockResolvedValue([...])` i `toHaveBeenCalledTimes(2)` |
| dotyk | `await fireEvent.press(screen.getByRole('button', { name: '…' }))` |
| wpisanie | `await fireEvent.changeText(screen.getByLabelText('Odbiorca'), 'Jan')` |

Zapytania: preferuj `getByRole(rola, { name })` i `getByLabelText` (sprawdzają dostępność), potem
`getByText`; `getByTestId` ostatecznie.

## Trasy: renderRouter

```tsx
import { renderRouter } from 'expo-router/testing-library';
await renderRouter({ '(zakladki)/index': ListaZamowien, 'zamowienie/[id]': Szczegoly }, { initialUrl: '/' });
```

Mapa plików zastępuje katalog `src/app/`; dostarczasz tylko trasy potrzebne w teście.
Dane podstawiasz kontekstem (`ZrodloKontekst.Provider`) przez opcję `wrapper` — dlatego źródło jest
w kontekście, a nie importowane na sztywno (nie potrzeba `jest.mock` modułów).

## Typowe błędy testów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `You are passing an array of styles to a child of <Slot>` | `Link asChild` z tablicą stylów | `StyleSheet.flatten` |
| `Unable to find an element with label` na stanie ładowania | `await render` poczekał na dane | źródło bez odpowiedzi |
| `Cannot find name 'describe'` w `tsc` | brak typów jest | `"types": ["jest"]` w `tsconfig.json` |
| `Cannot use namespace 'jest' as a value` | to samo | to samo |
| test przechodzi lokalnie, pada raz na kilka | brak `await` przy `fireEvent` | `await` każdą akcję |
| `SyntaxError: Cannot use import statement` w node_modules | pakiet RN bez transformacji | preset `jest-expo` ma listę; dopisz pakiet do `transformIgnorePatterns` |

## Kod wyjścia jest dowodem

`jest` kończy się kodem 0 przy zielonych testach i 1 przy czerwonych. W skryptach nie filtruj
wyjścia przez `grep` bez sprawdzenia kodu (`jest > wynik.txt; kod=$?`). Kontrola przed oddaniem:

```bash
./node_modules/.bin/tsc --noEmit && ./node_modules/.bin/jest
```

Projektowy `typescript` to wersja 6 zgodna z Expo; globalne `tsc` z serwera to TS 7 i może zgłosić inne
błędy — w projekcie Expo używaj lokalnego (`tsc` w `node_modules/.bin`, patrz skill `tsc`).

## Co warto testować, a co nie

Testuj: walidację (wartości graniczne), cztery stany listy, ścieżkę formularza (pusty → błędy,
poprawny → zapis i przejście, błąd zapisu), role i etykiety. Nie testuj: wyglądu (to zrzuty), stylów,
implementacji bibliotek. Granica: jeśli test wymaga `testID` do znalezienia czegoś, to coś najpewniej nie ma
nazwy dostępnej — napraw komponent.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/testy.md`
