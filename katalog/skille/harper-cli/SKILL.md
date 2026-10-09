---
name: harper-cli
description: "harper-cli — bardzo szybki, w pełni offline'owy kontroler gramatyki, stylu i pisowni tekstów ANGIELSKICH (Markdown i zwykły tekst), z bogatym słownikiem (134 804 hasła), pełną analizą gramatyczną tokenów i setkami nazwanych reguł stylistycznych. Sięgaj po ten skill, gdy pada „sprawdź gramatykę/pisownię tekstu angielskiego\", „popraw tekst marketingowy po angielsku przed publikacją\", „zweryfikuj dokumentację techniczną angielską\", „szybki lint tekstu angielskiego bez sieci\" — WYŁĄCZNIE dla tekstów angielskich (do polskiego służą inne narzędzia, patrz sekcja 1); w odróżnieniu od cięższego, wielojęzycznego `languagetool`, harper-cli jest znacznie szybszy, ale sprawdza tylko angielski."
license: Harper — licencja Apache License 2.0. Użycie komercyjne bez ograniczeń.
---

# harper-cli — korekta tekstów angielskich: kiedy wystarczy, kiedy nie

`harper-cli` 2.11.0 (`/danaco-nexus/danaco-programs/bin/harper-cli`, binarium Rust, słownik wbudowany, bez sieci)
to wiersz poleceń silnika Harper — tego samego, który działa jako `harper-ls` w edytorach. Ma 892
nazwane reguły, dialekty angielskiego i słownik użytkownika. Jest szybki, ale wykrywa **tylko część**
błędów — ten skill mówi, które, i jak go łączyć z LanguageTool, żeby korekta była kompletna.

Sprawdzone 02.10.2026 na danaco-nexus: 20 zdań z typowymi błędami Polaków i nie-natywnych autorów
oraz 10 poprawnych zdań technicznych (pliki próbne w `$TMPDIR`).

## 1. Kiedy harper, kiedy LanguageTool, kiedy człowiek

| Sytuacja | Narzędzie |
|---|---|
| tekst polski | **nie harper** — na zdaniu „Zażółć gęślą jaźń…” zgłasza 5 bezsensownych błędów; użyj `languagetool` (pl-PL), `narzedzia-jezykowe-pl` |
| szybki lint dokumentacji/README w CI, setki plików | harper (64 200 słów w 4,5 s) |
| tekst angielski do publikacji (strona, oferta, artykuł) | **harper + LanguageTool** — wykrywają różne błędy (tabela niżej) |
| ton, rejestr, jasność, terminologia firmy | `vale` z przewodnikiem stylu albo redakcja modelem językowym; harper tego nie ocenia |
| umowa, tekst prawny | korektor natywny — automaty nie oceniają znaczenia |

**Zmierzone pokrycie** (20 zdań, każde z co najmniej jednym błędem):

| Błąd | harper | LanguageTool en-US (:8010) |
|---|---|---|
| recieve, alot (pisownia) | tak (alot jako `OpenCompounds`) | tak |
| Their going → They're | **tak** | nie |
| it's/its, the the | tak | tak |
| He don't, a important, could of, then/than, loose/lose, discuss about, more faster, affect/effect | tak | tak |
| less people → fewer | nie | **tak** |
| The results was | nie | **tak** |
| I am agree, between you and I | nie | **tak** |
| Your welcome, suggested him to, please advice, each … have | nie | nie |
| zdania z błędem wykryte | **13/20** | **15/20** |
| łącznie (suma obu) | **17/20** | |

