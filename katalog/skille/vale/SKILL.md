---
name: vale
description: Sprawdza styl, terminologię i jakość prozy w dokumentacji (Markdown, AsciiDoc, reStructuredText, HTML) według reguł zapisanych w plikach YAML — nie ortografię pojedynczych słów (do tego `typos`/`hunspell`), tylko wzorce typu strona bierna, słowa-wypełniacze, zakazane sformułowania, wymagana terminologia marki, zbyt długie zdania. Sięgaj po ten skill, gdy trzeba wymusić spójny głos marki i słownik terminów w dokumentacji Danaco (np. „agent" zamiast „agent AI", „ustawienia" zamiast „setup"), przy przeglądzie tekstu przed publikacją, oraz gdy trzeba zbudować własny, wielokrotnego użytku zestaw reguł stylu działający też na polskim tekście (reguły oparte na wzorcach `substitution`/`existence` są niezależne od języka — gotowe pakiety `write-good` i `proselint` są za to tylko angielskie).
---

# vale — linter prozy i stylu dokumentacji

## Do czego służy i mocne strony

`vale` to linter tekstu — jak `eslint` dla kodu, tylko dla prozy: reguły stylu zapisane w plikach
YAML, każda reguła to osobny, czytelny plik, który można włączać/wyłączać per katalog czy typ pliku.
Rozumie strukturę dokumentów (Markdown, AsciiDoc, reStructuredText, HTML, XML) — pomija bloki kodu,
adresy URL, YAML front matter, więc nie fałszuje alarmów na rzeczach, które nie są prozą do czytania.

Mocne strony:
- **Reguły są deklaratywne i własne** — nie trzeba pisać kodu, żeby dodać nową regułę; typ
  `substitution` (zamień X na Y), `existence` (zgłoś obecność wzorca), `occurrence` (za dużo
  powtórzeń), `consistency` (niespójny wybór między dwoma wariantami w tym samym dokumencie).
- **Niezależność od języka dla reguł własnych** — reguły oparte na wyrażeniach regularnych działają
  na dowolnym tekście, w tym polskim. Przetestowano na tym serwerze: reguła `substitution` złapała
  „agent AI", „customowy" i „setup" w polskim zdaniu i podała gotową poprawkę z własnym komunikatem
  po polsku.
- **Dwa gotowe pakiety open source na dysku** (`write-good`, `proselint`) — kontrola pisarstwa
  angielskiego (strona bierna, słowa-wypełniacze typu „very"/„really", frazesy, hiperbola). **Uwaga:
  oba pakiety są wyłącznie angielskie** — na polskim tekście reguły oparte na słowach angielskich
  (np. „was"/„is") nie znajdą nic sensownego; do polskiej prozy trzeba napisać własne reguły (patrz
  przepis 5).
- **Filtrowanie i poziomy alarmu** — `--minAlertLevel`, `--filter` pozwalają np. blokować publikację
  tylko na `error`, a `warning`/`suggestion` traktować jako informację.
- **Szybkość** — pojedynczy plik wykonywalny Go, skan pojedynczego dokumentu w ułamku sekundy.

## Kiedy NIE używać i czym zastąpić

