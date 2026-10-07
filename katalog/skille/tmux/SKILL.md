---
name: tmux
description: Sesje terminala w tle z prawdziwym pseudo-terminalem (PTY) — uruchamianie i sterowanie programem interaktywnym (REPL, kreator, coś bez trybu wsadowego), obserwowanie programu, który zachowuje się inaczej z terminalem niż w potoku. Użyj tego skilla, gdy program NIE ma trybu nieinteraktywnego, a trzeba nim sterować programowo (wysyłać wejście, czytać ekran), gdy zachowanie programu zależy od wykrycia TTY (kolor, pasek postępu, prompt), albo gdy w JEDNYM zadaniu `run_program` trzeba mieć kilka równoległych, obserwowalnych „okien” pracy. Nie służy do zwykłego uruchamiania programów wsadowych (to zwykłe `polecenie`/skrypt bash) ani do przetrwania między oddzielnymi wywołaniami `run_program` — sesja tmux NIE przeżywa końca jednego wywołania (katalog roboczy i cały `/tmp` piaskownicy znikają razem z nią).
---

# tmux — sesje terminala z pseudo-terminalem (PTY)

## 1. Do czego służy i kiedy sięgać

`tmux` tworzy sesje terminala działające w tle, z prawdziwym pseudo-terminalem (PTY) — program
uruchomiony w sesji tmux „widzi” terminal (może pytać o rozmiar ekranu, wykrywać TTY, drukować
kolor/kursor/pasek postępu) dokładnie tak, jakby ktoś siedział przy klawiaturze, mimo że
faktycznie steruje nim skrypt. Wartość dla agenta Nexusa jest wąska, ale realna: **programy bez
trybu nieinteraktywnego** (stary REPL, narzędzie pytające "Yes/no" bez flagi `--yes`, kreator
konfiguracji) da się w ogóle zautomatyzować tylko przez wysyłanie „klawiszy” do sesji i
odczytywanie „ekranu” — nic innego (`echo … | program`) nie zadziała, gdy program jawnie sprawdza
`isatty()`.

**Mocne strony:**
- `send-keys` + `capture-pane` = zdalna klawiatura + zdalny ekran — steruj DOWOLNYM programem
  interaktywnym z poziomu skryptu (test: pełna sesja Python REPL sterowana i odczytana
  programowo, wynik obliczenia poprawnie wyłowiony z „ekranu”).
- Programy **wykrywają TTY** wewnątrz tmux inaczej niż w zwykłym potoku — test: ten sam skrypt
  (`[ -t 1 ]`) dał `NIE` uruchomiony zwykle w `run_program` (stdout to plik/potok), `TAK`
  uruchomiony w sesji tmux — istotne dla programów zmieniających zachowanie zależnie od tego
  (kolorowanie, pasek postępu, prompt).
- `capture-pane -p` (widok wyrenderowanego ekranu) i `pipe-pane` (surowy strumień bajtów z
  terminala) to DWIE różne rzeczy — pierwsze czyste do parsowania, drugie zawiera sekwencje
  sterujące terminala (kolor, integracja powłoki) i wymaga oczyszczenia, jeśli ma być czytane
  programowo (przepis 8).
- `wait-for` daje **deterministyczną** synchronizację między poleceniem w sesji a skryptem
  sterującym, bez zgadywania czasu `sleep` (przepis 5).

**Kiedy NIE używać / czym zastąpić:**
- Zwykłe uruchomienie programu wsadowego (ma flagę `--yes`/`--non-interactive`/czyta z pliku) —
  bezpośrednio `polecenie`/skrypt bash (skill `bash`); tmux to dodatkowa warstwa złożoności bez
  żadnej korzyści, gdy program i tak nie sprawdza TTY.
- Przetrwanie stanu MIĘDZY oddzielnymi wywołaniami `run_program` — sesja tmux żyje w `/tmp`
  piaskownicy (`tmpfs`), która znika razem z całą piaskownicą po zakończeniu jednego wywołania
  `run_program`. Tmux NIE jest mechanizmem trwałości między zadaniami agenta — w obrębie
  JEDNEGO wywołania (jednego skryptu bash uruchomionego przez `run_program`) sesje tmux
  zakładane i zamykane w tym samym skrypcie działają normalnie.
