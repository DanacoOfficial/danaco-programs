---
name: zgodnosc-licencyjna-kodu
description: "Zgodność licencyjna kodu przed oddaniem klientowi — reuse (dodaje i sprawdza nagłówki SPDX-FileCopyrightText/SPDX-License-Identifier wg specyfikacji REUSE, generuje raport SPDX) i scancode (wykrywa licencje, prawa autorskie i deklarowane zależności pakietów w istniejącym, nieoznakowanym kodzie — także cudzym). Sięgaj po ten skill przed wysyłką projektu do klienta lub publikacją repozytorium: żeby dodać brakujące nagłówki licencyjne, sprawdzić, czy w projekcie nie ma nieoznaczonego lub niekompatybilnego kodu obcego pochodzenia, albo wygenerować SBOM/SPDX do dokumentacji dostawy. Nie mylić z `gitleaks`/`trufflehog` (sekrety, nie licencje) ani z `syft`/`trivy` (podatności i SBOM zależności binarnych, nie licencje w kodzie źródłowym)."
---

# zgodnosc-licencyjna-kodu — reuse, scancode

## 1. Do czego to służy i kiedy sięgać

Dwa narzędzia patrzą na tę samą sprawę z przeciwnych stron:

- **`reuse`** (Free Software Foundation Europe) — narzędzie **normatywne**: pomaga **oznaczyć**
  własny kod zgodnie ze specyfikacją REUSE (jeden ustandaryzowany sposób zapisu, kto jest autorem i
  na jakiej licencji dany plik, czytelny zarówno dla człowieka, jak i dla narzędzi) i **sprawdza**,
  czy oznaczenie jest kompletne. Zakłada, że **Ty decydujesz** o licencji — reuse tylko pilnuje
  formy i kompletności (czy każdy plik ma nagłówek, czy tekst licencji faktycznie leży w
  `LICENSES/`).
- **`scancode`** (AboutCode/nexB) — narzędzie **odkrywcze**: skanuje **istniejący** kod (własny albo
  cudzy, oznaczony albo nie) i **wykrywa**, jaka licencja/copyright/zależność faktycznie jest w nim
  obecna — z dopasowaniem tekstowym do bazy tysięcy znanych licencji, nie tylko odczytem gotowego
  znacznika. To narzędzie do audytu: "co naprawdę jest w tym repozytorium, które ktoś inny napisał
  albo które rozrosło się przez lata bez dyscypliny".

**Mocne strony grupy**: użyte razem dają pełny cykl — `scancode` na starcie projektu/przed przejęciem
cudzego kodu mówi "co tu w ogóle jest" (audyt), `reuse annotate` porządkuje własny, nowo pisany kod
na bieżąco, `reuse lint` jako bramka w CI pilnuje, żeby porządek się nie rozjechał, `reuse spdx` albo
`scancode --json` dają gotowy, maszynowo czytelny dokument do dostawy klientowi lub do repozytorium
publicznego.

**Kolejność w praktyce**: dla projektu pisanego od zera kolejność to `reuse annotate` → `reuse lint` →
`reuse spdx`. Dla projektu przejętego/cudzego (freelancer, poprzedni wykonawca, audyt przed
przejęciem utrzymania) kolejność jest odwrócona: najpierw `scancode -lcp` na całości, żeby zobaczyć
rzeczywisty stan (jakie licencje już tam są, zadeklarowane czy nie), **dopiero potem** decyzja, czy i
jak `reuse annotate` porządkuje to na przyszłość — nigdy nie zakładaj z góry, że przejęty kod jest
"na pewno MIT, bo tak mówi README", dopóki `scancode` tego nie potwierdzi fragment po fragmencie.

## 2. Kiedy NIE używać i czym zastąpić

- **Szukasz sekretów/kluczy API w kodzie** (nie licencji) → `gitleaks`/`trufflehog` — zupełnie inny
  cel, mimo że oba też "skanują repozytorium".
- **Potrzebujesz SBOM-u zależności binarnych/systemowych** (nie licencji w kodzie źródłowym własnego
  projektu) → `syft` (buduje wykaz składników) — `scancode` umie też wykryć pakiety z plików manifestu
  (przepis 10), ale `syft` jest szybszy i szerszy dla samych zależności bez analizy tekstu licencji.
