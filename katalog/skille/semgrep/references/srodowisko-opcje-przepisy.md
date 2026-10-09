# semgrep na Nexusie – lokalne reguły, opcje, sprawdzone przepisy, pysemgrep

Przepisy 1–8 sprawdzone 28.09.2026 (semgrep 1.177.0) na próbce `podatny.py`; uzupełnienia 02.10.2026.
Nakładka `/danaco-nexus/danaco-programs/bin/semgrep` (od 01.10.2026) przenosi dziennik i ustawienia do
`/danaco-nexus/danaco-cache/konta/<konto>/semgrep` i wyłącza sprawdzanie wersji oraz metryki – `~/.semgrep` już nie powstaje.

## 1. Uruchamianie

### 3.1 Polecenie i wersja

```
semgrep --version   →  1.177.0
```
W PATH jako `/danaco-nexus/danaco-programs/bin/semgrep` (Python opakowany w środowisko `bezpieczenstwo/semgrep/srodowisko`).

### 3.2 Katalogi

| Co | Katalog |
|---|---|
| Środowisko Python silnika | `bezpieczenstwo/semgrep/srodowisko` |
| Lokalne lustro 2191 reguł | `bezpieczenstwo/semgrep/reguly` |

Przykład: `semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python …`.

### 3.3 Tryb pracy

Bez okna, CPU-bound (analiza AST wielu reguł naraz — im więcej reguł/plików, tym dłużej, patrz sekcja 6
o wydajności). Domyślnie **skanuje tylko pliki śledzone przez git** — na katalogu roboczym zadania z
nowo utworzonymi, jeszcze niedodanymi do gita plikami to realna pułapka (przepis 3). Sieć: reguły lokalne
nie wymagają jej wcale; `--config auto`/`--config r/…` (rejestr semgrep.dev) i `semgrep login`/`ci`
wymagają pośrednika i/lub konta — unikaj ich na tym serwerze, chyba że zadanie wyraźnie tego wymaga.

## 2. Opcje

- `semgrep scan --config <ścieżka>` — **podstawowa forma**. `<ścieżka>` to plik `.yaml` (jedna reguła),
  katalog (wszystkie reguły rekurencyjnie) albo lista wielu `--config` (łączy zestawy, np. reguły
  bezpieczeństwa Pythona + reguły Dockerfile w jednym przebiegu).
- `--no-git-ignore` — **wyłącza** ograniczenie do plików śledzonych przez git; **konieczne** przy
  skanowaniu świeżo wygenerowanego/nieskomitowanego kodu (przepis 3 — bez tej flagi semgrep może
  zgłosić „Nothing to scan” mimo istniejących plików).
- `--metrics off` — wyłącza telemetrię do semgrep.dev; **niekompatybilne** z `--config auto` (przepis 2).
  Używaj zawsze przy pracy z lokalnymi regułami, żeby nie wysyłać żadnych danych na zewnątrz.
- `--json` — wynik jako JSON (`results[].check_id`, `.start`, `.end`, `.extra.message` itd.) do dalszego
  przetwarzania programowego zamiast parsowania tekstu terminala (przepis 7).
- `--sarif` — format SARIF, standard dla systemów raportowania bezpieczeństwa (np. integracje CI).
- `--autofix` — stosuje automatyczne poprawki dla reguł, które je definiują (pole `fix:` w YAML) —
  **modyfikuje pliki na dysku**, zawsze najpierw uruchom bez tej flagi i przejrzyj wynik (przepis 8).
- `--severity ERROR` (`INFO`/`WARNING`/`ERROR`) — filtrowanie po wadze, przydatne do zawężenia do
  najpoważniejszych znalezisk w dużym repo.
- `--exclude <wzorzec>` / `--include <wzorzec>` — zawężanie zbioru plików (np. pomiń `node_modules`,
  `.venv`, wygenerowany kod).
- `# nosemgrep: <check_id>` (komentarz w kodzie na końcu linii albo nad nią) — celowe wyciszenie
  pojedynczego trafienia z udokumentowanym powodem w samym kodzie (przepis 5).
- `semgrep scan --validate --config <plik>` — sprawdza poprawność składniową własnej reguły przed użyciem.
- `semgrep show` — informacje pomocnicze (np. `semgrep show supported-languages`).

## 3. Przepisy

Próbka: `podatny.py` z celowymi błędami (SQL injection, `shell=True`, MD5, `eval()`, twardy sekret).

### Przepis 1 — pełny zestaw reguł bezpieczeństwa dla Pythona z lokalnego lustra

