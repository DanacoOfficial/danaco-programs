---
name: repomix
description: Pakuje całe repozytorium albo dowolny katalog kodu do JEDNEGO pliku (XML, Markdown, JSON albo zwykły tekst) gotowego jako kontekst dla modelu językowego — respektuje .gitignore, wyklucza sekrety, liczy tokeny, potrafi kompresować treść do samych sygnatur. Sięgaj po ten skill, gdy agent sam potrzebuje ogarnąć CAŁY projekt klienta naraz przed analizą/refaktoryzacją/code review, albo gdy trzeba przygotować jeden plik z kodem do przekazania dalej (innemu zadaniu agenta, do wklejenia, do audytu) — to narzędzie zaprojektowane dokładnie pod ten cel, nie ręczne `find`+`cat`.
license: MIT — bez ograniczeń użycia komercyjnego.
---

# repomix — pakowanie repozytorium do jednego pliku dla modelu

## 1. Do czego służy i kiedy sięgać

`repomix` (Node.js, pakiet npm) rozwiązuje powtarzalny problem pracy agentowej: żeby model językowy
mógł sensownie ocenić/zrefaktoryzować/przejrzeć CAŁY projekt, trzeba mu dać cały istotny kod naraz, w
jednym, uporządkowanym dokumencie — nie dziesiątki osobnych odczytów plików. `repomix` robi dokładnie
to: przechodzi drzewo katalogów, respektuje `.gitignore` i własne wzorce wykluczeń, skanuje pod kątem
oczywistych sekretów, liczy tokeny dla wybranego tokenizera modelu, i składa wszystko w jeden plik
XML/Markdown/JSON/tekst ze spisem treści, podsumowaniem i strukturą katalogów na początku.

**Mocne strony:**
- Poszanowanie `.gitignore` "z pudełka" — nie trzeba ręcznie wykluczać `node_modules/`, `.git/`,
  katalogów budowania (potwierdzone testem, przepis 6.1).
- **Wbudowany skaner bezpieczeństwa** (`Security Check`) ostrzegający o plikach wyglądających na
  sekrety, zanim trafią do wyniku (choć nie jest niezawodny — patrz pułapka w sekcji 7).
- `--compress` — ekstrakcja samych sygnatur (klasy, funkcje, interfejsy) przez Tree-sitter zamiast
  pełnej treści, gdy liczy się zmieszczenie w limicie kontekstu bardziej niż pełna treść.
- Liczenie tokenów dla wybranego tokenizera (`o200k_base` dla GPT-4o, `cl100k_base` i inne) oraz
  twardy próg `--token-budget` przerywający pakowanie kodem błędu, gdy wynik przekroczy limit —
  gotowa bramka przed przekroczeniem okna kontekstu.
- Działa identycznie na repozytorium git i na zwykłym katalogu bez `.git` (przepis 6.9).

**Kiedy NIE używać i czym zastąpić:**
- Potrzebne tylko surowe **statystyki** (liczba linii/języków), nie treść plików — `scc`,
  szybsze i bez generowania dużego pliku wynikowego.
- Bardzo mały, wybrany zestaw plików (2–3 pliki) do jednego, konkretnego pytania — zwykłe `cat`/Read
  jest prostsze i szybsze niż uruchamianie całego narzędzia.
- Graf zależności między modułami (kto importuje kogo) zamiast płaskiego zrzutu treści — `madge`/
  `depcruise`/`pydeps` (per język) dają lepszy obraz struktury.
- Repozytorium przekraczające limity `run_program` piaskownicy (200 000 znaków plików tekstowych) —
  trzeba dzielić na części przez `--include`/podkatalogi, jedno pełne pakowanie się nie zmieści.

## 2. Uruchamianie na serwerze Danaco i warunki pracy agenta

```
repomix --version
# 1.18.1
```

