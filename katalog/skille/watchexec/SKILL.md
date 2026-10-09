---
name: watchexec
description: Uruchamia dowolne polecenie automatycznie za każdym razem, gdy zmienią się pliki w obserwowanym katalogu — przebudowa, restart serwera deweloperskiego, ponowne uruchomienie testów, regeneracja miniatur czy przekodowanie po podmianie źródła. Sięgaj po ten skill, gdy zadanie brzmi „przebuduj to za każdym razem gdy zmienię plik", „uruchamiaj testy automatycznie", „odśwież podgląd po zapisie", „pilnuj katalogu i reaguj na zmiany", „auto-rebuild", „watch mode", „live reload", „hot reload" bez własnego serwera deweloperskiego, albo gdy trzeba spiąć krok „zmiana pliku → polecenie" w potoku roboczym agenta. NIE używać do jednorazowego uruchomienia ani do zadań cyklicznych w czasie (do tego jest harmonogram/cron) — watchexec reaguje na zdarzenia systemu plików, nie na zegar.
license: MIT (Felix Saparelli i współtwórcy) — licencja liberalna, bez ograniczeń komercyjnych.
---

# watchexec — uruchamianie poleceń na zmianę plików

## 1. Do czego służy i kiedy sięgać

`watchexec` to napisany w Rust obserwator systemu plików: pilnuje wskazanego katalogu (domyślnie
bieżącego, rekurencyjnie) i przy każdej zmianie uruchamia podane polecenie. Zastępuje ręczne
`while true; do coś; sleep 1; done` i rozwiązuje typowe niedogodności takiej pętli: debounce
(łączenie serii zdarzeń w jedno uruchomienie), filtrowanie po rozszerzeniu/wzorcu, restart
poprzedniego procesu zamiast nawarstwiania kolejnych, czyszczenie ekranu, obsługa sygnałów.

**Mocne strony:**
- Jeden statyczny plik binarny, brak zależności, start natychmiastowy (< 50 ms).
- Debounce i filtrowanie wbudowane — nie trzeba pisać własnej logiki „zaczekaj i sprawdź czy się
  uspokoiło".
- Tryb `--restart` do serwerów długodziałających (ubija poprzedni proces przed startem nowego).
- Filtry programowalne (`--filter-prog`, język Jaq-podobny) do złożonych reguł bez pisania skryptu.
- Działa bez okna, idealny w piaskownicy agenta jako „obserwuj katalog roboczy zadania i reaguj".

**Kiedy NIE używać:**
- Zadanie jednorazowe → uruchom polecenie wprost, bez pośrednika.
- Harmonogram czasowy (co godzinę, o 3:00) → to nie jest obserwator plików; użyj mechanizmu
  harmonogramu agenta, nie watchexec.
- Obserwacja zdalnego zasobu (URL, kolejka, baza) → watchexec widzi tylko lokalny system plików.
- Bardzo duże drzewa katalogów (setki tysięcy plików) w trybie `--poll` → patrz sekcja Wydajność.
- Gdy narzędzie docelowe ma już własny tryb watch (np. `vite`, `tsc --watch`) — jeśli jest dostępny
  i wystarcza, jest zwykle wydajniejszy (zna semantykę własnego języka/bundlera). watchexec ma sens
  gdy trzeba spiąć ze sobą programy, które same trybu watch nie mają (np. `magick`, `ffmpeg`,
  `pandoc`, własny skrypt).

**Zamienniki na serwerze:** brak dedykowanego demona `inotifywait` w wykazie programów Nexusa —
watchexec jest tu jedynym ogólnym obserwatorem plików. Do zadań cyklicznych czasowych — harmonogram
agenta. Do jednorazowego przetworzenia — bezpośrednie wywołanie docelowego programu.

## 2. Uruchamianie na serwerze Nexusa

```
watchexec --version
# watchexec 2.7.3 (72ed5fd6 2026-09-15) +pid1
```

Polecenie `watchexec` jest w PATH przez `/danaco-nexus/danaco-programs/bin/watchexec` (program: `/danaco-nexus/danaco-programs/kod/narzedzia/watchexec`) —
nie trzeba podawać pełnej ścieżki. Program nie ma modeli ani danych zewnętrznych — to pojedynczy
plik binarny, bez katalogu z zasobami do przenoszenia.

