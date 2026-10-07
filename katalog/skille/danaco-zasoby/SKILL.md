---
name: danaco-zasoby
description: "Jedno wyszukiwanie po wszystkich gotowych zasobach serwera naraz — bibliotekach npm (React/Vue/Astro…), szablonach stron, blokach, ikonach, krojach, ilustracjach/grafice, modelach 3D, animacjach ruchu i dźwiękach — zamiast pobierać coś z internetu albo budować od zera. Sięgaj po ten skill zawsze, gdy przy budowie strony/aplikacji trzeba sprawdzić, czy potrzebny gotowiec (biblioteka wykresów, szablon portfolio, model 3D, animacja Lottie, dźwięk UI) już jest na serwerze, oraz na początku większego zadania jako szybkie „statystyki” dostępnych zasobów."
---

# danaco-zasoby — znaleźć gotowiec i ocenić, czy nadaje się do projektu

`danaco-zasoby` przeszukuje jednym poleceniem manifesty wszystkich zasobów serwera i zwraca nazwę,
opis, licencję i ścieżkę na dysku. Znalezienie kandydata to połowa pracy — druga połowa to
**ocena**: licencja, zgodność wersji z resztą projektu, ciężar zależności, stan utrzymania. Ten skill
prowadzi przez obie.

Sprawdzone 02.10.2026 na danaco-nexus: `statystyki` → razem 3362 (biblioteka 1053, szablon 1029,
animacja 459, ikony 265, 3d 208, kroj 190, bloki 54, ruch 43, grafika 41, dzwiek 20); wywołanie
< 40 ms; instalacja z półki do nowego projektu (przepis 3) 0,47 s bez sieci.

## 1. Polecenie

```
danaco-zasoby szukaj FRAZA... [--rodzaj R] [--limit N] [--wszystkie] [--json]
danaco-zasoby statystyki [--json]
```

- `--rodzaj`: `biblioteka | szablon | bloki | ikony | kroj | grafika | 3d | animacja | ruch | dzwiek`.
  **Nie jest walidowany** — `--rodzaj ikona` albo literówka daje „Brak wynikow.” z kodem 0.
- Słowa frazy łączy AND (każde musi trafić w nazwę, id, kategorię albo opis). Ranking: nazwa 3,
  id/kategoria 2, opis 1.
- `--limit 0` — wszystko; domyślnie ostatni wiersz `… i N wiecej`.
- `--wszystkie` — także szablony oznaczone jako archiwalne.
- `--json` — `{"liczba", "wyniki": [{rodzaj, id, nazwa, kategoria, opis, licencja, sciezka, zrodlo, …}]}`;
  szablony mają też pole `tier`.
- Brak wyników i błędny rodzaj dają ten sam wynik (kod 0) — przy zerze zawsze sprawdź pisownię
  rodzaju i spróbuj frazy w drugim języku.

**Język opisów jest mieszany.** Sprawdzone: `szukaj postac --rodzaj 3d` → 0, `character` → modele
Kenney; `szukaj klik --rodzaj dzwiek` → 2 trafienia, `click` → 0. Zasada: przy zerze powtórz po
angielsku lub po polsku, potem pojedynczym słowem zamiast frazy.

## 2. Gdzie szukać czego (i kiedy innym narzędziem)

| Potrzeba | Polecenie |
|---|---|
| Czy jest biblioteka do X (wykresy, tabele, edytor, mapy) | `danaco-zasoby szukaj X --rodzaj biblioteka` + ocena (przepis 2) |
| Szablon całej strony | `--rodzaj szablon`, potem skill `danaco-web-katalog` (rozstrzygnięcie Kit vs kolekcja) |
| Pojedyncze sekcje/bloki z biblioteki bloków | `--rodzaj bloki` wskazuje bibliotekę; bloki pojedynczo — `danaco-web-katalog` |
| Konkretna ikona jako SVG | `danaco-ikona` (render, kolor, rozmiar); `danaco-zasoby` wskaże tylko zestaw |
| Kroje Google Fonts | `danaco-kroj`; tu tylko kroje spoza Google Fonts (z informacją o polskich znakach w opisie) |
| Model 3D, Lottie, dźwięk UI, ilustracja | `--rodzaj 3d/animacja/dzwiek/grafika`; konwersja — `gltf-transform`, `f3d`, `ffmpeg` |

## 3. Ocena biblioteki npm — co odróżnia dobry wybór od przeciętnego

Przeciętny wybór: „pierwsze trafienie z MIT”. Dobry wybór sprawdza pięć rzeczy:

