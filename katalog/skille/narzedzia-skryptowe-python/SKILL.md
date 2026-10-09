---
name: narzedzia-skryptowe-python
description: "Sześć drobnych narzędzi Pythona przydatnych przy pisaniu i uruchamianiu własnych skryptów — `tqdm` (pasek postępu, jako biblioteka w pętli i jako filtr potoku powłoki), `dotenv` (wczytywanie/odczyt/zapis zmiennych z pliku `.env` bez pisania własnego parsera), `watchmedo` (uruchamia polecenie automatycznie przy zmianie plików — obserwator katalogu), `typer` (uruchamia gotowy skrypt zbudowany na bibliotece Typer jako CLI i generuje z niego dokumentację Markdown), `markdown-it` (Markdown → HTML z linii poleceń, bez pisania kodu), `pygmentize` (kolorowanie składni kodu — do terminala, HTML albo innych formatów wyjścia). Sięgaj po ten skill, gdy trzeba: pokazać postęp długiej pętli/potoku bez pisania własnego licznika, wczytać sekrety/konfigurację z `.env` w skrypcie powłoki (nie tylko w Pythonie), uruchomić automatyczną akcję przy edycji pliku (np. przebudowę podglądu), przetestować gotowy skrypt CLI oparty o Typer albo wygenerować dla niego dokumentację, przekonwertować notatkę Markdown na HTML do wysłania/osadzenia, albo podświetlić kod źródłowy do dokumentacji/strony bez przepisywania go ręcznie w znacznikach `<span>`."
---

# narzedzia-skryptowe-python — tqdm, dotenv, watchmedo, typer, markdown-it, pygmentize

## 1. Do czego służy i kiedy sięgać

Sześć niezależnych, drobnych narzędzi Pythona — każde rozwiązuje jeden, wąski problem przy pisaniu i
uruchamianiu własnych skryptów. Żyją w trzech różnych środowiskach (`narzedzia`, `wiedza`, `wideo/manim`
— zbieg instalacyjny, nie związek funkcjonalny), połączone wspólnym tematem: **wygoda pracy skryptowej
agenta**, nie narzędzia produkcyjne dla klienta wprost.

**Sześć poleceń w skrócie:**

| Polecenie | Biblioteka | Środowisko | Co robi |
|---|---|---|---|
| `tqdm` | tqdm | `wiedza` | pasek postępu — biblioteka i filtr potoku |
| `dotenv` | python-dotenv | `narzedzia` | wczytywanie/zapis zmiennych z pliku `.env` |
| `watchmedo` | watchdog | `wideo/manim` | uruchamia polecenie przy zmianie plików |
| `typer` | typer | `wiedza` | uruchamia i dokumentuje skrypty CLI oparte na Typer |
| `markdown-it` | markdown-it-py | `wiedza` | konwersja Markdown → HTML z linii poleceń |
| `pygmentize` | Pygments | `narzedzia` | kolorowanie składni kodu (terminal/HTML/inne) |

**Mocne strony:**
- **`tqdm` jako filtr powłoki** (nie tylko biblioteka Pythona) — `polecenie | tqdm > /dev/null` daje
  pasek postępu **dowolnemu** potokowi tekstowemu bez modyfikowania źródłowego programu.
- **`dotenv` CLI działa niezależnie od tego, w jakim języku jest właściwy program** — `dotenv run --
  polecenie` wstrzykuje zmienne z `.env` do **dowolnego** procesu potomnego (nie tylko skryptu Pythona),
  przydatne przy uruchamianiu narzędzi Node/Go/binarnych ze wspólnym plikiem `.env` projektu.
- **`watchmedo shell-command` to gotowy obserwator plików bez pisania własnej pętli `inotify`** —
  jedna linia poleceń zamiast biblioteki `watchdog` we własnym skrypcie.
- **`typer app.py utils docs`** generuje **gotową** dokumentację Markdown z samej struktury poleceń/
  opcji aplikacji Typer — bez ręcznego przepisywania listy komend do README.
- **`pygmentize -f html`** daje w pełni samodzielny, stylowany plik HTML z podświetloną składnią — do
  osadzenia fragmentu kodu na stronie WWW klienta bez ładowania biblioteki JS podświetlającej składnię
  po stronie przeglądarki (np. zamiast highlight.js/Prism — szybszy pierwszy render, zero JS).