- **Literówki pojedynczych słów** (np. „recieve") — to `typos` (angielski) albo `hunspell -d pl_PL`
  (polski). `vale` domyślnie nie ma słownika ortograficznego (choć da się dopiąć regułę `spelling`
  z własnym słownikiem — rzadko warto, bo `hunspell`/`languagetool` robią to lepiej).
  W testowanym zdaniu polskim vale nie zgłosiło błędu w słowie z literówką — to nie jego zadanie.
- **Gramatyka i odmiana polska** (przypadki, zgoda rodzaju) — `vale` nie rozumie gramatyki, tylko
  dopasowuje wzorce tekstowe. Do gramatyki polskiej: `languagetool`/`languagetool-server`.
- **Kontrola stylu kodu źródłowego** — to `eslint`/`ruff`/`stylelint`/`biome`, nie `vale` (który
  celowo pomija bloki kodu w dokumentach Markdown).
- **Jednorazowe, ad hoc sprawdzenie jednego zdania bez configu** — `vale` bez pliku `.vale.ini`
  (albo `--config`) i bez `BasedOnStyles` nic nie zrobi (zero reguł załadowanych) — zawsze potrzebny
  minimalny config, patrz przepis 1.

## Uruchamianie na serwerze Nexusa

Polecenie: `vale` (katalog `dokumenty/vale` w nowym układzie, plik wykonywalny w
`/danaco-nexus/danaco-programs/bin`, jest w `PATH`). Zweryfikowana wersja: `vale --version` →
**vale version 3.19.0**.

Pakiety stylów na dysku (`/danaco-nexus/danaco-programs/dokumenty/vale/program/styles`):
- `styles/write-good/` — 8 reguł (Cliches, E-Prime, Illusions, Passive, So, ThereIs, TooWordy, Weasel).
- `styles/proselint/` — ok. 30 reguł (Airlinese, AnimalLabels, Annotations, Apologizing, Archaisms,
  But, Cliches, CorporateSpeak, Currency, Cursing, DateCase/Midnight/Redundancy/Spacing,
  DenizenLabels, Diacritical, GenderBias, GroupTerms, Hedging, Hyperbole i inne).

Oba pakiety trzeba wskazać w `.vale.ini` przez `StylesPath` (katalog `styles/`) i `BasedOnStyles`.
Vale nie ma żadnych modeli AI ani danych zewnętrznych do pobierania — całość to statyczne pliki YAML
+ jeden plik wykonywalny, praca w pełni offline, tylko CPU, bez okna.

## Przegląd opcji istotnych w praktyce

```
vale [OPCJE] [wejście...]           # plik, kilka plików, katalog, albo `-` dla stdin
```

- `--config ŚCIEŻKA` — inny plik configu niż domyślny `.vale.ini` w katalogu bieżącym/nadrzędnym.
  Przydatne przy kilku profilach (np. `.vale-marketing.ini` z ostrzejszymi regułami niż
  `.vale-wewnetrzne.ini` do notatek roboczych).
- `--output=JSON` — pełny wynik jako JSON (do przetwarzania przez `jq` albo przez agenta).
  Domyślny `--output=line` to zwięzła tabela tekstowa do czytania przez człowieka.
- `--minAlertLevel=error|warning|suggestion` — próg wyświetlania. Przetestowano:
  `--minAlertLevel=error` na dokumencie z samymi `warning`/`suggestion` dał „0 errors, 0 warnings
  and 0 suggestions" — użyteczne jako bramka „czy blokować publikację", bo `warning`/`suggestion`
  nie wpływają wtedy na kod wyjścia.
- `--glob='*.{md,txt}'` — filtr rozszerzeń przy skanowaniu katalogu. Przetestowano na katalogu z
  plikiem `.md` i `.txt` — `--glob='*.md'` sprawdził tylko plik Markdown.
- `--filter='WYRAŻENIE'` — filtr po polu wyniku, np. `--filter='.Name == "write-good.Weasel"'`
  pokazuje tylko alerty z jednej konkretnej reguły — przydatne przy debugowaniu nowej reguły albo
  przy chwilowym wyciszeniu reszty.
- `--no-exit` — zawsze kod wyjścia 0, nawet przy błędach — do trybu „tylko informacyjnie", gdy nie
  ma blokować niczego automatycznego.
- `--ignore-syntax` — sprawdza plik linia po linii bez parsowania formatu (np. plik `.txt` bez
  struktury Markdown) — omija czasem mylące założenia parsera o strukturze dokumentu.
- `-v`, `--version` / `-h`, `--help`.

## Format pliku reguły (typ `substitution` — najbardziej praktyczny dla terminologii marki)

```yaml
# styles/Danaco/Terminologia.yml
extends: substitution
message: "Użyj '%s' zamiast '%s' (słownik terminów Danaco)."
level: error
ignorecase: true
swap:
  'agent AI': 'agent'
  'setup': 'ustawienia'
  'customowy': 'niestandardowy'
```
Przetestowano na tym serwerze na polskim zdaniu „Ten agent AI wymaga customowy setup przed pierwszym
uruchomieniem." — `vale` zwrócił trzy błędy `error` z gotową poprawką dla każdego, po polsku, kod
wyjścia 1 (bo `level: error` i domyślny próg wyświetlania obejmuje błędy). To **kluczowy wzorzec** dla
Danaco: `vale` sam nie zna polskiego, ale reguła `substitution` to zwykłe dopasowanie tekstu (z opcją
`ignorecase`), więc działa identycznie na polskim i angielskim.

Inne przydatne typy reguł: `existence` (zgłoś każde wystąpienie wzorca, bez sugerowanej poprawki —
np. zakazane słowa bez zamiennika), `occurrence` (zgłoś, gdy dany wzorzec powtarza się w dokumencie
więcej niż `max` razy — np. to samo słowo kluczowe cztery razy w jednym akapicie), `consistency`
(zgłoś niespójność, gdy dokument miesza dwa warianty tej samej rzeczy, np. „e-mail" i „email").

## Przepisy krok po kroku (przetestowane na tym serwerze)

**1. Minimalny config i pierwsze uruchomienie na angielskim tekście**
```ini
# .vale.ini
StylesPath = /danaco-nexus/danaco-programs/dokumenty/vale/program/styles
MinAlertLevel = suggestion

[*.md]
BasedOnStyles = write-good
```
```bash
vale przyklad.md
```
Wynik próby: 9 alertów (6 warning + 3 suggestion) na 2-zdaniowym akapicie ze stroną bierną i słowami-
-wypełniaczami — `vale` poprawnie znalazł `E-Prime` (użycie „is"/„was"), `Illusions`+`Weasel` (powtórzone
„very"), `TooWordy` („it was"), `Passive` (dwa zdania w stronie biernej). Kod wyjścia 0, bo
`MinAlertLevel = suggestion` nie ustawia `level: error` na żadnej regule z `write-good`.

**2. Wynik jako JSON do przetwarzania**
```bash
vale --output=JSON przyklad.md | jq '.[] | length'
```
Wynik próby: JSON z listą alertów per plik, każdy wpis z polami `Check`, `Line`, `Message`,
`Severity` — gotowe do zbudowania raportu albo do zliczenia alertów per reguła.

**3. Bramka „blokuj publikację tylko na błędach krytycznych"**
```bash
vale --minAlertLevel=error dokument.md; echo "kod: $?"
```
Wynik próby: na dokumencie z samymi `warning`/`suggestion` (żadnego `error`) polecenie zwróciło
„0 errors" i kod wyjścia 0 — bezpieczne do wpięcia w proces publikacji materiałów portalu: `error`
blokuje, `warning`/`suggestion` tylko informują.

**4. Reguła terminologii marki po polsku (`substitution`)** — patrz sekcja wyżej, pełny test z
komunikatem po polsku i kodem wyjścia 1 przy złamaniu reguły.
```bash
vale --config=.vale-danaco.ini polski.md
```

**5. Własny pakiet stylu tylko dla polskiego tekstu Danaco**
```
styles-danaco/
└── Danaco/
    └── Terminologia.yml
```
```ini
# .vale-danaco.ini
StylesPath = styles-danaco
MinAlertLevel = suggestion
[*.md]
BasedOnStyles = Danaco
```
To wzorzec do zbudowania pełnego przewodnika stylu Danaco: każda reguła to osobny plik YAML w
katalogu `Danaco/`, dodawanie nowej reguły = nowy plik, bez zmiany kodu.

**6. Filtrowanie po nazwie reguły (debugowanie jednej reguły naraz)**
```bash
vale --config=.vale.ini --filter='.Name == "write-good.Weasel"' przyklad.md
```
Wynik próby: tylko 2 alerty `Weasel` (oba wystąpienia „very"), reszta reguł wyciszona — przydatne przy
strojeniu nowej reguły bez szumu z pozostałych.

**7. Skan całego katalogu z filtrem rozszerzeń**
```bash
vale --config=.vale.ini --glob='*.md' .
```
Wynik próby: w katalogu z plikiem `.md` i `.txt` o tej samej treści, `--glob='*.md'` sprawdził tylko
plik Markdown — `.txt` pominięty mimo identycznej zawartości.

**8. Łączenie dwóch pakietów stylu naraz (angielski tekst międzynarodowy)**
```ini
[*.md]
BasedOnStyles = write-good, proselint
```
Daje szerszy zestaw reguł (styl + pisarstwo) na raz — dla treści, które mają iść po angielsku (np.
strona produktowa dla klientów zagranicznych), zanim trafią do tłumaczenia.

**9. Reguła `existence` — zakaz konkretnych sformułowań bez zamiennika**
```yaml
extends: existence
message: "Unikaj obietnic bez pokrycia: '%s'."
level: warning
ignorecase: true
tokens:
  - 'gwarantujemy 100%'
  - 'zawsze działa bezbłędnie'
```
Przydatne do reguł prawnych/marketingowych („nieuzasadnione twierdzenia" z przeglądu marki) —
`existence` zgłasza samo wystąpienie, bez sugerowania konkretnej poprawki (bo nie ma jednej dobrej).

**10. Reguła `occurrence` — za dużo powtórzeń tego samego słowa**
```yaml
extends: occurrence
message: "Słowo '%s' powtórzone %d razy — rozważ synonimy."
level: suggestion
scope: paragraph
ignorecase: true
max: 3
token: '\bagent\b'
```
Kontroluje monotonię tekstu (jedno słowo kluczowe użyte zbyt wiele razy w jednym akapicie) — dobre
dla dłuższych materiałów portalu.

**11. `--no-exit` do trybu czysto informacyjnego (bez blokowania procesu)**
```bash
vale --no-exit --config=.vale.ini katalog_dokumentacji/
```
Kod wyjścia zawsze 0, niezależnie od liczby i wagi alertów — użyj w krokach, które tylko mają
wypisać raport (np. do logu agenta), a nie przerwać dalszy proces.

**12. Sprawdzenie tylko zmienionych plików w gicie (wzorzec analogiczny do `typos`)**
```bash
git diff --name-only --diff-filter=ACMR -- '*.md' | xargs -r vale --config=.vale.ini --output=JSON \
  | jq -s 'add'
```
Sprawdza tylko zmienione pliki Markdown w danym commicie/PR zamiast całej dokumentacji za każdym
razem — szybsze w dużym repo (skala projektów www Danaco: 200+ podstron).

**13. Pakiet stylu „TypografiaPL” – polska typografia i kolokwializmy (sprawdzone 01.10.2026)**

Gotowe reguły w skillu: `/danaco-nexus/danaco-programs/katalog/skille/vale/references/TypografiaPL/` – `Pauza.yml`
(dywiz ze spacjami → półpauza), `Cudzyslow.yml` (`"…"` → `„…”`), `Spacje.yml` (podwójna spacja, błąd),
`Kolokwializmy.yml` (substitution: „w każdym bądź razie”, „ilość osób”, „w/w”, „póki co”).
```bash
mkdir -p styles && cp -r /danaco-nexus/danaco-programs/katalog/skille/vale/references/TypografiaPL styles/
printf 'StylesPath = styles\nMinAlertLevel = suggestion\n[*.md]\nBasedOnStyles = TypografiaPL\n' > .vale.ini
vale --output=line tekst.md          # 0,013 s, kod 1
# tekst.md:3:1:TypografiaPL.Kolokwializmy:Napisz „w każdym razie” zamiast „W każdym bądź razie”.
# tekst.md:3:37:TypografiaPL.Spacje:Podwójna spacja.
# tekst.md:3:57:TypografiaPL.Pauza:Użyj półpauzy „–” zamiast dywizu ze spacjami.
# tekst.md:4:1:TypografiaPL.Kolokwializmy:Napisz „liczba osób” zamiast „Ilość osób”.
# tekst.md:4:48:TypografiaPL.Cudzyslow:Polskie cudzysłowy: „tekst”, nie "tekst".
```
```yaml
# Pauza.yml – wzorzec reguły typu existence z dosłownym ciągiem
extends: existence
message: "Użyj półpauzy „–” zamiast dywizu ze spacjami."
level: warning
nonword: true
tokens:
  - ' - '
```
W regule `substitution` kolejność w komunikacie to **najpierw zamiennik, potem znalezisko**
(`message: "Napisz „%s” zamiast „%s”."`) – pierwsza wersja z odwrotną kolejnością dawała mylące
„Zamiast »w każdym razie« napisz »W każdym bądź razie«”. `nonword: true` – wzorzec dopasowuje znaki,
nie całe słowa (potrzebne dla spacji, dywizów, cudzysłowów). Blok kodu Markdown (```` ``` ````) jest
pomijany automatycznie – `echo "kod - nie sprawdzaj"` nie dał alertu.

**14. Pisownia polska: Vale tylko częściowo – używaj hunspella**
```yaml
# Pisownia.yml – reguła spelling z polskim słownikiem
extends: spelling
message: "Nieznane słowo: „%s”."
dicpath: /ścieżka/slowniki          # słownik w UTF-8 (patrz niżej)
dictionaries: [pl_PL]
```
Próby: (1) słownik systemowy `/usr/share/hunspell/pl_PL.aff` jest w **ISO-8859-2** – Vale kończy się
`E201:unable to compile [^dsz]n��$`; po konwersji (`iconv -f ISO-8859-2 -t UTF-8` obu plików i zmianie
`SET ISO8859-2` na `SET UTF-8`) reguła działa, ale (2) **wykrywa tylko słowa bez polskich liter**
(„Kozystamy”, „materialow”), a „Kożystamy” i „ksiązek” przechodzą bez uwag, (3) każde uruchomienie z
regułą pisowni trwa **7,7 s** (wczytanie słownika) zamiast 0,013 s. Pisownię sprawdzaj więc osobno:
```bash
hunspell -d /usr/share/hunspell/pl_PL -l < tekst.md      # Kożystamy / ksiązek
aspell --lang=pl list < tekst.md                         # to samo (skill aspell)
```

**15. Wyłączanie reguł w tekście (cytaty, nazwy własne, przykłady błędów)**
```markdown
<!-- vale TypografiaPL.Pauza = NO -->
Cytat - zostawiamy.
<!-- vale TypografiaPL.Pauza = YES -->

<!-- vale off -->
Całość  - wyłączona.
<!-- vale on -->
```
Z czterech linii z dywizem alert dał tylko pierwszy, zwykły akapit (`kom.md:1:6`). Komentarze HTML są
niewidoczne po renderowaniu Markdown, a wyjątek jest jawny w źródle – lepsze niż obniżanie poziomu
reguły dla całego projektu.

**16. Vale w bramce dokumentacji (lefthook, CI)**
```yaml
# fragment lefthook.yml
pre-commit:
  jobs:
    - name: proza
      glob: "*.{md,mdx,txt}"
      run: vale --minAlertLevel=error {staged_files}
```
```bash
vale --output=JSON tekst.md | jq '[.[]|.[]] | length'      # 5 – liczba alertów do raportu
vale --minAlertLevel=error docs/                           # kod 1 tylko przy błędach
# sprawdzone: z 5 alertów tekstu testowego został jeden – tekst.md:3:37:TypografiaPL.Spacje:Podwójna spacja.
```
W bramce commitów zostaw tylko `error` (szybko, mało szumu), ostrzeżenia (`warning`) – w przeglądzie
redakcyjnym i raporcie. Reguły pisowni (7,7 s) nie wpinaj w każdy commit – uruchamiaj `hunspell -l` na
zmienionych plikach albo raz przed publikacją.

## Jakość, wydajność, limity i pułapki

- **Czas**: pakiet reguł typu `existence`/`substitution` – 0,013 s na plik; reguła `spelling` z polskim
  słownikiem – 7,7 s na każde uruchomienie (wczytanie i kompilacja słownika), niezależnie od długości tekstu.
- **Słowniki systemowe w ISO-8859-2** (`/usr/share/hunspell/pl_PL.*`) – Vale wymaga UTF-8 (przepis 14);
  hunspell i aspell czytają je bez konwersji.

- **Pakiety gotowe są tylko angielskie.** Największa pułapka: uruchomienie `write-good`/`proselint`
  na polskim tekście da fałszywe poczucie bezpieczeństwa („0 alertów") — bo reguły szukają
  angielskich słów, których po prostu nie ma. Dla polskiej dokumentacji Danaco **zawsze** dopisz
  własny pakiet reguł (`substitution`/`existence`/`occurrence`/`consistency`) albo traktuj
  `write-good`/`proselint` wyłącznie jako narzędzie do treści anglojęzycznych.
- **Brak configu = brak wyniku, nie błąd.** Uruchomienie `vale plik.md` bez żadnego `.vale.ini` w
  drzewie katalogów nie zgłasza błędu — po prostu nic nie sprawdza (zero załadowanych reguł). Zawsze
  sprawdzaj, czy plik configu faktycznie się znalazł (np. przez celowy błąd w ścieżce `StylesPath`
  i obserwację komunikatu).
- **Wydajność**: pojedynczy skan pliku to ułamek sekundy — nie wymaga `nice`/`ionice` z zasad
  ZLECENIA (lekki program, nie model AI).
- **Kod wyjścia zależy od `level` reguł, nie od samej ich liczby** — dokument z 20 alertami typu
  `suggestion` zwróci 0, dokument z 1 alertem `error` zwróci 1. Projektując bramkę publikacji, dobierz
  `level` reguł świadomie (co naprawdę ma blokować, a co tylko doradzać).
- **`ignorecase` domyślnie `false`** w regułach `substitution`/`existence` — bez jawnego
  `ignorecase: true` reguła terminologii nie złapie wariantu z wielkiej litery na początku zdania.

## Łączenie z innymi programami i weryfikacja wyniku

- **Z `typos`**: `typos` łapie literówki pojedynczych angielskich słów, `vale` pilnuje stylu i
  terminologii na poziomie zdania/dokumentu — uruchamiaj oba w pełnym przeglądzie tekstu.
- **Z `hunspell`/`languagetool`**: ortografia i gramatyka polska — `vale` ich nie zastępuje.
- **Z `git`**: wzorzec z przepisu 12 — sprawdzanie tylko zmienionych plików w PR.
- **Z `jq`**: `--output=JSON` + `jq` do agregacji wyników w raport (np. liczba alertów per reguła,
  per plik, do rankingu „które strony wymagają poprawek przed publikacją").
- **Weryfikacja wyniku**: po dodaniu nowej reguły zawsze testuj ją najpierw `--filter` na małym
  przykładzie z celowym złamaniem i celowym poprawnym zdaniem obok — potwierdź, że reguła łapie
  jedno, a nie drugie (fałszywe pozytywy są łatwe przy niedopracowanym wyrażeniu regularnym).

## Checklista

- [ ] `.vale.ini` w repozytorium, `StylesPath` z pakietami w repozytorium (np. `styles/TypografiaPL`,
      `styles/Danaco` z terminologią marki), osobne sekcje dla `*.md`, `*.txt`, `*.html`.
- [ ] Poziomy: `error` blokuje (spacje, zakazane słowa), `warning` – do poprawy przy redakcji, `suggestion` – informacyjnie.
- [ ] Komunikaty reguł po polsku, z podaniem poprawnej formy; `substitution` w kolejności „zamiennik, znalezisko”.
- [ ] Pisownia osobno (`hunspell`/`aspell` z `pl_PL`), nie regułą `spelling` Vale (pomija słowa z polskimi
      literami).
- [ ] Pakiet stylu wersjonowany razem z dokumentacją; zmiana reguły = przegląd wszystkich dokumentów.
- [ ] Wyjątki w tekście komentarzami `<!-- vale … -->`, nie przez wyłączanie reguł globalnie.
- [ ] W CI `--output=JSON` jako artefakt; kod wyjścia 1 = alerty na poziomie progu, 2 = błąd konfiguracji/reguły.

## Ścieżka nauki

1. Przepisy 1–3 – pierwsza konfiguracja, wynik JSON, bramka.
2. Przepisy 4–5, 9–10, 13 – reguły po polsku: terminologia, zakazy, powtórzenia, typografia.
3. Przepisy 6–8, 11–12, 15 – filtrowanie, katalogi, pakiety, tryb informacyjny, wyjątki w tekście.
4. Przepisy 14, 16 – pisownia i bramka w hookach/CI.

Zasada: Vale pilnuje tego, co da się opisać regułą (terminologia, typografia, zakazane zwroty);
styl, ton i poprawność merytoryczną ocenia redaktor – raport Vale to lista kandydatów, nie wyrok.

## Licencja

`vale` — licencja MIT, open source, bez ograniczeń komercyjnych. Pakiety stylów na dysku:
`write-good` — MIT; `proselint` — BSD-3-Clause. Żaden komponent nie jest modelem AI (statyczne
reguły YAML + silnik Go) — brak ograniczeń licencyjnych do zaznaczania klientowi poza standardowymi
notami open source w stopce projektu, jeśli wymagana.
