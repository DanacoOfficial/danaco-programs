---
skill: mraptor
danaco-id: danaco-id-0074
program: mraptor
plik: references/kody-wyjscia-i-heurystyka.md
temat: "Kody wyjścia mraptor, znaczenie flag A, W i X, granice heurystyki oraz opcje -r, -z i -m"
---

# Kody wyjścia i heurystyka mraptor

## Kiedy czytać ten plik

Czytaj go, gdy `mraptor` zwrócił kod inny niż oczekiwany, gdy trzeba zinterpretować flagi A, W i X
w wypisanym wyniku, gdy zlecenie wymaga ustalenia, ile wolno wnioskować z braku flag, albo gdy
budujesz kontrolę w skrypcie opartą na kodzie wyjścia. Wywołania i przepisy są w `SKILL.md`, a
postępowanie z dużą liczbą załączników w `references/przesiew-zalacznikow.md`.

## Kody wyjścia

`mraptor` zgłasza wynik kodem wyjścia, dlatego w skryptach sprawdzaj kod, a nie tylko tekst.

| Kod | Znaczenie | Werdykt ze `scripts/ocena-kodu-mraptor.sh` | Co zrobić |
|---|---|---|---|
| 0 | w pliku nie ma makr | `BRAK-MAKR` | plik nie niesie makr VBA; makra XLM i DDE bada się innymi narzędziami |
| 1 | plik nie jest dokumentem Office | `NIE-JEST-PLIKIEM-OFFICE` | ustal prawdziwy typ pliku, zanim zaufasz jakiemukolwiek wynikowi |
| 2 | makra są, ale bez oznak złośliwości | `MAKRO-BEZ-OZNAK` | to nie jest dowód bezpieczeństwa; przeczytaj kod `olevba` |
| 10 | błąd analizy | `BLAD-ANALIZY` | plik uszkodzony, zaszyfrowany lub nietypowy; powtórz z hasłem albo innym narzędziem |
| 20 | makro podejrzane | `PODEJRZANE` | kwarantanna i analiza `olevba` |

Każdy inny kod skrypt oceny zgłasza jako `NIEZNANY-KOD-N` i kończy się kodem 64. W praktyce zawsze
dopisz taki przypadek do raportu, bo oznacza zachowanie, którego skill nie opisuje.

## Co oznaczają flagi A, W i X

Program przegląda kod makr pod kątem trzech rodzin zachowań. Wynik zawiera po jednej fladze dla
każdej rodziny, jeśli ją wykryto.

| Flaga | Rodzina | Przykład zachowania |
|---|---|---|
| A | automatyczne uruchomienie (autostart) | procedura uruchamiana przy otwarciu dokumentu lub skoroszytu |
| W | zapis | zapis pliku, wpisu w rejestrze lub innych danych na dysku |
| X | wykonanie | uruchomienie polecenia, programu lub skryptu |

Heurystyka opiera się na łączeniu flag. Sam autostart jest powszechny w nieszkodliwych dokumentach
(automatyczne odświeżanie, formatowanie), dlatego o podejrzeniu decyduje połączenie autostartu z
zapisem lub wykonaniem. Makro bez autostartu wymaga od ofiary dodatkowej akcji i program ocenia je
łagodniej. Zastosuj tę regułę jako wskazówkę do czytania wyniku, a nie jako gwarancję.

## Granice heurystyki

1. **Brak flag nie oznacza bezpieczeństwa.** Kod 2 mówi tylko, że `mraptor` nie znalazł wzorców
   autostartu połączonych z zapisem lub wykonaniem. Zaciemnione makro albo makro, które pobiera
   dalszy kod w trakcie pracy, może przejść bez flag. Pełny kod pokaże `olevba`.
2. **Nie wszystko, co ma kod 20, jest złośliwe.** Dokumenty z własnymi makrami firmowymi (generowanie
   plików, eksport) potrafią łączyć autostart z zapisem. Traktuj kod 20 jako powód do analizy, a nie
   jako wyrok.
3. **Plik tekstowy daje kod 2.** Zwykły plik tekstowy kończy się wynikiem „Macro OK” i kodem 2, więc ten
   kod nie dowodzi, że plik jest dokumentem Office. Typ pliku ustal wcześniej, na przykład poleceniem
   `oleid`, które pokazuje pola `File format` i `Container format`.
4. **RTF kończy się wyjątkiem.** Na pliku RTF pakiet 0.60 zgłasza wyjątek `AttributeError` z
   `global_result`. To usterka pakietu, a nie pliku. Do RTF służy `rtfobj`.
5. **Makra XLM i łącza DDE** nie są makrami VBA. Łącza DDE i DDEAUTO wykrywa `msodde`, a makra XLM
   pokazuje `oleid` (pole `XLM Macros`).

## Opcje

| Opcja | Znaczenie | Uwaga |
|---|---|---|
| `-r` | przeszukiwanie rekurencyjne | wzorzec w cudzysłowie, np. `-r 'zalaczniki/*'`, żeby powłoka nie rozwinęła go przed programem |
| `-z HASŁO` | hasło do archiwum zip | dla załączników przekazywanych w zaszyfrowanym archiwum |
| `-m` | pokaż dopasowane ciągi | przydatne, gdy trzeba wiedzieć, który fragment kodu wywołał flagę |

Pozostałe opcje sprawdź w pomocy programu. Test dostępności, który nie ładuje dokumentów, to
`mraptor --help`.

## Odczyt wyniku w trzech krokach

1. Zacznij od kodu wyjścia, nie od tekstu. Przepuść kod przez `scripts/ocena-kodu-mraptor.sh`.
2. Przy kodzie 2 i 20 powtórz analizę z `-m`, żeby zobaczyć dopasowane ciągi.
3. Dla kodu 20 oraz dla kodu 2 przy dokumencie od nieznanego nadawcy uruchom `olevba` i przeczytaj
   kod makra z tabelą `AutoExec`, `Suspicious`, `IOC`.

## Zależności od innych programów oletools

`mraptor` działa w tym samym środowisku Pythona co `olevba`, `oleid` i `msodde`
(`/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko`). Nie instaluj `oletools` osobno; polecenie
w `/danaco-nexus/danaco-programs/bin/mraptor` jest nakładką, która wywołuje właściwe środowisko.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mraptor` · danaco-id-0074 · plik `references/kody-wyjscia-i-heurystyka.md`