- Uruchomienie usługi w tle na czas testu (baza, serwer HTTP) — prostszy wzorzec to zwykłe `&`
  w skrypcie bash + `wait`/polling gotowości (opisane w instrukcji `run_program` wprost: „usługę
  uruchom w tle w tym samym skrypcie i zatrzymaj przed końcem”) — tmux dodaje wartość dopiero,
  gdy trzeba coś wysłać do STDIN działającego procesu PO jego starcie (nie tylko poczekać, aż
  wystartuje).

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja

```
$ tmux -V
tmux 3.6
```

Program systemowy, w PATH.

### 2.2. `run_program`

`TMPDIR` w `run_program` jest ustawiony na krótkie `/tmp` (piaskownica ma własny, świeży
`tmpfs`) — dokładnie z tego samego powodu, dla którego gniazda Chromium/Xvfb tam działają:
gniazdo uniksowe ma twardy limit 108 bajtów ścieżki, a katalog zadania bywa głęboko zagnieżdżony.
Domyślny socket tmux (`/tmp/tmux-<uid>/default`) mieści się w tym limicie bez potrzeby ustawiania
`TMUX_TMPDIR` ręcznie. `HOME` to świeży, pusty katalog (`.dom`) — sesja tmux otwiera w nim
zwykłą, interaktywną powłokę logowania systemowej konfiguracji (`/etc/bash.bashrc`, jeśli serwer
ma tam coś ustawione globalnie — na tym serwerze jest tam integracja sekwencji powłoki, widoczna
w surowym `pipe-pane`, patrz przepis 8), nie ma własnego `.bashrc` konta.

**Sesja tmux żyje wyłącznie w obrębie jednego wywołania `run_program`** — zakładaj ją, używaj,
zamknij (`kill-session`) w TYM SAMYM skrypcie. Zapomniana, niezamknięta sesja tmux po prostu
znika razem z całą piaskownicą przy końcu zadania (nie zostaje osieroconym procesem na serwerze
— piaskownica kończy WSZYSTKIE procesy, nie tylko główny).

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Do czego |
|---|---|
| `tmux new-session -d -s nazwa` | nowa sesja ODŁĄCZONA (bez blokowania skryptu na terminalu) — zawsze `-d` w automatyzacji |
| `tmux send-keys -t cel 'tekst' Enter` | wpisz tekst do sesji i naciśnij Enter (osobny argument `Enter`, nie `\n` w tekście) |
| `tmux send-keys -t cel -l 'tekst'` | wyślij tekst DOSŁOWNIE — bez tego słowa-klucze jak `Enter`/`C-c` w treści są interpretowane jako nazwy klawiszy, nie tekst (przepis 10) |
| `tmux capture-pane -t cel -p` | wypisz WYRENDEROWANY aktualny ekran panelu jako czysty tekst |
| `tmux capture-pane -t cel -p -S -N` | jw., ale z N linii historii (scrollback) wstecz, nie tylko widoczny ekran (przepis 9) |
| `tmux pipe-pane -t cel -o 'polecenie'` | przekieruj SUROWY strumień bajtów panelu (ze wszystkimi sekwencjami terminala) do polecenia/pliku — logowanie na bieżąco |
| `tmux new-window -t sesja -n nazwa` | nowe okno w istniejącej sesji |
| `tmux split-window -h/-v -t cel` | podziel na panele (poziomo/pionowo) w jednym oknie |
| `tmux list-sessions` / `list-windows` / `list-panes` | co aktualnie istnieje |
| `tmux kill-session -t nazwa` | zamknij sesję i WSZYSTKIE procesy w niej |
| `tmux wait-for -S sygnal` / `tmux wait-for sygnal` | prymitywna, ale deterministyczna synchronizacja międzyprocesowa (przepis 5) |
| `-x N -y N` (przy `new-session`) | jawny rozmiar terminala — programy odczytujące rozmiar ekranu (np. do formatowania tabel) dostają przewidywalną wartość zamiast domyślnej |

## 4. Przepisy (przetestowane na tym serwerze, tmux 3.6)

### Przepis 1 — sesja odłączona, wysłanie polecenia, odczyt wyniku

