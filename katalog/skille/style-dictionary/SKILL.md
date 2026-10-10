---
name: style-dictionary
description: "Buduje tokeny projektowe zapisane raz w JSON (format DTCG z $value i $type albo klasyczny value) naraz na wiele platform (Style Dictionary 5.5.5): zmienne CSS z odwołaniami var(), SCSS, moduł JS/ES6, zasoby Androida, obiekt Jetpack Compose, klasy Swift i Objective-C; motywy jasny i ciemny z warstwy semantycznej. Używaj zawsze, gdy kolory, odstępy i kroje marki mają trafić jednocześnie na stronę i do aplikacji mobilnej, gdy trzeba wygenerować zmienne CSS motywów z pliku tokenów, utrwalić paletę z identyfikacji w kodzie albo zsynchronizować tokeny po zmianie koloru marki, także gdy użytkownik mówi tylko „design tokens” czy „zmienne CSS z palety”. Walidacja i lint tokens.json: terrazzo; opis marki w jednym pliku: python-brand-yml."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/style-dictionary, pakiet npm w /danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/style-dictionary); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0610
  program: style-dictionary
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "5.5.5"
---

# style-dictionary — tokeny projektowe na wiele platform

Tokeny (nazwane wartości: kolor, odstęp, krój, promień) zapisujesz raz w plikach JSON,
a `style-dictionary build` zamienia je na pliki każdej platformy według `config.json`.
Zmiana koloru marki w źródle przechodzi po przebudowie do CSS, Androida i iOS bez ręcznego
przepisywania.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| zmienne CSS, SCSS, JS i zasoby mobilne z jednego źródła | **style-dictionary** |
| motywy jasny/ciemny jako zmienne CSS z łańcuchem `var()` | **style-dictionary** + `scripts/motywy-css.sh` |
| lint tokenów DTCG (aliasy, typy, kontrast), formatowanie pliku | `terrazzo` |
| identyfikacja marki w jednym pliku (`_brand.yml`: paleta, kroje, logo) | `python-brand-yml` |
| dobór palety, skale jasności, kontrast | `pastel`, `python-kolor`, `apca-kontrast` |
| paleta z wariantu logo lub zdjęcia | `okolors` |

Przy kilku zmiennych CSS i jednej platformie wystarczy ręczny blok `:root` — narzut budowy
opłaca się przy wielu platformach, motywach albo dużej liczbie tokenów.

## Miejsce w ścieżce logo

Krok utrwalenia wyniku identyfikacji (po kroku 6, paleta i kontrast): paleta, kroje i odstępy
z zatwierdzonego logo trafiają do `tokens/*.json` (ręcznie albo konwersją `_brand.yml` do DTCG
w paczce `python-brand-yml`), a `style-dictionary` oddaje je jako zmienne CSS i zasoby aplikacji.
Kolory wpisane na sztywno w kodzie stron zamiast tokenów rozjeżdżają się z księgą znaku przy
pierwszej zmianie; ręcznie rysowany SVG w kodzie nie zastępuje ścieżki logo.

## Składnia

```
style-dictionary build [-c config.json|config.mjs] [-p platforma ...] [-v] [-s] [-n]
style-dictionary clean [-c ...] [-p ...]
style-dictionary init basic|complete
```

Bez `-c` szuka `./config.json`, potem `./config.js`; brak obu: `Build failed; unable to find
config file.` (kod 1). `-v` pokazuje szczegóły błędów referencji, `-s` wycisza wszystko poza
błędami, `-p` buduje tylko wskazaną platformę.

Pola `config.json`: `source` (wzorce plików tokenów), `platforms.<nazwa>.transformGroup`
(`css`, `scss`, `js`, `android`, `compose`, `ios-swift`, `ios`), `buildPath` (z ukośnikiem na
końcu), `files[]` z `destination`, `format` i `options` (`outputReferences`, `selector`,
`className`, `packageName`).

Formaty sprawdzone na serwerze: `css/variables`, `scss/variables`, `javascript/es6`, `json`,
`android/colors`, `android/resources`, `compose/object`, `ios-swift/class.swift`.

## Przepisy

### 1. Tokeny DTCG marki do CSS, Androida i Compose

```bash przepis
mkdir -p tokens
echo '{ "kolor": { "marka": { "$type": "color", "podstawowy": { "$value": "#1A2B6D" }, "akcent": { "$value": "#E0662A" } }, "tekst": { "$type": "color", "$value": "{kolor.marka.podstawowy}" } }, "odstep": { "$type": "dimension", "m": { "$value": "1rem" } } }' > tokens/marka.json
cat > config.json <<'KONIEC'
{ "source": ["tokens/**/*.json"], "platforms": {
  "css": { "transformGroup": "css", "buildPath": "build/", "files": [{ "destination": "zmienne.css", "format": "css/variables", "options": { "outputReferences": true } }] },
  "android": { "transformGroup": "android", "buildPath": "build/", "files": [{ "destination": "kolory.xml", "format": "android/colors" }] },
  "compose": { "transformGroup": "compose", "buildPath": "build/", "files": [{ "destination": "Tokeny.kt", "format": "compose/object", "options": { "className": "Tokeny", "packageName": "pl.firma.marka" } }] } } }
KONIEC
style-dictionary build -s
grep -h -e '--kolor-tekst' -e 'kolor_marka_podstawowy' -e 'odstepM' build/*
# oczekiwane: --kolor-tekst: var(--kolor-marka-podstawowy);
# oczekiwane: <color name="kolor_marka_podstawowy">#ff1a2b6d</color>
# oczekiwane: val odstepM = 16.00.dp
```

