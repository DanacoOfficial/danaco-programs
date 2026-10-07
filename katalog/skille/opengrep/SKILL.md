---
name: opengrep
description: "Skaner wzorców błędów i podatności w kodzie źródłowym — otwarta, społecznościowa kontynuacja Semgrep (po zmianie licencji Semgrep) z tym samym silnikiem dopasowania wzorców składniowych (nie tekstowych) w kilkunastu językach, ponad tysiącem wbudowanych reguł bezpieczeństwa i możliwością pisania własnych reguł YAML. Sięgaj po ten skill przy „przeskanuj ten kod pod kątem podatności”, „znajdź to niebezpieczne wywołanie we wszystkich plikach”, „napisz regułę wykrywającą nasz własny, wewnętrzny wzorzec błędu”, „wygeneruj raport SARIF/JSON z audytu kodu”. Silnik dopasowuje strukturę kodu (AST), nie surowy tekst — jak `ast-grep`, ale z gotowym, ogromnym zestawem reguł bezpieczeństwa. Uczy też pisania i testowania reguł (opengrep test), bramki CI (--error, --baseline-commit) i wyciszeń nosemgrep."
---

# opengrep — skaner wzorców błędów i podatności (otwarta gałąź Semgrep)

## 1. Do czego służy i kiedy sięgać

`opengrep` to społecznościowy fork silnika Semgrep, powstały po zmianie licencji oryginalnego
projektu na bardziej restrykcyjną — zachowuje **ten sam silnik** dopasowania wzorców opartego o
strukturę składniową kodu (AST), tę samą składnię reguł YAML i **te same** (na dzień powstania
forka) reguły społecznościowe. To narzędzie **pierwszego wyboru** do audytu bezpieczeństwa kodu
źródłowego na tym serwerze, obok `bandit` (wąski, tylko Python) i `semgrep` (oryginalny projekt,
jeśli dostępny w innym rejestrze) — `opengrep` wyróżnia się **szerokim pokryciem językowym** jednym
narzędziem i **wolną licencją** bez ograniczeń komercyjnych oryginalnego Semgrep.

**Mocne strony:**
- Dopasowanie **strukturalne**, nie tekstowe — reguła `$VAR = "..."` dopasuje przypisanie
  dowolnego literału do dowolnej zmiennej niezależnie od formatowania/nazwy zmiennej, czego zwykły
  `grep`/regex nie potrafi w niezawodny sposób.
- **Ponad tysiąc wbudowanych reguł** (`--config auto`) obejmujących dziesiątki języków —
  potwierdzone testem: `1074 Code rules` załadowanych dla skanu pojedynczego pliku Python.
- Własne reguły w prostym YAML (`pattern`, `message`, `severity`) — do wykrywania wzorców
  specyficznych dla konwencji/architektury Danaco, niedostępnych w regułach ogólnospołecznościowych.
- Trzy formaty wyjścia (tekst czytelny, JSON, SARIF) — SARIF do integracji z narzędziami statycznej
  analizy akceptującymi ten standard (np. GitHub code scanning).

**Kiedy NIE używać i czym zastąpić:**
- Wyłącznie Python, z regułami dostrojonymi specyficznie pod ten język (severity/confidence,
  baseline w stylu tego ekosystemu) → `bandit` bywa prostszy/szybszy dla czysto pythonowego
  projektu — `opengrep`/Semgrep-owe reguły `S` w `ruff` dają tylko podzbiór.
- Dopasowanie strukturalne do **przepisywania** kodu (nie tylko wykrywania) → `ast-grep` ma
  wygodniejszy tryb `--rewrite`/interaktywnej zamiany; `opengrep` skupia się na **wykrywaniu**
  (`autofix` istnieje dla części reguł, ale to nie jego główna mocna strona).
- Analiza przepływu danych między wieloma plikami/modułami na poziomie grafu (nie pojedynczych
  wzorców) → `joern` (jeśli dostępny w innym skillu) dla głębszej analizy CPG.

## 2. Uruchamianie na serwerze Nexusa

```
$ opengrep --version
1.30.0
```

