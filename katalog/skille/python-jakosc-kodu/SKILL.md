---
name: python-jakosc-kodu
description: "Kontrola jakości kodu Python dwoma szybkimi narzędziami: `pyrefly` (kontrola typów od Meta, silnik w Rust — alternatywa dla mypy/pyright/basedpyright nastawiona na szybkość na dużych repozytoriach) i `deptry` (wykrywa brakujące, nieużywane i „ukryte tranzytywne\" zależności projektu, porównując `pyproject.toml`/`requirements.txt` z faktycznymi importami w kodzie). Sięgaj po ten skill przy „sprawdź typy w tym projekcie Python\", „dlaczego import się nie powiódł mimo zainstalowanego pakietu\", „czego brakuje w zależnościach\", „posprzątaj pyproject.toml\", „ten typecheck jest za wolny na dużym repo\", „waliduj kod Python przed commitem/wydaniem\"."
license: pyrefly — MIT (Meta Platforms). deptry — MIT. Obie licencje zweryfikowane w metadanych
  zainstalowanych pakietów na serwerze (patrz sekcja 8).
---

# python-jakosc-kodu (pyrefly, deptry) — kontrola typów i zależności Python

## 1. Do czego służą i kiedy sięgać

Ta paczka łączy dwa **uzupełniające się**, ale niezależne narzędzia kontroli jakości kodu Python:

- **`pyrefly`** — kontroler **typów statycznych** (jak mypy/pyright/basedpyright), napisany przez
  Meta **w Rust**, z naciskiem na **szybkość** na dużych repozytoriach. To nie jest „jeszcze jeden
  mypy" — architektura (Rust zamiast Pythona, wielowątkowa analiza — flaga `-j`/`--threads`) ma dać
  wyraźnie krótszy czas kontroli **całych, dużych** baz kodu, gdzie mypy/pyright bywają zauważalnie
  wolniejsze. Ma też bogaty zestaw podkomend poza samym sprawdzaniem: `init` (generowanie/migracja
  configu z mypy/pyright), `infer` (automatyczne dopisywanie adnotacji typów), `suppress` (dopisywanie
  komentarzy tłumiących błędy), `stubgen` (generowanie plików `.pyi`), `snippet` (sprawdzenie
  fragmentu kodu bez pliku), `lsp`/`tsp` (serwer języka dla edytorów).
- **`deptry`** — wykrywacz **problemów z zależnościami** projektu: importy w kodzie **bez**
  odpowiadającej deklaracji w `pyproject.toml`/`requirements.txt` (`DEP001`), zależności
  **zadeklarowane, ale nieużywane** w kodzie (`DEP002`), importy działające **tylko dzięki
  przypadkowej zależności tranzytywnej** innego pakietu — czyli kruche, bo mogą przestać działać przy
  zmianie tamtej zależności (`DEP003`), oraz zależności dev użyte w kodzie produkcyjnym (`DEP004`).

**Czym `pyrefly` różni się od `mypy`/`pyright`/`basedpyright` (które mają już osobne skille na tym
serwerze)**: ten sam **rodzaj** zadania (kontrola typów wg adnotacji PEP 484+), ale inny silnik i inna
domyślna filozofia — **potwierdzone testem**: `pyrefly check` **bez pliku konfiguracyjnego** w
projekcie używa domyślnie **znacznie łagodniejszego** zestawu reguł (`preset basic`) niż mypy/pyright
w ich typowej konfiguracji — patrz krytyczne zastrzeżenie w przepisie 5.1. Wybieraj `pyrefly`, gdy
liczy się **czas** kontroli na dużym repozytorium klienta i akceptowalne jest jawne ustawienie
`--preset default`/`strict` (opisane niżej), a `mypy`/`basedpyright`, gdy projekt już ma dojrzałą
konfigurację jednego z nich i nie ma powodu migrować.

**Kiedy NIE używać i czym zastąpić:**
- Projekt **już ma** stabilną, dopracowaną konfigurację `mypy`/`pyright`/`basedpyright` i nie ma
  problemu z czasem kontroli → zostań przy istniejącym narzędziu (skille `mypy`, `basedpyright`,
  `pyright` — osobne na tym serwerze); `pyrefly init --migrate-from mypy`/`pyright` istnieje właśnie
  na wypadek, gdyby jednak zaszła potrzeba migracji.
- Wykrywanie **nieużywanego importu w pojedynczym pliku** (nie na poziomie całego projektu/zależności)
  → to zadanie `ruff`/`pyflakes` (analiza AST jednego pliku), nie `deptry` (który patrzy na
  **zależności projektu jako całość**, porównując z `pyproject.toml`).