**Kiedy NIE używać i czym zastąpić:**
- **Pasek postępu w kodzie, który i tak loguje strukturalnie (JSON per linia) do pliku** — `tqdm` pisze
  do terminala (stderr) z zamierzonym nadpisywaniem linii — miesza się z logiem strukturalnym; do logów
  plikowych używaj zwykłego, okresowego `print`/`logging`, nie `tqdm`.
- **Zmienne środowiskowe w produkcyjnej usłudze Nexusa** — sekrety usług Nexusa idą przez
  `/etc/danaco/klucze`, nie przez plik `.env` w katalogu roboczym agenta (którego agent i tak nie
  czyta — zasada „nie czytaj sekretów”); `dotenv` tego skilla dotyczy **własnych, tymczasowych** plików
  `.env` w zadaniu agenta (np. przygotowanie szablonu projektu dla klienta), nie sekretów Nexusa.
- **Obserwowanie zmian plików jako usługa działająca stale** — w piaskownicy agenta `watchmedo` (jak
  każdy proces „serwerowy”) żyje tylko na czas jednego wywołania `run_program`; do prawdziwego,
  ciągłego nasłuchu w projekcie klienta poza piaskownicą to zadanie dla samego projektu (npm
  `nodemon`/`vite`, nie dla agenta w trakcie zadania).
- **Budowanie nowej aplikacji CLI od zera** — jeśli kod nie istnieje jeszcze, po prostu pisz go od razu
  z `import typer` (skill `python-kod`/dokumentacja Typer), `typer` tego skilla to narzędzie do
  **uruchamiania i dokumentowania już napisanego** skryptu, nie generator szkieletu nowego projektu.
- **Pełny skład dokumentu z Markdown** (spis treści, style, PDF) — `pandoc`/`weasyprint` (osobne
  skille); `markdown-it` tego skilla to szybka, jednokierunkowa konwersja fragmentu, nie system składu.