Pojedynczy plik binarny, praca bezokienna, wyłącznie CPU. **`--config auto` nie wymaga sieci** na
tym serwerze mimo nazwy „auto" (sugerującej pobieranie reguł z chmury Semgrep) — reguły są
wbudowane lokalnie w tę instalację (potwierdzone: skan zadziałał, `Scanning 1 file tracked by git`
bez żadnego opóźnienia typowego dla pobierania danych z sieci).

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Znaczenie |
|---|---|
| `opengrep scan --config auto PLIK/KATALOG` | pełny skan wbudowanym zestawem reguł dopasowanym do wykrytych języków |
| `opengrep scan --config PLIK.yml` | skan **wyłącznie** regułami z podanego pliku (własna reguła zastępuje, nie dodaje do wbudowanych) |
| `--json -o WYNIK.json` | wynik jako JSON (lista `results` z polami `check_id`, `path`, `start`/`end`, `extra.message`) |
| `--sarif -o WYNIK.sarif` | wynik jako SARIF (rozwlekły, do integracji z narzędziami akceptującymi ten standard) |
| `pattern: $VAR = "..."` (reguła YAML) | podstawowa składnia wzorca — `$VAR` dopasowuje dowolny identyfikator, `"..."` dowolną wartość tego kształtu |
| `severity: ERROR\|WARNING\|INFO` (reguła YAML) | waga własnej reguły widoczna w wyniku |
| `languages: [python, javascript, ...]` (reguła YAML) | języki, do których reguła ma zastosowanie |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `opengrep/proby/`, plik `podatny.py` z trzema celowymi problemami: `subprocess.call(...,
shell=True)`, `hashlib.md5(...)`, hasło zaszyte w kodzie.

### Przepis 1 — skan wbudowanym zestawem reguł (`--config auto`)

```
opengrep scan --config auto podatny.py
```
**Wynik potwierdzony testem:** `Scanning 1 file tracked by git with 1074 Code rules` →
`Language python: 243 rules, <multilang>: 47 rules` → `Ran 290 rules on 1 file: 1 finding` —
znaleziono **jedno** trafienie:
```
python.lang.security.audit.subprocess-shell-true.subprocess-shell-true
Found 'subprocess' function 'call' with 'shell=True'. This is dangerous...
  5┆ subprocess.call(cmd, shell=True)
```
**Ważna, potwierdzona testem obserwacja: wbudowany zestaw `auto` NIE znalazł pozostałych dwóch,
równie realnych problemów** (`hashlib.md5` — słaby hash, oraz `PASSWORD = "sekret123"` — hasło w
kodzie) w tym konkretnym, małym pliku testowym — wbudowane reguły społecznościowe są dostrojone pod
kątem unikania fałszywych trafień i mogą wymagać bardziej specyficznego kontekstu (np. użycia
`hashlib.md5` akurat w kontekście hasła, nie dowolnego użycia) niż trywialny przykład testowy.
**Wniosek: nie polegaj wyłącznie na `--config auto` przy audycie krytycznym** — uzupełnij własnymi
regułami (przepis 2) dla wzorców specyficznych dla Danaco, i nie traktuj braku trafienia jako
dowodu braku problemu.

### Przepis 2 — własna reguła YAML (wykrywa to, czego `auto` nie znalazło)

```yaml
rules:
  - id: hardcoded-password-danaco
    languages: [python]
    severity: WARNING
    message: "Haslo zaszyte w kodzie"
    pattern: $VAR = "..."
    metadata:
      category: security
```
```
opengrep scan --config moja-regula.yml podatny.py
```
**Wynik potwierdzony testem:** `Ran 1 rule on 1 file: 1 finding` →
```
hardcoded-password-danaco
Haslo zaszyte w kodzie
  10┆ PASSWORD = "sekret123"
```
Dokładnie znalazło to, czego `--config auto` nie wykrył — potwierdza wartość **własnych, prostych**
reguł dopasowanych do konkretnych, znanych wzorców ryzyka w konwencjach Danaco, jako uzupełnienie
(nie zamiennik) wbudowanego zestawu.

### Przepis 3 — wynik JSON do automatycznej bramki

