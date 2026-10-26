---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/nawigacja-expo-router.md
temat: "Nawigacja i struktura expo-router: trasy, zakładki, stos, pułapki"
---

# Nawigacja i struktura: expo-router

## Kiedy czytać ten plik

Gdy aplikacja ma więcej niż jeden ekran: układ katalogów `src/app/`, zakładki, stos, parametry, motyw nagłówka, oraz gdy trasy zachowują się dziwnie (biały ekran, `Unmatched route`).

Szablon `expo-nowy` ma tylko `App.tsx`. Aplikacja z więcej niż jednym ekranem używa `expo-router`
(routing plikowy): każdy plik w `src/app/` jest ekranem, `_layout.tsx` definiuje nawigator.
`scripts/szkielet-aplikacji.sh` robi to za Ciebie (instaluje pakiety w wersjach SDK, usuwa `App.tsx`
i `index.ts`, ustawia `"main": "expo-router/entry"`, `scheme` i wtyczkę w `app.json`).

## Układ katalogów

```
src/
  app/                      tylko trasy i układy
    _layout.tsx             Stack główny + motyw nagłówka
    +not-found.tsx          ekran dla nieznanego adresu
    (zakladki)/             grupa: nawias nie wchodzi do adresu
      _layout.tsx           Tabs
      index.tsx             adres /
      nowe.tsx              adres /nowe
    zamowienie/[id].tsx     adres /zamowienie/7
  komponenty/               Przycisk, PoleTekstowe, StanyEkranu, WierszZamowienia
  dane/                     źródło danych, hooki, kontekst
  motyw/                    tokeny i useKolory
  walidacja/                czyste funkcje bez Reacta
__tests__/                  testy poza src/app (plik w src/app byłby trasą)
```

Reguły: **w `src/app/` nic poza trasami** (każdy plik tam, także pomocniczy, staje się ekranem);
logika w `dane/` i `walidacja/`, żeby testować ją bez nawigacji; testy w `__tests__/`.

## Stos, zakładki, modal

| Potrzeba | Konstrukcja |
|---|---|
| 2–5 równorzędnych miejsc | `Tabs` w grupie `(zakladki)` |
| przejście w głąb | `Stack`, ekran `zamowienie/[id]` |
| krótka czynność nad ekranem | w układzie głównym `<Stack.Screen name="filtr" options={{ presentation: 'modal' }} />` |
| ekran po zalogowaniu | grupy `(auth)` i `(aplikacja)` oraz `Stack.Protected guard={zalogowany}` |

## Przejścia i parametry

```tsx
import { Link, useLocalSearchParams, useRouter } from 'expo-router';
<Link href={{ pathname: '/zamowienie/[id]', params: { id: z.id } }} asChild>...</Link>
router.push({ pathname: '/zamowienie/[id]', params: { id } });
const { id } = useLocalSearchParams<{ id: string }>();   // parametry zawsze string
```

`asChild` przekazuje właściwości dziecku, a dziecko **nie może dostać tablicy stylów**: komunikat
`You are passing an array of styles to a child of <Slot>` kończy test, a na urządzeniu psuje styl.
Spłaszcz: `style={StyleSheet.flatten([styl.wiersz, { backgroundColor }])}`.

## Nagłówek i pasek zakładek w motywie

Nagłówek i pasek nie biorą kolorów z Twoich komponentów — ustawiasz je w `screenOptions`
(`headerStyle`, `headerTintColor`, **`headerTitleStyle: { color }`**, `contentStyle` w Stack,
`sceneStyle` w Tabs, `tabBarStyle`, `tabBarActiveTintColor`). Pominięty `headerTitleStyle` daje w ciemnym
motywie tytuł w kolorze systemowym, czasem niewidoczny.

Zakładki bez ikon: pakiet `@expo/vector-icons` nie jest w szablonie. Zamiast emoji ukryj ikonę
(`tabBarIconStyle: { display: 'none' }`) i daj etykietom pion `paddingVertical: 16` — cel dotyku ≥ 48.
Nie ustawiaj stałej `height` paska zakładek: Android i iPhone dodają margines dolny systemu, stała
wysokość go zjada.

## Typy tras i adres w web

`"web": { "output": "single" }` w `app.json` daje aplikację jednostronicową: jeden `index.html`,
a serwer musi zwracać go dla każdej ścieżki (`/nowe`, `/zamowienie/1`). Dla stron indeksowanych
przez wyszukiwarki `output: "static"` generuje HTML na trasę. `scripts/zrzuty-ekranow.cjs` ma
serwer z takim powrotem do `index.html`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| biały ekran, `Unmatched route` | brak `"main": "expo-router/entry"` albo pozostał `index.ts` | usuń `index.ts` i `App.tsx`, ustaw `main` |
| „No route named X exists in layout” | nazwa w `Stack.Screen` nie zgadza się z plikiem | nazwa = ścieżka pliku bez rozszerzenia |
| plik pomocniczy w `src/app/` ostrzega o braku domyślnego eksportu | każdy plik jest trasą | przenieś do `src/komponenty/` |
| w web odświeżenie `/nowe` daje 404 | serwer bez powrotu do `index.html` | konfiguracja serwera (Caddy: `try_files {path} /index.html`) |
| `Link` w teście: „Cannot read … of undefined” | test bez kontekstu routera | `renderRouter` z `expo-router/testing-library` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/nawigacja-expo-router.md`
