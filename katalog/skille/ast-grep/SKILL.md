---
name: ast-grep
description: "Pakiet kompetencji refaktoryzacji strukturalnej: ast-grep 0.45.3 (alias `sg` wycofywany) – wyszukiwanie i przepisywanie kodu po drzewie składni (tree-sitter), nie po tekście: wzorce z meta-zmiennymi `$X`/`$$$ARGS`, 28 języków, reguły YAML z komunikatem, wagą, `fix` i testami, JSON/SARIF/adnotacje GitHub, `outline`; gotowe skrypty: bezpieczny codemod w git (raport trafień, podgląd, zapis, kontrola kompilatorem/testami i automatyczne cofnięcie przy porażce), mapa występowania wzorca z rozkładem wariantów przed migracją, przetestowany zestaw reguł Danaco dla TS/JS, Pythona i Go (luźna równość, console.log, await w pętli, == None, goły except, mutowalne wartości domyślne, defer i sklejanie Sprintf w pętli). Sięgaj po ten skill przy „refaktoryzacja wzorca”, „zmień wywołanie/sygnaturę w całym repo”, „migracja przestarzałego API”, „znajdź wszystkie użycia konstrukcji”, „zakaż wzorca regułą”, „grep bez trafień w komentarzach i napisach”, „codemod bez pisania wtyczki”, „ten sam błąd w innych miejscach”, a także gdy skrypt woła `sg`."
---

# ast-grep – pakiet refaktoryzacji strukturalnej i reguł kodu

## Kiedy i po co

Gdy zmiana albo wyszukiwanie dotyczy KONSTRUKCJI języka w wielu miejscach: migracja API, zmiana
sygnatury, zakaz wzorca w CI, znalezienie „tego samego błędu gdzie indziej” po debugowaniu,
szybki przegląd repozytorium wielojęzycznego. ast-grep parsuje kod (tree-sitter), więc nie trafia
w komentarze i napisy (sprawdzone: 21 wywołań, 0 trafień w komentarzu i napisie).

Nie używaj do: zwykłego tekstu (`rg`, `sd`), zmian zależnych od typów i zakresu – rename symbolu
(LSP: skill `serena`, `gopls rename`), skanów bezpieczeństwa z gotowymi zestawami (`semgrep`),
reguł, które już ma linter języka (ruff, eslint, golangci-lint – znają typy).

## Model mentalny specjalisty

1. **Wzorzec to kod z dziurami** – `$X` jeden węzeł, `$$$X` dowolnie wiele, `$_` bez przechwytywania.
   Gdy nie trafia – nie zgaduj, obejrzyj drzewo (`--debug-query=ast`) i nazwy węzłów.
2. **Relacje domyślnie patrzą o jeden poziom** – `inside`/`has` prawie zawsze z `stopBy`.
3. **Najpierw mapa, potem zmiana** – ile trafień, gdzie, jakie warianty; od wzorców szczegółowych
   do ogólnych.
4. **ast-grep nie zna typów** – każdy codemod kończy się kompilatorem/testami; zły zamiennik bez
   tego przechodzi bez ostrzeżenia (sprawdzone: odwrócone argumenty złapał dopiero `tsc`).
5. **Reguła = kontrakt z testami** – przykłady dobre i złe, kontrola negatywna, komunikat uczący.
6. **Jedna transformacja = jeden commit** z poleceniem w opisie – zmiana odtwarzalna i do cofnięcia.

## Uruchamianie

`ast-grep` (`/danaco-nexus/danaco-programs/bin/ast-grep` → `@ast-grep/cli` 0.45.3, bez sieci, bez cache).
W skryptach zawsze `ast-grep`, nie `sg` (`sg` wypisuje ostrzeżenie o wycofaniu, a bez PATH Danaco
`/usr/bin/sg` to `newgrp`). Kody wyjścia: `run` 0 = są trafienia, 1 = brak; `scan` 1 = są błędy
`error`; `test` 4 = test nieudany; 3 = błąd użycia. Pełne opcje: `references/opcje-i-srodowisko.md`.

## Przepisy

### A. Znajdź konstrukcję / „gdzie jeszcze?”
```bash
ast-grep run -l ts -p 'console.log($$$A)' src
ast-grep run -l py -p '$X not in $L' --json=stream . | jq -r '.file' | sort | uniq -c
bash scripts/raport-wzorca.sh -l ts -p 'api.$M($$$A)' -m M src        # mapa + rozkład $M
```

