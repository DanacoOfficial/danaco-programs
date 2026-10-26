---
skill: reg-cli
danaco-id: danaco-id-1052
program: reg-cli
plik: references/opcje-i-wynik.md
temat: "Opcje reg-cli, pola reg.json i kody wyjścia"
---

# Opcje i wynik

## Kiedy czytać ten plik

Gdy potrzebujesz opcji spoza przepisów w `SKILL.md` albo przetwarzasz wynik reg-cli w skrypcie lub CI.

## Opcje (reg-cli 0.19.0-rc3, z `reg-cli --help`)

| Opcja | Znaczenie |
|---|---|
| `AKTUALNE OCZEKIWANE DIFF` | trzy katalogi w tej kolejności; porównanie jest symetryczne, ale `-U` nadpisuje drugi z nich |
| `-U, --update` | kopiuje aktualne obrazy do oczekiwanych dla wszystkich zmienionych i nowych; kod 0 |
| `-R, --report PLIK` | jeden plik HTML z osadzonymi podglądami |
| `-J, --json PLIK` | wynik maszynowy (domyślnie `./reg.json`) |
| `--junit PLIK` | JUnit XML |
| `-I, --ignoreChange` | kod 0 mimo zmian, do raportów informacyjnych |
| `-E, --extendedErrors` | nowe i usunięte obrazy też są błędem |
| `-F, --from` | zbuduj raport HTML z istniejącego `reg.json` bez ponownego porównania |
| `-X, --additionalDetection` | `none` albo `client`: dodatkowe wykrywanie w przeglądarce |
| `-P, --urlPrefix` | prefiks adresów obrazów w raporcie HTML (gdy raport publikujesz pod innym adresem) |
| `-M, --matchingThreshold` | czułość koloru piksela YIQ, 0 do 1, domyślnie 0 (najostrzej) |
| `-T, --thresholdRate` | dopuszczalny odsetek różnych pikseli, 0 do 1 |
| `-S, --thresholdPixel` | dopuszczalna liczba różnych pikseli |
| `-C, --concurrency` | liczba procesów równoległych, domyślnie 4; na serwerze współdzielonym nie podnoś ponad 4 |
| `-A, --enableAntialias` | wygładzone piksele liczone jako różnica |
| `-D, --customDiffMessage` | dopisek po wyniku |
| `--diffFormat` | `webp` albo `png` dla obrazów różnic; na serwerze próbnym powstał `diff/<nazwa>.png` |

## Pola reg.json

`failedItems` (zmienione), `newItems` (tylko w aktualnych), `deletedItems` (tylko w oczekiwanych), `passedItems`, `diffItems` (pliki w `diff/`), `expectedItems`, `actualItems`, `actualDir`, `expectedDir`, `diffDir`. Trzy pierwsze wymagają trzech różnych reakcji: zmiana to ocena obrazu, nowy plik to nowa strona bez wzorca, usunięty to strona, której już nie renderujesz.

## Kody wyjścia

| Sytuacja | Kod |
|---|---|
| wszystko zgodne | 0 |
| co najmniej jeden zmieniony obraz | 1 |
| tylko nowe albo usunięte | 0, a z `-E` 1 |
| `-U` | 0 |
| `-I` | 0 |
| zmiana poniżej `-T` albo `-S` | 0 |

Kod odczytuj bezpośrednio z polecenia, nie z końca potoku (`reg-cli ... | tail` zwraca kod `tail`).

## Dobór progów

- Komponenty marki i elementy UI: bez tolerancji (`-T` pominięte), zrzut samego elementu zamiast całej strony; zmiana promienia zaokrąglenia o 2 px jest widoczna tylko przy zrzucie elementu.
- Strony z treścią: `-T 0.001` do `0.01`, zależnie od tego, jak dużo treści dynamicznej zamaskowano.
- Wydruk PDF zrenderowany do PNG tą samą rozdzielczością: bez tolerancji, różnicę treści potwierdź `pdftotext` i `diff`.
- Obraz o innych wymiarach niż wzorzec to zmiana, nie szum: sprawdź `magick identify` obu plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reg-cli` · danaco-id-1052 · plik `references/opcje-i-wynik.md`