- Znane **podatności bezpieczeństwa** w zależnościach (nie: czy zależność jest zadeklarowana, tylko:
  czy ma znaną lukę) → `osv-scanner`/`trivy`/`grype` — inny rodzaj problemu niż `deptry`.
- Formatowanie kodu → `ruff format`/`black` (poza zakresem obu programów tej paczki).
- Wydajność/profil czasu wykonania kodu Python (nie: typy/zależności) → skill `profilery-wydajnosci`
  (`scalene`).

## 2. Uruchamianie na serwerze Nexusa

```
pyrefly --version
# pyrefly 1.3.1
deptry --version
# deptry 0.25.1
```

Oba to nakładki w `/danaco-nexus/danaco-programs/bin/`, każde z **własnym dedykowanym środowiskiem Python 3.13**:
```sh
# /danaco-nexus/danaco-programs/bin/pyrefly
exec /danaco-nexus/danaco-programs/kod/pyrefly/srodowisko/bin/pyrefly "$@"
# /danaco-nexus/danaco-programs/bin/deptry
exec /danaco-nexus/danaco-programs/kod/deptry/srodowisko/bin/deptry "$@"
```
**Ważna konsekwencja dla `deptry`, potwierdzona testem**: `deptry` klasyfikuje import jako
brakujący/tranzytywny/prawidłowy na podstawie tego, **co jest faktycznie zainstalowane w środowisku
Python, którym `deptry` jest uruchamiane** (`/danaco-nexus/danaco-programs/kod/deptry/srodowisko/`), **nie**
środowiska projektu klienta. Jeśli projekt klienta ma **własne** wirtualne środowisko z innym zestawem
zainstalowanych pakietów, uruchom `deptry` **tym** środowiskiem (np.
`/sciezka/do/projektu/.venv/bin/python -m deptry .`, jeśli `deptry` jest tam zainstalowane) — w
przeciwnym razie wyniki (zwłaszcza rozróżnienie `DEP001` vs `DEP003`, patrz przepisy 5.10–5.12) będą
odzwierciedlać **to** środowisko, nie środowisko docelowe klienta. Dla `pyrefly` analogicznie:
`dump-config` (przepis 5.8) pokazuje wprost, którego interpretera i `site-packages` używa do
rozwiązywania importów.

## 3. Warunki pracy agenta

