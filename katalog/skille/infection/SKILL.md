---
name: infection
description: "Testy mutacyjne kodu PHP (Infection 0.35.5 z PHPUnit lub Pest): wprowadza do kodu drobne błędy (granice porównań, stałe, operatory, zwracane wartości), uruchamia na każdym testy i podaje MSI, pokrycie mutacjami i MSI kodu pokrytego oraz listę mutantów, które przeżyły, z diffem; tryb tylko zmienionych linii względem gałęzi (PR), progi --min-msi i --min-covered-msi jako kontrola w CI, raporty tekstowy, JSON i HTML. Używaj zawsze, gdy pada: czy testy PHP naprawdę łapią błędy, jakość testów projektu Laravel lub Symfony, wysoki coverage a błędy przechodzą, kontrola jakości testów PHP w CI — także gdy użytkownik nie wymienia Infection."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie infection; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1027
  program: infection
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.35.5"
---

# infection — testy mutacyjne PHP

Infection mierzy, czy testy sprawdzają zachowanie kodu, a nie tylko go wykonują: tworzy mutanty
(np. `>=` → `>`, `100` → `99`), uruchamia na każdym testy PHPUnit i liczy, ile mutantów testy
wykryły. Mutant, który przeżył (escaped), to brakująca asercja albo brakujący przypadek graniczny.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `infection` → nakładka uruchamiająca `kod/infection/program/infection.phar` przez `php -d pcov.enabled=1` |
| wersja | Infection 0.35.5, PHP 8.5.4, PHPUnit 13.4.1 (z composera projektu) |
| pokrycie | PCOV włączany przez nakładkę tylko na ten przebieg |
| wymagania projektu | `vendor/bin/phpunit` (`composer require --dev phpunit/phpunit`), `phpunit.xml` z sekcją `<source>`, `infection.json5` |
| kody wyjścia | 0; 1 niespełniony próg `--min-msi`/`--min-covered-msi` albo błąd konfiguracji |
| czas | moduł z 21 mutantami poniżej 1 s |

## Trzy liczby wyniku

| Miara | Znaczenie |
|---|---|
| MSI (Mutation Score Indicator) | zabite / wszystkie mutanty — liczone tylko z `--with-uncovered` |
| Mutation Code Coverage | jaka część mutantów leży w kodzie wykonywanym przez testy |
| Covered Code MSI | zabite / mutanty w kodzie pokrytym — jakość asercji |

W raporcie podawaj co najmniej dwie: MSI (z `--with-uncovered`) i Covered Code MSI.

## Opcje (z `infection --help`)

| Opcja | Znaczenie |
|---|---|
| `-j, --threads N` | wątki (na wspólnym serwerze 2–4) |
| `--with-uncovered` | mutuj też kod bez testów — bez tego kod nieprzetestowany znika z wyniku |
| `-s, --show-mutations=max` | pokaż wszystkie przeżyte mutanty z diffem |
| `--min-msi N`, `--min-covered-msi N` | progi — kontrola w CI |
| `--git-diff-lines`, `--git-diff-base=GAŁĄŹ` | tylko dodane i zmienione linie (tryb PR) |
| `--filter=PLIKI`, `--mutators=LISTA` | zawężenie plików i mutatorów |
| `--only-covering-test-cases` | tylko testy pokrywające mutowaną linię (wolne zestawy) |
| `--logger-html PLIK`, `--logger-summary-json PLIK` | raporty |
| `-c, --configuration PLIK` | inny plik konfiguracji |
| `--no-progress` | bez paska postępu (CI) |

Minimalny `infection.json5`: `{"source": {"directories": ["src"]}}`; sekcja `logs` zapisuje raporty
(`text`, `summaryJson`, `html`) przy każdym przebiegu.

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada klasę `Kwoty` (brutto, rabat od 1000 zł, czyDodatnia,
netto) ze słabymi testami i instaluje PHPUnit composerem.