```bash
tmux new-session -d -s praca -x 80 -y 24
tmux send-keys -t praca 'echo hej; echo $((2+2))' Enter
sleep 0.5
tmux capture-pane -t praca -p
```
Test: `capture-pane` zwrócił dokładnie to, co widać na „ekranie” sesji — prompt, wpisane
polecenie, jego wynik (`hej`, `4`), kolejny prompt. Podstawowy schemat: załóż sesję → wyślij →
**poczekaj** (program potrzebuje czasu na uruchomienie/odpowiedź — `sleep` albo lepiej
`wait-for`, przepis 5) → odczytaj.

### Przepis 2 — kilka okien w jednej sesji

```bash
tmux new-window -t praca -n drugie
tmux send-keys -t praca:drugie 'polecenie' Enter
```
Adresowanie celu przez `sesja:okno` (i dalej `sesja:okno.panel`) — jedna sesja tmux może
prowadzić kilka niezależnych „terminali” naraz, każdy z własną historią poleceń i stanem.

### Przepis 3 — zamknięcie sesji

```bash
tmux kill-session -t praca
```
Kończy WSZYSTKIE procesy uruchomione w sesji (nie tylko powłokę) — zawsze na końcu skryptu,
który zakładał sesje tmux, żeby nie zostawiać działających procesów do końca `limit_s` bez
potrzeby.

### Przepis 4 — sterowanie programem interaktywnym (REPL)

```bash
tmux new-session -d -s repl -x 80 -y 24
tmux send-keys -t repl 'python3' Enter
sleep 1
tmux send-keys -t repl 'x = 21*2' Enter
tmux send-keys -t repl 'print("wynik:", x)' Enter
sleep 0.5
tmux capture-pane -t repl -p
```
Wynik testu: pełny przebieg sesji Python widoczny na „ekranie” — `>>> x = 21*2`, `>>> print(…)`,
`wynik: 42`. To JEDYNY sposób zautomatyzować program, który nie ma trybu `-c`/wsadowego (dla
samego Pythona oczywiście lepszy jest `python3 -c`/skrypt plikowy — ten przepis pokazuje wzorzec
dla programów, które TAKIEJ opcji nie mają).

### Przepis 5 — `wait-for`: deterministyczna synchronizacja bez zgadywania `sleep`

```bash
tmux new-session -d -s zadanie
tmux send-keys -t zadanie 'dlugotrwale_polecenie; tmux wait-for -S sygnal-gotowe' Enter
tmux wait-for sygnal-gotowe    # BLOKUJE skrypt sterujący do chwili sygnału z sesji
```
Test: polecenie w sesji z `sleep 1` na końcu wysłało sygnał `tmux wait-for -S`, zewnętrzny `tmux
wait-for sygnal-gotowe` (bez `-S`) zablokował się DOKŁADNIE na czas trwania polecenia (1,14 s
zmierzone), nie mniej, nie więcej z zapasem „na wszelki wypadek”. Znacznie solidniejsze niż
`sleep N` z zgadywaniem, ile program będzie potrzebował — szczególnie ważne, gdy czas wykonania
polecenia w sesji jest zmienny/nieznany z góry.

### Przepis 6 — `pipe-pane`: surowy log kontra `capture-pane`: czysty tekst

```bash
tmux pipe-pane -t sesja -o 'cat >> log.txt'    # SUROWY strumień bajtów, ze wszystkimi sekwencjami terminala
tmux capture-pane -t sesja -p                   # WYRENDEROWANY tekst, czysty
```
Test: `capture-pane -p` dał czysty tekst gotowy do dalszego przetwarzania (`grep`/`awk`).
`pipe-pane -o` na tym samym poleceniu zapisał do pliku surowy strumień zawierający sekwencje
sterujące terminala — na tym serwerze konkretnie kody integracji powłoki (OSC), bo globalna
konfiguracja bash w interaktywnych sesjach je emituje. **Wniosek praktyczny:** do
programowego CZYTANIA wyniku zawsze `capture-pane -p` (ewentualnie z `-S` dla historii,
przepis 9), nie `pipe-pane` — `pipe-pane` jest do CIĄGŁEGO logowania „na żywo” do pliku (np. do
podglądu długiego builda przez człowieka później), nie do parsowania przez skrypt.

### Przepis 7 — `split-window`: panele w jednym oknie