```
opengrep scan --config auto --json -o wynik.json podatny.py
python3 -c "import json;d=json.load(open('wynik.json'));print(len(d['results']),'trafien')"
```
**Wynik potwierdzony testem:** `1 trafien` — struktura JSON z listą `results`, każdy wpis z
`check_id`/`path`/`start`/`end`/`extra.message`/`extra.severity` — gotowa do parsowania
programowego zamiast tekstu konsolowego (format tekstowy z ramkami Unicode, jak w przepisach 1–2,
nie jest stabilnym kontraktem między wersjami).

### Przepis 4 — wynik SARIF

```
opengrep scan --config auto --sarif -o wynik.sarif podatny.py
ls -la wynik.sarif
```
**Wynik potwierdzony testem:** plik **1 912 543 B** (blisko 2 MB) dla **jednego** trafienia w
**jednym** małym pliku — format SARIF zawiera pełne definicje **wszystkich** 290 uruchomionych
reguł (nie tylko tej, która trafiła), stąd tak duży rozmiar nawet przy minimalnym wyniku. Dla
większych projektów rozważ, czy SARIF jest faktycznie potrzebny (integracja z konkretnym
narzędziem akceptującym ten format) — do zwykłego raportu dla człowieka JSON (przepis 3) albo
zwykły tekst (przepisy 1–2) są znacznie lżejsze.

### Przepis 5 — reguła z wieloma wzorcami (pattern-either)

```yaml
rules:
  - id: niebezpieczne-funkcje-danaco
    languages: [python]
    severity: ERROR
    message: "Uzycie potencjalnie niebezpiecznej funkcji"
    pattern-either:
      - pattern: eval(...)
      - pattern: exec(...)
      - pattern: subprocess.call(..., shell=True)
```
**Wynik potwierdzony testem:** `Ran 1 rule on 1 file: 1 finding` — dopasowało `subprocess.call(cmd,
shell=True)` (trzeci wariant `pattern-either`, pozostałe dwa — `eval`/`exec` — nieobecne w tym
pliku, poprawnie niedopasowane). `pattern-either` łączy kilka alternatywnych wzorców w jedną regułę
(dopasowanie **któregokolwiek** z nich) — przydatne do zgrupowania rodziny pokrewnych,
niebezpiecznych wywołań w jedną, czytelną regułę zamiast osobnego wpisu na każdy wariant.

### Przepis 6 — potwierdzona pułapka: `pattern-not` z argumentem nazwanym nie zawsze wyklucza tak, jak oczekiwano

```yaml
rules:
  - id: md5-bez-wyjatku
    languages: [python]
    severity: WARNING
    message: "MD5 bez oznaczenia usedforsecurity=False"
    pattern: hashlib.md5(...)
    pattern-not: hashlib.md5(..., usedforsecurity=False)
```
```
opengrep scan --config regula-not.yml podatny.py      # bez wyjatku w kodzie
opengrep scan --config regula-not.yml bezpieczny.py   # KOD MA usedforsecurity=False
```
**Wynik potwierdzony testem — zaskakujący:** reguła znalazła trafienie w **obu** plikach, także w
`bezpieczny.py` zawierającym `hashlib.md5(dane.encode(), usedforsecurity=False)` — czyli
**`pattern-not` NIE wykluczył wariantu z jawnym argumentem, wbrew intencji reguły**. Przyczyna leży
w subtelnej semantyce dopasowania argumentów nazwanych przez elipsę (`...`) w połączeniu z
`pattern-not` — dopasowanie „ten sam kształt wywołania z dodatkowym argumentem” nie działa tu tak
intuicyjnie, jak sugerowałaby dokumentacja wzorców. **Wniosek dla agenta: zawsze testuj regułę na
**obu** wariantach (przypadku, który ma zostać złapany, i przypadku, który ma zostać wykluczony)
przed zaufaniem jej w produkcyjnej bramce** — reguła, która „wygląda poprawnie” w YAML, może nie
działać zgodnie z intencją dla `pattern-not` z argumentami nazwanymi; rozważ zamiast tego osobną,
jawną regułę `pattern-not: hashlib.md5(..., usedforsecurity=...)` (dopasowanie samej **obecności**
parametru `usedforsecurity` niezależnie od jego wartości) albo weryfikację przez dodatkowy krok
poza samym silnikiem wzorców.

### Przepis 7 — skan całego katalogu, nie pojedynczego pliku