Polecenie `repomix` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/repomix`, pakiet npm zainstalowany
globalnie w `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/repomix`. Agent Danaco uruchamia go przez
`run_program` w piaskownicy zadania — **katalog roboczy zadania to naturalne miejsce na projekt
klienta do spakowania** (pliki wracają jako wynik zadania, znikają po jego zakończeniu razem z
piaskownicą). Sieć przez pośrednika `127.0.0.1:3128` na portach 80/443 ma znaczenie WYŁĄCZNIE dla
trybu `--remote URL` (klonowanie zdalnego repozytorium przed spakowaniem) — `git`, którego repomix
używa wewnętrznie do klonowania, honoruje zmienne `http_proxy`/`https_proxy`; zwykłe pakowanie
lokalnego katalogu nie dotyka sieci w ogóle. Program pracuje bez okna, wyłącznie na CPU, kończy
działanie po zapisaniu wyniku — dla projektów rzędu pojedynczych/kilkudziesięciu plików to ułamek
sekundy (przepisy niżej), dla bardzo dużych repozytoriów może rosnąć, ale nie jest to operacja
"ciężka" w rozumieniu wymagającym `flock`/`nice`.

**Ważne ograniczenie piaskownicy do uwzględnienia:** wynikowy plik może być duży — `pliki_tekstowe`
`run_program` mają łączny limit 200 000 znaków, a samego wyjścia programu (log postępu) wraca tylko
ostatnie 6000 znaków. Zawsze zapisuj wynik do PLIKU (`-o wynik.xml`), nigdy nie polegaj na `--stdout`
w piaskownicy, jeśli projekt jest choćby średniej wielkości — sam log paska postępu repomix (emoji,
liczniki plików) już zajmuje sporo z tych 6000 znaków widocznego wyjścia.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-o`/`--output PLIK` | plik wynikowy (domyślnie `repomix-output.xml`); `-` dla stdout |
| `--style xml\|markdown\|json\|plain` | format wynikowy (domyślnie `xml`) |
| `--compress` | ekstrakcja sygnatur (Tree-sitter) zamiast pełnej treści plików |
| `--include WZORCE` | pakuj TYLKO pliki pasujące do wzorców glob (przecinek jako separator) |
| `-i`/`--ignore WZORCE` | dodatkowe wzorce wykluczeń ponad `.gitignore` i domyślne (`node_modules` itd.) |
| `--no-gitignore` | wyłącza poszanowanie `.gitignore` projektu |
| `--no-default-patterns` | wyłącza wbudowane wykluczenia (`node_modules`, `.git`, katalogi budowania) |
| `--remote URL` / `--remote-branch NAZWA` | sklonuj i spakuj zdalne repozytorium zamiast lokalnego katalogu |
| `--token-count-encoding NAZWA` | tokenizer do liczenia tokenów (`o200k_base`, `cl100k_base` i inne) |
| `--token-budget N` | **kod błędu**, gdy wynik przekroczy N tokenów — bramka przed przepełnieniem kontekstu |
| `--top-files-len N` | ile największych (wg tokenów) plików pokazać w podsumowaniu |
| `-c`/`--config PLIK` | własny plik konfiguracyjny zamiast domyślnego `repomix.config.json` |
| `--no-security-check` | wyłącza wbudowany skaner sekretów (przyspiesza, ale wyłącza ochronę) |
| `--remove-comments`, `--remove-empty-lines` | dodatkowa redukcja rozmiaru wyniku |
| `--split-output ROZMIAR` | dzieli duży wynik na kilka ponumerowanych plików (np. `500kb`, `2mb`) |
| `-w`/`--watch` | tryb ciągły — przepakowuje przy każdej zmianie pliku (do pracy interaktywnej, nie do jednorazowego zadania agenta) |

## 4. Przepisy krok po kroku (przetestowane na serwerze Danaco)

Próby w `~/tmp/skille-proby/repomix/projekt/` — mały przykładowy projekt: `src/main.py`,
`src/util.py`, `.gitignore` (wykluczający `node_modules/`, `*.log`, `sekret.env`), oraz faktyczne
pliki `sekret.env`, `node_modules/fake/plik.js`, `debug.log` do sprawdzenia, czy rzeczywiście
zostają wykluczone.