```bash
tmux split-window -h -t sesja
tmux send-keys -t sesja.0 'polecenie-lewe' Enter
tmux send-keys -t sesja.1 'polecenie-prawe' Enter
```
Adresowanie panelu przez `.0`/`.1` (numer panelu w oknie). Przydatne, gdy w jednym zadaniu
trzeba obserwować DWA równoległe procesy (np. serwer w jednym panelu, klient testowy w drugim) w
jednej spójnej strukturze zamiast dwóch osobnych sesji.

### Przepis 8 — TTY w tmux kontra zwykły potok: realna różnica zachowania

```bash
[ -t 1 ] && echo "TTY: TAK" || echo "TTY: NIE"
```
Test: uruchomione zwykłą powłoką (jak w `run_program` poza tmux — stdout to plik/potok) →
`TTY: NIE`. Uruchomione WEWNĄTRZ sesji tmux (przez `send-keys`, odczytane `capture-pane`) →
`TTY: TAK`. To dokładnie ten mechanizm, dla którego tmux ma sens: program sprawdzający `isatty()`
zachowuje się inaczej (kolor włączony/wyłączony, pasek postępu zamiast linii tekstu, prompt
interaktywny zamiast oczekiwania na argument) — jeśli zadanie WYMAGA zachowania „jak w prawdziwym
terminalu”, tmux jest jedynym narzędziem z tego zestawu, które to daje.

### Przepis 9 — `capture-pane -S`: pełna historia, nie tylko widoczny ekran

```bash
tmux capture-pane -t sesja -p              # tylko WIDOCZNY ekran (ograniczony do -y wierszy)
tmux capture-pane -t sesja -p -S -1000     # do 1000 linii WSTECZ w historii przewijania
```
Test: sesja o wysokości 5 linii, 20 poleceń wykonanych — samo `capture-pane -p` dało tylko
ostatnie 5 widocznych linii, `-S -1000` dało **wszystkie 20** linii wyniku z pełnej historii
przewijania. Zawsze `-S` z rozsądnie dużą wartością ujemną, gdy interesuje CAŁY dotychczasowy
przebieg sesji, nie tylko to, co akurat mieści się na „ekranie” o zadanej wysokości.

### Przepis 10 — `send-keys -l`: tekst dosłowny kontra nazwy klawiszy

```bash
tmux send-keys -t sesja -l 'echo "tekst z sekwencja ktora NIE ma byc klawiszem"'
tmux send-keys -t sesja Enter
```
Bez `-l`, `send-keys` interpretuje pewne słowa (`Enter`, `Tab`, `C-c`, `Escape`…) jako NAZWY
klawiszy, nie dosłowny tekst — gdy wysyłany tekst może przypadkiem zawierać takie słowo (rzadkie,
ale realne przy tekście generowanym programowo), `-l` wymusza dosłowne wysłanie, a `Enter` trzeba
wtedy wysłać osobnym wywołaniem `send-keys` bez `-l`. Test potwierdził: tekst z `-l` trafił do
sesji w całości jako literalny ciąg, osobne `send-keys … Enter` (bez `-l`) faktycznie
zatwierdziło polecenie.

### Przepis 11 — własne gniazdo serwera (`-L`): bez kolizji z sesjami ludzi i innych agentów (sprawdzone 01.10.2026)

```bash
T="tmux -L zadanie-123"                    # osobny serwer tmux tylko dla tego zadania
$T new-session -d -s praca -x 160 -y 40     # rozmiar okna jawnie – bez klienta domyślny bywa 80×24
$T ls                                       # praca: 1 windows …
$T kill-server                              # sprząta tylko serwer zadania
ls /tmp/tmux-$(id -u)/                      # default  proba-skill  tst  zz … – pliki gniazd zostają
tmux -L tst ls                              # no server running on /tmp/tmux-1001/tst – stare gniazdo bez serwera
```
Bez `-L` wszystkie polecenia trafiają do domyślnego serwera konta (`default`) – agent mógłby zabić albo
„wpisać” coś do sesji człowieka. `kill-server` nie usuwa pliku gniazda w `/tmp/tmux-<uid>/` (nieszkodliwe,
czyści je system); sprawdzaj stan przez `ls`, nie przez obecność pliku.

### Przepis 12 — kod wyjścia polecenia uruchomionego w panelu (`remain-on-exit`)