```
opengrep scan --config auto .
```
**Wynik potwierdzony testem:** identyczne trafienie (`subprocess-shell-true` w `podatny.py`) jak w
przepisie 1 — `opengrep` sam wykrywa języki obecnych plików w katalogu i dobiera odpowiednie
reguły dla każdego, mechanizm identyczny niezależnie od tego, czy skanowany jest jeden plik czy
cały katalog.

### Przepis 8 — łączenie własnej reguły z wbudowanym zestawem

```
opengrep scan --config auto --config moja-regula.yml podatny.py
```
**Wynik potwierdzony testem:** `Ran ... rules on 1 file: 2 findings` — **oba** trafienia naraz
(wbudowane `subprocess-shell-true` **oraz** własne `hardcoded-password-danaco`), potwierdzając, że
wielokrotne `--config` **łączy** źródła reguł (wbudowany zestaw `auto` **plus** własny plik), w
odróżnieniu od pojedynczego `--config PLIK.yml` (przepis 2), który używa **wyłącznie** wskazanego
pliku i dał tylko 1 znalezisko. Zawsze używaj tej złożonej formy w produkcyjnej bramce audytu, żeby
nie stracić pokrycia wbudowanych 1074 reguł przy dodawaniu własnych, specyficznych dla Danaco.

### Przepis 9 — skan JavaScript (potwierdzenie wielojęzykowości)

```
cat > podatny.js <<'EOF'
function pobierzDane(userInput) {
    eval(userInput);
    document.getElementById("wynik").innerHTML = userInput;
}
EOF
opengrep scan --config auto podatny.js
```
**Wynik potwierdzony testem:** `Ran 200 rules on 1 file: 1 finding` —
`javascript.browser.security.eval-detected.eval-detected` na linii `eval(userInput);`. **Podobnie
jak w przepisie 1 (Python), zestaw `auto` złapał tylko jeden z dwóch realnych problemów** — drugi,
równie klasyczny wzorzec XSS (`innerHTML = userInput`, wstrzyknięcie niezaufanych danych do DOM),
**nie został wykryty** przez wbudowane reguły w tym teście. Potwierdza ponownie zasadę z sekcji 5:
uzupełniaj `--config auto` własnymi regułami dla wzorców, o których wiesz, że są istotne dla
konkretnego projektu.

### Przepis 10 — wykluczenie katalogu ze skanu (`--exclude`)

```
mkdir -p wyklucz && cp podatny.py wyklucz/
opengrep scan --config auto --exclude "wyklucz/*" .
```
**Wynik potwierdzony testem:** tylko **jedno** trafienie (w `podatny.py` w katalogu głównym),
kopia w `wyklucz/podatny.py` poprawnie pominięta — przydatne do wykluczenia katalogów z kodem
wygenerowanym/zależności zewnętrznych/przykładów testowych z właściwego audytu bezpieczeństwa.

### Przepis 11 — tryb taint: śledzenie przepływu od źródła do ujścia (najpotężniejsza funkcja)

```yaml
rules:
  - id: taint-eval-danaco
    languages: [python]
    severity: ERROR
    message: "Niezaufane dane trafiaja do eval()"
    mode: taint
    pattern-sources:
      - pattern: input(...)
    pattern-sinks:
      - pattern: eval(...)
```
```python
def main():
    dane = input("Podaj:")
    eval(dane)
```
**Wynik potwierdzony testem:** `Ran 1 rule on 1 file: 1 finding` — `taint-eval-danaco` poprawnie
wykryło, że wartość z `input()` (źródło niezaufanych danych, linia 2) **faktycznie dociera** do
`eval()` (niebezpieczne ujście, linia 3) **przez zmienną pośrednią** `dane` — to jest **analiza
przepływu danych** (dataflow/taint analysis), znacznie potężniejsza niż proste dopasowanie wzorca
składniowego z przepisów 1–2: `mode: taint` śledzi wartość **między liniami i przez przypisania**,
nie tylko dopasowuje pojedynczy, statyczny kształt kodu w jednym miejscu. To najbardziej
zaawansowana, wyróżniająca funkcja silnika opengrep/Semgrep, wartościowa przy pisaniu reguł
specyficznych dla Danaco wykrywających przepływ danych użytkownika do wrażliwych operacji
(zapytania SQL, wykonanie poleceń, zapis pliku) niezależnie od tego, ile pośrednich zmiennych
dzieli źródło od ujścia.

