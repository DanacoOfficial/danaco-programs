---
skill: danaco-zasoby
danaco-id: danaco-id-0100
program: danaco-zasoby
plik: references/ocena-biblioteki-npm.md
temat: "Ocena biblioteki npm z półki serwera: licencja, peerDependencies, ciężar, typy, spójność; instalacja bez sieci"
---

# Ocena biblioteki npm z półki serwera

## Kiedy czytać ten plik

Czytaj go, gdy `danaco-zasoby szukaj ... --rodzaj biblioteka` zwróciło kilku kandydatów i trzeba wybrać
jednego, gdy instalacja zgłasza ostrzeżenie o peerDependencies, albo gdy trzeba zainstalować bibliotekę z
półki bez dostępu do sieci. Ocena szablonów i zasobów multimedialnych jest w
`references/szablony-i-multimedia.md`, a polecenie i jego opcje w `SKILL.md`.

## Pięć pytań przed wyborem

Przeciętny wybór to „pierwsze trafienie z licencją MIT”. Dobry wybór sprawdza pięć rzeczy.

### 1. Licencja

MIT, ISC, Apache i BSD nie mają warunków utrudniających użycie komercyjne. Na półce jest 47 pakietów spoza
licencji permisywnych. Ich listę wypisuje polecenie:

```bash
jq '.licencje_spoza_permisywnych' /danaco-nexus/danaco-programs/zasoby/web-biblioteki/manifest.json
```

Przykłady: `@gsap/react` (licencja standardowa GSAP) i `react-apexcharts` (własna licencja ApexCharts, płatna
dla firm z przychodem od 2 mln USD rocznie, według pliku LICENSE). GPL i AGPL nie nadają się do zamkniętego
produktu klienta. MPL i LGPL są dopuszczalne, ale zmiany w samej bibliotece trzeba udostępnić.

### 2. Zgodność wersji (peerDependencies)

Półka ma React 19.3.0. Pakiet, który deklaruje starszy zakres, instaluje się bez błędu, a tylko z jednym
łatwym do przeoczenia wierszem. Przykład: `@tremor/react` 3.18.7 deklaruje `react@^18.0.0`, a `pnpm add` obok
React 19 kończy się sukcesem i ostrzeżeniem `[WARN] Issues with peer dependencies found. Run "pnpm peers
check"`. Błędy ujawnią się dopiero w działaniu. Tymczasem `recharts` 3.10.1 obsługuje React 16 do 19.

### 3. Ciężar i zależności wciągane za sobą

`@mui/x-charts` wymaga `@mui/material`, `@mui/system`, `@emotion/react` i `@emotion/styled`, więc ma sens
tylko w projekcie opartym na MUI. W projekcie na Tailwind i shadcn wybierz `recharts`, na którym stoją
wykresy shadcn.

### 4. Typy TypeScript i ESM

Brak typów oznacza `any` w całym kodzie użycia. Brak ESM oznacza gorsze usuwanie nieużywanego kodu w Vite.

### 5. Spójność z resztą projektu

Jedna biblioteka na zadanie. Dwie biblioteki wykresów albo dwa systemy komponentów w jednym projekcie to dług
techniczny. Zanim dodasz nową, sprawdź `package.json` projektu.

## Karta pakietu

Skrypt `scripts/ocen-pakiet.sh` wypisuje kartę pakietu z manifestu półki: wersję, licencję, informację o ESM,
liczbę zależności, peerDependencies, obecność typów i rozmiar katalogu. Przykład wyniku dla `react:recharts`:

```
== react:recharts
wersja:     3.10.1
licencja:   MIT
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
3. Odrzuć: peer niezgodny z wersją frameworka, licencję spoza permisywnych bez zgody klienta, pakiet ciągnący
   drugi system komponentów.
4. Z pozostałych wybierz ten, który ma typy i najmniej zależności.
5. Zapisz w notatce projektu, dlaczego wybrano tę bibliotekę.

## Instalacja z półki do własnego projektu

Instalacja korzysta z magazynu pnpm, więc nie wymaga sieci:

```bash
mkdir -p "$PROJEKT" && cd "$PROJEKT" && pnpm init
V=$(jq -r '.pozycje[]|select(.id=="react:recharts").wersja' /danaco-nexus/danaco-programs/zasoby/web-biblioteki/manifest.json)
pnpm add "recharts@$V" react@19.3.0 react-dom@19.3.0 --prefer-offline
```

Pomiar z 02.10.2026: 0,47 s i 51 MB w `node_modules` (twarde dowiązania do magazynu
`/danaco-nexus/danaco-programs/zasoby/pnpm/store/v11`). Zasady:

1. Podawaj wersje z manifestu. Bez wersji pnpm pyta rejestr o `latest`.
2. Używaj `--prefer-offline`. Opcja `--offline` kończy się błędem `Failed to resolve ... in package mirror`,
   bo w pamięci podręcznej brakuje metadanych, nawet z dokładną wersją.
3. Nigdy nie instaluj ani nie edytuj w `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/<projekt>`. Pliki są twardymi
   dowiązaniami do wspólnego magazynu, więc zmiana trafiłaby do każdego projektu.
4. Instrukcja półki: `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/README.md`.

## Kontrola po instalacji

- `pnpm peers check` bez problemów.
- `pnpm ls --depth 0` pokazuje jedną bibliotekę na zadanie.
- Licencje zależności zapisane w pliku licencji projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-zasoby` · danaco-id-0100 · plik `references/ocena-biblioteki-npm.md`