### 4.1 Podstawowe pakowanie do XML
```
repomix --style xml -o wynik.xml projekt
```
**Wynik próby:** 0,55 s, `wynik.xml` 1967 B, `Total Files: 3` (tylko `src/main.py`, `src/util.py`,
`.gitignore` — `sekret.env`, `node_modules/fake/plik.js` i `debug.log` POPRAWNIE pominięte zgodnie z
`.gitignore`), `Total Tokens: 437`, sekcja `Security Check: ✔ No suspicious files detected`.

### 4.2 Weryfikacja, że sekrety naprawdę nie wyciekły (właściwy sposób sprawdzenia)
```bash
grep -c '<file path="sekret.env">' wynik.xml
```
**Wynik próby:** `0` — potwierdzone, że plik `sekret.env` NIE jest częścią spakowanej treści. **Ważna
pułapka metodologiczna wykryta w tej sesji:** naiwne `grep -c sekret wynik.xml` daje `1` i wygląda na
wyciek, ale w rzeczywistości to dopasowanie do treści pliku `.gitignore`, który SAM w sobie zawiera
literalny tekst `sekret.env` jako wzorzec wykluczenia (`.gitignore` jest zwykłym, niewykluczonym
plikiem tekstowym w wyniku). **Zawsze sprawdzaj obecność znacznika `<file path="...">` z dokładną
nazwą, nie samego słowa** — inaczej dostaniesz fałszywy alarm o wycieku, którego nie ma.

### 4.3 Pakowanie do Markdown i porównanie z XML
```
repomix --style markdown -o wynik.md projekt
```
**Wynik próby:** 0,39 s, `wynik.md` 1811 B (nieco mniej niż XML 1967 B dla tej samej treści — mniejszy
narzut znaczników). Wybór formatu zależy od odbiorcy: XML dla modeli preferujących ustrukturyzowane
znaczniki, Markdown dla czytelności przy ręcznym przeglądzie przez człowieka.

### 4.4 `--compress` — kiedy pomaga, a kiedy nie
```
repomix --style xml --compress -o wynik_compress.xml projekt
```
**Wynik próby:** 0,41 s, `wynik_compress.xml` **2084 B** — WIĘKSZY niż niescompresowany `wynik.xml`
(1967 B)! Na tak małym projekcie narzut samej analizy Tree-sitter i dodatkowych metadanych przewyższa
oszczędność z usunięcia treści funkcji. **`--compress` opłaca się dopiero przy większych, realnych
projektach** (dziesiątki/setki plików) — na garstce małych plików testowych efekt bywa odwrotny do
zamierzonego; zawsze zmierz obie wersje na rzeczywistym projekcie klienta przed założeniem, że
kompresja pomoże.

### 4.5 Wykluczanie wybranych plików ponad `.gitignore`
```
repomix --style xml --ignore "**/util.py" -o wynik_bez_util.xml projekt
```
**Wynik próby:** 0,42 s, `Total Files: 2` (bez `util.py`), potwierdzone `grep -c "def dodaj"
wynik_bez_util.xml` = 0. Przydatne do wykluczenia plików wygenerowanych/testowych bez zmiany
`.gitignore` samego projektu.

### 4.6 Pakowanie tylko wybranego podzbioru (`--include`)
```
repomix --style xml --include "**/*.py" -o wynik_tylko_py.xml projekt
```
**Wynik próby:** 0,40 s, `Total Files: 2` (oba pliki `.py`, `.gitignore` pominięty mimo że nie jest
wykluczony — bo nie pasuje do wzorca `--include`). Dobre do pakowania kodu jednego języka z
wielojęzycznego repozytorium (np. tylko backend Python, pomijając frontend JS).

### 4.7 Własny plik konfiguracyjny
```json
{"output": {"style": "markdown", "filePath": "z_configu.md"},
 "ignore": {"customPatterns": ["*.log"]}}
```
```
repomix -c repomix.config.json
```
**Wynik próby:** 0,45 s, `z_configu.md` 2141 B, `Total Files: 4` (dołączył sam plik konfiguracyjny do
wyniku, bo nie jest automatycznie wykluczony) — dobry wzorzec dla powtarzalnej konfiguracji zamiast
powtarzania tych samych długich flag w każdym wywołaniu.