Praca zawsze bez okna (nie wymaga terminala, choć tryb `--watch-when-idle`/klawisze interaktywne
wymagają TTY — na serwerze go nie ma, więc nie polegaj na trybie interaktywnym, tylko na fladze
`-r`/`--on-busy-update`). Wyłącznie CPU, zero GPU, koszt pomijalny — sam proces obserwujący zużywa
ułamek promila rdzenia.

**Zdarzenia inotify a `--poll` (pomiar 01.10.2026).** Na tym serwerze natywne zdarzenia (inotify)
DOCIERAJĄ do watchexec na kontach admin, agent i danaco-nexus: `watchexec --only-emit-events
--emit-events-to=stdio -w src` po zapisie pliku wypisało `create:…/src/a.txt` i `modify:…/src/a.txt`
(limity: `fs.inotify.max_user_watches` = 1 038 054, `max_user_instances` = 128). Wcześniejsza
uwaga, że w piaskownicy agenta zdarzenia nie docierają, pochodzi sprzed przeprowadzki serwera i może
dotyczyć tylko ograniczonych środowisk wykonawczych (np. `run_program` serwera MCP). Zasada:
najpierw test diagnostyczny z przepisu 4.10 **bez** `--poll`; jeśli po zmianie pliku nic się nie
pojawia – dopiero wtedy `--poll=300ms` (koszt: `stat` każdego pliku co interwał; pojedyncze szybkie
zmiany mogą się złączyć). W obu trybach po wywołaniu zmiany sprawdzaj efekt (plik wyjściowy, log),
a gdy go brak – `touch` na pliku.

## 3. Przegląd opcji istotnych w praktyce

| Flaga | Działanie |
|---|---|
| `-w, --watch ŚCIEŻKA` | dodaje katalog/plik do obserwacji (powtarzalna); bez niej obserwowany jest cwd |
| `-e, --exts a,b,c` | filtr po rozszerzeniu pliku (szybki, najczęściej wystarcza) |
| `-f, --filter WZORZEC` | filtr po wzorcu glob — precyzyjniejszy niż `-e` |
| `-i, --ignore WZORZEC` | wyklucza pliki/katalogi pasujące do wzorca (powtarzalna) |
| `--poll [MS]` | odpytywanie zamiast zdarzeń jądra — **wymagane w piaskownicy Nexusa** |
| `-d, --debounce CZAS` | okno łączenia serii zdarzeń w jedno uruchomienie (domyślnie ok. 50 ms — w trybie poll zwykle nieistotne, bo i tak ograniczone interwałem odpytywania) |
| `-p, --postpone` | nie uruchamiaj polecenia od razu przy starcie — czekaj na pierwszą zmianę |
| `-r, --restart` | jeśli poprzednie polecenie wciąż działa, zabij je i uruchom nowe (serwery, długie procesy) |
| `--on-busy-update TRYB` | `queue` (dokończ, potem uruchom raz jeszcze jeśli była zmiana w trakcie — domyślne), `restart` (jak `-r`), `signal` (wyślij tylko sygnał, bez restartu — do programów z przeładowaniem konfiguracji) |
| `-c, --clear[=MODE]` | czyści ekran przed każdym uruchomieniem (sensowne tylko w trybie dołączonym do terminala człowieka) |
| `-E, --env KLUCZ=WARTOŚĆ` | dorzuca zmienną środowiskową do uruchamianego polecenia |
| `--timeout CZAS` | zabija polecenie, jeśli działa dłużej niż podany czas (osobno dla każdego uruchomienia) |
| `-n` / `--shell none` | uruchamia polecenie bez pośrednictwa powłoki (szybciej, bez globów/potoków) |
| `--fs-events LISTA` | ogranicza rodzaje zdarzeń: `create,remove,rename,modify,metadata` (domyślnie wszystko poza `access`) |
| `-1` *(nie istnieje!)* | brak takiej flagi — watchexec **zawsze** uruchamia polecenie raz na starcie, chyba że `-p`; nie ma trybu „jednorazowo i wyjdź" — do tego użyj `timeout N watchexec ...` albo owiń w `--on-busy-update=signal` + własny sygnał zakończenia |
| `--only-emit-events` | tryb diagnostyczny: wypisuje zdarzenia zamiast uruchamiać polecenie — przydatny do sprawdzenia, czy obserwacja w ogóle działa (patrz sekcja 2) |

## 4. Przepisy krok po kroku