### Przepis 12 — filtrowanie po wadze (`--severity`)

```
opengrep scan --config auto --config moja-regula.yml --severity ERROR podatny.py
```
**Wynik potwierdzony testem:** tylko **1** trafienie (`subprocess-shell-true`, wbudowana reguła
oznaczona `ERROR`) zamiast 2 z przepisu 8 — własna reguła `hardcoded-password-danaco`
(zdefiniowana z `severity: WARNING`) poprawnie **odfiltrowana** przez `--severity ERROR`. Przydatne
do stopniowego wdrażania bramki CI: zacznij od blokowania tylko `ERROR`, dopiero później zaostrzaj
do `WARNING`/`INFO`, gdy zespół oswoi się z narzędziem i pierwsza fala najpoważniejszych znalezisk
zostanie zamknięta.

### Przepis 13 — testy jednostkowe reguły (adnotacje `ruleid:` / `ok:`) — sprawdzone 02.10.2026

Obok reguły `reguly/shell.yml` połóż plik o tej samej nazwie bazowej (`reguly/shell.py`) z
adnotacjami nad liniami: `# ruleid: <id>` — tu reguła MA trafić, `# ok: <id>` — tu NIE może.

```python
import subprocess
# ruleid: subprocess-shell
subprocess.run("ls", shell=True)
# ok: subprocess-shell
subprocess.run(["ls"])
```
```
opengrep test reguly        # 1/1: ✓ All tests passed   (kod 0)
```
Gdy adnotacja nie zgadza się z wynikiem: `test failed for rule id subprocess-shell … (missing
findings lines 5.)`, kod 1. To jest odpowiedź na pułapkę z przepisu 6 — **każda własna reguła ma
mieć plik testów z oboma przypadkami** i `opengrep test` w CI repozytorium reguł.

### Przepis 14 — wyciszenie pojedynczego trafienia w kodzie (`nosemgrep`)

```python
subprocess.run("pwd", shell=True)  # nosemgrep: subprocess-shell
```
Sprawdzone: z dwóch wywołań w pliku zgłoszone tylko jedno. Zawsze podawaj id reguły (samo
`# nosemgrep` wycisza wszystkie reguły w linii) i komentarz z uzasadnieniem w przeglądzie kodu —
wyciszenia przeglądaj okresowo (`grep -rn nosemgrep`).

### Przepis 15 — bramka CI: kod wyjścia i tylko nowe znaleziska

```
opengrep scan --config auto --config reguly/ . -q --error --json -o wynik.json   # kod 1, gdy są trafienia
opengrep scan --config reguly/ . -q --baseline-commit origin/main --json -o nowe.json
```
Sprawdzone: bez `--error` kod 0 mimo trafień; z `--error` kod 1. `--baseline-commit HEAD~1` w
repozytorium z 2 trafieniami zgłosił tylko 1 — dodane w ostatnim commicie (linia 4). Tak wdraża się
skaner w starym projekcie: blokuj nowe problemy od razu, stare spłacaj planowo.

## 4a. Jak napisać dobrą regułę (kryteria)

1. **Cel w jednym zdaniu** w `message`: co jest źle i jak poprawić (np. „użyj listy argumentów zamiast
   shell=True”). Komunikat bez poprawki jest bezużyteczny dla programisty.
2. **Metavariable zamiast nazw**: `subprocess.$F(..., shell=True, ...)` łapie `run`, `call`, `Popen`;
   `...` po obu stronach — argument w dowolnym miejscu.
3. **Zawężaj, by uniknąć fałszywych trafień**: `pattern-inside` (tylko w funkcjach obsługi żądań),
   `pattern-not` (bezpieczny wariant), `metavariable-regex` (np. tylko nazwy `*password*`).
4. **Taint, gdy liczy się pochodzenie danych** (przepis 11): źródła = dane od użytkownika, ujścia =
   operacje wrażliwe, `pattern-sanitizers` = funkcje czyszczące.
5. **Testy** (przepis 13) z co najmniej jednym `ruleid` i jednym `ok`; uruchamiaj `opengrep test`.
6. **Metadane**: `severity` adekwatne do skutków, `metadata.cwe`, `metadata.references` — ułatwiają
   triaż i raport.