### 4.8 Praca bez repozytorium git
```
repomix --style xml -o wynik_bezgit.xml bez_git
```
**Wynik próby:** 0,45 s, sukces mimo braku `.git` w katalogu `bez_git` — `1 files`, `368 tokens`.
`repomix` czyta `.gitignore` jako zwykły plik tekstowy z wzorcami, nie wymaga faktycznego
repozytorium git do działania tej funkcji (w przeciwieństwie np. do `actionlint`, patrz jego skill).

### 4.9 Ranking największych plików (`--top-files-len`)
```
repomix --style xml --top-files-len 3 -o wynik_top.xml projekt
```
**Wynik próby:** 0,39 s, sekcja `Top 3 Files by Token Count` pokazuje trzy pliki z liczbą tokenów i
udziałem procentowym w całości — szybki sposób znalezienia, który plik "kosztuje" najwięcej miejsca w
kontekście modelu, zanim zdecydujesz o `--compress`/`--ignore` na nim punktowo.

### 4.10 Potwierdzona pułapka: styl `xml` nie jest ścisłym, poprawnym XML
```bash
xmllint --noout wynik.xml
```
**Wynik próby:** błąd `Start tag expected, '<' not found` — plik zaczyna się od zdania w zwykłym
tekście ("This file is a merged representation...") PRZED pierwszym znacznikiem `<file_summary>`,
więc nie jest to dokument zgodny ze specyfikacją XML (brak deklaracji, tekst poza korzeniem). **To
celowy wybór projektowy repomix — format zoptymalizowany pod czytelność dla modelu językowego, nie
pod parsery XML.** Do sprawdzenia "czy wynik wygląda sensownie" nie używaj `xmllint`; sprawdzaj
strukturalnie: `grep -c '<file path=' wynik.xml` (liczba spakowanych plików) i porównaj z oczekiwaną.

### 4.11 Styl JSON — struktura wymaga dokładności, nie intuicji
```
repomix --style json -o wynik.json projekt
```
**Wynik próby:** 0,60 s, `Total Files: 5`. Pole `files` w wyniku to **słownik** `{"sciezka":
"tresc", ...}`, NIE tablica obiektów `{path, content}` — pierwsza, intuicyjna próba dostępu
`jq '.files[].path'` daje pusty/błędny wynik. Poprawnie: `jq '.files | keys'` (lista ścieżek),
`jq -r '.files["src/main.py"]'` (treść jednego pliku). Pełny opis pól `fileSummary`/
`directoryStructure` i uzasadnienie wyboru stylu `json` do dalszego przetwarzania programowego —
`references/style-json-i-wzorce.md`.

### 4.12 Styl `plain` — tekst czysty bez znaczników XML ani JSON
```bash
repomix --style plain -o wynik-plain.txt projekt
```
**Wynik próby:** pakowanie zakończone poprawnie (`✔ No suspicious files detected`, `Total Files: 1
files`, `Total Tokens: 373`, `Total Chars: 2236`), plik wynikowy **66 linii** — nagłówek z opisem
struktury dokumentu w zwykłym tekście (bez tagów `<file>` jak w stylu `xml` ani nawiasów JSON jak w
stylu `json`), potem treść plików oddzielona czytelnymi separatorami linii. Trzeci, ostatni z
dostępnych stylów wyjścia — najlepszy, gdy docelowy model/narzędzie ma słabszą obsługę
XML/JSON albo gdy liczy się minimalna liczba tokenów zużytych na samo znakowanie struktury.

## 5. Jakość, wydajność, limity, pułapki

- **Fałszywy alarm przy `grep` po słowie "sekret"** (przepis 4.2) — zawsze weryfikuj obecność
  znacznika `<file path="dokladna-nazwa">`, nie samego słowa.
- **`--compress` nie zawsze zmniejsza wynik** (przepis 4.4) — zmierz na prawdziwym projekcie, nie
  zakładaj korzyści z góry.
- **Styl `xml` to nie prawdziwy XML** (przepis 4.10) — nie waliduj `xmllint`, sprawdzaj strukturalnie.
- **`.gitignore` sam w sobie trafia do wyniku jako zwykły plik** (przepis 4.2) — jeśli zawiera
  wrażliwe nazwy plików (co samo w sobie bywa informacją wartą ochrony), rozważ `--ignore ".gitignore"`
  przy pakowaniu materiału, który wyjdzie poza zaufany krąg.