Wszystkie próby wykonano na tym serwerze.
Wzorzec uruchamiania w tle w skrypcie agenta: `watchexec ... & WPID=$!; disown` — bez `nohup` i bez
zagnieżdżania w dodatkowej podpowłoce z `timeout` (te dwa akurat w testach nie przeszkadzały same w
sobie, ale prostszy wzorzec jest bardziej przewidywalny); zakończenie: `kill $WPID`.

### 4.1 Restart serwera/procesu długodziałającego przy zmianie kodu
```
watchexec --poll=300ms -r -e sh -- ./serwer.sh
```
**Wynik próby:** skrypt testowy zapisywał znacznik startu i (przez `trap TERM`) znacznik zatrzymania
z precyzją nanosekund. Log po jednej zmianie pliku `.sh`:
```
start 1790584156257206848
stop  1790584157808384787
start 1790584157811061031
```
Restart nastąpił ok. 1,5 s po zmianie (odstęp = interwał odpytywania + czas zamknięcia procesu).
**Sprawdzenie wyniku:** `ps aux | grep serwer.sh` — powinien istnieć dokładnie jeden proces potomny;
log startu/stopu parami.

### 4.2 Auto-przebudowa obrazu po zmianie źródła (łańcuch z magick)
```
watchexec --poll=300ms -e svg -- 'magick zrodlo.svg -resize 512x512 wynik.png'
```
Reaguje wyłącznie na pliki `.svg` w katalogu — zmiana `.png` (np. samego `wynik.png`) nie wywołuje
pętli zwrotnej, bo nie pasuje do `-e svg`. **Sprawdzenie:** `identify wynik.png` po zmianie — nowy
`mtime`, poprawne wymiary.

### 4.3 Filtrowanie po rozszerzeniu — tylko wskazane pliki wyzwalają polecenie
```
watchexec --poll=300ms -p -e md -- 'echo trig >> out2.log'
```
**Wynik próby:** zmiana pliku `.txt` w tym samym katalogu **nie** wywołała polecenia (plik `out2.log`
w ogóle nie powstał) — filtr `-e md` działa poprawnie i jest tani (nie trzeba pisać wzorca glob dla
prostego dopasowania po rozszerzeniu).

### 4.4 Wykluczanie katalogów (`node_modules`, `.git`, wyniki robocze)
```
watchexec --poll=300ms -i 'node_modules/**' -- 'data.sh'
```
**Wynik próby:** zmiana w `node_modules/x.txt` nie wywołała polecenia — filtr `-i` odciął cały
katalog. Warto dorzucać `-i '.git/**' -i '*/proby/**'` przy pracy w repozytorium Nexusa, żeby
watchexec nie reagował na własne pliki wynikowe zapisywane obok obserwowanego źródła (pętla
zwrotna: polecenie dopisuje log w obserwowanym katalogu → log jest traktowany jako zmiana → kolejne
uruchomienie). To realna pułapka: **zawsze kieruj log/wynik polecenia poza obserwowany katalog albo
dodaj go do `-i`**, inaczej dostaniesz nieskończoną pętlę uruchomień.

### 4.5 Limit czasu pojedynczego uruchomienia
```
watchexec --poll=300ms --postpone --timeout 1s -- 'proces_ktory_moze_zawiesic'
```
**Wynik próby:** polecenie ustawione na `sleep 10` zostało zabite po ok. 1 s (`--timeout 1s`), plik
wynikowy, który miało dopisać po zakończeniu, nie powstał. Przydatne przy spinaniu z narzędziami,
które czasem się zawieszają (konwersje mediów na dużych plikach) — ustaw limit z zapasem względem
zwykłego czasu wykonania.

### 4.6 Przebudowa dokumentacji (Markdown → HTML) przy edycji
```
watchexec --poll=300ms -e md -- 'pandoc dokument.md -o dokument.html'
```
Wzorzec identyczny jak 4.2/4.3; sprawdzenie: `wc -c dokument.html` rośnie/zmienia się po edycji.

### 4.7 Obserwacja kilku katalogów naraz
```
watchexec --poll=300ms -w src -w assets -e ts,css -- 'zbuduj.sh'
```
Dwie flagi `-w` obserwują `src` i `assets` niezależnie od katalogu bieżącego — przydatne, gdy
polecenie uruchamiane jest z katalogu głównego repozytorium, a źródła są rozbite na kilka folderów.