```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python --no-git-ignore --metrics off kod/
```
Wynik: `Ran 371 rules on 1 file: 5 findings` w `0m5.455s` — wykryte: SQL injection przez konkatenację w
`kursor.execute(... + id_uzytkownika)`, `subprocess.run` bez statycznego stringa (potencjalne command
injection), `shell=True`, MD5 jako słaby hasz, `eval()` na danych wejściowych. Każde trafienie z
wyjaśnieniem, numerem linii i identyfikatorem reguły do dalszego odszukania w dokumentacji reguły.

### Przepis 2 — pułapka: `--config auto` nie działa offline

```bash
semgrep scan --config auto --metrics off kod/podatny.py
```
Wynik: `[ERROR]: Cannot create auto config when metrics are off. Please allow metrics or run with a
specific config.` `auto` wymaga trybu z telemetrią włączoną (łączność z semgrep.dev) — na tym serwerze
(sieć tylko przez pośrednika, praca offline-first) **zawsze wskazuj lokalny katalog reguł jawnie**
zamiast `auto`.

### Przepis 3 — pułapka: domyślnie skanowane są tylko pliki śledzone przez git

```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/generic/secrets --metrics off kod/
# (BEZ --no-git-ignore, plik kod/podatny.py nowoutworzony, nieskomitowany)
```
Wynik: `Scanning 0 files tracked by git with 225 Code rules. Nothing to scan.` — **zero trafień, mimo że
plik z sekretem istnieje na dysku**. Dodanie `--no-git-ignore`:
```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/generic/secrets --metrics off --no-git-ignore kod/
```
→ `Ran 223 rules on 1 file: 1 finding` — `danaco.programy.bezpieczenstwo.semgrep.reguly.generic.secrets.gitleaks.generic-api-key`
na linii `HASLO_API = "sk-1234567890abcdef1234567890abcdef"`. **Zawsze dodawaj `--no-git-ignore` przy
skanowaniu świeżo wygenerowanego kodu** (typowa sytuacja agenta: kod jeszcze nie trafił do żadnego commita).

### Przepis 4 — łączenie kilku zestawów reguł jednym poleceniem

```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security \
             --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/generic/secrets \
             --no-git-ignore --metrics off kod/
```
`--config` można podać wielokrotnie — semgrep łączy zestawy w jeden przebieg (jedna analiza AST na plik,
wszystkie pasujące reguły ze wszystkich wskazanych katalogów).

### Przepis 5 — wyciszenie pojedynczego, świadomie zaakceptowanego trafienia

```python
return hashlib.md5(x.encode()).hexdigest()  # nosemgrep: python.lang.security.insecure-hash-algorithms-md5
```
```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security/insecure-hash-algorithms-md5.yaml \
             --no-git-ignore --metrics off kod/wyciszone.py
```
Wynik: `Ran 1 rule on 1 file: 0 findings` — komentarz `# nosemgrep: <identyfikator_reguły>` na końcu
linii skutecznie tłumi to konkretne trafienie (semgrep bez tego komentarza na tym samym pliku zgłosiłby
1 wynik). Używaj **z identyfikatorem konkretnej reguły**, nie gołego `# nosemgrep` — inaczej wyciszasz
też przyszłe, niezwiązane reguły na tej samej linii.

### Przepis 6 — własna reguła specyficzna dla Danaco

```yaml
# reguly/haslo-w-kodzie.yaml
rules:
  - id: danaco-haslo-w-kodzie
    languages: [python]
    severity: ERROR
    message: "Haslo/klucz API zapisane wprost w kodzie zrodlowym — przenies do zmiennej srodowiskowej."
    patterns:
      - pattern-either:
          - pattern: $ZMIENNA = "..."
      - metavariable-regex:
          metavariable: $ZMIENNA
          regex: (?i)(haslo|api_key|secret|token)
```
```bash
semgrep scan --config reguly/haslo-w-kodzie.yaml --no-git-ignore --metrics off kod/podatny.py
```
Wynik: `Ran 1 rule on 1 file: 1 finding` — `reguly.danaco-haslo-w-kodzie` na linii `HASLO_API = "sk-…"`.
Własna reguła znalazła to, czego **nie złapała** żadna reguła bezpieczeństwa Pythona z przepisu 1 (tamte
skupiają się na wzorcach kodu wykonywalnego, nie na nazwach zmiennych) — dowód, że warto pisać reguły
domenowe zamiast polegać wyłącznie na gotowym zestawie.