Dokładny tekst z `_zrodla/srodowisko-pracy-agenta.txt` (sekcja „Środowisko pracy"):

> - run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
>   zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami,
>   modelami i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. Z parametrem
>   `strona` dochodzi szkic strony w `strona/`, z `projekt` projekt modułu Kod w `projekt/` (tylko do
>   odczytu). Nie widzi plików innych kont, danych i usług Nexusa (baza, chmura, poczta), kodu serwera
>   ani kluczy — nie szukasz ich.
> - Sieć tylko przez pośrednika: adresy publiczne na portach 80 i 443 (pakiety, dane, API). Sieci
>   prywatne, usługi i adresy serwera oraz inne porty dostają odmowę. Przeglądarce podajesz
>   `--proxy-server=http://127.0.0.1:3128`.
> - Liczy tylko procesor (wątków: {rdzenie}), bez karty graficznej: w programach z modelami wybierasz
>   CPU (`--device cpu`), a liczbę wątków ustawiasz według tej liczby. Ciężkie modele serwer uruchamia
>   po jednym, reszta czeka w kolejce; pamięć serwera jest wspólna, więc duże dane dzielisz na części.
> - Limity run_program: czas `limit_s` domyślnie 600 s, najwyżej 3600 s; wyników najwyżej 40 plików
>   (więcej — `jako_zip`) i razem 1,5 GB; `pliki_tekstowe` razem do 200 000 znaków; z wyjścia programu
>   wraca ostatnie 6000 znaków — długie dzienniki zapisuj do pliku.
> - Modele AI leżą w {modele} (według dziedzin: obraz, wideo, lektor, muzyka…) i programy biorą je z
>   dysku, bez pobierania. Materiały do projektów (kroje, ikony, szablony, grafika, dźwięki, 3D) leżą
>   w {zasoby}.
> - Ekranu serwera w piaskownicy nie ma: program z oknem uruchamiasz przez `xvfb-run -a`, który daje
>   mu własny ekran na czas wywołania.
> - Kosza też nie ma: `rm` kasuje od razu, ale tylko w katalogu roboczym. Pliki użytkownika dostajesz
>   jako kopie, więc oryginałów w rozmowie i w chmurze nie zmienisz ani nie usuniesz.

**Co to znaczy konkretnie dla tej paczki — dobra wiadomość: oba programy analizują wyłącznie pliki na
dysku, w pełni lokalnie.** `deptry` **nie** łączy się z siecią, żeby sprawdzić, czy pakiet istnieje na
PyPI — opiera się wyłącznie na metadanych **już zainstalowanych** dystrybucji w bieżącym środowisku
Python (`importlib.metadata`). `pyrefly check`/`pyrefly --version` w naszych testach nie wykazały
żadnej aktywności sieciowej (w odróżnieniu od `nuitka --version` w skillu `nuitka`, które jawnie
komunikuje okresowe sprawdzanie aktualności wersji) — traktuj oba narzędzia tej paczki jako w pełni
offline na podstawie obserwowanego zachowania w tej sesji.

- **CPU-only nie jest ograniczeniem** — oba narzędzia to analiza statyczna kodu źródłowego, zero GPU.
- **Limity czasu `run_program` (600 s) wystarczają z zapasem** dla typowych zadań klienta — w naszych
  testach na małych projektach obie kontrole kończyły się w **ułamkach sekund** (`pyrefly check`:
  rząd 70–100 ms; `deptry .`: rząd sekundy). Dla bardzo dużych repozytoriów klienta (dziesiątki
  tysięcy plików) czas rośnie, ale to właśnie scenariusz, w którym przewaga szybkości `pyrefly`
  (silnik Rust, wielowątkowość) ma znaczenie w praktyce.
- **`pyrefly init` może próbować zadać pytanie interaktywne** (patrz krytyczna pułapka w przepisie
  5.4) — w piaskownicy bez interakcji człowieka to realne ryzyko zawieszenia zadania; zawsze używaj
  `--non-interactive` w automatyzacji.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 `pyrefly`

| Polecenie/opcja | Działanie |
|---|---|
| `pyrefly check [PLIKI...]` | Bez argumentów — tryb projektowy (szuka najbliższego configu); z plikami — sprawdza tylko wskazane. |
| `-p`/`--preset {off,basic,legacy,default,strict,all}` | Zestaw reguł bazowych — **kluczowa opcja, patrz przepis 5.1–5.2**: `basic` (domyślny bez configu) pomija m.in. kontrolę kształtu wywołań funkcji; `default` = pełna, standardowa kontrola; `strict` = dodatkowe reguły; `legacy` = łagodniejszy zestaw dla migracji z mypy. |
| `-o`/`--output FORMAT:CEL`, `--output-format` | Format wyjścia: `min-text`, `full-text`, `json`, `sarif`, `junit-xml`, `code-climate`, `github`, `omit-errors`. |
| `-j`/`--threads N` | Liczba wątków (0 = automatycznie) — realne wykorzystanie architektury wielowątkowej na dużym repo. |
| `pyrefly init [ŚCIEŻKA]` | Tworzy `pyrefly.toml` (albo sekcję `[tool.pyrefly]` w `pyproject.toml`), opcjonalnie migrując z mypy/pyright. |
| `--non-interactive` (dla `init`) | **Zawsze używaj w automatyzacji** — pomija pytania, bezpieczne domyślne odpowiedzi (odmowa). |
| `--dry-run`, `--print-config` (dla `init`) | Podgląd configu bez zapisu na dysk. |
| `pyrefly dump-config [PLIK]` | Pokazuje efektywną konfigurację: który interpreter, które pliki objęte, skąd `site-packages`. |
| `pyrefly snippet 'KOD'` | Sprawdza fragment kodu podany jako **argument pozycyjny** (nie stdin!) bez zapisywania pliku. |
| `pyrefly infer [PLIKI]` | Próbuje dopisać adnotacje typów do kodu bez nich. |
| `pyrefly suppress` | Dopisuje komentarze `# pyrefly: ignore` przy istniejących błędach (albo usuwa zbędne). |
| `pyrefly stubgen` | Generuje pliki `.pyi` z kodu źródłowego. |
| `-c`/`--config PLIK` | Wymusza konkretny plik konfiguracyjny zamiast wyszukiwania w górę drzewa katalogów. |

### 4.2 `deptry`

| Opcja | Działanie |
|---|---|
| `deptry ROOT...` | Skanuje wskazany katalog (najczęściej `.`); można podać kilka katalogów źródłowych naraz. |
| `-i`/`--ignore KODY` | Pomija wskazane kody błędów (`DEP001,DEP002,...`), rozdzielone przecinkiem. |
| `-pri`/`--per-rule-ignores MAPA` | Ignoruje konkretny kod błędu tylko dla wskazanych pakietów. |
| `-o`/`--json-output PLIK` | Zapisuje wynik jako JSON (obok tekstowego na stdout) — dobre do automatycznego przetwarzania. |
| `-e`/`--exclude`, `-ee`/`--extend-exclude` | Wzorce katalogów/plików pomijanych przy skanowaniu (domyślnie m.in. `venv`, `tests`, `.git`). |
| `-rf`/`--requirements-files PLIKI` | Wskazuje plik(i) `requirements.txt` zamiast/obok `pyproject.toml`. |
| `-v`/`--verbose` | Pokazuje **dokładnie**, jaką konfigurację i jaki „backend" deklaracji zależności (Poetry/uv/PDM/PEP 621/setuptools) wykrył — nieocenione przy diagnozowaniu „dlaczego deptry nie widzi mojej zależności". |
| `-nb`/`--ignore-notebooks` | Pomija pliki `.ipynb` przy skanowaniu importów. |
| `-go`/`--github-output` | Format adnotacji GitHub Actions zamiast zwykłego tekstu. |
| `-kf`/`--known-first-party` | Wskazuje moduły traktowane jako „własne" (nie zależności zewnętrzne). |
| `--no-ansi` | Wyłącza kolory/formatowanie ANSI — czystszy log do przetwarzania tekstowego. |

Kody błędów `deptry`: **DEP001** import bez deklaracji (pakiet w ogóle niezainstalowany/nieznany) —
**DEP002** zależność zadeklarowana, ale nieużywana w kodzie — **DEP003** import działający tylko
dzięki temu, że pakiet jest **tranzytywną** zależnością czegoś innego (zainstalowany, ale nie
zadeklarowany wprost — krucha sytuacja) — **DEP004** zależność `dev`/opcjonalna użyta w kodzie
produkcyjnym.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026)