**Zamienniki na serwerze:** `pandoc` (pełna konwersja dokumentów, więcej formatów niż sam Markdown→
HTML), `hyperfine`/`watchexec` (watchexec — ogólniejszy odpowiednik `watchmedo`, niezależny od Pythona,
osobne polecenie w rejestrze), `ruff`/`basedpyright` (jeśli „obserwowanie" ma sens sprawdzania jakości
kodu przy każdej zmianie, nie tylko uruchamiania dowolnego polecenia).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/tqdm
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/dotenv
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/watchmedo
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/typer
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/markdown-it
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/pygmentize
```

Wszystkie sześć to lekkie operacje CPU — `nice`/`ionice`/`timeout` niepotrzebne dla samych narzędzi,
**poza `watchmedo`**, które z natury **czeka** na zdarzenia systemu plików — zawsze uruchamiaj je z
jawnym `timeout` w piaskownicy agenta (proces bez ograniczenia czasu będzie czekał w nieskończoność na
zdarzenie, które może nigdy nie nadejść). Bez sieci, bez modeli AI.

## 3. Przegląd opcji istotnych w praktyce

### `tqdm`
- Biblioteka: `from tqdm import tqdm` → `for x in tqdm(iterowalne, desc="etykieta"):` — pasek postępu
  wokół dowolnej pętli `for`.
- CLI: `POLECENIE | tqdm [--desc TEKST] [--total N] > /dev/null` — filtr liczący linie przechodzące
  przez potok; `--total` daje dokładny procent zamiast samego licznika, jeśli znana jest z góry liczba
  oczekiwanych linii.

### `dotenv`
- `dotenv list` — wypisuje zmienne z `.env` w katalogu bieżącym.
- `dotenv get NAZWA` — wartość jednej zmiennej.
- `dotenv set NAZWA WARTOŚĆ` — dopisuje/aktualizuje zmienną w pliku `.env` (zachowując resztę pliku).
- `dotenv run -- POLECENIE [ARGUMENTY...]` — uruchamia dowolny program **z wstrzykniętymi** zmiennymi
  z `.env` w jego środowisku, bez eksportowania ich do bieżącej powłoki.
- `-f PLIK` (przed podkomendą) — wskazuje inny plik niż domyślny `.env` w katalogu bieżącym.

### `watchmedo`
- `watchmedo shell-command --patterns="WZORZEC" --command='POLECENIE' KATALOG` — przy każdym
  zdarzeniu pasującym do wzorca (domyślnie wszystkie pliki) uruchamia polecenie powłoki; zmienne
  `${watch_src_path}`/`${watch_event_type}` dostępne wewnątrz polecenia opisują zdarzenie.
- `watchmedo log --patterns="WZORZEC" KATALOG` — tylko wypisuje zdarzenia (create/modify/delete/move)
  na stdout, bez uruchamiania niczego — do diagnozy, co dokładnie generuje system plików.
- `watchmedo tricks-generate-yaml ŚCIEŻKI` — generuje plik konfiguracyjny YAML dla predefiniowanych
  „tricks" (gotowych handlerów zdarzeń, np. auto-restart procesu) zamiast budowania polecenia
  `shell-command` ręcznie za każdym razem.
- `-R`/`--recursive` — obserwuje też podkatalogi (domyślnie tylko wskazany katalog płasko).

### `typer`
- `typer PLIK.py run KOMENDA [ARGUMENTY]` — uruchamia jedną komendę z aplikacji Typer w pliku, bez
  bezpośredniego `python plik.py` (przydatne, gdy plik nie ma bloku `if __name__ == "__main__":`).
- `typer PLIK.py utils docs [--name NAZWA] [--output PLIK] [--title TYTUŁ]` — generuje pełną
  dokumentację Markdown wszystkich komend i opcji aplikacji.
- `typer --install-completion` — instaluje uzupełnianie w powłoce (bez znaczenia w piaskownicy
  jednorazowego wywołania agenta).

### `markdown-it`
- `markdown-it PLIK[...]` — konwertuje jeden lub więcej plików, wynik na stdout.
- `markdown-it --stdin` — czyta Markdown ze standardowego wejścia (do potoków).
- Domyślnie **nie** sanityzuje HTML — surowe znaczniki osadzone w Markdownie przechodzą do wyniku
  bez zmian, niefiltrowane (potwierdzone testem, przepis 14) — zgodne ze specyfikacją CommonMark, ale
  wymaga uwagi przy tekście od niezaufanego źródła (patrz sekcja 5).

### `pygmentize`
- `pygmentize PLIK` — koloruje kod kodami ANSI do terminala (wykrywa język po rozszerzeniu pliku).
- `-l NAZWA_LEXERA` — wymusza język zamiast wykrywania po rozszerzeniu (przydatne dla plików bez
  rozszerzenia albo z nietypowym rozszerzeniem).
- `-f FORMAT` — format wyjścia: `terminal`/`terminal256` (domyślny), `html`, `rtf`, `latex`, `svg`
  i inne.
- `-O OPCJE` — opcje formatera oddzielone przecinkiem, np. `full` (pełny dokument HTML, nie tylko
  fragment `<pre>`), `style=NAZWA` (jeden z ponad 50 wbudowanych motywów kolorystycznych),
  `linenos=True` (numery linii).
- `-L lexers`/`-L styles`/`-L formatters` — listy dostępnych języków/motywów/formatów wyjścia.

## 4. Przepisy krok po kroku (przetestowane na tym serwerze, 2026-09-28)

Wszystkie przepisy w `~/tmp/skille-proby/narzedzia-skryptowe-python/`.

### Przepis 1 — `tqdm` jako filtr potoku powłoki

```bash
seq 1 500000 | tqdm --desc "Liczby" > /dev/null
```
Wynik (potwierdzone): `Liczby: 500000it [00:00, 5250112.03it/s]` — pasek postępu (tu: sam licznik, bo
`--total` nie podano) przeliczający ponad 5 milionów linii/sekundę czystego narzutu — pomijalny koszt
nawet na dużych potokach tekstowych.

### Przepis 2 — `tqdm` jako biblioteka wokół pętli z realnym opóźnieniem

```python
from tqdm import tqdm
import time
suma = 0
for i in tqdm(range(5), desc='petla'):
    suma += i
    time.sleep(0.05)