### Przepis 7 — wynik JSON do przetwarzania programowego

```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security/audit/eval-detected.yaml \
             --no-git-ignore --metrics off --json kod/podatny.py
```
```python
import json
d = json.load(open("wynik.json"))
print(len(d["results"]), d["results"][0]["check_id"], d["results"][0]["start"])
```
Wynik: `1 danaco.programy.bezpieczenstwo.semgrep.reguly.python.lang.security.audit.eval-detected {'line': 19, 'col': 12,
'offset': 493}` — pełna struktura (`check_id`, `start`/`end` z numerem linii/kolumny/offsetu,
`extra.message`, `extra.severity`) do zbudowania własnego raportu albo bramki jakości w automatyzacji.

### Przepis 8 — automatyczna poprawka (`--autofix`)

Przed:
```python
subprocess.run("cat " + nazwa_pliku, shell=True)
```
```bash
semgrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security/audit/subprocess-shell-true.yaml \
             --no-git-ignore --metrics off --autofix kod/autofix_test.py
```
Po (plik zmieniony na dysku):
```python
subprocess.run("cat " + nazwa_pliku, shell=False)
```
Wynik potwierdzony przez `grep -n "shell=" kod/autofix_test.py` po uruchomieniu — `shell=True` stało się
`shell=False` automatycznie. **Uwaga**: to naprawia jeden konkretny symptom (uruchamianie przez powłokę
systemową), **nie** usuwa całego ryzyka wstrzyknięcia — `nazwa_pliku` nadal trafia do polecenia bez
sanityzacji; autofix nie zwalnia z przeglądu logiki, tylko usuwa najprostszy, mechaniczny błąd.

## 4. Tryb `--experimental` (osemgrep) – szybki, ale NIE równoważny (sprawdzone 02.10.2026)

- Poprawna składnia: `semgrep scan --experimental …` (forma `semgrep --experimental scan` traktuje
  `scan` jako ścieżkę: `Invalid scanning root: scan`).
- `-o plik` jest ignorowane – JSON idzie na stdout (`> plik.json`); `check_id` skrócone (bez prefiksu katalogu).
- Na aplikacji z `examples/01` (6 zestawów reguł): 0,3 s zamiast 7,2 s, ale **22 zamiast 24 trafień** –
  pominął `eval-detected` (JS) i `disabled-cert-validation` (requests). Do bramek używaj trybu domyślnego;
  `--experimental` tylko do szybkiej, iteracyjnej pętli przy pisaniu reguł.

## 5. `pysemgrep` — silnik Python pod maską, escape hatch „gdy `semgrep` zawodzi”

### 5.1 Co to jest i czym różni się od `semgrep`

Ten sam pakiet (`semgrep` 1.177.0) instaluje **dwa** polecenia: `semgrep` i `pysemgrep`
(`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/pysemgrep`) — **nie są to dwa różne silniki
dopasowania**, oba w końcu wywołują ten sam binarny `semgrep-core` do realnego przeszukiwania kodu.
Różnica leży w **warstwie CLI** ponad tym silnikiem:

- **`semgrep`** to lekki dysponent (`entrypoint.py`, potwierdzone w kodzie źródłowym pakietu) — domyślnie
  próbuje nowego, szybszego rdzenia CLI napisanego w OCaml/Rust („**osemgrep**”, dostępny przez binarkę
  `semgrep-core` wywołaną w specjalnym trybie), ale — cytując komentarz w kodzie źródłowym — „**we now
  default to osemgrep! but this will usually exec back to pysemgrep for most commands (for now)**”:
  osemgrep dla **większości** dzisiejszych podkomend (w tym `scan` z niestandardową konfiguracją) i tak
  **wewnętrznie przekazuje wykonanie do `pysemgrep`**.
- **`pysemgrep`** to **starszy, w pełni ukształtowany** interfejs Pythona (Click) — to, do czego `semgrep`
  najczęściej faktycznie oddaje sterowanie. Wywołanie go **bezpośrednio** pomija warstwę dyspozytora
  (`entrypoint.py`) — identyczny wynik merytoryczny, minimalnie inny narzut startowy.
- **`semgrep --legacy`** wywołuje `pysemgrep` **jawnie**, z pominięciem prób osemgrep — komentarz w
  kodzie źródłowym nazywa to „**escape hatch for users to pysemgrep in case of problems**” — to dokładnie
  sytuacja z opisu w rejestrze Danaco: „gdy `semgrep` zawodzi”.
