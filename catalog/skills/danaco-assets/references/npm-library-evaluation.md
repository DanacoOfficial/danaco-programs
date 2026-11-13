---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/npm-library-evaluation.md
temat: "Ocena biblioteki npm z półki serwera: peerDependencies, ciężar, typy, spójność; instalacja bez sieci"
---

# Ocena biblioteki npm z półki serwera

## Kiedy czytać ten plik

Czytaj go, gdy `danaco-assets szukaj ... --rodzaj biblioteka` zwróciło kilku kandydatów i trzeba wybrać
jednego, gdy instalacja zgłasza ostrzeżenie o peerDependencies, albo gdy trzeba zainstalować bibliotekę z
półki bez dostępu do sieci. Ocena szablonów i zasobów multimedialnych jest w
`references/templates-and-multimedia.md`, a polecenie i jego opcje w `SKILL.md`.

## Cztery pytania przed wyborem

Przeciętny wybór to „pierwsze trafienie”. Dobry wybór sprawdza cztery rzeczy.

### 1. Zgodność wersji (peerDependencies)

Półka ma React 19.3.0. Pakiet, który deklaruje starszy zakres, instaluje się bez błędu, a tylko z jednym
łatwym do przeoczenia wierszem. Przykład: `@tremor/react` 3.18.7 deklaruje `react@^18.0.0`, a `pnpm add` obok
React 19 kończy się sukcesem i ostrzeżeniem `[WARN] Issues with peer dependencies found. Run "pnpm peers
check"`. Błędy ujawnią się dopiero w działaniu. Tymczasem `recharts` 3.10.1 obsługuje React 16 do 19.

### 2. Ciężar i zależności wciągane za sobą

`@mui/x-charts` wymaga `@mui/material`, `@mui/system`, `@emotion/react` i `@emotion/styled`, więc ma sens
tylko w projekcie opartym na MUI. W projekcie na Tailwind i shadcn wybierz `recharts`, na którym stoją
wykresy shadcn.

### 3. Typy TypeScript i ESM

Brak typów oznacza `any` w całym kodzie użycia. Brak ESM oznacza gorsze usuwanie nieużywanego kodu w Vite.

### 4. Spójność z resztą projektu

Jedna biblioteka na zadanie. Dwie biblioteki wykresów albo dwa systemy komponentów w jednym projekcie to dług
techniczny. Zanim dodasz nową, sprawdź `package.json` projektu.

## Karta pakietu

Skrypt `scripts/ocen-pakiet.sh` wypisuje kartę pakietu z manifestu półki: wersję, informację o ESM,
liczbę zależności, peerDependencies, obecność typów i rozmiar katalogu. Przykład wyniku dla `react:recharts`:

```
== react:recharts
wersja:     3.10.1
esm:        tak
zaleznosci: 11
typy TS:    tak
rozmiar:    9,5M (sam pakiet, bez zaleznosci)
```

Rozmiar katalogu to nie rozmiar w bundlu, bo katalog zawiera źródła, mapy oraz warianty CJS i ESM. Służy tylko
do porównań typu „ten pakiet jest kilka razy cięższy od tamtego”.

## Porównanie kandydatów

1. Zbierz 2 do 3 kandydatów zgodnych ze stosem projektu.
2. Przepuść ich przez `scripts/ocen-pakiet.sh`.
3. Odrzuć: peer niezgodny z wersją frameworka, pakiet ciągnący
   drugi system komponentów.
4. Z pozostałych wybierz ten, który ma typy i najmniej zależności.
5. Zapisz w notatce projektu, dlaczego wybrano tę bibliotekę.

## Instalacja z półki do własnego projektu

Instalacja korzysta z magazynu pnpm, więc nie wymaga sieci:

```bash
mkdir -p "$PROJEKT" && cd "$PROJEKT" && pnpm init
V=$(jq -r '.pozycje[]|select(.id=="react:recharts").wersja' /danaco-nexus/danaco-programs/assets/web-biblioteki/manifest.json)
pnpm add "recharts@$V" react@19.3.0 react-dom@19.3.0 --prefer-offline
```

Pomiar z 02.10.2026: 0,47 s i 51 MB w `node_modules` (twarde dowiązania do magazynu
`/danaco-nexus/danaco-cache/accounts/<konto>/pnpm/store/v11`). Zasady:

1. Podawaj wersje z manifestu. Bez wersji pnpm pyta rejestr o `latest`.
2. Używaj `--prefer-offline`. Opcja `--offline` kończy się błędem `Failed to resolve ... in package mirror`,
   bo w pamięci podręcznej brakuje metadanych, nawet z dokładną wersją.
3. Nigdy nie instaluj ani nie edytuj w `/danaco-nexus/danaco-programs/assets/web-biblioteki/<projekt>`. Pliki są twardymi
   dowiązaniami do wspólnego magazynu, więc zmiana trafiłaby do każdego projektu.
4. Instrukcja półki: `/danaco-nexus/danaco-programs/assets/web-biblioteki/README.md`.

## Kontrola po instalacji

- `pnpm peers check` bez problemów.
- `pnpm ls --depth 0` pokazuje jedną bibliotekę na zadanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/npm-library-evaluation.md`