Próby w `python-jakosc-kodu/proby/`.

### `pyrefly`

Projekt testowy: `matematyka.py` (funkcje z adnotacjami `int`/`str`) + `glowny.py`
(`from matematyka import dodaj, powitanie`, wywołanie `dodaj(2, "trzy")` — celowy błąd: `str` tam,
gdzie adnotacja mówi `int`).

**5.1 Krytyczne odkrycie potwierdzone testem: `pyrefly check` bez configu NIE łapie błędu typu**
```bash
pyrefly check glowny.py
```
Wynik próby: `INFO 0 errors` — **błąd `dodaj(2, "trzy")` NIE został wykryty**, mimo oczywistej
niezgodności typu. Przyczyna (potwierdzona w `--help`): bez pliku `pyrefly.toml` w projekcie `pyrefly`
używa domyślnie **`preset basic`** — cytat z opisu presetu: „Minimal checking preset for
unconfigured projects... **Stricter checks like... broader call-shape or assignment validation are
disabled**." Kontrola kształtu wywołania funkcji (czy przekazany argument pasuje typem) jest w tym
presecie **wyłączona**. **To jest najważniejsza rzecz do zapamiętania o `pyrefly` na tym serwerze —
naiwne `pyrefly check` daje fałszywe poczucie bezpieczeństwa.**

**5.2 Naprawa: `--preset default` łapie ten sam błąd**
```bash
pyrefly check --preset default glowny.py
```
Wynik próby:
```
ERROR Argument `Literal['trzy']` is not assignable to parameter `b` with type `int` in function `matematyka.dodaj` [bad-argument-type]
 --> glowny.py:5:27
  |
5 |     wynik: int = dodaj(2, "trzy")  # blad typu: str zamiast int
  |                           ^^^^^^
 INFO 1 error
```
**Kod wyjścia 1.** To dokładnie odpowiada wpisowi w rejestrze serwera (`wywolanie: "pyrefly check
--preset default"`) — **zawsze dodawaj `--preset default` (albo `strict`) przy pierwszym kontakcie z
projektem bez istniejącego `pyrefly.toml`**, inaczej kontrola typów jest złudna.

**5.3 Wynik w formacie JSON (do automatycznego przetwarzania)**
```bash
pyrefly check --preset default glowny.py --output-format json -o -
```
Wynik: JSON z polami `line`, `column`, `path`, `name` (`"bad-argument-type"`), `description`,
`severity` — pole `name` to stabilny identyfikator reguły do filtrowania/liczenia błędów w skrypcie
agenta, czytelniejszy niż numeryczne `code`.