- **`semgrep --experimental`** wymusza **czyste** osemgrep, bez żadnego zejścia do `pysemgrep` — i to
  jest realnie **inny, szybszy** kod ścieżki (przepis 8.3).

### 5.2 Kiedy sięgać po `pysemgrep` bezpośrednio

- **`semgrep` zwraca błąd/zachowanie, którego nie rozumiesz**, a chcesz sprawdzić, czy problem jest w
  nowej warstwie dyspozytora czy w samym skanowaniu — `pysemgrep` z tymi samymi argumentami odseparowuje
  zmienną.
- **Piszesz automatyzację, w której zależy Ci na stabilnym, w pełni ukształtowanym interfejsie Click**
  (pełna lista opcji w jednym miejscu, `pysemgrep scan --help` — sekcja 8.4) — `semgrep --help` (poziom
  osemgrep) ma inny, krótszy układ pomocy dla tych samych opcji.
- **Chcesz ominąć ewentualne różnice w komunikatach/formatowaniu** wynikające z nowej ścieżki UX
  (`SEMGREP_NEW_CLI_UX`, ustawiane przez `entrypoint.py` w zależności od tego, czy stdout jest terminalem)
  — `pysemgrep` nie ustawia tej zmiennej samodzielnie.
- **NIE** sięgaj po `pysemgrep`, gdy priorytetem jest czysta szybkość skanowania dużego repo bez
  potrzeby pełnej kompatybilności z każdą starszą opcją — patrz `--experimental` w przepisie 8.3, które
  bywa wielokrotnie szybsze.

### 5.3 Przepisy krok po kroku (przetestowane na tym serwerze, ns341156, 2026-09-28)

Na regule `haslo-w-kodzie.yaml` (`reguly/haslo-w-
kodzie.yaml`) i tym samym pliku testowym (`kod/test_pysemgrep.py`, zawiera `subprocess.run(cmd,
shell=True)` i sztywno wpisany fikcyjny klucz `API_KEY = "sk-test-..."`) jak w przepisach z sekcji 5.

**Przepis 5.3.1 — `pysemgrep scan` daje identyczny wynik merytoryczny co `semgrep scan`:**
```bash
pysemgrep scan --config reguly/haslo-w-kodzie.yaml --metrics off kod/
```
Wynik (potwierdzone): `Ran 1 rule on 1 file: 1 finding.` — dokładnie ten sam finding, ten sam numer
linii, ten sam tekst reguły, co `semgrep scan` z identycznymi argumentami (sekcja 5, przepis 1). Czas:
`real 0m0,682s` — porównywalny z `semgrep scan` bez flag (`0m0,802s` na pierwszym uruchomieniu w tej
sesji) — **oba w praktyce wykonują tę samą pracę**, zgodnie z opisem w 8.1.

**Przepis 5.3.2 — tryb experimental jest wielokrotnie szybszy, bo pomija `pysemgrep` (składnia: patrz §4):**
```bash
time semgrep scan --experimental --config reguly/haslo-w-kodzie.yaml --metrics off kod/
```
Wynik (potwierdzone): ten sam finding, ale `real 0m0,082s` — **ok. 8× szybciej** niż `pysemgrep`/domyślne
`semgrep` (0,68–0,80 s) na tym samym, trywialnym przypadku (1 reguła, 1 plik). **Zweryfikowano, że
różnica rośnie z liczbą reguł**, nie tylko z rozmiarem repo: na całym zestawie `reguly/python` (355
reguł wykonanych, ten sam 1 plik) `semgrep --experimental` skończył w `real 0m0,292s`, wobec `real
0m4,461s` dla `semgrep scan` bez `--experimental` i `real 0m4,441s` dla `pysemgrep scan` na identycznym
poleceniu (patrz przepis 8.3.1 dla porównania jeden-do-jednego na małej regule) — tu różnica to już
**ok. 15×**, bo narzut Python/Click (import pakietu, logika `pysemgrep`) jest praktycznie stały niezależnie
od liczby reguł, a rdzeń dopasowania (`semgrep-core`) skaluje się z liczbą reguł w obu wariantach.
Zauważona różnica w treści: `--experimental` dopisuje ostrzeżenie „Scan was limited to files tracked by
git” (osemgrep domyślnie filtruje po `.gitignore`/śledzeniu git silniej niż pysemgrep w tym katalogu
testowym) — sprawdź to przy migracji skryptu na `--experimental`, jeśli oczekujesz skanowania plików
nieśledzonych przez git.

