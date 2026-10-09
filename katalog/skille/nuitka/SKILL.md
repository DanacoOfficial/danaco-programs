---
name: nuitka
description: "Kompiluje program Python do kodu C i dalej do natywnej binarki (`nuitka skrypt.py`) — tryby: pojedyncza binarka zależna od instalacji Pythona (domyślny, „accelerated\"), `--standalone` (folder gotowy do przeniesienia), `--onefile` (jeden plik wykonywalny), `--module`/`--package` (rozszerzenie importowalne z powrotem do Pythona). Sięgaj po ten skill przy „zrób z tego skryptu binarkę\", „chcę wydać program Python bez instalowania Pythona u klienta\", „przyspiesz ten skrypt kompilacją\", „ukryj kod źródłowy Pythona\", „skompiluj moduł do rozszerzenia .so\", albo gdy trzeba zmierzyć/ porównać rozmiar i czas startu różnych trybów dystrybucji programu Python."
license: >
  Kompilator Nuitka — GNU Affero General Public License v3 (AGPLv3), NIE Apache-2.0 (starsze
  założenie nieaktualne — projekt się relicencjonował, patrz sekcja 8). Kluczowe: dołączony
  „Nuitka Runtime Library Exception" wprost zezwala na to, żeby SKOMPILOWANY PROGRAM (wynik działania
  Nuitki) był w pełni zamknięto-źródłowy/komercyjny, mimo że sam kompilator jest AGPL — ograniczenie
  AGPL dotyczy modyfikacji i redystrybucji samej Nuitki, nie kodu, który się nią kompiluje.
---

# nuitka — kompilacja Pythona do C i natywnej binarki

## 1. Do czego służy i kiedy sięgać

`nuitka` kompiluje program Python do kodu C, a następnie do natywnej binarki przez prawdziwy
kompilator C (`gcc`/`clang`) — w odróżnieniu od „paczerów" typu PyInstaller (które tylko pakują
interpreter + bajtkod w jeden plik), Nuitka **faktycznie tłumaczy** semantykę Pythona na C i
kompiluje ją natywnie, zachowując pełną zgodność z CPython (obsługuje niemal całą składnię i
bibliotekę standardową).

**Cztery główne tryby** (flaga `--mode`, domyślny to `accelerated`):
- **`accelerated`** (domyślny) — kompiluje **tylko wskazany plik wejściowy** do binarki, która **nadal
  zależy od** obecności odpowiednich bibliotek współdzielonych/Pythona w systemie, w którym działa;
  najszybszy do zbudowania, najmniejszy plik wynikowy.
- **`standalone`** — buduje **cały folder** z binarką i wszystkimi zależnościami (łącznie z
  `libpythonX.Y.so`), gotowy do przeniesienia na inną maszynę **bez** instalowania tam Pythona.
- **`onefile`** — to co `standalone`, ale spakowane i skompresowane do **jednego pliku
  wykonywalnego**, który przy starcie sam się rozpakowuje do katalogu tymczasowego.
- **`module`** / **`package`** — kompiluje pojedynczy moduł (albo cały pakiet) do rozszerzenia
  `.so`/`.pyd`, które można **z powrotem zaimportować** w zwykłym Pythonie jak normalny moduł —
  przydatne do przyspieszenia jednego „gorącego" modułu bez kompilowania całej aplikacji.

**Mocne strony:**
- Realna kompilacja do C (nie tylko pakowanie bajtkodu) — dla kodu z ciężkimi pętlami/obliczeniami w
  czystym Pythonie daje realne, choć umiarkowane, przyspieszenie (patrz pomiar w przepisie 5.2).
- `standalone`/`onefile` dają **dystrybucję programu klienta bez wymogu instalowania Pythona** na
  maszynie docelowej — istotne przy przekazywaniu gotowego narzędzia poza serwer Nexusa.
- `module` pozwala przyspieszyć/ukryć **pojedynczy plik** w większym projekcie Python bez przepisywania
  reszty aplikacji.
- Wysoka zgodność z ekosystemem CPython — obsługuje typowe biblioteki, w tym rozszerzenia C (np.
  `zstandard`, patrz przepis 5.9) bez dodatkowej konfiguracji.