### 4.8 Uruchomienie polecenia bez powłoki (szybciej, bez globów)
```
watchexec --poll=300ms -n -e txt -- /danaco-nexus/danaco-programs/bin/fd -e txt --changed-within 5s
```
Flaga `-n` (`--shell=none`) pomija `sh -c`, więc polecenie i argumenty idą wprost do `execvp` — nie
zadziałają tu potoki (`|`) ani `$VAR`, ale start jest odrobinę szybszy i nie ma niespodzianek z
cudzysłowami przy ścieżkach zawierających spacje (częste w materiałach graficznych/wideo Nexusa).

### 4.9 Przekazanie zmiennej środowiskowej do polecenia
```
watchexec --poll=300ms -E TRYB=test -e sh -- './zbuduj.sh'
```
W skrypcie `zbuduj.sh` dostępna jest `$TRYB=test` — wygodne do przełączania trybu debug/prod bez
osobnego pliku konfiguracyjnego, gdy to samo polecenie watchexec ma dwa warianty wywołania.

### 4.10 Weryfikacja, że obserwacja w ogóle widzi zdarzenia (diagnostyka)
```
timeout 5 watchexec --only-emit-events --emit-events-to=stdio -e txt
```
Na tym serwerze (01.10.2026) wypisuje zdarzenia także bez `--poll`. Jeśli w innym środowisku po
zmianie pliku terminal milczy, inotify jest tam niedostępny – dodaj `--poll`.

### 4.11 `--on-busy-update=queue` — nie gub zmian z czasu przetwarzania
```
watchexec --poll=300ms --on-busy-update=queue -e wav -- 'ffmpeg -y -i zrodlo.wav -ar 48000 wynik.flac'
```
Domyślny tryb (`queue`) — jeśli plik źródłowy zmieni się ponownie, zanim poprzednie przekodowanie
się skończy, watchexec **dokończy bieżące** uruchomienie, a potem odpali jeszcze jedno (nie gubi
zmiany, ale i nie przerywa w połowie pliku wyjściowego, co przy transkodowaniu audio/wideo jest
ważne — przerwany zapis to uszkodzony plik).

### 4.12 Czyszczenie ekranu przy pracy interaktywnej człowieka (nie na serwerze bez TTY)
```
watchexec --poll=300ms -c -e py -- 'pytest -q'
```
Sensowne wyłącznie w sesji z terminalem człowieka (np. lokalny podgląd przez SSH), nie w
zautomatyzowanym zadaniu agenta bez TTY — tam `-c` nie ma efektu poza samym poleceniem.

### 4.13 Które pliki się zmieniły – zmienne `WATCHEXEC_*` i plik zdarzeń

Od wersji 2.0 watchexec domyślnie NIE przekazuje ścieżek. Trzeba wybrać tryb `--emit-events-to`:

```bash
watchexec -w src --postpone --debounce 500ms --emit-events-to=environment -- ./przetworz.sh
```
Wynik próby (w ciągu 0,5 s: utworzony `src/b.txt`, dopisany `src/a.txt` – JEDNO uruchomienie):
```
WATCHEXEC_COMMON_PATH=<katalog>/src
WATCHEXEC_CREATED_PATH=b.txt
WATCHEXEC_WRITTEN_PATH=a.txt:b.txt
```
Ścieżki są względem `WATCHEXEC_COMMON_PATH`, rozdzielone `:` (nazwy z dwukropkiem się psują).
Pewniejsze tryby: `--emit-events-to=file` (w `$WATCHEXEC_EVENTS_FILE` wiersze
`create:/pełna/ścieżka`, `modify:/pełna/ścieżka`) albo `json-file` (jeden obiekt JSON na
zdarzenie: `{"tags":[…{"kind":"fs","simple":"create"},{"kind":"path","absolute":"…","filetype":"file"}]}`).
Wzorzec skryptu przetwarzającego tylko zmienione pliki:

```sh
#!/bin/sh
# przetworz.sh – uruchamiany z --emit-events-to=file
cut -d: -f2- "$WATCHEXEC_EVENTS_FILE" | sort -u | while IFS= read -r f; do
  [ -f "$f" ] || continue                 # plik mógł zostać usunięty
  case "$f" in *.svg) magick "$f" -resize 512x512 "/sciezka/wyniki/$(basename "${f%.svg}").png";; esac
done
```
**Wynik próby skryptu powyżej** (`magick` z `-resize 64x64`): plik `wej/ikona 1.svg` (ze spacją w
nazwie) → `wyn/ikona 1.png PNG 64x64`, w logu `zrobione ikona 1.svg`; równoległy zapis
`wej/x.txt` został pominięty przez `case`. Odczyt `cut -d: -f2-` zachowuje dwukropki w dalszej
części ścieżki, `while read` – spacje.