- **Szukasz znanych podatności (CVE) w zależnościach** → `osv-scanner`/`grype`/`trivy` — to
  bezpieczeństwo, nie zgodność licencyjna; projekt może być w 100% zgodny licencyjnie i pełen
  podatności, i odwrotnie.
- **Chcesz automatycznie ZMIENIĆ licencję projektu** — żadne z tych narzędzi tego nie robi i nie
  powinno: decyzja o licencji jest prawna/biznesowa, oba narzędzia tylko dokumentują i weryfikują to,
  co **Ty** zdecydujesz(-łeś).
- **Mała, jednorazowa strona/skrypt bez ambicji dystrybucji** → pełna specyfikacja REUSE bywa
  przesadą; wystarczy nagłówek `SPDX-License-Identifier` w jednym pliku głównym. Sięgaj po pełny
  `reuse lint` w CI dopiero dla projektów faktycznie dystrybuowanych/publikowanych.

## 2a. Wiedza dziedzinowa: kategorie licencji i obowiązki

Narzędzia wykrywają identyfikatory; decyzję podejmuje się według kategorii licencji i sposobu
dystrybucji. (To wiedza ogólna, nie porada prawna — sporne przypadki do prawnika klienta.)

| Kategoria | Przykłady (SPDX) | Główny obowiązek przy dystrybucji | Ryzyko w zamkniętym produkcie klienta |
|---|---|---|---|
| permisywne | `MIT`, `ISC`, `BSD-2-Clause`, `BSD-3-Clause`, `Zlib`, `Apache-2.0` | zachować informację o prawach i tekst licencji; Apache-2.0 także plik `NOTICE` i informacja o zmianach | niskie |
| słaby copyleft (plikowy) | `MPL-2.0`, `EPL-2.0` | zmienione **pliki** tej biblioteki udostępnić na tej samej licencji | niskie, jeśli biblioteki nie modyfikujesz |
| słaby copyleft (biblioteka) | `LGPL-2.1`, `LGPL-3.0` | możliwość podmiany biblioteki przez użytkownika (linkowanie dynamiczne), kod zmian biblioteki | średnie — uwaga na linkowanie statyczne i bundlowanie |
| silny copyleft | `GPL-2.0`, `GPL-3.0` | całe dzieło pochodne rozprowadzane na GPL ze źródłami | wysokie przy dystrybucji binarki/aplikacji |
| sieciowy copyleft | `AGPL-3.0` | jak GPL, także przy udostępnianiu jako usługa sieciowa | wysokie dla SaaS i stron WWW |
| „nie do końca wolne" | `JSON` („Good, not Evil"), `SSPL-1.0`, `BUSL-1.1`, `CC-BY-NC-*` | ograniczenia użycia | wymaga decyzji prawnej |
| brak licencji | `BRAK`/`NOASSERTION` | domyślnie **wszelkie prawa zastrzeżone** | nie używać bez zgody autora |

Kluczowe zasady czytania wyrażeń SPDX:
- `MIT OR GPL-3.0-or-later` — **wybór**: możesz skorzystać z MIT. Narzędzie i polityka „zakazane GPL"
  zgłoszą ten pakiet, ale to fałszywy alarm (przepis 16, jszip).
- `MIT AND Zlib` — **oba** obowiązki naraz (różne pliki w paczce na różnych licencjach).
- `GPL-2.0-only` vs `GPL-2.0-or-later` — ma znaczenie przy łączeniu z kodem `GPL-3.0`/`Apache-2.0`
  (Apache-2.0 jest zgodna z GPL-3.0, ale nie z GPL-2.0-only).
- Licencja **sposobu użycia**: zależność deweloperska (lint, test, build) nietrafiająca do produktu nie
  przenosi obowiązków na produkt; liczy się to, co jest dystrybuowane (bundle, binarka, obraz Dockera).

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `reuse` | `/danaco-nexus/danaco-programs/bin/reuse` | 6.2.0 (specyfikacja REUSE 3.3) |
| `scancode` | `/danaco-nexus/danaco-programs/bin/scancode` | ScanCode 32.5.0 (format wyjścia 4.1.0) |