Wniosek: harper sam znajduje ok. dwóch trzecich błędów; z LanguageTool — 85%. Błędy semantyczne
(your/you're w zwrotach, advice/advise, konstrukcje kalkowane z polskiego „suggest him to”)
przechodzą przez oba — dlatego tekst do publikacji przeczytaj jeszcze raz pod tym kątem (lista
w sekcji 4).

## 2. Polecenia

```bash
harper-cli lint PLIK.md                         # pełny raport z kontekstem; kod 1 przy błędach
harper-cli lint --format compact --quiet PLIK   # jeden wiersz na błąd: plik:wiersz:kol: Rodzaj::Reguła: komunikat
harper-cli lint --format json --quiet PLIK      # [{file, lint_count, lints:[{rule, kind, line, column, message, suggestions, matched_text}]}]
harper-cli lint -c PLIK                         # liczba błędów i statystyka reguł
echo "tekst" | harper-cli lint                  # ze stdin; można też podać tekst jako argument
```

Najważniejsze opcje `lint` (sprawdzone):
- `-d, --dialect us|uk|au|ca|in` — domyślnie `us` (nieznany dialekt → `Error: Invalid dialect`). Dla klientów z UE pisz brytyjskim:
  sprawdzone — `colour`, `finalised`, `organised`, `programme`, `visualise` to 5 błędów w `us`,
  0 w `uk`. Najpierw ustal z klientem wariant, potem lintuj — mieszanie wariantów to błąd.
- `-u, --user-dict-path PLIK` — słownik użytkownika (jedno słowo w wierszu). Domyślna ścieżka
  `~/.config/harper-ls/dictionary.txt` jest w katalogu domowym zamkniętym do zapisu — trzymaj słownik
  w projekcie i podawaj `-u`.
- `--ignore Reguła` / `--only Reguła` — wyłączenie albo zawężenie reguł (nazwy z `harper-cli config`
  albo z wyniku compact, np. `ExpandTimeShorthands`).
- `-o` — nie usuwaj nakładających się zgłoszeń (domyślnie 17 → 14 po scaleniu).
- `--no-color` — bez kodów ANSI (do `grep`).

Kod wyjścia: 0 — brak błędów, 1 — są błędy. Przy `| head` na `config`/`words` Rust zgłasza
„failed printing to stdout: Broken pipe” — to kosmetyka, nie błąd danych.

Narzędzia pomocnicze: `config` (892 reguły z opisem i wartością domyślną — wyszukiwanie:
`harper-cli config | jq -r 'with_entries(select(.value.description|test("comma";"i")))|keys[]'`
→ np. `CommaFixes`, `DiscourseMarkers`),
`metadata SŁOWO` (`null` = słowa nie ma w słowniku), `forms SŁOWO`, `mine-words PLIK` (częstość
słów — szybka kontrola powtórzeń), `parse` (tokeny z częściami mowy, JSON).

## 3. Fałszywe trafienia i jak je usunąć

Na 10 poprawnych zdaniach technicznych (`us`) harper zgłosił 17 błędów, z czego żaden nie był
prawdziwy:
- nazwy własne i akronimy: Danaco, CD, pnpm, OAuth2, PKCE, Kraków, p95, SEPA → **słownik projektu**;
- `ms` → „milliseconds” (`ExpandTimeShorthands`) — w tekście technicznym skrót jest poprawny →
  `--ignore ExpandTimeShorthands`;
- `npm ci` w `.txt` → `ci` jako literówka; w pliku `.md` w `` `…` `` — pomijany (Markdown jest
  parsowany, kod w backtickach i blokach kodu nie jest sprawdzany). Lintuj Markdown jako `.md`.
- pisownia brytyjska w trybie `us` → `-d uk`.

Po tych trzech zmianach: 0 zgłoszeń, kod 0 (sprawdzone):
```bash
printf 'Danaco\nCD\npnpm\nOAuth2\nPKCE\nKraków\np95\nSEPA\n' > slownik-en.txt
harper-cli lint --format compact --quiet -d uk -u slownik-en.txt --ignore ExpandTimeShorthands czysty.md
```

Zasada: słownik projektu dopisuj tylko nazwami, które są poprawne (marki, produkty, akronimy). Nie
dopisuj słowa tylko dlatego, że lint go nie zna — sprawdź pisownię u źródła (strona producenta).

## 4. Przepis — korekta tekstu angielskiego do publikacji

1. Ustal wariant (`us`/`uk`) i zapisz go w projekcie.
2. Harper, wynik do pliku:
   `harper-cli lint --format json --quiet -d uk -u slownik-en.txt tekst.md > "$TMPDIR/harper.json"`.
3. LanguageTool (usługa na 127.0.0.1:8010 lub skill `languagetool`):
   `curl -s --data-urlencode "text@tekst.md" -d language=en-GB http://127.0.0.1:8010/v2/check > "$TMPDIR/lt.json"`.
4. Zestaw oba wyniki według wiersza; każde zgłoszenie rozstrzygnij: popraw, zignoruj (uzasadnij),
   dopisz do słownika projektu.
5. Przeczytaj tekst pod kątem błędów, których automaty nie łapią (sprawdzone wyżej):
   your/you're, its/it's w zwrotach, advice (rzeczownik) / advise (czasownik), suggest + bezokolicznik
   (popr.: *suggested that he use*), each/every + liczba pojedyncza, kalki z polskiego
   (*I am agree*, *discuss about*, *on the photo*), rodzajniki przed rzeczownikami policzalnymi.
6. Ponowny lint harper do zera zgłoszeń albo z listą świadomie pozostawionych.

**Kryterium jakości:** po korekcie 0 zgłoszeń harper (z udokumentowanymi wyjątkami w słowniku i
`--ignore`), 0 zgłoszeń LanguageTool kategorii GRAMMAR, TYPOS i CONFUSED_WORDS (`jq -r '.matches[].rule.category.id'`), spójny wariant pisowni. Liczba
zgłoszeń przed/po w raporcie dla klienta.

## 5. Przepis — bramka w CI dla dokumentacji

```bash
find docs -name '*.md' -print0 | xargs -0 harper-cli lint --format compact --quiet -d us \
  -u docs/slownik-en.txt --ignore ExpandTimeShorthands > "$TMPDIR/harper.txt" || {
  echo "Błędy językowe: $(wc -l < "$TMPDIR/harper.txt")"; cat "$TMPDIR/harper.txt"; exit 1; }
```
Wydajność: 20 zdań — 0,33 s, 64 200 słów — 4,5 s (jeden proces). Przy dużym repozytorium lintuj
tylko zmienione pliki (`git diff --name-only -- '*.md'`).

## 6. Typowe błędy użycia

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki błędów pisowni w poprawnym tekście | zły dialekt albo brak słownika projektu | `-d uk`, `-u slownik.txt` |
| bezsensowne zgłoszenia w tekście polskim | harper zna tylko angielski | LanguageTool `pl-PL` |
| kod w tekście zgłaszany jako literówki | lintowany plik `.txt` | lintuj jako `.md`, kod w backtickach |
| „No lints found”, a tekst ma błędy | harper nie ma reguły na ten typ błędu | LanguageTool + lektura (sekcja 4) |
| zapis słownika do `~/.config` się nie udaje | `~` zamknięte do zapisu | słownik w projekcie, `-u` |
| kody ANSI w pliku wynikowym | domyślne kolorowanie | `--no-color` lub `--format compact/json` |

## 7. Łączenie z innymi programami

- `languagetool` (skill) — drugi kontroler, także dla polskiego.
- `vale` — przewodnik stylu (terminologia, zakazane słowa, długość zdań).
- `pandoc` — tekst z DOCX/HTML do Markdown przed lintem: `pandoc oferta.docx -t gfm -o oferta.md`.
- `jq` — przetwarzanie wyniku JSON; `harper-ls` — ten sam silnik w edytorze.

Licencja: Apache-2.0, użycie komercyjne bez ograniczeń.