print('suma:', suma)
```
Wynik (potwierdzone): pasek postępu z aktualizowanym ETA (`petla: 80%|████████ | 4/5 [00:00<00:00,
19.92it/s]`), finalne `suma: 10`. Standardowy wzorzec do owinięcia dowolnej, potencjalnie długiej pętli
przetwarzania plików/rekordów w skrypcie agenta — widoczny postęp bez dodatkowego kodu licznika.

### Przepis 3 — `dotenv list`/`run`/`get`: odczyt i wstrzyknięcie do procesu potomnego

```bash
cat > .env << 'EOF'
KLUCZ_API=tajny123
NAZWA_PROJEKTU=DanacoDemo
EOF
dotenv list
dotenv run -- python3 -c "import os; print(os.environ.get('NAZWA_PROJEKTU'))"
dotenv get NAZWA_PROJEKTU
```
Wynik (potwierdzone): `list` → obie zmienne wypisane; `run --` → `DanacoDemo` (zmienna widoczna w
procesie potomnym mimo że nie była wyeksportowana w bieżącej powłoce); `get` → `DanacoDemo` bezpośrednio.

### Przepis 4 — `dotenv set`: dopisanie nowej zmiennej z zachowaniem reszty pliku

```bash
dotenv set NOWA_ZMIENNA wartosc123
cat .env
```
Wynik (potwierdzone):
```
KLUCZ_API=tajny123
NAZWA_PROJEKTU=DanacoDemo
NOWA_ZMIENNA='wartosc123'
```
Nowa zmienna dopisana na końcu, **istniejące dwie linie niezmienione** — bezpieczna, programowa
edycja pliku `.env` bez ryzyka przypadkowego uszkodzenia innych wpisów przez ręczne `sed`/`echo >>`.
Zauważ: wartość zapisana **z apostrofami** (`'wartosc123'`), nie goła — `dotenv set` cytuje wartości
przy zapisie.

### Przepis 5 — `watchmedo shell-command`: automatyczna reakcja na zmianę pliku — i pułapka wielokrotnego wyzwolenia

```bash
mkdir obserwowany
timeout 5 watchmedo shell-command --patterns="*.txt" \
  --command='echo "ZMIANA: ${watch_src_path}" >> log_zmian.txt' obserwowany &
sleep 1; echo "pierwsza wersja" > obserwowany/plik.txt
sleep 1; echo "druga wersja" > obserwowany/plik.txt
sleep 3; cat log_zmian.txt
```
Wynik (potwierdzone): **pięć** linii `ZMIANA: obserwowany/plik.txt` w logu, nie dwie! **Pułapka
potwierdzona testem:** pojedynczy zapis do pliku (`echo > plik`) generuje **wiele** zdarzeń systemu
plików (utworzenie/otwarcie/zapis/zamknięcie, zależnie od tego, jak dokładnie program docelowy zapisuje
plik) i `watchmedo shell-command` uruchamia polecenie **przy każdym** z nich osobno, nie raz na
„logiczną" zmianę. **Wniosek praktyczny:** jeśli wyzwalane polecenie ma efekt uboczny, który nie powinien
powtarzać się wielokrotnie w krótkim odstępie (np. kosztowna przebudowa), dodaj do niego własne
zabezpieczenie (blokadę plikową, sprawdzenie sumy kontrolnej treści) zamiast zakładać dokładnie jedno
wywołanie na jeden zapis.

### Przepis 6 — `watchmedo tricks-generate-yaml`: konfiguracja YAML zamiast ręcznego polecenia

```bash
watchmedo tricks-generate-yaml --help
```
Wynik: `usage: watchmedo tricks-generate-yaml [-h] ... [trick_paths ...]` — „Command to generate Yaml
configuration for tricks named on the command line." Przydatne przy powtarzalnych, bardziej złożonych
konfiguracjach obserwatora (wiele wzorców, wiele akcji) zamiast długiego jednowierszowego polecenia
`shell-command` z wieloma flagami — konfiguracja YAML jest czytelniejsza do przechowania w repozytorium
projektu klienta.

### Przepis 7 — `typer`: uruchomienie konkretnej komendy z pliku aplikacji

```python
# app_typer.py
import typer
app = typer.Typer()

@app.command()
def powitaj(imie: str, razy: int = 1):
    for _ in range(razy):
        print(f"Czesc, {imie}!")