**Przepis 5.3.3 — pułapka: `pysemgrep` NIE ma podkomend `show`/`validate`/`test`/`logout`/`lsp` — i nie
zgłasza tego błędem:**
```bash
pysemgrep show --help
pysemgrep validate --help
pysemgrep test --help
pysemgrep logout --help
pysemgrep lsp --help
```
Wynik (potwierdzone): wszystkie pięć wywołań **zwracają identyczny** tekst pomocy —
`Usage: semgrep show [OPTIONS] [SCANNING_ROOTS]...` (nazwa w komunikacie zmienia się, treść pomocy nie)
/ `Scan code using Semgrep rules (default)` — **bez błędu, kod wyjścia `0`** dla każdej z pięciu. `pysemgrep` (starszy interfejs Click) nie ma tych podkomend jako
osobnych — traktuje słowo `show`/`validate`/`test` jak **zwykły argument pozycyjny** (potencjalną ścieżkę
do skanowania) i pokazuje pomoc domyślnej komendy `scan`. Dla porównania `semgrep show --help`
(dyspozytor + osemgrep) **poprawnie** rozpoznaje `show` jako osobną podkomendę z własną pomocą (sekcja
źródła: `semgrep --help` w sekcji 3 tego skilla wymienia `show`/`validate`/`test`/`logout`/`lsp` jako
realne podkomendy osemgrep, których `pysemgrep` **nie ma**). **Wniosek:** jeśli w skrypcie/automatyzacji
potrzebne są `show`, `validate` (EXPERIMENTAL), `test` (EXPERIMENTAL), `logout` albo `lsp` — używaj
`semgrep`, nie `pysemgrep`; te podkomendy istnieją tylko w nowszej warstwie osemgrep.

**Przepis 5.3.4 — `--config auto` zawodzi identycznie w obu poleceniach:**
```bash
pysemgrep scan --config auto --metrics off kod/
```
Wynik (potwierdzone): `Cannot create auto config when metrics are off. Please allow metrics or run with
a specific config.` — ta sama awaria co `semgrep --config auto` (sekcja 5, przepis 2); `pysemgrep` nie
jest sposobem obejścia tego konkretnego ograniczenia (wymaga sieci/telemetrii niezależnie od poziomu
CLI) — do lokalnego skanowania offline zawsze wskazuj `--config` jawnie.

**Przepis 5.3.5 — wersje identyczne (to jeden pakiet):**
```bash
semgrep --version
pysemgrep --version
```
Wynik (potwierdzone): oba `1.177.0` — potwierdza, że to **jeden** zainstalowany pakiet z dwoma punktami
wejścia, nie dwie osobne instalacje do synchronizowania.

### 5.4 Pułapka: `pysemgrep` (i `semgrep`) zapisują stan w `$HOME/.semgrep/` domyślnie

**Zaobserwowane podczas testów do tego skilla:** samo uruchomienie `pysemgrep scan`/`semgrep scan` bez
dodatkowej konfiguracji zapisuje domyślnie `$HOME/.semgrep/settings.yml` (anonimowy identyfikator
telemetrii, flaga „czy pokazano powiadomienie o metrykach”) i `$HOME/.semgrep/semgrep.log` — **wbrew
zasadzie tego zlecenia, że praca odbywa się wyłącznie w katalogu prób zadania, nigdy w `$HOME`**.
Potwierdzone w kodzie źródłowym (`semgrep/env.py`): domyślna lokalizacja to
`{$XDG_CONFIG_HOME lub $HOME}/.semgrep`, ale **obie** ścieżki da się nadpisać:

```bash
mkdir -p .semgrep-home
XDG_CONFIG_HOME="$(pwd)/.semgrep-home" pysemgrep scan --config reguly/haslo-w-kodzie.yaml --metrics off kod/
```
Wynik (potwierdzone): plik trafia do `.semgrep-home/.semgrep/settings.yml` i
`.semgrep-home/.semgrep/semgrep.log` **w katalogu roboczym zadania**, `$HOME/.semgrep` **nie powstaje**.
Zamiast `XDG_CONFIG_HOME` (przestawia oba pliki naraz) można też osobno: `SEMGREP_SETTINGS_FILE=ścieżka`
i `SEMGREP_LOG_FILE=ścieżka` (potwierdzone w `semgrep/env.py`) — przydatne, gdy chcesz zmienić tylko
jeden z dwóch plików. **Zawsze** ustawiaj jedną z tych zmiennych przed pierwszym uruchomieniem
`semgrep`/`pysemgrep` w zadaniu agenta, żeby nie zaśmiecać współdzielonego `$HOME` serwera.