```bash
T="tmux -L proba-skill"
$T new-session -d -s zad -x 160 -y 40 'sh -c "echo start; sleep 1; exit 3"'
$T set-option -t zad remain-on-exit on       # panel zostaje po zakończeniu procesu
sleep 2
$T list-panes -t zad -F '#{pane_dead} #{pane_dead_status} #{pane_current_command}'     # 1 3 sh
```
`pane_dead=1` – proces się zakończył, `pane_dead_status=3` – jego kod wyjścia. Bez `remain-on-exit` panel
(i sesja) znika razem z procesem, a z nim informacja o wyniku. Dla wielu zadań: `set-option -g
remain-on-exit on` przed `respawn-pane -k -t sesja 'polecenie'`. Wzorzec dla długich zadań agenta:
uruchom w tmux, czekaj `wait-for` (przepis 5) albo sprawdzaj `pane_dead`, odczytaj `pane_dead_status`
i wynik `capture-pane -S -`.

### Przepis 13 — historia przewijania i kolory w przechwyceniu

```bash
$T send-keys -t h 'seq 1 5000; tmux -L proba-skill wait-for -S koniec' Enter
$T wait-for koniec
$T capture-pane -p -t h | grep -c .            # 29 – tylko widoczny ekran (rozmiar 120×30)
$T capture-pane -p -t h -S - | grep -c .       # 2003 – cała historia, ale…
$T display -p -t h '#{history_limit} #{history_size}'     # 2000 1973 – limit historii 2000 linii!
$T set-option -t h history-limit 100000        # przed długim zadaniem (dotyczy nowych paneli/okien)
$T capture-pane -p -e -t h                     # -e: z kodami kolorów ANSI (\033[31m … \033[39m)
```
Z 5000 linii `seq` zostały tylko ostatnie ~2000 – starsze **przepadły** (domyślne `history-limit 2000`).
Przy długich wyjściach ustaw większy limit przed startem albo zapisuj wynik do pliku (`polecenie > log`,
`pipe-pane` – przepis 6). `-e` zachowuje kolory (do zrzutów dla ludzi, np. przez `aha`/`ansi2html`);
do analizy tekstu przechwytuj bez `-e`.

### Przepis 14 — program pełnoekranowy (TUI) sterowany klawiszami: edycja pliku w vim

```bash
T="tmux -L proba-skill"
$T new-session -d -s ed -x 100 -y 30 "vim -u NONE -N notatka.txt"
sleep 0.5
$T send-keys -t ed 'i'                          # tryb wstawiania
$T send-keys -t ed -l 'Zażółć gęślą jaźń'      # -l: tekst dosłownie (polskie znaki bez interpretacji)
$T send-keys -t ed Escape ':wq' Enter           # nazwy klawiszy: Escape, Enter, C-c, Up, F5 …
$T has-session -t ed || echo "vim zakończony, sesja zamknięta"
cat notatka.txt                                 # Zażółć gęślą jaźń
```
Tak agent obsłuży program, który wymaga terminala (instalatory pytające w trybie pełnoekranowym, `top`,
menu konfiguracyjne). Po każdym kroku warto `capture-pane -p` i sprawdzić, czy ekran jest w oczekiwanym
stanie, zamiast wysyłać całą sekwencję na ślepo. Gdy program ma tryb nieinteraktywny (flagi, plik
odpowiedzi, `--batch`), wybierz go – tmux to ostateczność.

## 5. Jakość, wydajność, limity i typowe błędy

- **`sleep` po `send-keys` to zgadywanie** — program w sesji potrzebuje czasu na start/reakcję;
  zbyt krótki `sleep` da pusty/niepełny `capture-pane` (dokładnie to zaobserwowano w testach
  tego skilla przy zbyt krótkich odstępach). `wait-for` (przepis 5) jest solidniejszym wzorcem,
  gdy program w sesji może sam zasygnalizować gotowość; dla programów, które tego nie potrafią,
  zostaje `sleep` z bezpiecznym zapasem albo pętla `capture-pane` w `until`/`while` sprawdzająca
  obecność oczekiwanego tekstu na ekranie.
- **Sesja tmux NIE przeżywa końca `run_program`** (rozdział 2.2, powtórzone bo to najczęstsze
  błędne założenie) — nie próbuj zakładać sesji w jednym wywołaniu `run_program` i wracać do
  niej w kolejnym.