Oba działają w pełni lokalnie na plikach, bez okna, na CPU. `reuse download` (przepis 5) potrzebuje
sieci — pobiera oficjalny tekst licencji z listy SPDX przez port 443 (przez pośrednika, jak każdy
inny ruch HTTPS w piaskownicy). `scancode` **nie** potrzebuje sieci — cała baza wzorców licencji jest
lokalna w instalacji.

**Wydajność `scancode`**: uruchamia domyślnie tyle procesów, ile rdzeni CPU widocznych na maszynie
(w testach: 31 — na współdzielonym serwerze rozważ `-n LICZBA` żeby nie zająć wszystkich rdzeni
naraz; `scancode --help` pokazuje `-n`/`--processes` w pełnej liście, pominięte tu dla zwięzłości).
Nawet dla pojedynczego małego pliku narzut startowy silnika (ładowanie bazy licencji) to ok. 1,3–1,4 s
— dla wielu osobnych, małych wywołań szybciej wypada jedno wywołanie na cały katalog (przepis 11)
niż osobne dla każdego pliku.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 reuse — podkomendy

`annotate PATH...` — dodaje nagłówek (`-c`/`--copyright`, `-l`/`--license` z identyfikatorem SPDX,
`-y`/`--year`, `-r`/`--recursive`, `--merge-copyrights` łączy identyczne poza rokiem wpisy zamiast
mnożyć linie, `-s`/`--style` wymusza konkretny styl komentarza zamiast zgadywania po rozszerzeniu,
`--single-line`/`--multi-line`, `--no-replace` dopisuje nowy nagłówek zamiast zastępować pierwszy).
`lint` — pełna kontrola zgodności całego drzewa projektu (kod wyjścia `0`/`1`, sekcja SUMMARY +
RECOMMENDATIONS w czytelnym tekście). `lint-file PATH...` — to samo dla pojedynczych plików, **ciche
przy sukcesie** (brak wyjścia = OK — sprawdzaj kod wyjścia, nie tekst). `download IDENTYFIKATOR` —
pobiera oficjalny tekst licencji SPDX do `LICENSES/` (`--all` pobiera wszystkie użyte w projekcie
naraz, wygodne po serii `annotate` różnymi licencjami). `spdx -o PLIK` — generuje pełny dokument SPDX
tag-value (`--creator-person`/`--creator-organization` podpisują dokument, `--add-license-concluded`
dodaje pole `LicenseConcluded` — reuse zastrzega, że nie gwarantuje jego poprawności, bo to pole
prawnej **konkluzji**, nie tylko odczytu deklaracji). `supported-licenses` — pełna lista
identyfikatorów SPDX rozpoznawanych przez tę wersję. `convert-dep5` — migracja starszego formatu
`.reuse/dep5` do nowszego `REUSE.toml`.

### 4.2 scancode — opcje skanowania

Skany podstawowe: `-l`/`--license`, `-c`/`--copyright`, `-p`/`--package` (manifesty: `package.json`,
`composer.json`, `pyproject.toml`, `Cargo.toml`...), `--system-package` (bazy pakietów systemowych
zainstalowanego obrazu), `--package-in-compiled` (metadane pakietów **wewnątrz** skompilowanych
binarek Go/Rust — unikatowa funkcja, przydatna przy audycie dostarczonego binarnego artefaktu bez
źródeł), `-i`/`--info` (rozmiar, sumy kontrolne), `-e`/`--email`, `-u`/`--url`. Można łączyć w jednym
wywołaniu (`-lcpi`, przepis 11). `--license-score N` (0–100) odcina dopasowania poniżej pewności —
przydatne do redukcji szumu na dużym, niejednorodnym repozytorium. `--license-text`/
`--license-text-diagnostics` pokazują dopasowany fragment tekstu (do ręcznej weryfikacji trudnych
przypadków). Formaty wyjścia: `--json`/`--json-pp` (czytelny dla człowieka, z wcięciami)/
`--json-lines`/`--yaml`; `--csv` oznaczone jako przestarzałe przez sam projekt.

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Fixtura w `~/tmp/skille-proby/zgodnosc-licencyjna-kodu/projekt/`: `src/hello.py` (bez nagłówka),
`package.json` (`"license": "MIT"`, zależność `left-pad`), `README.md` (wzmianka o MIT zwykłym
tekstem). Pełny log w `proby/log-przebieg.txt`.

### reuse (8 przepisów)

