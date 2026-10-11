---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/motyw-i-tokeny.md
temat: "Motyw jasny i ciemny z tokenów, kontrast liczony, krój, skala tekstu"
---

# Motyw jasny i ciemny z tokenów

## Kiedy czytać ten plik

Gdy ustalasz kolory, odstępy i pismo, dodajesz ciemny motyw albo ciemny motyw „nie działa”, oraz gdy trzeba policzyć kontrast pary kolorów.

Wygląd żyje w jednym pliku: `src/motyw/tokeny.ts` (wzorzec w `assets/szablon-aplikacji/src/motyw/`).
Ekrany i komponenty nie zawierają liter `#`, liczb odstępów spoza siatki ani rozmiarów pisma — biorą je
z tokenów. `scripts/kontrola-kodu-ui.py` łapie odstępstwa (`kolor-poza-tokenami`, `rozmiar-pisma-wprost`,
`odstep-nie-z-siatki`).

## Struktura tokenów

| Token | Zawartość | Uwaga |
|---|---|---|
| `odstepy` | 4, 8, 12, 16, 24, 32 | siatka 4 pt; 13 lub 15 to błąd |
| `promienie` | pole 12, karta 16, przycisk 14, pigułka 999 | jeden zestaw dla całej aplikacji |
| `dotyk.minimum` | 48 | Android 48 dp, iOS 44 pt; bierzemy większy |
| `pismo` | nagłówek 30/36, tytuł 20/26, treść 16/24, etykieta 14/20, drobne 13/18 | zawsze para rozmiar/interlinia |
| `kolory.jasny`, `kolory.ciemny` | 9 ról: tlo, powierzchnia, tekst, tekstDrugi, granica, akcent, naAkcencie, blad, sukces | **role, nie odcienie** |

Nazywaj role (`tekstDrugi`), nie wygląd (`szary600`): wtedy ciemny motyw podmienia wartość, a nie zmienia
każde użycie.

## Dostęp do motywu

```ts
import { useColorScheme } from 'react-native';
export const useKolory = () => (useColorScheme() === 'dark' ? kolory.ciemny : kolory.jasny);
```

W `app.json`: `"userInterfaceStyle": "automatic"`. Bez tego pola aplikacja zawsze jest jasna, a
`useColorScheme()` zwraca `light` — zmora „ciemny motyw nie działa”. Na Androidzie `prebuild` wymaga do
tego pakietu `expo-system-ui` (`npx expo install expo-system-ui`); bez niego ostrzega „userInterfaceStyle:
Install expo-system-ui”, a okno natywne nie zmienia tła.

## Ciemny motyw to osobna para kolorów

Odwrócenie jasności (`#FFFFFF` ↔ `#000000`) daje ostre, męczące kontrasty. Zasady:

1. Tło `#17110D` (nie czerń), powierzchnie o 1–2 stopnie jaśniejsze `#231B15` — głębia z jasności, nie z cienia.
2. Tekst `#F3E9DB` (nie czysta biel), tekst drugorzędny `#BBA995`.
3. **Akcent jaśniejszy i mniej nasycony** niż w jasnym (`#B3301B` → `#EE7B63`), bo ciemne tło wzmacnia
   postrzeganą nasycenie. Tekst na akcencie jest wtedy ciemny (`naAkcencie: #17110D`).
4. Odcień ten sam w obu motywach (tu: czerwień-brąz), żeby aplikacja była rozpoznawalna.

## Kontrast liczony, nie zgadywany

```bash
python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py src/motyw/tokeny.ts
```

Progi: tekst 4,5:1, element interfejsu (obramowanie pola, ikona) 3:1. Zmierzone w szablonie:

| Para | Jasny | Ciemny |
|---|---|---|
| tekst / tło | 15,1 | 15,6 |
| tekstDrugi / powierzchnia | 6,8 | 7,4 |
| akcent / powierzchnia | 6,1 | 6,2 |
| granica pola / tło | 3,4 | 3,7 |

Typowa pułapka: obramowanie pola w szarości `#DDD` wygląda „subtelnie”, ma 1,3:1 i użytkownik
o słabszym wzroku nie widzi, gdzie pole się zaczyna. Granica **karty** może być subtelna (hairline,
dekoracja), granica **pola do wpisania** nie.

## Krój

Bez pobierania kroju (aplikacja ma działać offline) decyzja projektowa to **kontrast dwóch rodzin**:
nagłówek szeryfowy `Georgia` (iOS, web; na Androidzie spada na `serif`), treść systemowa. Zmienna
`krojNaglowka` w tokenach; pliki krojów lokalne dopiero z `expo-font` i pakietem kroju z `expo install`
(`@expo-google-fonts/<nazwa>`), a pliki do wbudowania bierz z `/danaco-nexus/danaco-programs/zasoby/kroje`.
Nie ustawiaj `fontFamily` na każdym `Text` — zrób komponent albo styl z tokenów.

## Skala tekstu

Użytkownicy zwiększają pismo systemowe do 200%. Lista kontrolna: nic nie ma stałej wysokości
(`minHeight`, nie `height`), tytuły w wierszach mają `numberOfLines={2}`, a nie jeden wiersz z wielokropkiem,
etykiety przycisków się zawijają. Test: w emulatorze „Rozmiar czcionki: największy” albo zrzut web
z `page.addStyleTag('html{font-size:200%}')`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/motyw-i-tokeny.md`
