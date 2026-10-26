---
skill: vale
danaco-id: danaco-id-0468
program: vale
plik: references/pakiety-i-reguly.md
temat: "Reguły w pakietach write-good i proselint, typy reguł własnych, kilka katalogów stylów, wyłączanie reguł"
---

# Pakiety na dysku i własne reguły

Kiedy czytać ten plik: dobierasz reguły dla tekstu angielskiego, piszesz własny pakiet stylu
(terminologia, zakazane zwroty, spójność zapisu) albo łączysz kilka katalogów stylów w jednym
`.vale.ini`. Sprawdzone na Vale 3.19.0 (10.10.2026).

## Pakiety w /danaco-nexus/danaco-programs/documents/vale/program/styles

Oba działają wyłącznie dla tekstu angielskiego — na polskim tekście nie znajdą nic i dają fałszywe
„0 alertów”.

| Pakiet | Reguły |
|---|---|
| `write-good` (8) | Cliches, E-Prime (is/was), Illusions (powtórzone słowo), Passive, So, ThereIs, TooWordy, Weasel |
| `proselint` (ok. 30) | m.in. Airlinese, Annotations (pozostawione znaczniki robocze w tekście), Archaisms, Cliches, CorporateSpeak, Currency, Hedging, Hyperbole, Jargon, Needless, Nonwords, Typography, Very |

Pojedyncze reguły wyłączasz w sekcji pliku: `write-good.So = NO`.

## Typy reguł własnych

| Typ | Kiedy | Kluczowe pola |
|---|---|---|
| `substitution` | terminologia: zamień X na Y | `swap`, `ignorecase: true`, komunikat „Napisz „%s” zamiast „%s”.” (najpierw zamiennik) |
| `existence` | zakazany zwrot bez jednego zamiennika | `tokens`, `nonword: true` dla znaków (spacje, dywizy, cudzysłowy) |
| `occurrence` | zbyt wiele powtórzeń w akapicie | `scope: paragraph`, `max`, `token` |
| `consistency` | dokument miesza dwa warianty zapisu | `either: {e-mail: email}`; w komunikacie jedno `%s` |

```yaml
extends: existence
message: "Nieuzasadnione twierdzenie: „%s”."
level: error
ignorecase: true
tokens:
  - 'gwarantujemy 100%'
  - 'zawsze działa bezbłędnie'
```

Bez `ignorecase: true` reguła nie złapie wariantu z wielkiej litery na początku zdania. Nową regułę
testuj na małym pliku z jednym celowym złamaniem i jednym poprawnym zdaniem obok, a dopiero potem
na całym repozytorium.

## Kilka katalogów stylów

```ini
StylesPath = /danaco-nexus/danaco-programs/documents/vale/program/styles
StylesPath = /ścieżka/projektu/styles
MinAlertLevel = suggestion
[*.md]
BasedOnStyles = write-good, Marka
```

Powtórzony klucz `StylesPath` scala katalogi. Zapis z dwukropkiem w jednym wierszu
(`…/styles:…/styles2`) kończy się `E201 Invalid value`.

## Pisownia

Reguła `spelling` z polskim słownikiem systemowym nie nadaje się do pracy: słownik
`/usr/share/hunspell/pl_PL` jest w ISO-8859-2 (Vale zgłasza `E201`), a po konwersji do UTF-8 pomija
słowa z polskimi literami i każde uruchomienie trwa kilka sekund. Pisownię sprawdzaj
`hunspell -d pl_PL -l`, gramatykę `languagetool`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vale` · danaco-id-0468 · plik `references/pakiety-i-reguly.md`