`$type` ustawiony na grupie dziedziczą wszystkie tokeny w niej. Nazwy zmieniają zapis zależnie od
platformy (kebab-case w CSS, PascalCase w `javascript/es6`, snake_case w Androidzie), a HEX trafia
małymi literami. Platformy SCSS (`scss/variables`), JS (`javascript/es6`) i Swift
(`ios-swift/class.swift` z `className`) dopisujesz tak samo.

### 2. Motyw jasny i ciemny z trzech warstw tokenów

Warstwa bazowa (paleta, skale) — nazwa opisuje wartość; warstwa semantyczna (`tlo.strona`,
`tekst.glowny`, `akcent`) — wartość jest odwołaniem do bazy; motyw to inny zestaw samej semantyki.
Skrypt buduje `:root` z bazy i semantyki jasnej oraz `[data-theme="ciemny"]` z samej semantyki.

```bash przepis
"$SKILL_DIR/scripts/motywy-css.sh" . --przyklad
grep -h -e '--akcent' dist/jasny.css dist/ciemny.css
# oczekiwane: dist/jasny.css: 10 zmiennych
# oczekiwane: --akcent: var(--kolor-iris-700);
# oczekiwane: --akcent: var(--kolor-iris-500);
```

Komponent używa tylko `var(--akcent)`; przełączenie atrybutu `data-theme` zmienia warstwę
semantyczną, a komponenty dziedziczą zmianę. Kontrast każdej pary tekst/tło sprawdź w obu motywach
(`apca-kontrast`).

### 3. Filtr jako funkcja w konfiguracji .mjs zamiast nazwy z poradnika

Nazwy wbudowanych filtrów z wersji 3 (`isColor`) nie istnieją w 5.5.5 i kończą się wyjątkiem
`Can't find filter`. Konfiguracja `.mjs` przekazana przez `-c` może mieć filtr jako funkcję —
bez importu pakietu, więc działa z każdego katalogu.

```bash przepis
mkdir -p tokens
echo '{ "kolor": { "$type": "color", "a": { "$value": "#112233" } }, "odstep": { "$type": "dimension", "m": { "$value": "1rem" } } }' > tokens/t.json
cat > kolory.mjs <<'KONIEC'
export default { source: ['tokens/**/*.json'], platforms: { android: { transformGroup: 'android', buildPath: 'build/',
  files: [{ destination: 'kolory.xml', format: 'android/resources', filter: (token) => token.$type === 'color' }] } } };
KONIEC
style-dictionary build -c kolory.mjs -s
echo "kolory: $(grep -c '<color' build/kolory.xml), wymiary: $(grep -c '<dimen' build/kolory.xml || true)"
# oczekiwane: kolory: 1, wymiary: 0
```

### 4. Mieszanie formatu DTCG i klasycznego gubi tokeny bez błędu

```bash przepis
mkdir -p tokens
echo '{ "kolor": { "sukces": { "$value": "#2ea043", "$type": "color" } } }' > tokens/dtcg.json
echo '{ "kolor": { "blad": { "value": "#da3633" } } }' > tokens/klasyczny.json
echo '{ "source": ["tokens/*.json"], "platforms": { "css": { "transformGroup": "css", "buildPath": "b/", "files": [{ "destination": "m.css", "format": "css/variables" }] } } }' > config.json
style-dictionary build -s
echo "zmiennych: $(grep -c -- '--kolor' b/m.css)"
# oczekiwane: zmiennych: 1
```

Gdy w źródłach jest choć jeden token `$value`, program przechodzi w tryb DTCG i pomija tokeny
`value` bez ostrzeżenia. Trzymaj jeden format (DTCG) i po dodaniu plików licz tokeny wyjściowe —
platforma z formatem `json` pokazuje każdy rozwiązany token z polem `filePath`.

## Pułapki

- Wymiary w `px` w Compose i iOS są mnożone przez 16 (`8px` → `128.00.dp`), bo transformacje
  mobilne traktują liczbę jak `rem`. Zapisuj wymiary w `rem` (`0.5rem` → `8.00.dp`, w CSS zostaje
  `0.5rem`) albo zbuduj platformy mobilne z osobnych tokenów.
- Jedna błędna referencja albo nieznany filtr przerywa cały build — nie powstaje plik żadnej
  platformy, także poprawnych. Szukaj winnego z `-v` i budując platformy po kolei (`-p`).
- Odwołanie do nieistniejącego tokenu (`{kolor.brak}`) kończy build błędem referencji.
- Własny skrypt `.mjs` z `import StyleDictionary from 'style-dictionary'` uruchomiony samym
  `node` kończy się `ERR_MODULE_NOT_FOUND` (`NODE_PATH` nie działa dla `import`). Używaj CLI
  z konfiguracją `.mjs` (przepis 3); API jest potrzebne tylko do rejestracji własnych formatów —
  wtedy importuj ścieżką `/danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/style-dictionary/lib/StyleDictionary.js`.
- `style-dictionary` nie tworzy bloków `@media (prefers-color-scheme: dark)`; motyw ciemny to osobny
  selektor (przepis 2), a regułę dla preferencji systemu dopisz w CSS strony.
- `init complete` kopiuje kilka MB przykładów (projekty Xcode i Gradle) — do strony WWW zacznij
  od własnego `config.json`.
- Wynik budowy zaczyna się komentarzem „Do not edit directly” — poprawki rób w tokenach, nie
  w wygenerowanych plikach.

## Pliki paczki

- `scripts/motywy-css.sh` — zmienne CSS motywów z warstw `tokens/baza` i `tokens/<motyw>`
  (przepis 2); użyj przy każdym projekcie z motywem ciemnym albo kilkoma markami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `style-dictionary` · danaco-id-0610 · plik `SKILL.md`