1. **Licencja.** MIT/ISC/Apache/BSD — bez warunków. Na półce jest 47 pakietów spoza licencji
   permisywnych (lista: `jq '.licencje_spoza_permisywnych' /danaco/programy/zasoby/web-biblioteki/manifest.json`),
   m.in. `@gsap/react` (licencja standardowa GSAP), `react-apexcharts` (własna licencja ApexCharts —
   płatna dla firm z przychodem od 2 mln USD rocznie, sprawdzone w pliku LICENSE). GPL/AGPL w zamkniętym produkcie klienta — nie; MPL/LGPL — można,
   ale zmiany w samej bibliotece trzeba udostępnić.
2. **Zgodność wersji (peerDependencies).** Półka ma React 19.3.0. Sprawdzone 02.10.2026:
   `@tremor/react` 3.18.7 deklaruje `react@^18.0.0` — `pnpm add` obok React 19 kończy się sukcesem z jednym wierszem
   `[WARN] Issues with peer dependencies found. Run "pnpm peers check"`, łatwym do przeoczenia;
   błędy ujawnią się dopiero w działaniu. `recharts` 3.10.1 obsługuje 16–19.
3. **Ciężar i zależności wciągane za sobą.** `@mui/x-charts` wymaga `@mui/material`, `@mui/system`,
   `@emotion/react`, `@emotion/styled` — sens tylko w projekcie już opartym na MUI. W projekcie na
   Tailwind/shadcn wybierz `recharts` (na nim stoją wykresy shadcn).
4. **Typy TypeScript i ESM.** Brak typów = `any` w całym kodzie użycia; brak ESM = gorszy
   tree-shaking w Vite.
5. **Spójność z resztą projektu.** Jedna biblioteka na zadanie: dwie biblioteki wykresów albo dwa
   systemy komponentów w jednym projekcie to dług. Zanim dodasz nową, sprawdź `package.json` projektu.

Karta pakietu jednym poleceniem (`references/ocen_pakiet.sh`, sprawdzone 02.10.2026):
```
$ /danaco/programy/katalog/skille/danaco-zasoby/references/ocen_pakiet.sh react:recharts react:@tremor/react
== react:recharts
wersja:     3.10.1
licencja:   MIT
esm:        tak
zaleznosci: 11
peer:       react@^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0, react-dom@…, react-is@…
typy TS:    tak
rozmiar:    9,5M (sam pakiet, bez zaleznosci)
== react:@tremor/react
wersja:     3.18.7
licencja:   Apache 2.0
peer:       react@^18.0.0, react-dom@>=16.6.0
…
```
Rozmiar katalogu pakietu to nie rozmiar w bundlu (zawiera źródła, mapy, CJS i ESM) — służy tylko
do porównań „ten pakiet jest kilka razy cięższy od tamtego”.

## 4. Ocena szablonu strony

Sprawdzone 02.10.2026 dla `szukaj portfolio --rodzaj szablon --limit 0` (69 szablonów): 49 × MIT,
5 × Apache, **12 bez licencji**, 2 × GPL-3.0, 1 × CC-BY-NC-4.0. Wnioski:
- **„brak licencji (brak pliku LICENSE)” znaczy: wszystkie prawa zastrzeżone.** Takiego szablonu
  nie wolno użyć w produkcie klienta; można się na nim wzorować (układ, pomysł), nie kopiować kodu.
- GPL w szablonie strony obejmuje kod szablonu; dla strony klienta niepraktyczne. NC — nigdy
  komercyjnie.
- Kategoria (`next, react, tailwind, shadcn | portfolio`) mówi o stosie — wybieraj szablon w
  stosie projektu, nie przepisuj szablonu Astro na Next.
- Szablon ze zdjęciami i tekstami demo: przed oddaniem usuń wszystkie treści demonstracyjne
  (`/usr/bin/grep -rniE 'lorem|john doe|example\.com' src/`).
- Pole `tier` i rozstrzygnięcie, czy brać szablon z kolekcji, czy budować z Kit — skill
  `danaco-web-katalog`.

## 5. Przepisy

### Przepis 1 — „czy to już mamy” przed dodaniem zależności

```bash
danaco-zasoby szukaj wykres --rodzaj biblioteka --limit 0 | /usr/bin/grep -E '^biblioteka +react:'
```
Sprawdzone: 39 bibliotek wykresów, z tego 18 dla React (m.in. `@mantine/charts`, `@mui/x-charts`, `recharts`,
`@visx/visx`). Wybierz 2–3 kandydatów zgodnych ze stosem projektu, przepuść przez
`ocen_pakiet.sh`, zdecyduj według sekcji 3 i zapisz w notatce projektu, dlaczego.

### Przepis 2 — porównanie kandydatów

```bash
/danaco/programy/katalog/skille/danaco-zasoby/references/ocen_pakiet.sh \
  react:recharts react:@mui/x-charts react:@tremor/react inne:chart.js
```
Odrzuć: peer niezgodny z wersją frameworka projektu, licencję spoza permisywnych bez zgody klienta,
pakiet ciągnący drugi system komponentów. Z pozostałych — ten, który ma typy i najmniej zależności.

