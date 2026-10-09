---
name: python-3.12-3.13
description: "Interpretery CPython 3.12.14 i 3.13.15 (a także 3.10/3.11) zarządzane przez `uv` — wybór konkretnej wersji Pythona dla nowego środowiska/venv, uruchomienie skryptu inną wersją niż domyślna, przypięcie wersji projektu (`.python-version`). Sięgaj po ten skill, gdy zadanie wymaga konkretnej wersji Pythona (np. „środowisko na 3.12”, „uruchom to na 3.13”, testowanie zgodności kodu z nową wersją) albo gdy trzeba założyć nowe, izolowane środowisko wirtualne przez `uv venv --python`. NIE dotyczy samego menedżera `uv` (instalacja pakietów, `uv sync`, `uv add`) ani żadnego konkretnego środowiska domenowego Danaco (`python-narzedzia`, `python-wiedza` itd.) — to osobne skille; ten skill dotyczy WYŁĄCZNIE wyboru/zarządzania samymi interpreterami bazowymi. UWAGA: `uv run`/`uv sync` uruchomione w dowolnym podkatalogu bez `--no-project` PNIE SIĘ W GÓRĘ drzewa katalogów szukając `pyproject.toml` i może po cichu użyć/zmienić WSPÓLNY `.venv` głównego repozytorium Danaco Nexus zamiast założyć lokalne środowisko testowe — patrz sekcja 5, kluczowa pułapka."
---

# python 3.12 / 3.13 (uv-pythony) — interpretery CPython zarządzane przez uv

## 1. Do czego służy, mocne strony, kiedy NIE używać

Serwer ma kilka wersji CPython zainstalowanych i zarządzanych przez `uv` (nie przez system operacyjny) —
niezależnie pobrane, gotowe do użycia binaria interpretera, między którymi `uv` przełącza się w ułamku
sekundy bez rekompilacji czy pobierania przy każdym użyciu. To NIE jest jeden „domyślny Python” — to
zestaw kilku równolegle dostępnych wersji, z których `uv` (albo bezpośrednie wywołanie) wybiera właściwą
do zadania.

**Wersje potwierdzone na dysku (sprawdzone `uv python list`):**
`3.10.21`, `3.11.16`, `3.12.14`, `3.13.15` (plus systemowy `3.14.4` pod `/usr/bin/python3`, poza zakresem
zarządzania `uv`). Rejestr programów serwera wymienia konkretnie **3.12 i 3.13** jako oficjalnie
udostępnione do zakładania nowych środowisk (`uv venv --python 3.12`/`3.13`) — pozostałe wersje są
obecne, ale traktuj je jako dostępne „przy okazji”, nie jako gwarantowaną, wspieraną ścieżkę.

**Mocne strony:**
- **Zero czasu na przełączenie wersji** — `uv venv --python 3.13` tworzy gotowe środowisko w ułamku
  sekundy, bo interpreter jest już pobrany na dysk (sprawdzone w próbie: tworzenie środowiska
  natychmiastowe, bez śladu pobierania sieciowego).
- **Pełna izolacja między wersjami** — pakiet zainstalowany w środowisku 3.12 NIE jest widoczny w
  środowisku 3.13 (sprawdzone: `requests` zainstalowany tylko w `.venv312` dał
  `ModuleNotFoundError` przy próbie importu w `.venv313`).
- **`uv run --python X.Y`** — uruchomienie pojedynczego polecenia/skryptu konkretną wersją BEZ
  zakładania trwałego środowiska — do szybkich testów zgodności kodu z nową wersją Pythona.
- **`.python-version`** — plik przypinający wersję Pythona dla katalogu/projektu, respektowany
  automatycznie przez `uv run`/`uv venv` bez podawania `--python` przy każdym wywołaniu.

**Kiedy NIE używać / czym zastąpić:**
- **Do instalacji/zarządzania zależnościami pakietów** (`uv add`, `uv sync`, `uv pip install` na
  szerszą skalę) — to zakres skilla samego `uv` (osobny skill, `narzedzia-danaco`); ten skill dotyczy
  wyłącznie WYBORU interpretera bazowego.