- **`pipe-pane` zawiera surowe sekwencje terminala** (przepis 6/8) — nie parsuj go bezpośrednio
  jak zwykłego tekstu bez filtrowania; do parsowania zawsze `capture-pane -p`.
- **Zawsze `kill-session` na końcu** — niezamknięte sesje w obrębie DŁUGIEGO skryptu (wiele
  kroków w jednym `run_program`, blisko `limit_s`) zostają aktywnymi procesami zużywającymi
  pamięć/CPU piaskownicy do samego końca zadania.
- **Rozmiar terminala (`-x`/`-y`) wpływa na to, co program „widzi”** — programy formatujące
  wyjście pod szerokość ekranu (tabele, zawijanie) zachowają się inaczej przy niepodanym
  (domyślnym, małym) rozmiarze niż przy jawnie ustawionym — ustawiaj `-x`/`-y` świadomie, gdy
  format wyjścia ma znaczenie dla dalszego parsowania.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`script`** (util-linux, `/usr/bin/script`; `asciinema` nie ma na serwerze) – nagranie całej sesji
  terminala z czasem (`script -q -T czasy.log sesja.log`) dla człowieka; tmux daje `capture-pane`.
- **Python `pexpect`** (w środowisku projektu, np. `uv run --with pexpect`; `expect` nie ma na serwerze) –
  alternatywa dla prostych dialogów pytanie–odpowiedź; tmux lepszy przy programach pełnoekranowych.
- **`watchexec`, długie budowy, serwery deweloperskie** – uruchamiane w tmux z `remain-on-exit`, żeby
  po zakończeniu móc odczytać kod wyjścia i ostatni ekran.

- **`tmux` + program bez trybu wsadowego + `grep`/`awk` na `capture-pane -p`**: standardowy
  łańcuch dla narzędzi „uparcie interaktywnych” — steruj przez `send-keys`, parsuj wynik jak
  zwykły tekst z `capture-pane`.
- **`tmux` do obserwacji usługi w tle** — alternatywa dla zwykłego `program &` w skrypcie bash,
  gdy oprócz uruchomienia trzeba jeszcze WYSŁAĆ coś do stdin działającego procesu po starcie
  (czego samo `&` nie daje bez dodatkowego FIFO/named pipe).
- **Weryfikacja wyniku:** sprawdzaj TREŚĆ `capture-pane -p` pod kątem oczekiwanego tekstu
  (`grep -q wzorzec`), nie tylko fakt, że polecenie `send-keys` „się wykonało” (ono zawsze zwraca
  sukces, bo tylko wysyła klawisze — nie wie nic o tym, czy program w sesji faktycznie
  zareagował poprawnie).

## Checklista

- [ ] Zawsze własny serwer `tmux -L <zadanie>` i jawny rozmiar `-x/-y`; na końcu `kill-server` tego serwera.
- [ ] Synchronizacja przez `wait-for` albo `pane_dead`, nie przez `sleep` „na oko”.
- [ ] Kod wyjścia przez `remain-on-exit` + `#{pane_dead_status}`; wynik przez `capture-pane -p -S -`
      (z dużym `history-limit`) albo przez plik dziennika.
- [ ] Tekst wysyłany z `-l`; klawisze sterujące osobno (nazwami).
- [ ] Nie dotykaj sesji domyślnego serwera (ludzie, inne agenty) – `tmux ls` bez `-L` tylko do odczytu.

## Ścieżka nauki

1. Przepisy 1–3, 11 – sesje odłączone, okna, sprzątanie, własne gniazdo.
2. Przepisy 4–5, 10, 14 – programy interaktywne, synchronizacja, klawisze, TUI.
3. Przepisy 6, 9, 12–13 – dzienniki, historia, kody wyjścia, kolory.
4. Przepisy 7–8 – panele i różnica TTY/potok.

Zasada: tmux daje programom prawdziwy terminal – używaj go tylko tam, gdzie terminal jest potrzebny, i
zawsze na własnym serwerze z jawnym sprzątaniem.

## 7. Licencja

tmux: **licencja BSD (ISC-podobna)**. Wolne oprogramowanie, bez ograniczeń użycia
komercyjnego/wewnętrznego. Brak modeli, brak komponentów o licencji niekomercyjnej.