**5.4 Krytyczna pułapka potwierdzona testem: `pyrefly init` może zawiesić automatyzację**
```bash
pyrefly init .          # NIEBEZPIECZNE w skrypcie nieinteraktywnym!
```
Wynik próby: gdy w projekcie są błędy, `pyrefly init` **po zapisaniu configu samo uruchamia
`pyrefly check`**, a przy znalezionych błędach **pyta interaktywnie**: „Would you like to suppress
them? (y/N):" — w naszym pierwszym teście uruchomionym jako `bash -s < skrypt.sh` przez SSH to pytanie
**skonsumowało resztę skryptu ze strumienia wejściowego jako (bezsensowną) odpowiedź**, przerywając
wykonanie kolejnych kroków bez żadnego jawnego komunikatu błędu. **Naprawa potwierdzona testem**:
```bash
pyrefly init --non-interactive .
```
Wynik: `INFO New config written to .../pyrefly.toml`, `INFO 1 error` (informacyjnie, bez pytania),
**kod wyjścia 0** — bezpieczne w pełni automatycznej pracy agenta. **Zawsze używaj
`--non-interactive` przy wywoływaniu `pyrefly init` z poziomu agenta.**

**5.5 Po zapisaniu `pyrefly.toml` — `pyrefly check` bez `--preset` już łapie błąd**
```bash
pyrefly check
```
Wynik: identyczny błąd `[bad-argument-type]` jak w 5.2, **bez** podawania `--preset default` —
obecność **jakiegokolwiek** pliku `pyrefly.toml` w projekcie (nawet minimalnego, z samym
`project-includes`) przełącza domyślne zachowanie z `basic` na pełną kontrolę. Wniosek praktyczny:
**pierwszy krok pracy z projektem klienta powinien to być `pyrefly init --non-interactive .`**, żeby
wszystkie kolejne, prostsze wywołania `pyrefly check` były już w pełni wiarygodne.

**5.6 `--preset strict` dla porównania**
```bash
pyrefly check --preset strict glowny.py
```
Wynik: ten sam błąd `bad-argument-type` (naturalny nadzbiór `default`) — `strict` dokłada dodatkowe
reguły ponad `default`, nie zastępuje ich.

**5.7 Naprawa kodu i czysty wynik**
```bash
sed -i 's/dodaj(2, "trzy")/dodaj(2, 3)/' glowny.py
pyrefly check
```
Wynik: `INFO 0 errors`, **kod wyjścia 0** — potwierdza, że po naprawie kontrola przechodzi czysto z
tą samą, już zapisaną konfiguracją.

**5.8 `dump-config` — diagnostyka rozwiązywania importów**
```bash
pyrefly dump-config glowny.py
```
Wynik: `Using interpreter: /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python3`, lista
`Covered files`, `Site package path queried from interpreter: [...]` — pierwszy krok diagnozy, gdy
`pyrefly` „nie widzi" pakietu zainstalowanego przez klienta w innym środowisku niż to domyślnie
wykryte.