- **Wydajność:** wszystkie testy na małym projekcie (3–5 plików) zamknęły się w 0,4–0,6 s — czas
  dominuje narzut startu Node.js/skanowania bezpieczeństwa, nie sama wielkość projektu przy tej
  skali; dla realnych repozytoriów klienta (setki plików) spodziewaj się sekund, nie minut.
- **Limit piaskownicy:** pamiętaj o 200 000 znaków `pliki_tekstowe` łącznie w `run_program` — dla
  bardzo dużych repozytoriów dziel pakowanie przez `--include` na moduły/katalogi zamiast jednego
  pełnego przebiegu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Przed pakowaniem dużego repozytorium:** `scc` na samym katalogu, żeby oszacować skalę
  (liczbę plików/linii) i zdecydować, czy potrzebny jest podział na `--include` per moduł.
- **Po spakowaniu:** wynik trafia jako kontekst do dalszej analizy przez agenta (code review,
  refaktoryzacja, odpowiedź na pytanie o architekturę) — to jest właściwe miejsce, gdzie spakowany
  plik jest faktycznie używany, samo `repomix` tylko go przygotowuje.
- **Weryfikacja wyniku bez człowieka:** `grep -c '<file path=' wynik.xml` (liczba plików zgodna z
  oczekiwaną), `wc -c wynik.xml` (rozmiar mieszczący się w limicie zadania), sekcja `Security Check`
  we własnym logu programu jako pierwsza, szybka bramka (ale nie jedyna — patrz pułapka 4.2 o
  fałszywych alarmach w drugą stronę też: brak alarmu nie gwarantuje stuprocentowo braku wrażliwych
  danych, jeśli nie mają rozpoznawalnego przez skaner kształtu klucza/hasła).
- **`jq`** nie ma tu zastosowania (wynik to nie JSON, chyba że jawnie `--style json`) — do stylu
  `json` zamiast `xmllint`/`grep` możesz normalnie użyć `jq` do walidacji i wyciągania pól.

## 6a. Zweryfikowany przepływ i budżet tokenów