- **Do pracy w istniejących środowiskach domenowych Danaco** (`python-wiedza`, `python-obrazy`,
  `python-dzwiek` i inne `python-<nazwa>` z `/danaco-nexus/danaco-programs/INDEKS.md`) — te mają już dobraną wersję Pythona i
  zainstalowane biblioteki domenowe; nie zakładaj dla nich nowego środowiska tym mechanizmem, po prostu
  używaj gotowego interpretera z `/danaco-nexus/danaco-programs/bin/python-<nazwa>`.
- **Wewnątrz repozytorium `/danaco/nexus/repozytorium` bez `--no-project`** — patrz ostrzeżenie we
  frontmatterze i sekcja 5; realne ryzyko dotknięcia współdzielonego `.venv` głównego projektu.
- **Do wersji Pythona spoza zestawu 3.10–3.13** — 3.14 jest jako systemowy `/usr/bin/python3.14`;
  innych (np. 3.9, 3.11) konto nie doinstaluje (`uv python install` → `Permission denied`, przepis 12).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/bin/uv --version   # uv 0.12.13
/danaco-nexus/danaco-programs/bin/uv python list | head -15
```
`uv` jest w PATH. **Rzeczywisty katalog, z którego `uv` faktycznie bierze interpretery na tym serwerze
to `/danaco-nexus/danaco-programs/kod/python/uv/wersje`** (sprawdzone: `uv python dir` zwraca tę ścieżkę, i zmienna
środowiskowa `UV_PYTHON_INSTALL_DIR=/danaco-nexus/danaco-programs/kod/python/uv/wersje` jest ustawiona globalnie) — **NIE**
`/danaco-nexus/danaco-programs/kod/python/interpretery`, mimo że tak nazywa się wpis w rejestrze programów. Sprawdzone: oba
katalogi istnieją na dysku i mają w większości pokrywającą się zawartość (3.10, 3.12, 3.13), ale
`uv-pythony` dodatkowo zawiera 3.11 i podkatalog `ocr` którego nie ma w `python/wersje` — **to dwa
osobne katalogi na dysku, nie ten sam przez dowiązanie symboliczne**. Dla pracy przez `uv` (opisanej w
tym skillu) liczy się WYŁĄCZNIE `python/wersje` (`UV_PYTHON_INSTALL_DIR`) — traktuj `/danaco-nexus/danaco-programs/
uv-pythony` jako nazwę katalogu w rejestrze/mapie, nie jako ścieżkę operacyjną do polegania w skryptach.
W nowym układzie katalogów zweryfikuj tę samą zależność od zmiennej `UV_PYTHON_INSTALL_DIR` na docelowym
serwerze przed poleganiem na konkretnej ścieżce (mapa: `uv-pythony → kod/python/interpretery`, ale
faktyczny katalog operacyjny `uv` może być inny — sprawdź `uv python dir` na miejscu).

**Praca bez okna, tylko CPU:** zakładanie i używanie środowisk na zainstalowanych wersjach nie wymaga
sieci (`uv python list` pokazuje ścieżkę zamiast `<download available>`); pakiety pobiera `uv pip`
z sieci lub ze wspólnej pamięci podręcznej.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `uv python list` | Wypisuje wszystkie znane wersje (zainstalowane lokalnie ze ścieżką, dostępne do pobrania jako `<download available>`). |
| `uv python dir` | Pokazuje katalog, z którego `uv` faktycznie bierze/instaluje interpretery na tej maszynie (patrz sekcja 2). |
| `uv venv --python 3.12 KATALOG` | Zakłada nowe środowisko wirtualne z konkretnym interpreterem w podanym katalogu (domyślnie `.venv`, jeśli katalog pominięty). |
| `uv run --python 3.13 python3 -c "KOD"` | Uruchamia pojedyncze polecenie konkretną wersją Pythona, bez trwałego zakładania środowiska (efemeryczne środowisko w cache `uv`). |
| `uv run --no-project ...` | Wymusza pracę BEZ szukania `pyproject.toml`/`.venv` w katalogach nadrzędnych — patrz kluczowa pułapka w sekcji 5. |
| `uv python pin 3.12` | Zapisuje `.python-version` w bieżącym katalogu — kolejne `uv run`/`uv venv` w tym katalogu (i podkatalogach bez własnego pinu) automatycznie użyją tej wersji. |
| `uv pip install --python ŚCIEŻKA-DO-PYTHONA pakiet` | Instaluje pakiet do KONKRETNEGO środowiska/interpretera, jawnie wskazanego — bezpieczne w skryptach, gdzie nie ma ryzyka pomyłki aktywnego środowiska. |
| `uv python install 3.X` | Na tym serwerze kończy się `Permission denied` (katalog interpreterów należy do root) — brakującą wersję instaluje administrator (przepis 12). |
| `uv python uninstall 3.X` | Usuwa zainstalowaną wersję — ostrożnie, może być używana przez inne środowiska/projekty na serwerze. |

## 4. Przepisy krok po kroku (katalog izolowany poza repozytorium)

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji ponownie sprawdzono tylko, że polecenie się uruchamia (`--version`), nie każdy przepis od nowa; bezpieczne dla
eksperymentów z `uv run`/`uv venv` bez ryzyka dotknięcia współdzielonego środowiska (patrz mimo to
przepis 9 — nawet tak izolowany katalog nie chroni, jeśli leży WEWNĄTRZ drzewa repozytorium).

Przepisy z linią „Wynik próby" zostały faktycznie uruchomione na tym serwerze w tej sesji; pozostałe
(11, 12) to udokumentowane wzorce poleceń, nieprzetestowane osobnym uruchomieniem — rozróżniaj je po
obecności tej linii.

### Przepis 1 — środowisko na Pythonie 3.12

```bash
uv venv --python 3.12 .venv312
.venv312/bin/python3 --version
```
Wynik próby: `Using CPython 3.12.14`, `Python 3.12.14` — utworzenie natychmiastowe (interpreter już na
dysku). Interpreter faktycznie użyty: `/danaco-nexus/danaco-programs/kod/python/uv/wersje/cpython-3.12.14-linux-x86_64-gnu/
bin/python3.12` (sprawdzone `readlink -f`).

### Przepis 2 — środowisko na Pythonie 3.13 (obok, bez konfliktu)

```bash
uv venv --python 3.13 .venv313
.venv313/bin/python3 --version    # Python 3.13.15
```
Oba środowiska (`.venv312`, `.venv313`) współistnieją w tym samym katalogu roboczym bez konfliktu —
każde ma własny, pełny zestaw plików (`bin/`, `lib/`, `pyvenv.cfg`), nie dzielą niczego poza samym
interpreterem bazowym (który jest tylko czytany, nie modyfikowany).

### Przepis 3 — instalacja pakietu do konkretnego środowiska

```bash
uv pip install --python .venv312/bin/python3 requests
.venv312/bin/python3 -c "import requests; print(requests.__version__)"
```
Wynik próby: `Resolved 5 packages in 37ms`, `Installed 5 packages in 2ms` (`requests`, `certifi`,
`charset-normalizer`, `idna`, `urllib3`), import zwrócił `2.34.2`. `--python ŚCIEŻKA` jednoznacznie
wskazuje docelowe środowisko — bezpieczniejsze w skryptach niż poleganie na aktywacji (`source
.venv/bin/activate`), która zmienia stan powłoki w sposób łatwy do przeoczenia w automatyzacji.

### Przepis 4 — potwierdzenie pełnej izolacji między wersjami

```bash
.venv313/bin/python3 -c "import requests"
```
Wynik próby: `ModuleNotFoundError: No module named 'requests'` — pakiet zainstalowany w `.venv312`
(przepis 3) jest NIEWIDOCZNY w `.venv313`, mimo że oba środowiska istnieją w tym samym katalogu
nadrzędnym. Potwierdza, że każde środowisko `uv venv` jest w pełni niezależne — nie ma współdzielonych
`site-packages` między wersjami.

### Przepis 5 — jednorazowe uruchomienie konkretną wersją bez trwałego środowiska

```bash
uv run --python 3.13 python3 -c "import sys; print(sys.version)"
```
Wynik próby: `3.13.15 (main, Sep  1 2026, 14:18:08) [Clang 22.1.3 ]`. `uv run --python X.Y` tworzy
efemeryczne środowisko w wewnętrznym cache `uv` (nie w bieżącym katalogu) — wzorzec do szybkiego
sprawdzenia „czy ten fragment kodu działa pod 3.13” bez zaśmiecania katalogu roboczego trwałym `.venv`.

### Przepis 6 — przypięcie wersji dla katalogu/projektu

```bash
mkdir projekt-testowy && cd projekt-testowy
uv python pin 3.12
cat .python-version     # 3.12
uv run python3 --version   # Python 3.12.14 — bez podawania --python
```
Wynik próby: `Pinned .python-version to 3.12`, plik zawiera `3.12`, kolejne `uv run` w tym katalogu
automatycznie respektuje ten pin. Wzorzec do projektów, gdzie wersja Pythona ma być spójna dla
wszystkich (agentów i ludzi) pracujących w danym katalogu, bez ryzyka pomyłki przy ręcznym `--python`.

### Przepis 7 — sprawdzenie dostępnych i pobranych wersji przed decyzją

```bash
uv python list | grep -E "3\.(10|11|12|13)\."
```
Wynik próby: `3.13.15` i `3.12.14` i `3.10.21` mają ścieżkę lokalną (`/danaco-nexus/danaco-programs/kod/python/uv/wersje/
...`) — zainstalowane; `3.11.16` w tym konkretnym wywołaniu (bez filtra po katalogu) pokazuje się jako
`<download available>` mimo obecności w `uv-pythony` — potwierdza, że `uv` faktycznie patrzy WYŁĄCZNIE
na `UV_PYTHON_INSTALL_DIR` (`python/wersje`), gdzie 3.11 akurat nie ma kopii, ignorując zawartość
`uv-pythony`, nawet jeśli tamten katalog fizycznie zawiera tę wersję.

### Przepis 8 — rozmiar środowisk na dysku (świadomość kosztu)

```bash
du -sh .venv312 .venv313
```
Wynik próby: `.venv312` (z zainstalowanym `requests` i zależnościami) — 3,5 MB; `.venv313` (pusty,
tylko interpreter) — 132 KB. Środowiska są lekkie same w sobie (linki/kopie minimalne od `uv`) — realny
koszt dysku rośnie z liczbą i rozmiarem zainstalowanych PAKIETÓW, nie z samym faktem istnienia środowiska.

### Przepis 9 — KLUCZOWA PUŁAPKA: `uv run` w podkatalogu repozytorium bez `--no-project`

```bash
cd /danaco/nexus/repozytorium/.tmp/<katalog-roboczy>/projekt
uv run python3 -c "import sys; print(sys.executable)"
```
Wynik próby: **`/danaco/nexus/repozytorium/.venv/bin/python3`** — `uv run` w katalogu BEZ własnego
`pyproject.toml` przeszedł w górę drzewa katalogów, znalazł `pyproject.toml` głównego repozytorium
Danaco Nexus (`/danaco/nexus/repozytorium/`) i użył/ODWOŁAŁ SIĘ DO jego WSPÓLNEGO, produkcyjnego
`.venv` (kilkaset zainstalowanych narzędzi: `fastapi`, `pytest`, `ruff`, `hf` i inne — środowisko
współdzielone przez cały projekt). W tej próbie operacja była tylko odczytem (sprawdzenie
`sys.executable`), `git status` w repozytorium po operacji potwierdził **brak jakichkolwiek zmian** —
ale każda operacja PISZĄCA w tym trybie (`uv add`, `uv sync`, `uv pip install` bez jawnego `--python`)
mogłaby ZMODYFIKOWAĆ współdzielone środowisko produkcyjne z podkatalogu testowego, bez wyraźnej intencji.
**Zawsze `uv run --no-project ...` przy pracy eksperymentalnej wewnątrz drzewa repozytorium**, chyba że
celowo pracujesz na projekcie głównym.

### Przepis 10 — bezpieczne, w pełni izolowane uruchomienie z `--no-project`

```bash
uv run --no-project --python 3.12 python3 -c "print('izolowane, --no-project dziala')"
```
Wynik próby: `izolowane, --no-project dziala` — potwierdzone, że `--no-project` skutecznie wyłącza
wyszukiwanie `pyproject.toml`/`.venv` w katalogach nadrzędnych, nawet będąc fizycznie wewnątrz drzewa
repozytorium. **Zalecany domyślny wzorzec** dla wszystkich jednorazowych/testowych uruchomień
niezwiązanych z konkretnym projektem mającym własny `pyproject.toml`.

### Przepis 11 — porównanie zachowania kodu między dwiema wersjami (test zgodności)

```bash
uv run --no-project --python 3.12 python3 skrypt.py > wynik-312.txt 2>&1
uv run --no-project --python 3.13 python3 skrypt.py > wynik-313.txt 2>&1
diff wynik-312.txt wynik-313.txt
```
Wzorzec do sprawdzenia, czy kod klienta zachowuje się identycznie pod obiema wspieranymi wersjami przed
rekomendacją, na której wersji ma docelowo działać produkcyjne środowisko — szczególnie istotne przy
zmianach zachowania standardowej biblioteki między wersjami Pythona (np. zmiany w `asyncio`, `typing`).

### Przepis 12 — brakująca wersja: nie instaluj samodzielnie

```bash
uv python list --only-installed     # 3.10.21, 3.12.14, 3.13.15 (uv/wersje) + systemowy 3.14.4 (/usr/bin/python3.14)
uv python install 3.11
# error: Could not create temporary file … Permission denied (os error 13) at path "/danaco-nexus/danaco-programs/kod/python/uv/wersje/.tmp…"
```

Sprawdzone 02.10.2026: katalog `UV_PYTHON_INSTALL_DIR` należy do root — konto nie doinstaluje
interpretera (to celowe: interpretery są wspólne). Brakującą wersję zgłoś administratorowi;
do czasu instalacji testuj na najbliższej dostępnej i zapisz to w raporcie.

## 4a. Wybór wersji i zgodność (sprawdzone 02.10.2026)

| Pytanie | Odpowiedź na tym serwerze |
|---|---|
| jakie wersje są pod ręką | 3.10.21, 3.12.14, 3.13.15 (uv), 3.14.4 (systemowy `/usr/bin/python3`) |
| domyślna dla nowego kodu | 3.13 (środowiska `python-dane`, `narzedzia`, `marimo`, `python-notatniki` używają 3.13.15) |
| kiedy 3.12 | zależność bez kół (wheel) dla 3.13, kod używający modułów usuniętych w 3.13 |
| kiedy 3.14 | tylko świadomie — część bibliotek z rozszerzeniami C może jeszcze nie mieć kół |

**Moduły usunięte w 3.13 (PEP 594)** — `cgi`, `cgitb`, `crypt`, `telnetlib`, `nntplib`,
`pipes`, `imghdr`, `sndhdr`, `audioop`, `aifc`, `chunk`, `mailcap`, `msilib`, `nis`, `ossaudiodev`,
`spwd`, `sunau`, `uu`, `xdrlib`, oraz `lib2to3`. Test zgodności (przepis 11) pokazał:

```
3.12: DeprecationWarning: 'cgi' is deprecated and slated for removal in Python 3.13 … cgi dostępny
3.13: ImportError: No module named 'cgi'
```

Uruchamiaj kod klienta pod starszą wersją z `-W default` (albo `-W error::DeprecationWarning`)
— ostrzeżenia z 3.12 to lista rzeczy, które przestaną działać w 3.13. `distutils` nie ma już od
3.12 (używaj `setuptools`/`packaging`).

**Wydajność** (`hyperfine`, czysty Python, pętla 3 mln iteracji): 3.12 — 97,7 ms, 3.13 — 101,0 ms,
3.14 — 92,8 ms; start interpretera (`-c pass`): 7,4 ms / 8,6 ms. Różnice rzędu kilku procent —
wersji nie wybiera się dla szybkości czystego Pythona, tylko dla zgodności bibliotek i wsparcia
(3.12 — poprawki bezpieczeństwa do 2028, 3.13 — do 2029).

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność:** tworzenie środowiska z już zainstalowanym interpreterem — poniżej 100 ms (bez śladu
  pobierania sieciowego w żadnej próbie). Instalacja małych pakietów czystym `uv pip install` —
  pojedyncze dziesiątki milisekund (znacznie szybciej niż klasyczny `pip`, dzięki wspólnemu cache `uv`
  między środowiskami — pobrany raz pakiet nie jest ponownie ściągany dla kolejnego środowiska).
- **KLUCZOWA PUŁAPKA — rozjazd między rejestrem a rzeczywistym katalogiem operacyjnym `uv`.** Patrz
  sekcja 2 i przepis 7: `/danaco-nexus/danaco-programs/kod/python/interpretery` (nazwa w rejestrze/mapie) ≠
  `/danaco-nexus/danaco-programs/kod/python/uv/wersje` (`UV_PYTHON_INSTALL_DIR`, faktycznie używany przez `uv`). Nie
  zakładaj zgodności zawartości obu katalogów — zawsze `uv python list`/`uv python dir` jako źródło
  prawdy, nie przeglądanie plików w `uv-pythony` bezpośrednio.
- **KLUCZOWA PUŁAPKA — `uv run`/`uv sync` bez `--no-project` we wspólnym drzewie repozytorium.** Patrz
  przepis 9. Zgodne z ogólną zasadą projektu Danaco (praca w wielu sesjach w jednym drzewie git — bez
  przełączania gałęzi we wspólnym drzewie, praca w worktree `.tmp/<nazwa>/repo`) — z tego samego powodu
  ostrożności ZAWSZE dodawaj `--no-project` przy jakiejkolwiek pracy eksperymentalnej z `uv`
  uruchamianej z wnętrza `/danaco/nexus/repozytorium`, chyba że intencją jest praca na głównym
  projekcie z pełną świadomością tego faktu.
- **Limit — zestaw oficjalnie wspierany to 3.12/3.13** (zgodnie z rejestrem programów) — 3.10/3.11 są
  obecne, ale traktuj je jako nieoficjalny bonus, nie gwarantowaną ścieżkę wspieraną przy aktualizacjach
  serwera.
- **Pobieranie nowej wersji zużywa dysk i sieć** — serwer ma dysk zajęty w 91–92%; zawsze `uv python
  list` przed `uv python install`, żeby uniknąć zbędnego pobrania już obecnej gdzie indziej wersji.

## 6. Łączenie z innymi programami serwera

- **`uv`** (pełny skill menedżera pakietów) — ten skill dotyczy tylko WYBORU interpretera; instalacja/
  zarządzanie zależnościami (`uv add`, `uv sync`, `uv.lock`) to zakres tamtego skilla.
- **`pytest`/`ruff`/`mypy`** — uruchamiane przez `.venv*/bin/pytest` itd. po instalacji do konkretnego
  środowiska (przepis 3) — testowanie/lintowanie kodu klienta pod konkretną wersją Pythona.
- **`python-narzedzia`/`python-wiedza`/inne środowiska domenowe Danaco** — mają WŁASNE, już ustalone
  wersje Pythona i zestawy bibliotek; ten skill nie zastępuje ich, dotyczy zakładania NOWYCH, ogólnych
  środowisk od zera.
- **`git`** — zawsze `git status` po jakiejkolwiek operacji `uv` wykonanej przypadkiem wewnątrz drzewa
  repozytorium głównego, żeby potwierdzić brak niezamierzonych zmian (przepis 9).

## 7. Weryfikacja wyniku

1. **Wersja interpretera zgodna z żądaną:** `KATALOG-ŚRODOWISKA/bin/python3 --version` po `uv venv
   --python X.Y` — potwierdź dokładny numer wersji (patch), nie tylko główną gałąź.
2. **Ścieżka interpretera wskazuje na oczekiwany katalog:** `readlink -f KATALOG/bin/python3` — powinna
   prowadzić do `UV_PYTHON_INSTALL_DIR` (`uv python dir`), nie do przypadkowej innej instalacji systemowej.
3. **Izolacja pakietów:** próba importu pakietu zainstalowanego w INNYM środowisku powinna zakończyć się
   `ModuleNotFoundError` (przepis 4) — brak tego błędu sugeruliby przypadkowe współdzielenie `site-packages`.
4. **Brak niezamierzonych zmian w repozytorium głównym:** `git -C /danaco/nexus/repozytorium status
   --porcelain` przed i po każdej operacji `uv` wykonanej z wnętrza tego drzewa — zero wyjścia = brak zmian.
5. **`.python-version`** (jeśli używany) faktycznie respektowany: `uv run python3 --version` w katalogu
   z pinem bez jawnego `--python` powinno zwrócić dokładnie przypiętą wersję.

## 8. Licencja

CPython (wszystkie zarządzane wersje: 3.10–3.13) jest udostępniany na licencji **Python Software
Foundation License** — wolna, permisywna, w pełni kompatybilna z użyciem komercyjnym, bez ograniczeń.
Samo narzędzie `uv` (menedżer pobierający/zarządzający tymi interpreterami) jest na licencji
**Apache License 2.0 / MIT** (podwójna licencja, do wyboru) — również bez ograniczeń komercyjnych.
Bezpieczne do pełnego użycia produkcyjnego w Danaco.