### Przepis 3 — instalacja z półki do własnego projektu (bez sieci)

```bash
mkdir -p "$PROJEKT" && cd "$PROJEKT" && pnpm init
V=$(jq -r '.pozycje[]|select(.id=="react:recharts").wersja' /danaco/programy/zasoby/web-biblioteki/manifest.json)
pnpm add "recharts@$V" react@19.3.0 react-dom@19.3.0 --prefer-offline
```
Sprawdzone 02.10.2026: 0,47 s, 51 MB `node_modules` (twarde dowiązania do magazynu
`/danaco/programy/zasoby/pnpm/store/v11`). **Podawaj wersje z manifestu**: bez wersji pnpm pyta
rejestr o `latest`. `--offline` kończy się błędem `Failed to resolve … in package mirror` (brak
metadanych w pamięci podręcznej) także z dokładną wersją — używaj `--prefer-offline`.
Nigdy nie instaluj ani nie edytuj w `/danaco/programy/zasoby/web-biblioteki/<projekt>` — pliki są
twardymi dowiązaniami do wspólnego magazynu, zmiana trafiłaby do każdego projektu.

### Przepis 4 — zasoby multimedialne do projektu

```bash
danaco-zasoby szukaj character --rodzaj 3d --json | jq -r '.wyniki[] | "\(.id)\t\(.licencja)\t\(.sciezka)"'
cp -r /danaco/programy/zasoby/3d/<…>/plik.glb "$PROJEKT/public/modele/"
```
Zasoby w `/danaco/programy/zasoby` są tylko do odczytu — **kopiuj** do projektu, potem przetwarzaj
kopię (`gltf-transform optimize` dla 3D, `ffmpeg` dla dźwięku). Licencję CC-BY zapisz w pliku
podziękowań projektu (autor, tytuł, licencja, źródło z pola `zrodlo`).

### Przepis 5 — zestawienie licencji użytych zasobów

```bash
for id in react:recharts react:@tanstack/react-table; do
  danaco-zasoby szukaj "${id#*:}" --rodzaj biblioteka --json |
    jq -r --arg i "$id" '.wyniki[] | select(.id==$i) | "\(.id)\t\(.licencja)\t\(.zrodlo // "")"'
done > "$PROJEKT/LICENCJE-ZASOBOW.tsv"
```
Plik oddaj razem z projektem — klient dostaje jasną listę, czego użyto i na jakich warunkach.

## 6. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Brak wynikow.” | rodzaj w złej formie (`ikona`, `kroje`), język frazy, fraza zbyt długa (AND) | rodzaj z sekcji 1; drugi język; jedno słowo |
| `[WARN] Issues with peer dependencies found` przy instalacji | biblioteka nie wspiera React 19 | inny kandydat (przepis 2) albo świadoma decyzja z testem |
| `Failed to resolve … package mirror` | `--offline` albo brak wersji | `pnpm add pakiet@WERSJA --prefer-offline` |
| projekt ma dwa systemy UI (MUI + shadcn) | biblioteka ciągnie własny ekosystem | sprawdzaj `peer` przed dodaniem |
| szablon bez licencji w produkcie klienta | nie przeczytano pola licencji | zastąp szablonem MIT; z bezlicencyjnego tylko inspiracja |
| `statystyki` → `razem 0` | rozjazd ścieżek manifestów (było przed 28.09.2026) | `ls /danaco/programy/zasoby/`; awaryjnie `scripts/zasoby_szukaj.sh FRAZA` (jq po manifestach) |
| zmieniony plik w półce | edycja zasobu na miejscu | kopia do projektu; zgłoś koordynatorowi |

## 7. Kontrola jakości wyboru

Przed oddaniem projektu, w którym użyto gotowców:
1. Każda zależność ma licencję permisywną albo zapisaną zgodę (przepis 5 → plik licencji).
2. `pnpm peers check` bez problemów; `pnpm ls --depth 0` pokazuje jedną bibliotekę na zadanie.
3. Zasoby CC-BY mają przypisanie autora w projekcie.
4. Z szablonu usunięte treści demo (przepis z sekcji 4).
5. Nic nie zostało zmienione w `/danaco/programy/zasoby` (`git status` projektu pokazuje kopie).

## 8. Łączenie z innymi programami

`danaco-ikona` (ikony), `danaco-kroj` (Google Fonts), `danaco-web-katalog` (bloki i szablony z
oceną), `pnpm` (instalacja z magazynu), `jq` (manifesty: `/danaco/programy/zasoby/*/manifest.json`,
README z instrukcją półki: `/danaco/programy/zasoby/web-biblioteki/README.md`), `gltf-transform`/`f3d`
(3D), `lottie` — przez skill animacji.

Licencja: skrypt wewnętrzny Danaco; licencje zawartości — pole `licencja` każdej pozycji.