**1. Stan wyjściowy — projekt niezgodny**
```bash
reuse lint
```
Wynik: `Files with license information: 0 / 3`, `your project is not compliant`, kod wyjścia `1`.
Punkt odniesienia przed jakimkolwiek oznaczeniem.

**2. Nagłówek w pliku z komentarzami (`#`)**
```bash
reuse annotate -c "Danaco sp. z o.o." -l MIT -y 2026 --style python src/hello.py
```
Wynik: `Successfully changed header of src/hello.py`, plik dostaje na górze
`# SPDX-FileCopyrightText: 2026 Danaco sp. z o.o.` i `# SPDX-License-Identifier: MIT` (pełna treść w
`proby/hello-po-annotate.py`).

**3. Nagłówek w formacie bez komentarzy (JSON) — plik-siostra `.license`**
```bash
reuse annotate -r -c "Danaco sp. z o.o." -l MIT -y 2026 --merge-copyrights README.md package.json
```
Wynik: `Successfully changed header of README.md` (Markdown, komentarz HTML `<!-- -->` wstawiony
automatycznie), ale dla `package.json`: **`Successfully changed header of package.json.license`** —
JSON nie ma składni komentarzy, więc reuse **nie rusza** samego `package.json`, tylko tworzy obok
plik `package.json.license` z tymi samymi znacznikami SPDX. **Zawsze sprawdź, w którym pliku
faktycznie wylądował nagłówek** dla formatów bez komentarzy (JSON, niektóre binaria, obrazy) — to
samo dotyczy np. `.svg.license`, `.png.license`.

**4. Lint po nagłówkach, wciąż niezgodny — inny powód**
```bash
reuse lint
```
Wynik: `Missing licenses: MIT`, `Files with license information: 3 / 3` (nagłówki są!), ale nadal kod
wyjścia `1` — bo **tekst** licencji MIT fizycznie nie leży jeszcze w `LICENSES/MIT.txt`. Ważna
lekcja: "ma nagłówek" i "jest zgodny" to dwa różne warunki specyfikacji REUSE, sprawdzane osobno.

**5. Pobranie tekstu licencji**
```bash
reuse download MIT
```
Wynik: `Successfully downloaded .../LICENSES/MIT.txt`. Dla projektu z wieloma licencjami naraz
`reuse download --all` pobiera brakujące jednym poleceniem zamiast wymieniać każdą osobno.

**6. Lint po pobraniu — pełna zgodność**
```bash
reuse lint
```
Wynik: `Missing licenses: 0`, `Used licenses: MIT`, **`Congratulations! ... compliant`**, kod
wyjścia `0`. Gotowa bramka CI: `reuse lint || exit 1` przed tagiem wydania/publikacją.

**7. Raport SPDX do dostawy**
```bash
reuse spdx --creator-organization "Danaco" -o bom.spdx
```
Wynik: dokument SPDX 2.1 tag-value, sekcja per plik (`FileName`, `SPDXID`, `FileChecksum: SHA1`,
`LicenseInfoInFile`, `FileCopyrightText`) plus nagłówek dokumentu z `Creator: Organization: Danaco`
i znacznikiem czasu. Gotowy załącznik do dostawy projektu klientowi korporacyjnemu wymagającemu
formalnego wykazu licencji.

**8. Kontrola pojedynczego pliku**
```bash
reuse lint-file src/hello.py
```
Wynik: **brak wyjścia na stdout** — to oznacza sukces (plik zgodny). `lint-file` jest celowo cichy
przy powodzeniu; w skrypcie agenta sprawdzaj wyłącznie kod wyjścia procesu, nie obecność/brak tekstu.

### scancode (4 przepisy)

**9. Licencja i prawa autorskie jednego pliku**
```bash
scancode -lc --json wynik-plik.json src/hello.py
```
Wynik (po sparsowaniu JSON): `license_expression: ["mit"]`, `copyright: ["Copyright 2026 Danaco sp.
z o.o."]` — scancode **odczytał** dokładnie to, co `reuse annotate` **zapisał** w przepisie 2. Dwa
narzędzia się uzupełniają: jedno pisze deklarację, drugie ją niezależnie odczytuje/weryfikuje (dobra
kontrola krzyżowa — jeśli scancode NIE wykryje tego, co reuse rzekomo zapisał, znaczy że nagłówek ma
błąd składniowy).