```
```bash
typer app_typer.py run powitaj Danaco
```
Wynik (potwierdzone): `Czesc, Danaco!` — uruchomienie tej samej komendy co `python3 app_typer.py
powitaj Danaco` (przy założeniu, że plik ma blok `if __name__ == "__main__": app()`), ale **bez**
potrzeby, żeby ten blok w ogóle istniał w pliku — `typer run` sam odnajduje i wywołuje obiekt `app`.

### Przepis 8 — `typer utils docs`: automatyczna dokumentacja Markdown aplikacji

```bash
typer app_typer.py utils docs --name "moja-appka" --output dokumentacja.md
cat dokumentacja.md
```
Wynik (potwierdzone): plik `dokumentacja.md` z gotową strukturą:
```markdown
# `moja-appka`
**Usage**: `$ moja-appka [OPTIONS] COMMAND [ARGS]...`
**Commands**:
* `powitaj`
* `zegnaj`
## `moja-appka powitaj`
```
**Pułapka nazwy flagi:** wyjście zapisuje się flagą `--output`, **nie** `-o` (próba `-o PLIK` kończy się
błędem `No such option: -o`, potwierdzone testem) — sprawdź `typer PLIK utils docs --help` zamiast
zgadywać skrót po wzorcu innych narzędzi Unix. Gotowa dokumentacja przydaje się natychmiast jako
README/sekcja dokumentacji projektu klienta z CLI zbudowanym na Typer, bez ręcznego przepisywania listy
komend.

### Przepis 9 — `markdown-it`: konwersja pliku wskazanego argumentem

```bash
cat > test.md << 'EOF'
# Tytul