### Przebieg i mutanty, które przeżyły

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
nice -n 10 infection --threads=2 --no-progress > wynik.txt 2>&1; echo "kod=$?"
grep -E 'mutations were generated|were killed|Covered Code MSI' wynik.txt
grep -E '^[-+] ' wyniki/infection.log
# oczekiwane: kod=0
# oczekiwane: 15 mutations were generated
# oczekiwane: Covered Code MSI: 80%
# oczekiwane: +        return $netto + intdiv($netto * $stawka, 99);
# oczekiwane: +        if ($kwota > 1000) {
# oczekiwane: +        return $n >= 0;
```

Każdy diff to brakujący test: dzielnik 99 daje ten sam wynik dla (100, 23); brak kwoty dokładnie
1000 na granicy rabatu; brak `czyDodatnia(0)`.

### Kod bez testów i pełne MSI

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
nice -n 10 infection --threads=2 --no-progress --with-uncovered > wynik.txt 2>&1
grep -E 'were not covered|Indicator|Mutation Code Coverage' wynik.txt
python3 -c 'import json; s=json.load(open("wyniki/podsumowanie.json"))["stats"]; print(s["msi"], s["mutationCodeCoverage"], s["coveredCodeMsi"])'
# oczekiwane: 6 mutants were not covered by tests
# oczekiwane: Mutation Score Indicator (MSI): 57%
# oczekiwane: 57.14 71.43 80
```

Bez `--with-uncovered` metoda `netto()` bez testów w ogóle nie trafia do wyniku i raport wygląda
lepiej, niż jest.

### Kontrola w CI z progami

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
nice -n 10 infection --threads=2 --no-progress --with-uncovered --min-msi=70 --min-covered-msi=90 > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'The minimum required MSI percentage should be 70%' wynik.txt
# oczekiwane: kod=1
# oczekiwane: The minimum required MSI percentage should be 70%
```

### Tylko linie zmienione w gałęzi

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
git init -q -b main . && git add src tests ./*.json ./*.xml ./*.json5
git -c user.email=t@przyklad.pl -c user.name=t commit -q -m baza && git switch -q -c zmiana
sed -i 's/return \$n > 0;/return $n > 0 \&\& $n < 1000000;/' src/Kwoty.php
git -c user.email=t@przyklad.pl -c user.name=t commit -qam zmiana
nice -n 10 infection --threads=2 --no-progress --git-diff-lines --git-diff-base=main > wynik.txt 2>&1
grep -E 'mutations were generated' wynik.txt
# oczekiwane: 8 mutations were generated
```

Tryb PR mutuje tylko dodane i zmienione linie — szybka kontrola na każdą zmianę; pełny przebieg rzadziej.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| „Configuration generation aborted” | brak `infection.json5`, kreator interaktywny bez terminala | utwórz `infection.json5` z `source.directories` |
| `Could not locate the files "phpunit.xml"` | brak konfiguracji PHPUnit | `phpunit.xml` z `<testsuites>` i `<source>` |
| „No source code was executed” | testy nie dotykają kodu z `source.directories` | sprawdź autoload i `<source>` w `phpunit.xml` |
| MSI 100% przy kodzie bez testów | brak `--with-uncovered` | zawsze `--with-uncovered` w raportach |
| `String "=max" provided` | `-s=max` | `--show-mutations=max` albo `-s max` |
| przebieg bardzo długi | testy uruchamiane na każdy mutant | `--git-diff-lines`, `--filter`, `--only-covering-test-cases` |
| mutant nie do zabicia | mutant równoważny | uprość kod albo wyłącz mutator w `infection.json5` z uzasadnieniem |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy zaczynasz konfigurację dla projektu PHP (wzór `infection.json5` i `phpunit.xml`) albo chcesz sprawdzić działanie programu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `infection` · danaco-id-1027 · plik `SKILL.md`