**10. Deklarowana licencja z manifestu pakietu**
```bash
scancode -p --json-pp wynik-pakiet.json package.json
```
Wynik: `package_data: [{"type": "npm", "name": "nexus-demo", "declared_license_expression": "mit"}]`
— scancode rozumie strukturę `package.json` (pole `"license"`), nie tylko szuka tekstu licencji w
treści pliku. To samo działa dla `composer.json`, `pyproject.toml`, `Cargo.toml` i dziesiątek innych
formatów manifestów bez dodatkowej konfiguracji.

**11. Pełny audyt katalogu — pułapka plików metadanych**
```bash
scancode -lcpi --json-pp wynik-projekt.json .
```
Wynik: 9 zasobów (6 plików + 3 katalogi), `5,92 pliku/s`, zero błędów. Wynik per plik obejmuje też
**własne artefakty** wygenerowane wcześniej przez reuse: `bom.spdx` → wykryta licencja `cc0-1.0`.
**To poprawne, ale mylące**: nagłówek `DataLicense: CC0-1.0` wewnątrz `bom.spdx` to licencja **samego
dokumentu SPDX** (wymóg specyfikacji SPDX), nie licencja projektu, który on opisuje. W raporcie
zbiorczym dla klienta zawsze **wyklucz** `LICENSES/`, `*.spdx`/`*.spdx.json`, lockfile'e z
interpretacji "ten projekt ma pliki na różnych licencjach" — inaczej wygląda to jak niespójność,
która nie istnieje.

**12. Filtrowanie po pewności dopasowania**
```bash
scancode -l --license-score 90 --json-pp wynik-prog.json README.md
```
Wynik: `['mit']` nawet przy wysokim progu pewności 90/100 — potwierdza, że dopasowanie tekstu
„na licencji MIT” w README nie jest przypadkowym niskopewnym trafieniem, tylko solidnym
rozpoznaniem. Na dużym, obcym repozytorium ustaw `--license-score 80`–`90`, żeby odsiać przypadkowe
wzmianki słowa "license" w komentarzu bez realnego znaczenia prawnego, zanim ktokolwiek przejrzy
wynik ręcznie.

**13. Lista identyfikatorów SPDX rozpoznawanych przez tę instalację**
```bash
reuse supported-licenses
```
Wynik: 699 wierszy (`IDENTYFIKATOR<TAB>pełna nazwa<TAB>URL specyfikacji`), np. `Apache-2.0`,
`GPL-3.0-only`, `GPL-3.0-or-later` (zwróć uwagę: starsze `GPL-3.0`/`GPL-3.0+` też są rozpoznawane
jako aliasy, ale specyfikacja SPDX zaleca formy `-only`/`-or-later` w nowym kodzie — `reuse lint`
nie odrzuci starszej formy, ale warto ujednolicić w nowych `annotate`). Sprawdź tę listę **przed**
`annotate -l`, żeby uniknąć literówki w identyfikatorze — `reuse` zaakceptuje tylko dokładne
dopasowanie do tej listy (albo prefiks `LicenseRef-` dla licencji własnych/niestandardowych).

**14. Podgląd dopasowanego fragmentu tekstu (diagnostyka trudnych przypadków)**
```bash
scancode -l --license-text --json-pp wynik-tekst.json README.md
```
Wynik: pole `matches[].matched_text` = `'SPDX-License-Identifier: MIT'` — dokładnie ten fragment
tekstu, który silnik dopasował do wzorca licencji MIT. Przy niejasnym/spornym wyniku (np. plik z
fragmentami dwóch różnych licencji naraz) `--license-text` pokazuje **co konkretnie** zdecydowało o
klasyfikacji, zamiast zmuszać do zgadywania na podstawie samego identyfikatora wyniku.

### Audyt zależności projektu (sprawdzone 01.10.2026)