**5.9 `snippet` — szybkie sprawdzenie fragmentu bez pliku**
```bash
pyrefly snippet 'x: int = "napis"'
```
Wynik: `ERROR Literal['napis'] is not assignable to int [bad-assignment]`, **kod wyjścia 1**.
**Uwaga**: argument to **pozycyjny parametr wiersza poleceń**, nie stdin — `echo '...' | pyrefly
snippet` **nie zadziała** (błąd „required arguments were not provided").

### `deptry`

Projekt testowy: `pyproject.toml` z `dependencies = ["click"]`; `main.py` z
`import json, os` (biblioteka standardowa — ma być zignorowana) i `from packaging.version import
Version` (pakiet **zainstalowany** w środowisku `deptry`, ale **niezadeklarowany** w
`pyproject.toml`) — `click` zadeklarowany, ale **nigdzie nieużywany** w kodzie.

**5.10 `DEP002` — zależność zadeklarowana, ale nieużywana**
```bash
deptry .
```
Wynik próby:
```
main.py:3:1: DEP003 'packaging' imported but it is a transitive dependency
pyproject.toml: DEP002 'click' defined as a dependency but not used in the codebase
Found 2 dependency issues.
```
**Kod wyjścia 1.** `click` (zadeklarowany, ale nigdzie nie zaimportowany) → `DEP002`, dokładnie jak
oczekiwano.

**5.11 `DEP003` — import działa tylko dzięki zależności tranzytywnej (subtelniejszy niż zwykłe „brak")**
Ten sam przebieg co wyżej: `packaging` **jest** zainstalowane w środowisku (bo jest zależnością
`deptry`/innego zainstalowanego pakietu), więc import **faktycznie działa** — ale ponieważ `main.py`
go używa **bezpośrednio**, a `pyproject.toml` go **nie deklaruje wprost**, `deptry` zgłasza `DEP003`,
nie `DEP001`. To jest **realny, częsty** problem w praktyce: kod działa dziś (bo coś inne przypadkiem
przyciągnęło pakiet jako zależność pośrednią), ale przestanie działać, gdy tamta pośrednia zależność
zniknie/zmieni swoje własne zależności — `deptry` wyłapuje to **zanim** stanie się awarią na
produkcji.

**5.12 `DEP001` — import pakietu, którego w ogóle nie ma w środowisku**
```bash
# main.py: import numpy  (numpy nie jest zainstalowane w tym srodowisku)
deptry .
```
Wynik próby: `main.py:1:8: DEP001 'numpy' imported but missing from the dependency definitions`,
**kod wyjścia 1**. To jest „czyste" (nie tranzytywne) zgłoszenie brakującej zależności — kontrast z
5.11 pokazuje, że `deptry` **rozróżnia** te dwie różne przyczyny tego samego objawu (`ImportError` u
klienta w gorszym scenariuszu), co ułatwia dobranie właściwej naprawy (dodać do `pyproject.toml` vs
zbadać, skąd naprawdę bierze się pakiet).

**5.13 Wynik JSON do automatycznego przetwarzania**
```bash
deptry . -o raport-deptry.json
```
Wynik: plik JSON z tablicą obiektów `{"error": {"code": "...", "message": "..."}, "module": "...",
"location": {"file": "...", "line": ..., "column": ...}}` — struktura gotowa do zliczenia/filtrowania
w skrypcie agenta bez parsowania tekstu.

**5.14 Pomijanie wybranego kodu błędu**
```bash
deptry . --ignore DEP002
```
Wynik: raport zawiera już tylko `DEP003` (transitive), `Found 1 dependency issue` — przydatne, gdy
`DEP002` (nieużywana zależność) jest świadomą decyzją zespołu (np. zależność zarezerwowana na
najbliższą przyszłość) i nie ma być traktowana jako błąd bramki jakości.

**5.15 Tryb diagnostyczny `--verbose` — którą metodę deklaracji zależności wykryto**
```bash
deptry . --verbose
```
Wynik (fragment): „pyproject.toml does not contain a [tool.poetry] section... pyproject.toml contains
a [project] section, so PEP 621 is used..." — jednoznacznie pokazuje, **którą** konwencję
(Poetry/uv/PDM/PEP 621/setuptools) `deptry` rozpoznał w `pyproject.toml` klienta — pierwszy krok, gdy
`deptry` „nie widzi" zależności zadeklarowanych w nietypowym miejscu pliku.

**5.16 Projekt oparty na `requirements.txt` zamiast `pyproject.toml`**
```bash
echo "click" > requirements.txt
deptry . --requirements-files requirements.txt
```
Wynik: identyczne zachowanie jak z `pyproject.toml` (`DEP002` dla `click`, `DEP003` dla `packaging`)
— `deptry` obsługuje oba style deklaracji zależności równorzędnie.

## 5a. Porównanie z mypy i basedpyright – wykrywanie, szybkość, wdrożenie w starym kodzie (02.10.2026)

**Wykrywanie** – `references/bledy.py` z sześcioma typowymi błędami: `Optional` bez sprawdzenia
`None`, `str` zamiast `float`, literówka w atrybucie, brak `return` w jednej ścieżce, niezgodne
nadpisanie metody (Liskov), zły typ elementu listy:

| Narzędzie | Wykryte | Uwagi |
|---|---|---|
| `pyrefly check bledy.py` (bez configu = preset `basic`) | **0 z 6** | zielony wynik przy sześciu błędach |
| `pyrefly check --preset default` | 6 z 6 | `bad-argument-type`, `missing-attribute`, `bad-return`, `bad-override`, `bad-assignment` |
| `mypy` | 6 z 6 | podpowiada poprawkę („maybe "nazwa"?”) |
| `basedpyright` | 6 z 6 + 7 ostrzeżeń | dodatkowo styl: `Optional` → `X \| None`, brak `@override`, nieużyty parametr; komunikaty po polsku |

**Szybkość** – `pip` z `site-packages` (404 pliki, 134 tys. wierszy), `--threads 8` gdzie dostępne:

| Narzędzie | Czas | CPU | RAM | Błędów |
|---|---|---|---|---|
| `pyrefly --preset default --search-path .` | **0,25–0,32 s** | 1,3–1,5 s | 265 MB | 413 |
| `mypy --ignore-missing-imports` (zimny, `--no-incremental`) | 2,4 s | 2,3 s | 236 MB | 155 (w 39 plikach) |
| `mypy` z pamięcią podręczną (`MYPY_CACHE_DIR` ustawione globalnie) | 0,07 s | – | – | 155 |
| `basedpyright --threads 8` | 3,3 s | **40,8 s** | 465 MB | 1119 + 15 069 ostrzeżeń |

**Liczby błędów nie są porównywalne między narzędziami** – każde ma inne reguły domyślne. Porównuj
stan jednego narzędzia w czasie (przed/po zmianie), nie narzędzia między sobą.

**Konfiguracja ścieżek decyduje o wyniku.** Ten sam kod skopiowany do katalogu o innej nazwie niż
pakiet (`duzy_pip/` zamiast `pip/`) dał w pyrefly **1550 błędów, z czego 1178 `missing-import`** –
importy `from pip._internal…` nie miały gdzie się rozwiązać. Po ułożeniu `root/pip/` i
`--search-path .`: 413 (39 `missing-import`). Pierwszy krok na cudzym repozytorium: policz błędy wg
kodu (`--output-format min-text | sed -E 's/.*\[([a-z-]+)\]$/\1/' | sort | uniq -c | sort -rn`) –
jeśli dominuje `missing-import`, popraw ścieżki/środowisko, zanim zaczniesz czytać resztę.

**Wdrożenie w istniejącym kodzie – linia bazowa:**
```bash
pyrefly check --preset default --search-path . pip --baseline baza.json --update-baseline   # zapis stanu
pyrefly check --preset default --search-path . pip --baseline baza.json
#  INFO 0 errors (273 suppressed, …)   – od teraz zgłaszane są tylko NOWE błędy
```
Linię bazową trzymaj w repozytorium i zmniejszaj przy każdej poprawce; w CI uruchamiaj z `--baseline`.

**Wybór narzędzia:** szybka bramka w pętli pracy agenta i duże repozytoria → `pyrefly --preset
default` (lub `strict` dla nowego kodu); projekt z istniejącą konfiguracją mypy → `mypy` (zgodność
z oczekiwaniami zespołu, pluginy np. Django/pydantic); maksymalna surowość i podpowiedzi w edytorze →
`basedpyright` (skill `basedpyright`) – kosztowny CPU, ogranicz wątki. `pyrefly init` potrafi
przenieść istniejącą konfigurację mypy/pyright.

## 6. Jakość studyjna, wydajność na CPU, limity, pułapki

- **Najważniejsza pułapka całego skilla**: domyślny `pyrefly check` na projekcie bez `pyrefly.toml`
  **wygląda** jak pełna kontrola typów, a **nie jest** (`preset basic` wyłącza kontrolę kształtu
  wywołań i przypisań) — potwierdzone bezpośrednim testem z realnym błędem typu, który przeszedł
  niezauważony. **Zawsze** albo uruchamiaj `pyrefly init --non-interactive .` na początku pracy z
  nowym projektem klienta, albo dodawaj `--preset default` (lub `strict`) do każdego wywołania
  `pyrefly check` bez configu.
- **`pyrefly init` z domyślnymi ustawieniami pyta interaktywnie** i w kontekście automatyzacji
  (potok/skrypt bez terminala) to realne ryzyko nieoczekiwanego zachowania — zawsze
  `--non-interactive`.
- **`deptry` klasyfikuje względem ŚRODOWISKA URUCHOMIENIA, nie względem projektu klienta** — jeśli
  agent uruchomi systemowe `deptry` (własne środowisko) na projekcie klienta z zupełnie innym
  zestawem zainstalowanych zależności, wyniki `DEP001`/`DEP003` będą mylące. Zawsze uruchamiaj
  `deptry` **z tego samego środowiska Python**, w którym normalnie uruchamia się/instaluje projekt
  klienta (jeśli klient ma własne `.venv` z zainstalowanym `deptry`, użyj tamtego, nie
  `/danaco-nexus/danaco-programs/bin/deptry`).
- **Wydajność — potwierdzone empirycznie na małym projekcie, ekstrapolacja jakościowa na duży**: obie
  kontrole na 1–2-plikowych projektach testowych zajęły ułamki sekund (`pyrefly check`: 70–100 ms
  łącznie ze startem procesu; `deptry .`: rząd sekundy, głównie narzut startu interpretera i
  wczytania metadanych pakietów) — nasz test **nie** obejmował repozytorium rzędu dziesiątek tysięcy
  plików, więc nie możemy podać tu zmierzonej liczby dla „dużego repo"; przewaga `pyrefly`
  (implementacja w Rust, wielowątkowość przez `--threads`) jest architektoniczną cechą narzędzia
  (dokumentowaną przez autorów jako główny powód jego powstania obok mypy/pyright), nie czymś, co
  ujawniło się w naszym małym teście — potraktuj to jako uzasadnienie **do wypróbowania** na
  konkretnym dużym repozytorium klienta, jeśli obecny checker jest zbyt wolny, a nie jako gwarancję
  konkretnej wielokrotności przyspieszenia.
- **`pyrefly snippet` wymaga argumentu pozycyjnego, nie stdin** (przepis 5.9) — częsty błąd przy
  pierwszym użyciu.
- **`deptry` nie zna wersji/podatności pakietów** — tylko fakt obecności/braku deklaracji; do
  bezpieczeństwa zależności zawsze dokładaj `osv-scanner`/`trivy` osobno.
- **Poprzeczka jakości**: dla tej paczki jakością jest **brak fałszywego poczucia bezpieczeństwa** —
  najgorszy możliwy wynik to zielony raport, który **nie** odzwierciedla stanu kodu (jak w 5.1).
  Zawsze udokumentuj klientowi/w logu zadania, **z jakim presetem** uruchomiono `pyrefly` i **z jakiego
  środowiska** uruchomiono `deptry`, żeby wynik był odtwarzalny i interpretowalny.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Bramka jakości Python u klienta (proponowana kolejność)**: `deptry .` (zależności) →
  `pyrefly check --preset default` albo `pyrefly check` (po `pyrefly init`) (typy) → `ruff check .`
  (styl/nieużywane zmienne lokalne, martwy kod w pliku) → `pytest` (testy). Cztery różne warstwy,
  żadna nie zastępuje pozostałych.
- **`pyrefly` + `basedpyright`/`mypy` na tym samym repozytorium**: jeśli klient już ma konfigurację
  jednego z nich, `pyrefly init --migrate-from mypy` (albo `pyright`) przenosi ustawienia zamiast
  zaczynać od zera — sprawdź `--dry-run --print-config` najpierw, żeby zobaczyć wynik migracji bez
  zapisu.
- **`deptry` + `pip`/`uv`**: po naprawieniu `DEP001` (dopisanie brakującej zależności do
  `pyproject.toml`) uruchom `uv sync`/`pip install -e .`, żeby zainstalować naprawdę, potem
  **ponownie** `deptry .` jako weryfikację, że problem faktycznie zniknął (nie tylko że plik configu
  wygląda poprawnie).
- **Weryfikacja wyniku dla automatyzacji agenta**: sprawdzaj **kod wyjścia** obu narzędzi (`0` = brak
  problemów) jako pierwszą bramkę, a przy błędzie parsuj wynik `--output-format json`
  (`pyrefly`)/`-o plik.json` (`deptry`) zamiast tekstu — stabilniejsze pola (`name`/`code`) niż
  dopasowywanie tekstu komunikatu, który może się zmienić między wersjami.
- **Po naprawie błędu typu wskazanego przez `pyrefly`**: jeśli poprawka dotyczy kodu, który wcześniej
  był profilowany pod kątem wydajności, rozważ ponowny przebieg `scalene`/`0x` (skill
  `profilery-wydajnosci`) — poprawki typów czasem zmieniają kształt kodu na tyle, że warto potwierdzić,
  że wydajność się nie pogorszyła.

## 8. Licencja

- **`pyrefly`**: **MIT** (Meta Platforms, Inc.) — zweryfikowane w
  `pyrefly-1.3.1.dist-info/METADATA` (`Classifier: License :: OSI Approved :: MIT License`) na
  serwerze. Bez ograniczeń użycia komercyjnego.
- **`deptry`**: **MIT** — zweryfikowane w `deptry-0.25.1.dist-info/METADATA`
  (`License-Expression: MIT`). Bez ograniczeń użycia komercyjnego.
- Żaden z dwóch programów nie korzysta z modeli AI ani zasobów o odrębnej licencji — oba analizują
  wyłącznie kod/metadane pakietów wskazane przez użytkownika.