7. **Pomiar precyzji** na prawdziwym repozytorium: liczba trafień i ręcznie oceniony odsetek
   fałszywych; reguła z >30% fałszywych trafień nie powinna blokować CI (`severity: INFO`).

## 5. Jakość, wydajność, limity, typowe błędy

- **`--config auto` nie jest wyrocznią — potwierdzone testem, że pomija realne problemy** (przepis
  1: 2 z 3 celowo wprowadzonych problemów umknęły w Python; przepis 9: analogicznie w JavaScript).
  Traktuj brak trafienia jako „nic **znanego wbudowanym regułom** nie znaleziono", nie jako dowód
  bezpieczeństwa kodu.
- **`pattern-not` z argumentem nazwanym może nie wykluczać zgodnie z intencją** (przepis 6,
  potwierdzone empirycznie na realnym przykładzie) — zawsze testuj własną regułę na **obu**
  wariantach (ma złapać / ma wykluczyć) przed zaufaniem jej w bramce produkcyjnej, nie polegaj na
  samej lekturze YAML jako dowodzie poprawności logiki wykluczenia.
- **Pojedynczy plik `--config PLIK.yml` ZASTĘPUJE, nie DODAJE do wbudowanych reguł** (przepis 2 vs
  8) — łatwa do przeoczenia różnica składniowa (`--config auto --config PLIK.yml` łączy, sam
  `--config PLIK.yml` zastępuje).
- **SARIF jest bardzo rozwlekły** (przepis 4: ~2 MB dla jednego trafienia) — nie trzymaj wyniku
  SARIF w rozmowie/logu zadania agenta bez wyraźnej potrzeby integracji z konkretnym narzędziem
  akceptującym ten format.
- **Format tekstowy konsolowy (z ramkami Unicode) nie jest stabilnym kontraktem** — do
  automatycznego przetwarzania zawsze `--json`, nigdy parsowanie tekstu z przepisów 1–2 wprost.
- **Wydajność:** skan pojedynczego, małego pliku z pełnym zestawem 1074 reguł — poniżej sekundy
  (mimo dużej liczby reguł, silnik filtruje najpierw wg wykrytego języka: 290 z 1074 faktycznie
  uruchomionych dla pliku Python, nie wszystkie 1074).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny audyt bezpieczeństwa kodu Danaco**: `opengrep scan --config auto --config
  reguly-danaco.yml . --json -o wyniki-opengrep.json` obok `bandit` (Python, dodatkowe
  reguły specyficzne dla tego ekosystemu), `gitleaks` (sekrety w historii git), `trivy`
  (zależności/obrazy) — cztery różne, uzupełniające się warstwy jednego audytu.
- **Reguły specyficzne dla architektury Danaco**: napisz reguły `opengrep` wykrywające naruszenia
  własnych konwencji (np. `standardy-nazewnictwa`, `dyscyplina-inzynierska`) — np. regułę
  wykrywającą literały nazw plików/komponentów niezgodne z konwencją nazewnictwa, jako
  zautomatyzowaną, uzupełniającą bramkę obok ręcznego code review.
- **Weryfikacja wyniku bez GUI:** `jq '.results | length' wynik.json` (liczba trafień jako bramka
  CI: zero = przejście), `jq -r '.results[].check_id' wynik.json | sort | uniq -c` (zestawienie,
  które konkretnie reguły trafiły najczęściej — pomocne przy priorytetyzacji poprawek w dużym,
  nowo poddanym audytowi projekcie z wieloma znaleziskami).

## 7. Licencja

`opengrep`: **licencja LGPL 2.1** (kontynuacja społecznościowa po zmianie licencji oryginalnego
Semgrep na bardziej restrykcyjną, komercyjną) — wolna, użycie komercyjne bez ograniczeń typowych
dla LGPL (dotyczy głównie redystrybucji zmodyfikowanego kodu samego silnika, nie wpływa na kod
skanowany ani na wyniki skanowania). Reguły społecznościowe dziedziczone z Semgrep Registry na
moment powstania forka — sprawdź aktualne warunki licencyjne konkretnego zestawu reguł przy
redystrybucji własnego zestawu reguł opartego na wbudowanych.