**15. Szybki spis licencji z manifestów (sekundy, pierwszy krok).**
```bash
# npm/pnpm: pakiety najwyższego poziomu node_modules
find node_modules -mindepth 2 -maxdepth 3 -name package.json -not -path '*/node_modules/*/node_modules/*' -print0 \
  | xargs -0 jq -r 'select(.name and .version) | [.name, .version, (.license // (.licenses|tostring) // "BRAK")] | @tsv' \
  | sort -u > licencje.tsv
cut -f3 licencje.tsv | sort | uniq -c | sort -rn
```
Wynik dla projektu `express@4 + jszip@3` (78 pakietów, < 0,1 s): `73 MIT`, `2 ISC`,
`1 BSD-3-Clause`, `1 (MIT OR GPL-3.0-or-later)`, `1 (MIT AND Zlib)`. W pnpm to samo daje
`pnpm licenses list --json`.
```python
# Python: środowisko projektu (uv run python spis.py)
from importlib.metadata import distributions
for d in sorted(distributions(), key=lambda d: d.metadata['Name'].lower()):
    m = d.metadata
    lic = m.get('License-Expression') or m.get('License') or ';'.join(
        c.split('::')[-1].strip() for c in (m.get_all('Classifier') or []) if c.startswith('License'))
    print(f"{m['Name']}\t{d.version}\t{(lic or 'BRAK')[:40]}")
```
Wynik dla projektu z httpx/rich/pyyaml: m.in. `certifi 2024.12.14 MPL-2.0` (słaby copyleft
plikowy — bez modyfikacji pakietu: tylko informacja i tekst licencji), `sniffio MIT OR Apache-2.0`,
`idna BSD License` (klasyfikator zamiast SPDX — dopisz ręcznie `BSD-3-Clause` po sprawdzeniu pliku
LICENSE), własny projekt `faktury BRAK` (uzupełnij `license` w `pyproject.toml`).

**16. Głęboki skan zależności z polityką licencji.**
```yaml
# polityka.yml
license_policies:
  - license_key: mit
    label: Dozwolona
    color_code: '#008000'
    icon: icon-ok-circle
  - license_key: gpl-3.0-plus
    label: Zabroniona
    color_code: '#c83025'
    icon: icon-ban-circle
```
```bash
nice -n 19 scancode -clpi -n 8 --classify --summary --tallies \
  --license-policy polityka.yml --json-pp wynik.json node_modules
```
Pomiar: 777 plików, **39,6 s**, 1,4 GB RAM (8 procesów). `--summary` wymaga `--classify` (bez niego:
`The option --summary requires the option(s) --classify`, kod 2). Odczyt:
```python
import json, collections
d = json.load(open('wynik.json'))
print([(x['value'], x['count']) for x in d['tallies']['detected_license_expression']][:10])
pol = [(f['path'], [p['label'] for p in f.get('license_policy', [])]) for f in d['files'] if f.get('license_policy')]
print(collections.Counter(l for _, ls in pol for l in ls))
print([p for p, ls in pol if 'Zabroniona' in ls][:5])
```
Wynik: `(None, 479)` (pliki bez licencji — normalne: kod bez nagłówków), `mit 370`, `zlib 49`,
`bsd-new 11`, `isc 6`; polityka: `Dozwolona 276`, `Zabroniona 7` — wszystkie 7 to `jszip`
(`LICENSE.markdown`, `package.json`, `dist/jszip.js`) i zbiorczy `.package-lock.json`. Interpretacja:
`jszip` deklaruje `(MIT OR GPL-3.0-or-later)` — wybór MIT, pakiet **dozwolony**; w raporcie dla
klienta zapisz „wybrano MIT". Uwaga: wykrycie na poziomie pliku `jszip/package.json` dało błędne
`(mit OR gpl-1.0-plus) AND gpl-3.0-plus`, a `package_data[].declared_license_expression` poprawne
`mit OR gpl-3.0-plus` — dla zależności ufaj deklaracji pakietu + plikowi LICENSE, wykrycia z
pojedynczych plików traktuj jako wskazówki. Pojedyncze trafienia typu `dco-1.1` w `CONTRIBUTING.md`
to dokumenty projektu, nie licencja kodu.

**17. Decyzja i raport dla klienta.**
1. Spis z manifestów (przepis 15) → podział na kategorie z tabeli 2a.
2. Pakiety z `OR`, `BRAK`, copyleftem, licencjami nietypowymi → głęboki skan (przepis 16) tylko tych
   katalogów i lektura ich LICENSE.
3. Dla zależności dystrybuowanych: zebrać teksty licencji i `NOTICE` do pliku
   `THIRD-PARTY-LICENSES` dołączanego do produktu.