### 4.13a Filtrowanie rodzajów zdarzeń (`--fs-events`)

```bash
watchexec -w wej --postpone --fs-events create,remove --emit-events-to=environment -- ./nowe.sh
```
Próba: dopisanie do istniejącego `wej/x.txt` – brak uruchomienia; utworzenie `wej/n.txt` –
uruchomienie z `WATCHEXEC_CREATED_PATH=n.txt`; usunięcie `n.txt` nakładką `rm` (przenosi do kosza
`/danaco-nexus/danaco-trash`) – osobne uruchomienie bez `CREATED/WRITTEN` (zdarzenie usunięcia/przeniesienia z
katalogu). Rodzaje: `access`, `create`, `remove`, `rename`, `modify`, `metadata`. Typowy przypadek:
„przetwórz każdy NOWY plik w skrzynce wejściowej” = `--fs-events create,rename`. Sprawdzone, jak
przychodzą pliki (z `--emit-events-to=file`, debounce 300 ms):

| Sposób dostarczenia | Zdarzenia w pliku zdarzeń |
|---|---|
| `cp zr.txt wej/c.txt` | `create:wej/c.txt` |
| `mv zr.txt wej/m.txt` (ten sam system plików) | `rename:wej/m.txt` |
| `rsync zr.txt wej/r.txt` | `create:wej/.r.txt.7MfAOL`, `rename:wej/.r.txt.7MfAOL`, `rename:wej/r.txt` |

Wniosek: przy `rsync` (i przy programach zapisujących przez plik tymczasowy) na liście są też
nazwy plików tymczasowych, które już nie istnieją – stąd w skrypcie `[ -f "$f" ] || continue` i
pomijanie nazw zaczynających się od kropki (`case "$(basename "$f")" in .*) continue;; esac`). Przy
`cp` dużego pliku `create` przychodzi na początku kopiowania – plik może być jeszcze niepełny;
bezpieczny wzorzec dla nadawcy: kopiuj pod tymczasową nazwą i rób `mv` na końcu.

Bez `--postpone` watchexec uruchamia polecenie raz od razu na starcie – wtedy zmiennych/pliku
zdarzeń nie ma; skrypt musi to obsłużyć (np. przetworzyć wszystko).

### 4.14 `.gitignore` jest respektowany automatycznie

W katalogu z repozytorium git (`.gitignore`: `wynik/`, `*.log`) zapis do `wynik/x.bin` i `a.log`
NIE wywołał polecenia; zmiana `src/z.txt` – tak. Z `--no-vcs-ignore` oba ignorowane pliki
wywołały uruchomienie. To najprostsza ochrona przed pętlą zwrotną: wyniki pracy wpisz do
`.gitignore`, a dodatkowe wzorce trzymaj w pliku `.ignore` lub podawaj `-i`. Uwaga: reguły są
czytane z katalogu projektu (`--project-origin`), więc uruchamiaj watchexec z katalogu repozytorium.

### 4.15 Łagodny restart: `--stop-signal` i sprzątanie przy wyjściu

```bash
watchexec -r -w src --stop-signal SIGINT -n -- ./serwer.sh
```
Próba ze skryptem z pułapkami `trap INT`/`trap TERM`: po zmianie pliku serwer dostał **INT**
(log: `start`, `dostal INT`, `start`). Bez `--stop-signal` dostaje TERM. Gdy sam watchexec
zostanie zakończony (`timeout`, `kill`), wysyła TERM do procesu potomnego – sprawdzone: proces
zakończył się, w `ps` nie został osierocony potomek. Serwery Node/Python, które sprzątają dopiero
na Ctrl+C, restartuj z `--stop-signal SIGINT`.

### 4.16 Watchexec jako usługa użytkownika lub zadanie w tle

```bash
watchexec -w /sciezka/wejscie -e pdf --postpone --emit-events-to=file \
  --on-busy-update=queue -- /sciezka/przetworz.sh >> /sciezka/logi/watchexec.log 2>&1 &
WPID=$!
# … praca …
kill "$WPID"
```
Zawsze: log poza obserwowanym drzewem, `--postpone`, `--on-busy-update=queue` (nie gubi zmian w
trakcie przetwarzania), PID zapisany do zatrzymania. Na serwerze trwałe usługi zakłada właściciel
(jednostki systemd są poza zakresem pracy agenta) – watchexec w tle uruchamiaj tylko na czas zadania.