- Kompilator jest w pełni lokalny — nie wysyła kodu source do żadnej zewnętrznej usługi (w
  przeciwieństwie do niektórych komercyjnych „code protector" SaaS).

**Kiedy NIE używać i czym zastąpić:**
- **Szybka iteracja podczas rozwoju** → zwykły `python skrypt.py`; kompilacja (sekundy–minuty) ma sens
  dopiero przy **wydaniu** gotowego narzędzia, nie przy każdej zmianie kodu.
- **Cel to tylko „jeden plik do rozdania", bez potrzeby przyspieszenia ani ukrycia kodu** → rozważ
  prościej: `zipapp`/`shiv`/zwykłe archiwum z `requirements.txt`, jeśli klient i tak ma Pythona.
- **Bezpieczne ukrycie tajemnicy handlowej** → kompilacja do C **utrudnia**, ale **nie uniemożliwia**
  inżynierii wstecznej (dekompilatory C istnieją) — nie traktuj tego jako pełnej ochrony, tylko jako
  podniesienie poprzeczki.
- **Środowisko docelowe ma zupełnie inną architekturę CPU/system operacyjny niż serwer budujący** →
  Nuitka kompiluje natywnie dla platformy, na której działa (**brak** cross-compilingu między
  architekturami w standardowej konfiguracji) — buduj na platformie zgodnej z celem albo dostarczaj
  kod źródłowy + instrukcję budowy dla innej platformy.
- **Duże przyspieszenie kodu numerycznego** (macierze, sygnał) → biblioteki wektoryzowane (`numpy`) i
  ich własne kompilowane jądra dają zwykle więcej niż sama kompilacja pętli Python przez Nuitkę;
  Nuitka i tak z nich skorzysta (są to gotowe rozszerzenia C), ale **nie przyspiesza** kodu, który już
  jest w numpy.
- **Kod, który ma zostać poddany review jako czytelny Python** → kompilacja jest krokiem
  **końcowym**, po zaakceptowaniu kodu (`ruff`/`pyrefly`/testy) — nie zastępuje kontroli jakości.

## 2. Uruchamianie na serwerze Nexusa

```
nuitka --version
```
Wynik na tym serwerze:
```
4.2.2
Update status: up to date with stable release '4.2.2' (cached, 3 hours old).
Commercial: None
Python: 3.13.15 (main, Sep  1 2026, 14:18:08) [Clang 22.1.3 ]
Flavor: Python Build Standalone
GIL: yes
Executable: /danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python
OS: Linux
Arch: x86_64
Distribution: Ubuntu (based on Debian) 26.04.1
Version C compiler: gcc (gcc 15).
```
`Commercial: None` potwierdza, że działa wyłącznie **darmowa, otwartoźródłowa** edycja (bez wtyczek
komercyjnych Nuitka Commercial). `Version C compiler: gcc (gcc 15)` potwierdza, że Nuitka **znalazła i
zweryfikowała działający kompilator C** — na tym serwerze zainstalowane są zarówno `gcc` (15.2.0), jak
i `clang`, oraz `patchelf` (0.18.0, używany przy `--standalone`/`--onefile` do poprawy ścieżek
bibliotek współdzielonych) i `ccache` — **wszystkie zależności budowania są już obecne**, nie trzeba
niczego doinstalowywać.

`/danaco-nexus/danaco-programs/bin/nuitka` to nakładka:
```sh
exec /danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python -m nuitka "$@"
```
Nuitka ma **własne, dedykowane środowisko Python 3.13** (`Python Build Standalone`, budowane
Clangiem — to dotyczy samego interpretera URUCHAMIAJĄCEGO Nuitkę, nie wpływa na to, jakim
kompilatorem C Nuitka kompiluje Twój kod, tym jest `gcc`). **Konsekwencja praktyczna**: skrypt, który
kompilujesz, jest analizowany i uruchamiany (w trybie `--module`) w kontekście **tego** interpretera —
jeśli potrzebuje pakietów spoza biblioteki standardowej, muszą być zainstalowane w
`/danaco-nexus/danaco-programs/kod/nuitka/srodowisko/` (przykład z zainstalowanym tam pakietem `zstandard` — patrz
przepis 5.9) albo trzeba wskazać Nuitce inny interpreter przez `--python-for-scons`/uruchomienie jej
z poziomu innego `python -m nuitka` (poza zakresem tego skilla dla prostych zadań klienta).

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

**Co to znaczy konkretnie dla `nuitka` — dobra wiadomość: kompilacja jest w 100% lokalna i offline.**
`gcc`, `ccache`, `patchelf` i cała reszta łańcucha budowania są już zainstalowane na serwerze — Nuitka
nie łączy się z siecią przy zwykłej kompilacji (poza jednym wyjątkiem opisanym niżej).

- **Jeden realny wyjątek sieciowy**: `nuitka --version` w naszym teście wypisało „Update status: up
  to date... (cached, 3 hours old)" — Nuitka **okresowo sprawdza dostępność nowszej wersji** przez
  sieć. To sprawdzenie idzie przez zwykłe HTTPS (port 443) i **powinno** przejść przez pośrednika
  `127.0.0.1:3128` jeśli Nuitka honoruje `HTTPS_PROXY` (nie testowano wprost w tej sesji — jeśli
  agent zauważy opóźnienie przy pierwszym wywołaniu w zadaniu, ustaw `HTTPS_PROXY=http://127.0.0.1:3128`
  przed wywołaniem; sama kompilacja **działa poprawnie nawet bez dostępu do sieci**, to sprawdzenie
  wersji nie blokuje budowy przy niepowodzeniu).
- **CPU-only nie jest ograniczeniem** — kompilacja C i sam skompilowany program działają wyłącznie na
  CPU, GPU nie wchodzi w grę.
- **Limity `run_program` mają praktyczne znaczenie przy `--standalone`/`--onefile`**: folder
  `*.dist` waży w naszych testach **36 MB** dla niemal pustego skryptu (bo zawiera całą
  `libpython3.13.so`) — mieści się z zapasem w limicie 1,5 GB, ale zbliża się do limitu **40 plików**
  jeśli projekt ma więcej zależności (każda biblioteka współdzielona to osobny plik); przy większych
  projektach zwracaj wynik jako **jeden plik onefile** (przepis 5.3) albo jako `jako_zip`/`tar` całego
  folderu standalone zamiast dziesiątek osobnych plików.
- **Katalog roboczy znika po zadaniu** — jeśli chodzi o **dystrybucję** binarki do klienta (nie o
  jednorazowe uruchomienie na serwerze), to właśnie plik `.bin`/folder `.dist` jest wynikiem zadania,
  który ma wrócić do klienta — pamiętaj, żeby wskazać go jako wynik `run_program`, nie zostawiać
  tylko w logu.
- **Katalogi budowy (`*.build/`) są duże i zbędne dla klienta** — zawierają pośrednie pliki `.c`/`.o`,
  pliki `ccache-*.txt`, `scons-report.txt` — **nie** są potrzebne do uruchomienia skompilowanego
  programu; usuń je przed zwróceniem wyniku (`rm -rf *.build`), żeby nie zużywać niepotrzebnie limitu
  plików/rozmiaru `run_program`.

## 4. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `--mode=accelerated` (domyślny) | Kompiluje tylko plik wejściowy; wynik zależy od obecności Pythona/bibliotek w systemie docelowym. |
| `--standalone` | Skrót na `--mode=standalone` — folder `*.dist/` ze wszystkim potrzebnym; **domyślnie włącza `--follow-imports`**. |
| `--onefile` | Skrót na `--mode=onefile` — jeden plik, samorozpakowujący się do katalogu tymczasowego przy starcie. |
| `--module` | Kompiluje **jeden plik** do rozszerzenia `.so`/`.pyd` importowalnego z powrotem do Pythona. |
| `--follow-imports` | Wchodzi we **wszystkie** importowane moduły i też je kompiluje/dołącza. Domyślnie **wyłączone** w trybie `accelerated` — patrz krytyczna pułapka w przepisie 5.7! |
| `--follow-import-to=MODUŁ` | Jak wyżej, ale tylko dla wskazanego modułu/pakietu (precyzyjniejsze niż `--follow-imports` na całości). |
| `--nofollow-import-to=WZORZEC` | Wyklucza wskazany moduł/pakiet z podążania (nawet gdy `--follow-imports` jest włączone) — wspiera wzorce (`*.tests`). |
| `--include-package=PAKIET` / `--include-module=MODUŁ` | Wymusza dołączenie konkretnego pakietu/modułu do wyniku, nawet jeśli Nuitka by go pominęła. |
| `--output-dir=KATALOG` | Katalog, w którym mają powstać pliki wynikowe i budowy (domyślnie bieżący). |
| `--output-filename=NAZWA` | Wymusza nazwę pliku wynikowego (zamiast domyślnej wywiedzionej z nazwy skryptu). |
| `--report=PLIK.xml` | Zapisuje szczegółowy raport kompilacji (czasy, cache, rozmiary obiektów) w XML — patrz przepis 5.6. |
| `--onefile-tempdir-spec=WZORZEC` | Gdzie `--onefile` ma się rozpakowywać przy starcie; domyślnie unikalny katalog czyszczony po zakończeniu — ustaw stałą ścieżkę, żeby uniknąć powtórnego rozpakowywania przy każdym uruchomieniu. |
| `--lto=yes` | Optymalizacja Link-Time — może skrócić/przyspieszyć wynik kosztem dłuższej kompilacji; przydatne przy finalnym wydaniu, nie podczas iteracji. |
| `-j`/przez zmienną `NUITKA_NUM_PARALLEL_JOBS` | Liczba równoległych zadań kompilacji C — na współdzielonym serwerze (32 rdzenie, wielu autorów naraz) **nie** ustawiaj agresywnie wysoko, zostaw wartość domyślną albo ogranicz. |
| `--python-flag=FLAGA` | Przekazuje flagi jak dla zwykłego `python` (`-S`/`no_site`, `-O`/`no_asserts`, `no_docstrings`, `-u`/`unbuffered` itd.) do skompilowanego programu. |
| `--python-debug` | Buduje wariant z symbolami debugowania (do diagnostyki błędów kompilacji, nie do zwykłego wydania). |
| `--show-progress` / `--show-memory` | Więcej informacji podczas długiej kompilacji dużych projektów. |
| `CC`/`CXX` (zmienne środowiskowe) | Wymuszają konkretny kompilator C/C++ — patrz symulacja błędu w przepisie 5.5; normalnie **nie ustawiaj**, Nuitka sama znajduje `gcc`. |

## 5. Przepisy krok po kroku (przetestowane 28.09.2026)

Wszystkie kompilacje uruchamiane jako
`flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 nuitka ...`
zgodnie z zasadami pracy na współdzielonym serwerze. Próby w `nuitka/proby/`.

**5.1 Prosty skrypt → binarka (tryb domyślny, `accelerated`)**
```bash
cat > prosty.py << 'EOF'
def powitaj(imie):
    return f"Czesc, {imie}!"
if __name__ == "__main__":
    print(powitaj("Nexus"))
EOF
nuitka prosty.py
./prosty.bin
```
Wynik próby: kompilacja zakończona komunikatem `Nuitka: Successfully created 'prosty.bin'.`, plik
**309 736 B** (~302 KB), ELF `pie executable, stripped`. Wynik uruchomienia identyczny z
`python3 prosty.py` (`Czesc, Nexus!`). Nuitka tworzy też `prosty.sh` (skrypt uruchamiający z
odpowiednim środowiskiem — użyteczny, gdy binarka potrzebuje zmiennych środowiskowych) i katalog
`prosty.build/` z plikami pośrednimi C (do usunięcia po zbudowaniu, patrz sekcja 3).

**5.2 Pomiar: przyspieszenie realnego kodu obliczeniowego**
```bash
cat > oblicz.py << 'EOF'
def licz_pierwsze(limit):
    c = 0
    for n in range(2, limit):
        jest = True
        i = 2
        while i * i <= n:
            if n % i == 0:
                jest = False; break
            i += 1
        if jest: c += 1
    return c
if __name__ == "__main__":
    print(licz_pierwsze(120000))
EOF
nuitka --output-dir=oblicz_wynik oblicz.py
```
Wynik próby (3 powtórzenia każdy, `/usr/bin/time -f "%e s"`): interpretowany **0,10 s** za każdym
razem, skompilowany (`accelerated`) **0,08 s** za każdym razem — **ok. 20% szybciej** dla kodu z
rzeczywistą pętlą obliczeniową w czystym Pythonie. **Ważne zastrzeżenie z testu 5.1**: dla
**trywialnego** skryptu (samo `print` bez obliczeń) różnica czasu startu między interpretowanym a
skompilowanym była w granicach szumu pomiaru (rzędu 10–30 ms w obie strony) — **realna korzyść z
kompilacji ujawnia się przy kodzie, który faktycznie coś liczy w pętli Python**, nie przy narzucie
startu samego procesu.

**5.3 `--onefile` — jeden plik do przekazania klientowi**
```bash
nuitka --onefile --output-dir=onefile_wynik prosty.py
./onefile_wynik/prosty.bin
```
Wynik próby: kompilacja **14,0 s** (najdłuższa spośród trybów — dodatkowy krok pakowania/kompresji),
plik wynikowy **9 890 000 B** (~9,5 MB). Log potwierdza: „Onefile payload compression ratio (26,36%)
size 36905796 to 9730086" — cały folder standalone (~36 MB) skompresowany do ~9,3 MB wewnątrz jednego
pliku. Dwa kolejne uruchomienia — **0,064 s** i **0,063 s** — bez zauważalnej różnicy w tym prostym
teście; mimo to domyślnie **każde** uruchomienie rozpakowuje się do nowego katalogu tymczasowego
(wzorzec `{TEMP}/onefile_{PID}_{TIME_US}_{RANDOM}`, czyszczony po zakończeniu) — dla programu
wywoływanego **wielokrotnie** w jednym zadaniu rozważ `--onefile-tempdir-spec` ze stałą ścieżką, żeby
uniknąć powtarzalnego rozpakowywania.

**5.4 `--standalone` — folder do przeniesienia bez instalowania Pythona**
```bash
nuitka --standalone --output-dir=standalone_wynik prosty.py
du -sh standalone_wynik/prosty.dist        # 36M
./standalone_wynik/prosty.dist/prosty.bin
```
Wynik próby: kompilacja **4,36 s**, folder `prosty.dist/` **36 MB** (zawiera m.in.
`libpython3.13.so.1.0` obok `prosty.bin`) — w pełni samodzielny, uruchomiony bezpośrednio dał
poprawny wynik. To jest właściwy format do **przekazania klientowi** programu bez zakładania, że ma
zainstalowanego Pythona — cały folder trzeba skopiować razem (nie sam plik `.bin`).

**5.5 `--module` — kompilacja modułu importowalnego z powrotem do Pythona**
```bash
cat > mojmodul.py << 'EOF'
def kwadrat(x): return x * x
def szesc(x): return x ** 6
EOF
nuitka --module --output-dir=modul_wynik mojmodul.py
cd modul_wynik
/danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python -c "import mojmodul; print(mojmodul.kwadrat(7))"
```
Wynik próby: kompilacja **3,23 s**, plik `mojmodul.cpython-313-x86_64-linux-gnu.so` (**294 616 B**,
~288 KB). Import zwrócił poprawnie `49`. **Ważne**: importuj skompilowany moduł **tym samym
interpreterem** (albo binarnie kompatybilnym — ten sam major.minor Pythona i ABI), którym go
skompilowano — plik `.so` ma w nazwie tag ABI (`cpython-313-x86_64-linux-gnu`) i systemowy `python3`
o innej wersji go po prostu nie zaimportuje.

**5.6 Weryfikacja, że moduł jest naprawdę skompilowany — `__compiled__`, nie `__file__`**
```bash
python -c "import mojmodul; print(mojmodul.__compiled__)"
```
Wynik próby: zwraca strukturę `__nuitka_version__(major=4, minor=2, micro=2, ..., module=True,
extension_filename='.../mojmodul.cpython-313-x86_64-linux-gnu.so')` — atrybut `__compiled__` istnieje
**tylko** na modułach skompilowanych Nuitką i niesie metadane budowy (wersja Nuitki, czy standalone/
onefile, prawdziwa ścieżka pliku binarnego). **Pułapka potwierdzona testem**: `mojmodul.__file__` w
naszej próbie pokazywał ścieżkę **źródłowego `.py`** (kompatybilność wsteczna), nie prawdziwy plik
`.so` — do pewnej weryfikacji „czy to na pewno skompilowana wersja" używaj `__compiled__`
(`getattr(modul, '__compiled__', None)`), nie polegaj na `__file__`.

**5.7 Krytyczna pułapka potwierdzona testem: lokalny moduł obok skryptu NIE jest widoczny bez `--follow-imports`**
```bash
# main_a.py: from pomocnik import formatuj  (pomocnik.py w tym samym katalogu)
nuitka --output-dir=wynik_a main_a.py
./wynik_a/main_a.bin
```
Wynik próby: `ModuleNotFoundError: No module named 'pomocnik'` — **mimo że `pomocnik.py` fizycznie
leżał w tym samym katalogu co skompilowany plik**. W trybie `accelerated` **bez** `--follow-imports`
Nuitka kompiluje **wyłącznie** wskazany plik wejściowy i **nie** dodaje automatycznie katalogu
skryptu do ścieżki wyszukiwania modułów w binarce (inaczej niż zwykłe `python main_a.py`, które
zawsze dorzuca katalog skryptu na początek `sys.path`). **Naprawa potwierdzona testem**:
```bash
nuitka --follow-imports --output-dir=wynik_b main_b.py
rm pomocnik.py            # usuwamy zrodlo PRZED uruchomieniem
./wynik_b/main_b.bin      # -> "[dziala]", kod wyjscia 0
```
Z `--follow-imports` moduł `pomocnik` został **skompilowany i wbudowany** w binarkę — działa nawet po
**usunięciu** oryginalnego `pomocnik.py`. **Zawsze używaj `--follow-imports` (albo precyzyjnego
`--follow-import-to=nazwa_modulu`/`--include-module=...`) dla projektów wieloplikowych w trybie
accelerated** — `--standalone`/`--onefile` mają to włączone domyślnie (patrz tabela opcji), więc ta
pułapka dotyczy głównie trybu `accelerated`/`--module`.

**5.8 Kontrast: pakiet zewnętrzny (już skompilowane rozszerzenie C) działa BEZ `--follow-imports`**
```bash
cat > main_c.py << 'EOF'
import zstandard
print("zstandard wersja:", zstandard.__version__)
print("skompresowano bajtow:", len(zstandard.compress(b"test" * 100)))
EOF
nuitka --output-dir=wynik_c main_c.py
./wynik_c/main_c.bin
```
Wynik próby: **bez żadnych dodatkowych flag** wypisało poprawnie `zstandard wersja: 0.25.0` i
`skompresowano bajtow: 31` — identycznie jak zwykły `python3 main_c.py`. **Wyjaśnienie różnicy
względem przepisu 5.7**: `zstandard` to pakiet **zainstalowany w site-packages** środowiska Nuitki
(rozszerzenie C, `.so`) — katalog site-packages jest zawsze na ścieżce wyszukiwania modułów, więc
zwykły import w czasie wykonania go znajduje; problem z 5.7 dotyczył wyłącznie **luźnego pliku `.py`
leżącego obok skryptu głównego**, nie zainstalowanych zależności. **Wniosek praktyczny**: zależności
zainstalowane jako pakiety (nawet czysto-Pythonowe, nie tylko rozszerzenia C) zwykle działają bez
`--follow-imports`, dopóki są importowalne przez interpreter Nuitki w czasie wykonania — jedyny
pewny sposób, żeby to sprawdzić dla konkretnego projektu klienta, to **uruchomić skompilowaną binarkę
i sprawdzić**, czy nie brakuje modułu (jak w 5.7), zamiast zakładać z góry.

**5.9 Symulacja i naprawa: brakujący/zepsuty kompilator C**
```bash
CC=/nie/ma/takiego/gcc nuitka --output-dir=x prosty.py
echo "kod: $?"     # -> 1
```
Wynik próby: `FATAL: Error, failed to detect GCC version of backend compiler '/nie/ma/takiego/gcc'.`
→ `FATAL: Failed unexpectedly in Scons C backend compilation.` → wskazówka na
`https://nuitka.net/info/scons-backend-failure.html` → zapisany diagnostyczny
`nuitka-crash-report.xml`. **Potwierdzony kod wyjścia: 1.** **Naprawa**: usuń/nie ustawiaj zmiennej
`CC` (Nuitka sama poprawnie wykrywa `gcc` — potwierdzone: ten sam skrypt bez `CC` skompilował się z
kodem wyjścia **0**). Na tym serwerze `gcc` (15.2.0), `clang`, `patchelf` (0.18.0) i `ccache` są
**już zainstalowane** — ten scenariusz to wyłącznie symulacja na potrzeby testu, nie realny stan
serwera; jeśli mimo to pojawi się ten błąd u klienta, sprawdź czy jakiś wcześniejszy krok zadania nie
nadpisał `CC`/`PATH`.

**5.10 Raport kompilacji do dalszej automatycznej analizy**
```bash
nuitka --report=raport-kompilacji.xml --output-dir=r prosty.py
```
Wynik próby: plik XML **4032 B** z m.in. `<scons_environment c_compiler="gcc" .../>`,
`<optimization-time pass="1" time="0.0006" .../>`, `<c-cache tech="ccache" result="cache hit"/>`,
`<object-file size="48248"/>`, `<cpu system-cpu-time="..." user-cpu-time="..."/>`,
`<memory memory-max-rss-kb="36712"/>` — dane gotowe do sparsowania (np. `xml.etree.ElementTree` w
Pythonie) do automatycznego dziennika/bramki wydajności budowy, bez ręcznego parsowania gadatliwego
logu tekstowego.

**5.11 Porównanie rozmiarów wyniku między trybami (podsumowanie z prób 5.1–5.5)**

| Tryb | Rozmiar wyniku | Czas kompilacji (mały skrypt) | Wymaga Pythona w celu? |
|---|---|---|---|
| `accelerated` (domyślny) | 302–318 KB | ~2–3 s (ciepły cache) | Tak |
| `--module` | 288 KB (`.so`) | ~3,2 s | Tak (import) |
| `--standalone` | 36 MB (folder) | ~4,4 s | **Nie** |
| `--onefile` | 9,5 MB (1 plik, skompresowany z ~36 MB) | ~14,0 s | **Nie** |

Zasada wyboru: **`accelerated`** do przyspieszenia kodu uruchamianego **na tym samym serwerze**
(Python i tak jest); **`standalone`/`onefile`** dopiero, gdy program ma **opuścić** środowisko z
zainstalowanym Pythonem (przekazanie klientowi, inny serwer) — `onefile` wygodniejszy do przekazania
(jeden plik), `standalone` szybszy do zbudowania i łatwiejszy do podejrzenia/zdebugowania zawartości.

**5.12 Pierwsza kompilacja w nowym katalogu roboczym jest wolniejsza (zimny `ccache`)**
Zaobserwowane w tej sesji: pierwsze wywołanie `nuitka prosty.py` (zimny `ccache`, zajęty globalny
`flock` innych autorów) trwało zauważalnie dłużej niż kolejne kompilacje na tych samych/podobnych
plikach C (logi kolejnych kompilacji pokazywały `Cached C files (using ccache) with result 'cache
hit': 4` — część plików pomocniczych Nuitki jest wspólna między projektami i po rozgrzaniu cache
przyspiesza kolejne kompilacje). **Praktyczna wskazówka**: nie ekstrapoluj czasu kompilacji **z
pierwszego** wywołania w sesji — jeśli zależy Ci na realistycznym pomiarze dla klienta, zmierz drugie/
trzecie wywołanie po rozgrzaniu cache.

**5.13 Argumenty wiersza poleceń działają identycznie w binarce co w interpreterze**
```bash
cat > argv_test.py << 'EOF'
import sys
print("argumenty:", sys.argv[1:])
print("liczba:", len(sys.argv) - 1)
EOF
nuitka --output-dir=argv_wynik argv_test.py
./argv_wynik/argv_test.bin alfa beta "gamma delta"
```
Wynik próby: interpretowany `python3 argv_test.py alfa beta "gamma delta"` i skompilowany
`./argv_wynik/argv_test.bin` z tymi samymi argumentami dały **identyczny** wynik:
`argumenty: ['alfa', 'beta', 'gamma delta']`, `liczba: 3` — `sys.argv` (łącznie z argumentami
zawierającymi spacje, prawidłowo cudzysłowione w powłoce) działa w skompilowanej binarce dokładnie
tak samo jak w zwykłym skrypcie. Istotne przy kompilowaniu narzędzi CLI klienta przyjmujących własne
parametry — nie trzeba niczego dodatkowo konfigurować.

**5.14 Precyzyjne wykluczenie jednego modułu spośród kilku (`--nofollow-import-to`)**
```bash
# main_h.py importuje modul_a ORAZ modul_b (oba lokalne pliki obok siebie)
nuitka --follow-imports --nofollow-import-to=modul_b --output-dir=wynik_h main_h.py
rm -f modul_a.py modul_b.py     # usuwamy oba zrodla PRZED uruchomieniem
./wynik_h/main_h.bin
```
Wynik próby: `wynik z modulu A | modul_b niedostepny: No module named 'modul_b'`, **kod wyjścia 0**
(program sam obsłużył brak modułu przez `try`/`except`, zgodnie z zamierzeniem testu) — `modul_a`
został poprawnie **wbudowany** binarnie (działa mimo usunięcia `modul_a.py` ze źródeł, tak jak w
przepisie 5.7 z `--follow-imports` na całości), a `modul_b` został **świadomie wykluczony** mimo że
`--follow-imports` było włączone globalnie. Przydatne, gdy projekt klienta ma moduł, którego
kompilować nie warto/nie trzeba (np. duży, rzadko używany, czysto opcjonalny), a reszta ma być
wbudowana w binarkę.

## 5a. Dobór trybu i zmierzony zysk (02.10.2026, Nuitka 4.2.2, Python 3.13.15, gcc, `--jobs=8`)

**Start programu** (`witaj.py` – import json, wydruk; `hyperfine -N`, 20–40 powtórzeń):

| Wariant | Rozmiar | Budowa | Start |
|---|---|---|---|
| `python witaj.py` | – | – | 10,3 ms |
| `--mode=accelerated` | 300 KB (+ Python w systemie) | ~3 s | 19,6 ms |
| `--mode=standalone` (katalog) | 36 MB | 4,4 s | 15,2 ms (do 34 ms pod obciążeniem serwera) |
| `--mode=onefile` | 9,6 MB | 15,5 s | **64 ms** (rozpakowanie przy każdym starcie) |
| `--onefile-tempdir-spec="{CACHE_DIR}/witaj/{VERSION}"` + `--product-version` | 9,6 MB | ~15 s | 65 ms – stały katalog **nie skrócił** startu |
| PyInstaller `--onefile` (porównawczo) | 12 MB | 5,6 s | 106 ms |

**Obliczenia** (`oblicz.py`: sito do 2 mln + pętla 5 mln w czystym Pythonie, 5 powtórzeń):

| Wariant | Czas | Zysk |
|---|---|---|
| CPython | 232 ms | – |
| cały program `accelerated` | 177 ms | −24 % |
| tylko moduł `--mode=module` (`.so` importowany z Pythona) | 193 ms | −17 % |

Wyniki identyczne we wszystkich wariantach (`{"pierwsze": 148933, "petla": 9999999}`). Moduł
skompilowany rozpoznasz po `__compiled__` (`getattr(modul, '__compiled__', None) is not None` → `True`).

**Przenośność – sprawdzona w kontenerach:**

| Binarka | Debian 13 (glibc 2.41) | Debian 12 bookworm (glibc 2.36) |
|---|---|---|
| Nuitka `standalone`/`onefile` zbudowana tutaj | działa | **`GLIBC_2.38' not found`** |
| PyInstaller `--onefile` (bootloader wymaga GLIBC_2.14) | działa | działa |

Serwer ma glibc 2.43; kod C wygenerowany przez Nuitkę linkuje symbole do GLIBC_2.38 (`objdump -T
binarka | grep -oE "GLIBC_[0-9.]+" | sort -V | tail -1`). **Binarka działa tylko na systemach z glibc
≥ najwyższej wymaganej wersji.** Dla starszych systemów odbiorcy buduj w kontenerze najstarszej
docelowej dystrybucji (np. `debian:bookworm-slim` z Pythonem i Nuitką – wymaga pobrania pakietów)
albo wybierz PyInstaller. Test przenośności zawsze w czystym kontenerze bez sieci:
```bash
docker run --rm --network none -v $PWD/prog.dist:/app:ro debian:bookworm-slim /app/prog.bin
```

**Decyzja:**

| Cel | Tryb | Dlaczego |
|---|---|---|
| szybszy skrypt na tej samej maszynie | `accelerated` (lub `module` dla jednego gorącego modułu) | zysk 15–25 % w czystym Pythonie; start wolniejszy o ~10 ms – nie dla krótkich, częstych wywołań |
| program dla odbiorcy bez Pythona, częste uruchamianie (CLI, cron) | `standalone` (katalog w archiwum) | najszybszy start spośród trybów przenośnych |
| jeden plik do pobrania, uruchamiany rzadko (instalator, narzędzie GUI) | `onefile` | wygoda; koszt ~50 ms na start i dłuższa budowa |
| ochrona kodu źródłowego | dowolny tryb Nuitki | kod jest skompilowany do C (PyInstaller zawiera bajtkod łatwy do odtworzenia) |
| maksymalna zgodność ze starszymi systemami | PyInstaller lub budowa Nuitką w starym kontenerze | glibc |
| kod numeryczny | `numpy`/wektoryzacja zamiast kompilacji | Nuitka nie przyspiesza wnętrza bibliotek C |

**Pułapka `accelerated`:** wynik to `prog.bin` **i** `prog.sh` – Nuitka zaznacza „Execute it by
launching 'prog.sh', the batch file needs to set environment”; plik `.bin` przeniesiony bez `.sh` może
nie znaleźć `libpython`. Do przenoszenia – tylko `standalone`/`onefile`.

## 6. Jakość, wydajność na CPU, limity, pułapki

- **Realne przyspieszenie jest umiarkowane dla czystego Pythona** (~20% w naszym teście z pętlą
  liczącą liczby pierwsze) — Nuitka to nie „magiczne" przyspieszenie rzędu wielokrotności, jakie dają
  np. przepisanie krytycznej pętli w `numpy`/Cythonie z typowaniem statycznym. Największa korzyść to
  **dystrybucja** (jeden plik/folder bez zależności od zainstalowanego Pythona), nie zawsze surowa
  szybkość.
- **Krytyczna pułapka z lokalnymi modułami** (przepis 5.7) — to najczęstszy błąd przy pierwszym
  kontakcie z Nuitką na projekcie wieloplikowym: kompilacja **kończy się sukcesem** (Nuitka nie wie,
  że coś jest nie tak), a błąd `ModuleNotFoundError` ujawnia się dopiero **przy uruchomieniu**
  binarki. Zawsze **uruchom** skompilowany wynik jako część weryfikacji, nie poprzestawaj na
  sprawdzeniu kodu wyjścia samej kompilacji.
- **`--onefile` ma zauważalny koszt budowy** (14 s vs 2–4 s dla pozostałych trybów w naszych testach)
  — dla iteracyjnego rozwoju używaj `accelerated`/`--standalone`, zostaw `--onefile` na sam koniec,
  do przygotowania ostatecznej wersji do wydania.
- **Rozmiar `--standalone`/`--onefile` rośnie z każdą zależnością** — 36 MB dla niemal pustego skryptu
  to głównie koszt `libpython3.13.so`; duże biblioteki (np. `numpy`, `pandas`) w projekcie klienta
  potrafią zwiększyć wynik do dziesiątek–setek MB — sprawdzaj `du -sh` na wyniku przed zwróceniem go
  jako plik `run_program` (limit 1,5 GB na zadanie).
- **Brak cross-compilingu** — binarka działa na architekturze/systemie, na którym została
  zbudowana (tu: Linux x86_64) — dla klienta na innej platformie (Windows, ARM) trzeba budować NA tej
  platformie (poza zakresem serwera Nexusa w typowym zadaniu; udokumentuj to ograniczenie klientowi
  zamiast próbować wymusić cross-build).
- **Sprzątanie po kompilacji**: zawsze usuń `*.build/` (pliki pośrednie C, spore i bezużyteczne dla
  klienta) przed zwróceniem wyniku; dla `--onefile` można też usunąć `*.onefile-build/` i
  `*.dist/` (zachowane „do wglądu" przez Nuitkę, ale zbędne, gdy `--onefile` się powiódł).
- **Poprzeczka jakości**: dla tego skilla jakością jest **poprawność i kompletność** wyniku
  (uruchamia się identycznie jak oryginalny skrypt, żadnych brakujących modułów) — materiały wizualne
  marki Nexusa nie mają tu zastosowania (produkt to binarka/moduł, nie treść dla klienta końcowego).
  Zawsze porównaj **wyjście** oryginalnego skryptu i skompilowanej wersji na tych samych danych
  wejściowych przed uznaniem kompilacji za udaną.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Przed kompilacją — jakość kodu źródłowego**: `pyrefly check --preset default`/`ruff check` na
  skrypcie klienta (skill `python-jakosc-kodu`) — łatwiej naprawić błąd w czytelnym Pythonie niż
  debugować go po kompilacji.
- **Po kompilacji — porównanie zachowania**: uruchom oryginał (`python3 skrypt.py argumenty`) i
  wynik (`./skrypt.bin argumenty`) na tych samych danych i porównaj wyjście (`diff`) — najprostsza,
  najpewniejsza bramka jakości dla tego skilla.
- **Sprawdzenie typu/architektury binarki**: `file skrypt.bin` (potwierdza ELF, architekturę,
  `stripped`/`not stripped`), `ldd skrypt.bin` (lista bibliotek współdzielonych — przydatne przed
  przeniesieniem binarki `accelerated` na inną maszynę, żeby sprawdzić czego dokładnie wymaga).
- **Pakowanie wyniku do przekazania klientowi**: `tar czf program.tar.gz -C standalone_wynik
  prosty.dist` (folder standalone) albo po prostu przekazanie pojedynczego pliku `--onefile`;
  `sha256sum` na pliku wynikowym jako suma kontrolna do zweryfikowania integralności po przekazaniu.
- **Pomiar wydajności przed/po**: `hyperfine 'python3 skrypt.py' './skrypt.bin'` (jeśli różnica
  czasu ma znaczenie dla klienta) zamiast pojedynczego pomiaru `time` — więcej powtórzeń, statystyka,
  mniej podatne na szum pojedynczego uruchomienia (patrz nasza metodyka 3-krotnego pomiaru w
  przepisie 5.2, `hyperfine` robi to automatycznie i wygodniej).
- **Weryfikacja modułu skompilowanego** (`--module`): `getattr(modul, '__compiled__', None)` (przepis
  5.6) jako pewny test w automatycznym potoku CI/agenta, zamiast polegać na `__file__`.

## 8. Licencja

**Kompilator Nuitka: GNU Affero General Public License v3 (AGPLv3)** — zweryfikowane bezpośrednio w
zainstalowanych metadanych pakietu (`nuitka-4.2.2.dist-info/METADATA`: `License: GNU Affero General
Public License v3`; pełny tekst AGPLv3 w dołączonym `LICENSE.txt`). **To NIE jest Apache-2.0** —
wcześniejsze wersje/część współtwórców kodu były na Apache-2.0, ale projekt **relicencjonował się** na
AGPLv3 + licencje komercyjne (potwierdzone w `NOTICE.txt`: „Other individuals contributed to the
development of Nuitka under Apache License 2.0, but this has since been relicensed under AGPLv3 and
proprietary licenses").

**Kluczowe, sprawdzone zastrzeżenie — „Nuitka Runtime Library Exception" (dołączony
`LICENSE-RUNTIME.txt`)**: ten wyjątek **wprost zezwala** na kompilowanie **zamkniętoźródłowych
(również komercyjnych) programów Pythona** przy użyciu biblioteki uruchomieniowej Nuitki, **bez**
wymogu licencjonowania wynikowej binarki na AGPLv3. Cytat kluczowego fragmentu: „The purpose of this
Exception is to allow the compilation of non-AGPL (including proprietary) Python programs to use...
the header files and runtime libraries covered by this Exception, without the requirement that the
resulting executable or library be licensed under the AGPLv3." Ograniczenie AGPL dotyczy więc
**wyłącznie modyfikacji i redystrybucji samego kompilatora Nuitka** (scenariusz nierelewantny dla
typowego zadania Nexusa — agent **używa** Nuitki jako narzędzia, nie redystrybuuje jej zmodyfikowanego
kodu źródłowego) — **skompilowany program klienta może być w pełni zamkniętoźródłowy i komercyjny**.
Analogiczny mechanizm do słynnego „GCC Runtime Library Exception" dla programów kompilowanych GCC.

`nuitka --version` potwierdza też `Commercial: None` — na serwerze działa **wyłącznie darmowa
edycja open-source**, bez wtyczek Nuitka Commercial (które istnieją jako osobny, płatny produkt z
dodatkowymi funkcjami, np. lepszą ochroną kodu — nierelewantne, skoro nie są zainstalowane).

Zależności własne Nuitki (np. `zstandard`, używany wewnętrznie do kompresji `--onefile`) mają własne,
niezależne, permisywne licencje — nie wpływają na licencję wyniku kompilacji programu klienta.