Sprawdzony na serwerze łańcuch pakowania małego projektu:
```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp
repomix -o "$TMPDIR/repomix.xml" ./projekt        # spakuj + podsumowanie
#   -> "Total Files: 3 files", "Total Tokens: 404 tokens", "Top 5 Files by Token Count"
repomix --compress -o "$TMPDIR/mini.xml" ./projekt # sama struktura (mniej tokenów)
repomix --stdout ./projekt | head                  # do potoku, bez pliku
```
Zweryfikowano: domyślny XML z podsumowaniem tokenów, `--compress` (66 linii zamiast pełnej treści),
`--stdout` (nagłówek „merged representation"). Kluczowa liczba to **Total Tokens** — repomix pakuje
repo JAKO WEJŚCIE dla modelu, więc zanim wynik trafi do `claude`/modelu, sprawdź, czy mieści się w
oknie kontekstu. Gdy nie: najpierw `--include`/`--ignore` na potrzebny podzbiór, potem `--compress`
(struktura klas/sygnatur zamiast całej treści), a dopiero na końcu dzielenie repo na części. Podsumowanie
„Top N Files by Token Count" (`--top-files-len 20`) wskazuje, które pliki najbardziej rozdymają wynik —
zwykle to wygenerowane/duże pliki danych, które warto wykluczyć `--ignore`.

## 7. Pliki tymczasowe i cache

- **Wynik pakowania (`repomix.xml`/`.md`) kieruj do `$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp` albo
  do katalogu roboczego zadania; NIGDY do `~` (0750). Spakowane repozytorium bywa duże (setki KB–MB) —
  sprzątaj po użyciu (dysk 91–92%).
- **Respektuje `.gitignore` i własne domyślne ignorowania** (`node_modules`, `.git`, pliki binarne) —
  dzięki temu wynik nie puchnie od zależności. Dodatkowo `--ignore "wzorce"` i `--include "wzorce"`
  zawężają zakres. Zweryfikowano: pakowanie katalogu pomija katalog zależności.
- **`--stdout`** pisze wynik wprost na stdout (bez pliku) — do potoku do innego narzędzia/agenta bez
  pliku pośredniego. Zweryfikowano nagłówek „merged representation".
- **Bezstanowy** — repomix nie trzyma pamięci podręcznej; każde uruchomienie czyta drzewo od nowa.
- **Uwaga na tajemnice:** spakowany plik zawiera CAŁĄ treść pakowanych plików — nie pakuj katalogów
  z sekretami (`.env`, klucze) bez `--ignore`; wynik trafiający do modelu/na zewnątrz nie może zawierać
  poświadczeń.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik ogromny, pełen zależności | nie zadziałało ignorowanie (brak `.gitignore`/git) | `--ignore "node_modules/**,dist/**"`; sprawdź `.gitignore` |
| za dużo tokenów dla okna modelu | całe repo w jednym pliku | `--compress` (sama struktura), `--include` na podzbiór, `--token-count-tree` do diagnozy |
| tajemnice (`.env`, klucze) w wyniku | repomix pakuje treść wszystkich plików | `--ignore` na pliki z sekretami PRZED pakowaniem |
| wynik nie parsuje się jako XML | znaki specjalne w treści plików | `--parsable-style` (escapuje znaki) albo `--style markdown`/`json` |
| brak numerów linii (utrudnia odwołania) | domyślnie bez numerów | `--output-show-line-numbers` |
| nie wiadomo, co zajmuje najwięcej | brak przeglądu | `--token-count-tree`/`--top-files-len 20` (największe pliki) |
| `Permission denied` przy zapisie | zapis do `~` (0750) | `-o "$TMPDIR/..."` albo `--stdout` |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; wynik tam/w projekcie, nie w `~`.
2. Zakres: `.gitignore` + `--ignore`/`--include`; nie pakuj zależności ani sekretów.
3. Budżet tokenów: `--token-count-tree`/podsumowanie („Total Tokens") — czy mieści się w oknie modelu.
4. Za duże → `--compress` (struktura), `--include` na podzbiór, albo pakuj część repo.
5. Format pod odbiorcę: `xml` (domyślny, dobry dla modeli), `markdown` (czytelny), `json` (programowo).
6. Do potoku bez pliku: `--stdout`.
7. Odwołania do kodu: `--output-show-line-numbers`.
8. Sekrety: `--ignore` na `.env`/klucze PRZED pakowaniem (wynik zawiera pełną treść plików).
9. Zdalne repo: `--remote <url>` (wymaga sieci/git; na serwerze przez pośrednika).
10. Sprzątanie dużego wyniku po użyciu (dysk 91–92%).

## 10. Ścieżka nauki

1. **Podstawa.** `repomix -o repomix.xml .` — spakuj katalog, obejrzyj podsumowanie (pliki, tokeny).
2. **Budżet tokenów.** `--token-count-tree`, „Total Tokens" — repomix służy do WEJŚCIA dla modelu, więc
   liczba tokenów decyduje, czy zmieści się w oknie.
3. **Zawężanie.** `--include`/`--ignore`, `.gitignore` — pakuj tylko to, co potrzebne (i NIC z sekretów).
4. **Kompresja.** `--compress` — sama struktura kodu (klasy, sygnatury) zamiast pełnej treści, gdy repo
   za duże na okno.
5. **Formaty.** `xml` vs `markdown` vs `json`; `--stdout` do potoku, `--output-show-line-numbers` do
   odwołań.
6. **Bezpieczeństwo.** Sekcja 7/8: wynik zawiera całą treść — świadome wykluczanie sekretów.
7. **Integracja.** Wynik jako kontekst dla `claude`/modelu; alternatywy do nawigacji po kodzie bez
   pakowania całości (LSP `typescript-language-server`, `rg`) gdy nie trzeba całego repo naraz.

## 11. Licencja

`repomix` jest na licencji **MIT** (potwierdzone polem `"license"` w `package.json` instalacji na
serwerze) — pełna swoboda użycia komercyjnego, bez ograniczeń.