### B. Migracja API / zmiana sygnatury (codemod)
```bash
bash scripts/refaktor-bezpieczny.sh -l ts -p 'api.get($URL, $OPC)' -r "api.request('GET', \$URL, \$OPC)" -s "tsc -p ." .
git commit -am "codemod: api.get(u, o) → api.request('GET', u, o)"
```
Decyzje: czyste drzewo git (skrypt wymusza); kolejność od szczegółowych wzorców; `-s` = kompilator
+ testy + formater; przy porażce skrypt cofa zmienione pliki. Przykład: `examples/01-migracja-api-ts.md`
(21 wywołań w 3 krokach, kontrola negatywna). Python: `-s "ruff check . && pytest -q"`; Go:
`-s "gofmt -l . && go build ./... && go test ./..."`.

### C. Reguły projektu (linter deklaratywny w CI)
```bash
cp -r /danaco-nexus/danaco-programs/katalog/skille/ast-grep/scripts/reguly-danaco .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml
ast-grep scan -c .ast-grep/sgconfig.yml --format github .     # CI; --format sarif – raport
```
10 przetestowanych reguł (TS 4, Python 4, Go 2), z `fix` tam, gdzie zamiana zawsze poprawna.
Nowa reguła – proces w `references/projektowanie-regul.md`; przykład `examples/02-reguly-danaco-skan.md`.

### D. Reguły złożone, `--selector`, `constraints`, `outline`, `--stdin`, SARIF, wydmuszki testów
`references/przepisy.md` (16 przepisów sprawdzonych 29.09.2026), pułapki `$$$` z `constraints`,
`inside` bez `stopBy`, średnik przy przepisywaniu.

### E. Język bez gramatyki / zamiana „tekst z nawiasami”
`comby` – `references/comby.md`.

## Kryteria jakości efektu

| Kryterium | Próg / dowód |
|---|---|
| wzorzec | liczba trafień zgodna z oczekiwaną; 0 w komentarzach/napisach; 10 losowych trafień przejrzanych |
| codemod | czyste drzewo przed, kompilator + testy po, jeden commit na transformację, raport przed/po |
| reguła | testy `valid`/`invalid` z przypadkami podchwytliwymi, kontrola negatywna, snapshoty `fix` |
| komunikat | co, dlaczego, jak poprawić; waga adekwatna (error = poprawność/bezpieczeństwo) |
| `fix` | tylko gdy zamiana zawsze poprawna; inaczej instrukcja w komunikacie |
| zgodność z linterem | nie dubluj reguł ruff/eslint w projektach, które je mają |

## Lista kontrolna

- [ ] Mapa trafień (`raport-wzorca.sh`) przed zmianą; warianty `$M` przejrzane.
- [ ] Codemod przez `refaktor-bezpieczny.sh` z `-s` (typy/testy); commit z poleceniem.
- [ ] Formatowanie po przepisaniu (prettier/biome, gofmt, ruff format).
- [ ] Reguły: `ast-grep test` zielony, kontrola negatywna, ścieżki w `sgconfig.yml` względne.
- [ ] Skan w CI (`--format github`) i hak przed commitem, jeśli reguła ma chronić na stałe.

## Łańcuchy z innymi programami katalogu

`debugowanie` (po znalezieniu przyczyny: ten sam wzorzec w całym kodzie), `profilery-wydajnosci`
(antywzorce wydajności jako reguły: `go-sklejanie-sprintf`, `ts-await-w-petli`), `serena` (zmiany
zależne od typów i odwołań), `semgrep`/`eslint` (bramki), `tsc`/`ruff`/`go` (kontrola po codemodzie),
`difft` (przegląd diffu po składni), `lefthook` (hak), bramka `bramka --jakosc` (wydmuszki testów JS/TS
– `references/przepisy.md`, przepis 16).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| mapa wzorca przed zmianą | `scripts/raport-wzorca.sh` |
| codemod z kontrolą i cofnięciem | `scripts/refaktor-bezpieczny.sh`, `examples/01-migracja-api-ts.md` |
| gotowe reguły z testami | `scripts/reguly-danaco/` (`sgconfig.yml`, `rules/`, `rule-tests/`), `examples/02-…` |
| jak napisać dobrą regułę, kiedy linter, zasady codemodu | `references/projektowanie-regul.md` |
| 16 przepisów (wzorce, relacje, constraints, JSON, outline, SARIF, wydmuszki) | `references/przepisy.md` |
| opcje, ścieżki, kody wyjścia, pliki tymczasowe | `references/opcje-i-srodowisko.md` |
| integracja, wydajność, typowe błędy, ścieżka nauki | `references/integracja-wydajnosc-bledy.md` |
| comby | `references/comby.md` |

Skrypty i przykłady uruchomione na tym serwerze 02.10.2026; przepisy z `references/przepisy.md` – 29.09.2026.

## Licencja

ast-grep – MIT (`@ast-grep/cli` 0.45.3); użycie komercyjne dozwolone.