4. Raport: tabela pakiet | wersja | licencja | kategoria | decyzja (wybrana opcja przy `OR`,
   uzasadnienie przy copyleft) | dystrybuowany tak/nie.

## 6. Jakość, wydajność, limity, typowe pułapki

- **Wydajność potwierdzona**: `scancode` na pojedynczym małym pliku — ok. 2 s (głównie narzut startu
  silnika, sam skan pliku 0,7–0,8 s); na katalogu 6 plików — 2,3 s, `5,92 pliku/s`. `reuse` — każda
  operacja poniżej 1 s poza `download` (zależne od sieci). Dla dużego repozytorium (tysiące plików)
  licz w minutach, nie sekundach — uruchamiaj `scancode` z jasno ograniczonym `--license-score` i bez
  zbędnych typów skanu (`-e`/`-u` tylko gdy naprawdę potrzebne).
- **Pułapka plików bez komentarzy** (przepis 3): `reuse annotate` na JSON/inne formaty bez składni
  komentarzy tworzy `PLIK.license` **obok**, nie modyfikuje `PLIK` — łatwo przeoczyć i pomyśleć, że
  operacja się nie powiodła, mimo że zakończyła się sukcesem (inaczej, niż oczekiwano).
- **Pułapka „nagłówek ≠ zgodność”** (przepis 4): mieć `SPDX-License-Identifier` w każdym pliku to
  dopiero połowa specyfikacji REUSE — bez odpowiadającego pliku tekstu w `LICENSES/` `reuse lint`
  nadal zwróci błąd. Zawsze kończ serię `annotate` przez `download --all`, nie tylko przez ręczne
  dopisanie nagłówków.
- **Pułapka cichego `lint-file`** (przepis 8): sukces nie drukuje niczego — skrypt agenta sprawdzający
  tylko "czy jest jakiś tekst na wyjściu" źle zinterpretuje sukces jako brak wyniku/błąd. Zawsze kod
  wyjścia.
- **Pułapka artefaktów własnych narzędzi w audycie** (przepis 11): `bom.spdx`, `LICENSES/*.txt`,
  raporty JSON z poprzednich skanów — wszystkie to pliki, które same `scancode` też przeskanuje i
  przypisze im jakąś licencję/treść, jeśli leżą w skanowanym katalogu. Skanuj **kod źródłowy**
  osobno od katalogu, w którym trzymasz wygenerowane raporty, albo świadomie filtruj wynik.
- **Jakość na poziomie studia/produkcji**: przed każdą dostawą projektu klientowi korporacyjnemu —
  `reuse lint` (kod wyjścia 0) **i** `scancode -lcp` na całym drzewie z przeglądem
  `declared_license_expression` każdej zależności zewnętrznej (nie tylko własnego kodu) — klient
  korporacyjny częściej pyta o licencje **zależności** (npm/composer/pip) niż o Twój własny kod,
  a to dokładnie pole, które `scancode -p` wyciąga automatycznie z manifestów.
- **Limit `reuse`**: nie wykrywa NICZEGO samodzielnie — wymaga, żeby ktoś (człowiek albo `annotate`)
  najpierw jawnie zadeklarował licencję. Dla kodu, o którym nic nie wiadomo (przejęty projekt,
  fragment skopiowany z internetu bez źródła), `reuse` nie pomoże — od tego jest `scancode`.
- **Limit `scancode`**: dopasowanie tekstowe do bazy wzorców może dać fałszywie pozytywny wynik na
  krótkim, przypadkowym fragmencie tekstu przypominającym licencję (stąd `--license-score`) — traktuj
  wynik jako **silną wskazówkę do weryfikacji przez człowieka** przy podejmowaniu decyzji prawnych, nie
  jako ostateczny werdykt bez przeglądu.

- **Wybór identyfikatora SPDX dla własnego, niepublikowanego kodu klienta**: projekty pisane na
  zlecenie i pozostające własnością klienta zwykle **nie** dostają otwartej licencji SPDX w ogóle —
  w takim wypadku `reuse annotate` nadal ma sens (nagłówek `SPDX-License-Identifier: LicenseRef-
  Danaco-Proprietary` plus własny plik `LICENSES/LicenseRef-Danaco-Proprietary.txt` z treścią umowy/
  zastrzeżenia praw), tylko `reuse download` nie pomoże (to nie jest licencja z oficjalnej listy SPDX)
  — plik trzeba przygotować ręcznie. `reuse lint` i tak zweryfikuje kompletność (czy każdy plik ma
  nagłówek, czy `LicenseRef-*` ma odpowiadający plik tekstu) niezależnie od tego, czy to licencja
  otwarta, czy zastrzeżona.