Akapit z **pogrubieniem** i [linkiem](https://danaco.pl).

- punkt 1
- punkt 2
EOF
markdown-it test.md
```
Wynik (potwierdzone):
```html
<h1>Tytul</h1>
<p>Akapit z <strong>pogrubieniem</strong> i <a href="https://danaco.pl">linkiem</a>.</p>
<ul>
<li>punkt 1</li>
<li>punkt 2</li>
</ul>
```

### Przepis 10 — `markdown-it --stdin`: ten sam wynik z potoku

```bash
cat test.md | markdown-it --stdin
```
Wynik (potwierdzone): identyczny HTML jak w przepisie 9 — oba tryby (plik, stdin) dają ten sam wynik;
`--stdin` przydaje się w potoku, gdy Markdown pochodzi z wcześniejszego kroku przetwarzania (np.
fragment wyciągnięty z odpowiedzi API) zamiast leżeć już w pliku na dysku.

### Przepis 11 — `pygmentize`: kolorowanie terminalowe (ANSI)

```bash
cat > przyklad.py << 'EOF'
def dodaj(a: int, b: int) -> int:
    return a + b
EOF
pygmentize przyklad.py
```
Wynik (potwierdzone): kod z kodami ucieczki ANSI (kolory słów kluczowych `def`/`return`, typów `int`,
nazwy funkcji) — czytelne po wypisaniu w terminalu obsługującym ANSI, np. do pokazania fragmentu kodu w
odpowiedzi agenta z zachowanym podświetleniem.

### Przepis 12 — `pygmentize -f html`: samodzielny plik HTML z motywem kolorystycznym

```bash
pygmentize -f html -O full,style=monokai -o kolorowy.html przyklad.py
```
Wynik (potwierdzone): plik `kolorowy.html` (5712 B) — **pełny, samodzielny dokument HTML** (opcja
`full`) z osadzonym CSS motywu `monokai`, gotowy do otwarcia w przeglądarce albo osadzenia jako `<iframe>`
na stronie klienta, bez potrzeby ładowania zewnętrznej biblioteki JS podświetlającej składnię.

### Przepis 13 — `pygmentize -L`: przegląd dostępnych języków i motywów

```bash
pygmentize -L lexers | grep -i bash
pygmentize -L styles | head -10
```
Wynik (potwierdzone): lista aliasów dla Bash (`bash, sh, ksh, zsh, shell, openrc`, z dopasowanymi
rozszerzeniami plików `*.sh`, `.bashrc` itd.), oraz początek listy ponad 50 motywów (`abap`, `algol`,
`algol_nu`...) — **Pygments 2.21.0** (widoczne w nagłówku `-L styles`). Sprawdź tę listę przed wyborem
`style=` w przepisie 11, żeby dopasować motyw do identyfikacji wizualnej materiału (jasny/ciemny,
kontrastowy/stonowany).

### Przepis 14 — `markdown-it`: potwierdzenie, że surowy HTML przechodzi bez sanityzacji

```bash
echo '<script>alert(1)</script>' | markdown-it --stdin
```
Wynik (potwierdzone): `<script>alert(1)</script>` — **dosłownie ten sam, niezmieniony** znacznik w
wyjściu, nie encja HTML (`&lt;script&gt;`) i nie usunięcie. Dla porównania, zwykły tekst formatujący
(`<b>pogrubione</b> i *kursywa*`) też przechodzi znacznik `<b>` bez zmian, dodając tylko własne `<em>`
dla gwiazdek: `<p><b>pogrubione</b> i <em>kursywa</em></p>`. **Potwierdza to wprost pułapkę
bezpieczeństwa z sekcji 5** — `markdown-it` bez dodatkowej sanityzacji nie jest bezpieczne do
przetwarzania Markdownu od niezaufanego źródła, jeśli wynik trafia bezpośrednio na stronę WWW.

## 4a. Zachowania, które psują wynik – sprawdzone 02.10.2026

**`tqdm` w logach i potokach.** Gdy stderr nie jest terminalem, pasek i tak jest pisany – jako seria
nadpisań `\r`. Pętla 300 iteracji (1,5 s) dała w pliku logu 18 „klatek” paska (1162 B, ~10
aktualizacji/s przy domyślnym `mininterval=0.1`); zadanie godzinne to dziesiątki tysięcy wpisów.
Rozwiązania (sprawdzone):
- `tqdm(…, disable=None)` – sam wyłącza się poza terminalem (log: tylko właściwe wyjście, 7 B);
- `tqdm(…, mininterval=1.0)` – rzadziej (4 wpisy zamiast 18);
- `TQDM_DISABLE=1` w środowisku – wyłącza wszystkie paski bez zmiany kodu.
W zadaniach wsadowych agenta loguj postęp zwykłym `logging` co N elementów, a `tqdm` zostaw do pracy
interaktywnej.

**`dotenv run` nadpisuje środowisko – odwrotnie niż biblioteka.**

| Wywołanie | `TRYB` ze środowiska = `ze_srodowiska`, w `.env` = `z_pliku` |
|---|---|
| `dotenv run -- cmd` (CLI, domyślnie `--override`) | **`z_pliku`** |
| `dotenv run --no-override -- cmd` | `ze_srodowiska` |
| `load_dotenv()` w Pythonie (domyślnie `override=False`) | `ze_srodowiska` |
| `load_dotenv(override=True)` | `z_pliku` |

Skutek: ten sam `.env` daje inny wynik w CLI i w kodzie. Zasada: zmienne podane jawnie przy
uruchomieniu (CI, serwer) powinny wygrywać z plikiem – w CLI dopisuj `--no-override`. `.env` nigdy do
repozytorium (`.gitignore`), w repozytorium tylko `.env.example` bez wartości tajnych.

**`markdown-it` przepuszcza HTML – ryzyko XSS.** Plik z `<script>alert(1)</script>` i
`<img src=x onerror=alert(3)>` zamieniony przez CLI trafia do HTML **bez zmian**. Biblioteka z
wyłączonym HTML je unieszkodliwia:
```python
from markdown_it import MarkdownIt               # środowisko „wiedza”
MarkdownIt("commonmark", {"html": False}).render(tekst)
# <p>&lt;script&gt;alert(1)&lt;/script&gt;</p>  <p>&lt;img src=x onerror=alert(3)&gt;</p>
```
Link `[klik](javascript:alert(2))` w obu trybach nie staje się odnośnikiem (walidacja schematu URL).
Treść od użytkowników/klientów renderuj zawsze z `html: False`; na serwerze nie ma `bleach`/`nh3` do
sanityzacji po fakcie.

**`pygmentize` zgaduje język źle.** Plik bez rozszerzenia z `SELECT * FROM t;`: `pygmentize -N` →
`text`, a `-C` (zgadywanie z treści) → `scdoc`. Zawsze podawaj język: `-l sql`. Do strony WWW
generuj fragment z klasą i osobny arkusz stylów (sprawdzone):
```bash
pygmentize -l python -f html -O cssclass=kod,linenos=inline a.py > frag.html   # 646 B
pygmentize -S github-dark -f html -a .kod > kod.css                             # 5 KB; 50 stylów: -L styles
```
Jeden arkusz na stronę zamiast `-O full` w każdym fragmencie (powtarza CSS w każdym pliku).

## 5. Jakość, wydajność, limity, pułapki

- **Wydajność:** wszystkie sześć — operacje rzędu milisekund do ułamków sekundy na danych tej skali;
  `tqdm` sam w sobie dodaje pomijalny narzut (miliony iteracji/sekundę, przepis 1).
- **`watchmedo` wyzwala polecenie wielokrotnie na jedną zmianę pliku** (przepis 5) — buduj
  odporność na powtórzenia we własnym wyzwalanym poleceniu, nie zakładaj dokładnie jednego wywołania.
- **`watchmedo` bez `timeout` czeka w nieskończoność** — zawsze uruchamiaj z jawnym, skończonym
  `timeout` w piaskownicy agenta; proces bez ograniczenia czasu zablokuje `run_program` do limitu
  domyślnego (600 s) albo maksymalnego (3600 s) bez własnej korzyści.
- **`typer utils docs --output`, nie `-o`** (przepis 8) — sprawdzaj `--help` per polecenie zamiast
  zakładać spójność skrótów flag z innymi narzędziami.
- **`dotenv set` cytuje wartości apostrofami** (przepis 4) — jeśli dalszy kod parsuje `.env` własnym,
  naiwnym parserem (nie przez `dotenv`/`python-dotenv`), uwzględnij możliwe apostrofy wokół wartości.
- **`markdown-it` nie sanityzuje surowego HTML osadzonego w źródle** — jeśli wejściowy Markdown pochodzi
  od niezaufanego użytkownika (np. komentarz klienta wklejony bez przeglądu) i wynik trafia bezpośrednio
  na stronę WWW, doczyść wynik (biblioteka `bleach`/podobna) przed publikacją, żeby uniknąć wstrzyknięcia
  znaczników.
- **Poziom studyjny:** `pygmentize -f html -O full,style=...` (przepis 11) jako szybka droga do
  estetycznego fragmentu kodu na stronie marki — dobierz `style=` spójnie z paletą projektu (jasny motyw
  do jasnej strony, ciemny do trybu dark-first Nexusa) zamiast zostawiać domyślny.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`dotenv run --` → dowolny program projektu klienta:** wspólny plik `.env` do lokalnego uruchamiania
  wielojęzycznego stosu (Python + Node + binarka Go) bez kopiowania tych samych wartości do trzech
  różnych mechanizmów konfiguracji.
- **`watchmedo` → dowolne polecenie budowania:** `watchmedo shell-command --patterns="*.scss"
  --command='sass styl.scss styl.css'` jako lekki odpowiednik obserwatora kompilacji dla prostych
  projektów bez pełnego bundlera (Vite/webpack) — pamiętaj o pułapce wielokrotnego wyzwolenia (przepis
  5) przy kosztownych poleceniach budowania.
- **`typer utils docs` → repozytorium projektu:** wygenerowany plik trafia prosto jako sekcja/plik
  README projektu z własnym CLI — regeneruj po każdej zmianie zestawu komend, żeby dokumentacja nie
  rozjechała się z rzeczywistością.
- **`markdown-it` → `weasyprint`/strony WWW:** konwertuj Markdown do HTML, potem `weasyprint plik.html
  plik.pdf` (skill osobny) do finalnego PDF, albo wklej HTML wprost do szablonu strony (Web Kit).
- **`pygmentize` → strony/dokumentacja Danaco:** fragment kodu podświetlony przez `pygmentize -f html`
  osadzony bezpośrednio w szablonie strony zamiast ładowania highlight.js/Prism po stronie klienta —
  szybszy pierwszy render, brak migotania nieostylowanego kodu przed załadowaniem JS.
- **Weryfikacja wyniku:** `dotenv get NAZWA` po `dotenv set` (przepis 3–4) potwierdza zapis bez
  otwierania pliku ręcznie; `cat log_zmian.txt` po teście `watchmedo` (przepis 5) potwierdza, że
  zdarzenia faktycznie dotarły; `wc -l kolorowy.html`/otwarcie w przeglądarce po `pygmentize -f html`
  potwierdza poprawność wygenerowanego dokumentu.

## 7. Licencja

`tqdm` — **MIT** (i MPL-2.0 dual, do wyboru). `python-dotenv` (polecenie `dotenv`) — **BSD-3-Clause**.
`watchdog` (polecenie `watchmedo`) — **Apache License 2.0**. `typer` — **MIT**. `markdown-it-py` —
**MIT**. `Pygments` — **BSD-2-Clause**. Wszystkie sześć: wolne użycie komercyjne bez ograniczeń, brak
modeli AI ani danych z osobną licencją.