## 5. Jakość, wydajność, limity, typowe błędy

- **Wydajność:** sam proces obserwujący to kilka MB RAM i pomijalne CPU w spoczynku; przy
  `--poll` koszt rośnie liniowo z liczbą plików w drzewie (każde odpytanie to `stat` na każdym
  pliku) — dla drzew rzędu dziesiątek tysięcy plików ustaw dłuższy interwał (`--poll=1s` lub
  więcej) albo zawęź `-w` do konkretnego podkatalogu zamiast obserwować cały projekt.
- **Debounce a poll:** w trybie `--poll` faktyczna rozdzielczość wykrywania to interwał odpytywania,
  nie wartość `-d` — nie ma sensu ustawiać `-d` poniżej `--poll`.
- **Pętla zwrotna:** najczęstszy błąd w praktyce — polecenie zapisuje wynik do obserwowanego
  katalogu bez wykluczenia go filtrem, co odpala kolejne uruchomienie w nieskończoność. Zawsze albo
  kieruj wynik poza drzewo obserwacji, albo dodaj go do `-i`/`.gitignore`/zawęź `-e`.
- **Brak trybu jednorazowego:** nie ma flagi „uruchom raz i wyjdź po pierwszej zmianie” — najbliżej
  jest `--postpone` (czeka na pierwszą zmianę, potem uruchamia) połączone z zewnętrznym `timeout`
  lub z zabiciem procesu po pierwszym zaobserwowanym uruchomieniu (np. przez odczyt loga w pętli w
  skrypcie wywołującym).
- **Sygnały:** `-r`/`restart` wysyła domyślnie `SIGTERM` i czeka do 10 s (`--stop-timeout`) przed
  `SIGKILL` — dla procesów, które długo sprzątają po sobie (np. serwer z otwartymi połączeniami),
  skróć `--stop-timeout`, żeby restart nie czekał zbyt długo w pętli iteracyjnej.
- **TTY:** flagi interaktywne (klawisze r/s/p/q) wymagają terminala — w zadaniu agenta (bez TTY) są
  nieaktywne, nie generują błędu, po prostu nic nie robią.

## 6. Łączenie z innymi programami i weryfikacja wyniku

Typowy łańcuch w pracy Nexusa: `watchexec` jako klej między edycją pliku a docelowym programem
przetwarzającym — `magick`, `ffmpeg`, `pandoc`, `svgo`, własny skrypt Pythona z `python-obrazy`.
Weryfikacja, że wynik jest dobry, zależy od programu docelowego (np. `identify wynik.png`,
`ffprobe9 wynik.mp4`, `magick compare`) — watchexec sam w sobie nie waliduje wyniku, tylko uruchamia
polecenie; walidację dopisz jako kolejny krok w tym samym poleceniu (`&&`), np.:
```
watchexec --poll=300ms -e png -- 'magick wejscie.png -strip wyjscie.png && identify wyjscie.png'
```
Dzięki `&&` błąd w pierwszym kroku jest widoczny od razu w logu watchexec (kod wyjścia ≠ 0), zamiast
gubić się w kolejnym niezależnym poleceniu.

## Checklista

- [ ] Test diagnostyczny 4.10 – czy zdarzenia docierają bez `--poll`.
- [ ] Wyniki i logi poza obserwowanym drzewem albo w `.gitignore`/`-i` (brak pętli zwrotnej).
- [ ] `--postpone` + `--emit-events-to=file`, gdy polecenie ma przetwarzać tylko zmienione pliki.
- [ ] `--debounce` dobrany do serii zapisów (edytory i kopiowanie zapisują plik kilkakrotnie).
- [ ] `--on-busy-update=queue` dla konwersji, `-r` + `--stop-signal` dla serwerów.
- [ ] PID zapisany, proces zatrzymany po zadaniu; efekt każdego uruchomienia zweryfikowany.

## Ścieżka nauki

1. Przepisy 4.1–4.4 – restart, filtry, wykluczenia.
2. Przepisy 4.5, 4.11, 4.13a, 4.15 – czasy, kolejka, sygnały.
3. Przepisy 4.13–4.14 – ścieżki zmienionych plików, `.gitignore`.
4. Przepis 4.16 – praca w tle w zadaniu agenta.

## 7. Licencja

MIT — bez ograniczeń użycia komercyjnego, bez wymogu udostępniania kodu wywołującego.