- **Kiedy `--all` przy `download` zawiedzie**: jeśli projekt używa `LicenseRef-*` (licencja własna),
  `reuse download --all` pobierze tylko brakujące licencje **z oficjalnej listy SPDX** i pominie
  `LicenseRef-*` bez błędu — `reuse lint` i tak zgłosi ich brak, dopóki nie dołożysz ich ręcznie.

### Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polityka zgłasza GPL w pakiecie `MIT OR GPL-…` | licencja do wyboru | zapisz wybór MIT, nie usuwaj pakietu |
| setki plików `None` w `tallies` | pliki bez nagłówków (normalne) | oceniaj pakiet po deklaracji i LICENSE |
| `--summary requires … --classify` | brak opcji zależnej | dodaj `--classify` |
| `cc0-1.0` w raporcie projektu | `bom.spdx` / `LICENSES/` skanowane jako kod | wyklucz artefakty (`--ignore`) |
| `reuse lint`: `Missing licenses` mimo nagłówków | brak tekstów w `LICENSES/` | `reuse download --all` |
| pakiet bez licencji (`BRAK`) | autor nie nadał licencji | nie dystrybuuj bez zgody; szukaj zamiennika |
| licencja `JSON`, `SSPL`, `BUSL`, `*-NC-*` | ograniczenia użycia | decyzja prawna klienta przed użyciem |

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`scancode` (audyt startowy) → `reuse annotate` (uporządkowanie) → `reuse lint` (bramka CI)**:
  naturalny łańcuch przy przejmowaniu cudzego/starszego projektu bez dyscypliny licencyjnej — najpierw
  zobacz, co tam jest, potem ujednolić zapis, na końcu pilnować, żeby się nie rozjechało.
  Naturalna kolejność przy nowym projekcie od zera: `reuse annotate` na bieżąco przy każdym nowym
  pliku → `reuse lint` w pre-commit/CI → `reuse spdx`/`scancode --json` przy tagu wydania jako
  załącznik do dostawy.
- **`lefthook` (hooki gita) → `reuse lint`**: wepnij `reuse lint` jako krok `pre-commit`/`pre-push` w
  `lefthook.yml` (wzorcowa konfiguracja w `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml`) — tanie (poniżej
  sekundy dla typowego repozytorium) i zapobiega narastaniu zaległości licencyjnej plik po pliku,
  zamiast odkrywać setki brakujących nagłówków tuż przed wydaniem.
- **`git-cliff`/repozytorium**: `reuse spdx`/`scancode` dobrze komponują się z dziennikiem zmian z
  `git-cliff` (skill `automatyzacja-zadan-repo`) jako komplet dokumentów towarzyszących wydaniu —
  jeden mówi "co się zmieniło", drugi "z czego to jest zbudowane i na jakich prawach".
- **Weryfikacja wyniku dla agenta**: `reuse lint` — kod wyjścia `0`/`1` to gotowa bramka bez
  parsowania tekstu; do szczegółów parsuj linie `SUMMARY` (`grep -A2 "Missing licenses"`).
  `scancode --json`/`--json-pp` — pole `license_detections[].license_expression` (pusta lista = nic
  nie wykryto, nie błąd), `package_data[].declared_license_expression` dla zależności,
  `headers[0].errors` (lista błędów skanu — pusta = brak problemów z samym uruchomieniem, niezależnie
  od tego, co wykryto).

## 8. Licencja

`reuse` — GPL-3.0-or-later (sam program FSFE) — narzędzie wiersza poleceń używane jako zewnętrzny
proces, nie linkowane z własnym kodem, więc nie nakłada GPL na projekt, który nim tylko oznaczasz.
`scancode` — Apache License 2.0 (silnik) z bazą danych licencji CC-BY-4.0/CC0 (dane referencyjne, nie
kod) — oba bez ograniczeń użycia komercyjnego jako narzędzia audytu.
