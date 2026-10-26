---
skill: html-validate
danaco-id: danaco-id-1084
program: html-validate
plik: references/formaty-fix-i-integracja-ci.md
temat: "html-validate 11.16.1: formaty wyjścia tekst json checkstyle codeframe, walidacja katalogu i wielu plików, wejście ze standardowego wejścia, zakres --fix, kontrola jakości w CI"
---

# Formaty wyjścia, --fix i integracja z CI

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz wyniku w postaci maszynowej, sprawdzasz cały katalog stron, walidujesz HTML wygenerowany w potoku albo planujesz automatyczną naprawę. Fakty z prób html-validate 11.16.1 (2026-10-10).

## Formaty wyjścia

| Opcja | Wynik |
|---|---|
| domyślny | tekst czytelny dla człowieka z linkami do wyjaśnień reguł |
| `--formatter codeframe` | zgłoszenia z fragmentem kodu |
| `--formatter=json` | tablica JSON: `filePath`, `messages` z `ruleId`, `severity`, `message`, `line`, `column`, `ruleUrl` |
| `-f checkstyle=wynik.xml` | XML checkstyle do pliku dla narzędzi CI; kilka formatów naraz: `-f text,json=wynik.json` |

Wynik JSON nadaje się do zbiorczego raportu wielu plików; do wydobycia pól użyj `jq`.

## Kody wyjścia

- Kod 0: brak zgłoszeń (poprawny plik przechodzi bez żadnego wyjścia).
- Kod 1: zgłoszono błędy.
- Kod wyjścia jest prostym warunkiem w skrypcie (`&&`, `||`).

## Wiele plików i katalogi

- `html-validate dobra.html zla.html` sprawdza oba pliki jednym wywołaniem.
- Podanie katalogu sprawdza tylko pliki `.html`: `html-validate dist/`.
- Szablony (Twig, JSX) wymagają wtyczek i konfiguracji `transform`.
- Do raportu zbiorczego: pętla po plikach, każdy wynik JSON do osobnego wiersza, potem scalenie przez `jq -s`.

## Wejście ze standardowego wejścia

```
generator | html-validate --stdin --stdin-filename strona.html
```

- Bez `--stdin-filename` raport nie wskazuje pliku; z opcją podaje podaną nazwę.
- Przydatne przy HTML generowanym w potoku, bez zapisu pliku pośredniego.

## Zakres --fix

- `--fix` poprawia tylko część reguł i nadpisuje pliki; uruchamiaj go na kopii albo w repozytorium z commitem.
- Błędy wymagające decyzji (brak `lang`, brak `alt`) nie są naprawiane: w próbie plik pozostał bez zmian, a zgłoszenia zostały.
- W 11.16.1 `--fix` poprawił `doctype-style` (`<!doctype html>` na `<!DOCTYPE html>`), a nie poprawił `attr-quotes` ani `attribute-boolean-style`; liczbę poprawialnych zgłoszeń podaje podsumowanie raportu („potentially fixable”).
- Błędy treści i semantyki rozdziel od mechanicznych w automatycznej naprawie.

## Brak trybu obserwowania

Program nie ma wbudowanego trybu `--watch`. Do ciągłej walidacji przy edycji użyj zewnętrznego `watchexec`.

## Raport zbiorczy

1. Dla każdej strony uruchom `html-validate --formatter=json strona.html` i dopisz wynik jako osobny wiersz do pliku.
2. Scal wiersze poleceniem `jq -s`.
3. Zestaw liczbę zgłoszeń na stronę i na regułę.
4. Wynik tekstowy (z numerami wierszy i linkami do reguł) możesz wkleić do raportu dla klienta jako dowód kontroli przed odbiorem.

## Kontrola jakości przed publikacją

1. `html-validate --formatter=json katalog/` daje wynik maszynowy.
2. Zero błędów jest warunkiem przejścia dalej.
3. Dopiero potem uruchom droższe kontroły: `pa11y`, `lighthouse`, zrzuty ekranu.
4. Uzupełnieniem jest `vnu` (zgodność z WHATWG) i `lychee` lub `linkinator` (martwe odnośniki).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `html-validate` · danaco-id-1084 · plik `references/formaty-fix-i-integracja-ci.md`
