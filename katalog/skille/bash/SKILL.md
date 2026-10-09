---
name: bash
description: Pisanie skryptów powłoki (bash) dla agenta Nexusa — łączenie kilku programów serwera w jedno wywołanie run_program, pętle bezpieczne dla nazw plików ze spacjami, obsługa błędów (set -euo pipefail), parsowanie argumentów, sprzątanie po sobie. Użyj tego skilla ZAWSZE, gdy pole pliki_tekstowe w run_program ma zawierać skrypt .sh, gdy trzeba złożyć kilka programów w jeden potok/skrypt, gdy pojawia się pytanie „jak to zapętlić bezpiecznie po plikach”, „dlaczego mój skrypt się urywa w połowie”, albo gdy trzeba sprawdzić jakość skryptu (shellcheck, shfmt) przed uruchomieniem. To nie jest skill do samego jednego polecenia find/grep/sed/awk/tar/curl — te mają własne skille; ten dotyczy KLEJENIA ich w skrypt i pułapek samej powłoki.
---

# bash — skrypty powłoki dla agenta Nexusa

## 1. Do czego służy i kiedy sięgać

Bash to powłoka i język skryptowy — dla agenta Nexusa jest **klejem między programami serwera**.
`run_program` uruchamia jeden program na raz z podanymi argumentami, ale gdy trzeba: wykonać kilka
poleceń po kolei, sprawdzić warunek między nimi, przetworzyć listę plików w pętli, obsłużyć błąd
jednego kroku bez wywalenia całości, albo uruchomić usługę w tle i zamknąć ją na końcu — jedynym
sposobem jest napisanie skryptu `.sh` w polu `pliki_tekstowe` i wywołanie `polecenie: "bash"`,
`argumenty: ["skrypt.sh"]` (albo wprost `bash -c "..."`).

**Mocne strony:**
- Jest wszędzie — nie trzeba niczego instalować, wersja na serwerze to bash 5.3.9, jedna z
  najnowszych gałęzi, z pełnym wsparciem tablic asocjacyjnych, `mapfile`, `${var@Q}` itd.
- Naturalny klej: każdy program serwera (od `ffmpeg` po `sqlite3`) to proces uruchamiany z
  powłoki — bash pozwala złożyć je w potok, warunek, pętlę, powtórzenie z backoffem.
- `set -euo pipefail` + `trap` daje **przewidywalne** zachowanie przy błędzie: skrypt, który się
  cicho nie wywala w połowie, tylko zatrzymuje się i mówi dlaczego — kluczowe, gdy wynik czyta
  model, a nie człowiek przy terminalu.
- `shellcheck` i `shfmt` są na serwerze (oba w PATH pod samą nazwą, przez `/danaco-nexus/danaco-programs/bin`)
  — każdy nietrywialny skrypt wart jest przepuszczenia przez
  `shellcheck` PRZED uruchomieniem: łapie realne błędy (rozbite na spacjach `$f`, `ls` w pętli,
  niezacytowane zmienne), nie tylko styl.

**Kiedy NIE używać / czym zastąpić:**
- Do przetwarzania tekstu kolumnami, sum, filtrów liczbowych — `awk` (osobny skill) jest
  krótszy i szybszy niż odtwarzanie tego samego w bashu pętlą i `cut`/`IFS`.
- Do samej podmiany tekstu w pliku — `sed` (osobny skill) albo `sd`
  (`/danaco-nexus/danaco-programs/kod/narzedzia/sd`, prostsza składnia, opisane w skillu `narzedzia`), nie
  pętla bash z `read`+podmianą ręczną.
- Do szukania plików po nazwie/czasie/rozmiarze — `find` (osobny skill) albo szybszy `fd`
  (`/danaco-nexus/danaco-programs/kod/narzedzia/fd`), nie własna rekurencyjna funkcja w bashu.
- Do logiki z prawdziwymi strukturami danych (JSON, wielowymiarowe dane, liczby zmiennoprzecinkowe
  poza prostym `bc`) — `python` (w PATH pod samą nazwą) jest czytelniejszy i mniej pułapkowy niż
  bash z `jq`+tablicami dla czegokolwiek złożonego.
- Skrypt uruchamiany **wielokrotnie** przez wiele kont/zadań i mający zostać na stałe — to nie
  jest zadanie dla `pliki_tekstowe` w jednym zadaniu; taki program dostaje właściwe miejsce w
  `/danaco-nexus/danaco-programs/<nazwa>` (poza zakresem agenta w rozmowie).

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja i lokalizacja

```
$ bash --version | head -1
GNU bash, version 5.3.9(1)-release (x86_64-pc-linux-gnu)
$ shellcheck --version | head -2
version: 0.11.0
$ shfmt --version
v3.14.1
```

`bash` jest programem serwera jak każdy inny (`/usr/bin/bash`, w PATH). `shellcheck` i `shfmt`
mają własne wpisy w rejestrze i osobne polecenia w PATH przez `/danaco-nexus/danaco-programs/bin`.

### 2.2. Dwa różne miejsca, w których bash bywa uruchamiany — NIE mylić

To najważniejsza rzecz do zrozumienia zanim napiszesz pierwszy skrypt:

1. **Tryb Kod (rozmowa, narzędzie `Bash`)** — bezpośrednia powłoka programistyczna. Ma sieć
   (`--share-net` w piaskownicy `bwrap`), ale reguły CLI **blokują w dobrej wierze** polecenia
   sieciowe wprost z tego miejsca: `curl`, `wget`, `ssh`, `scp`, `sftp`, `rsync`, `nc`, `ncat`,
   `socat`, `telnet`, `sudo`/`su`/`doas`/`pkexec`, `systemctl`, oraz `git push`/`fetch`/`pull`/
   `remote`. To ograniczenie panelu poleceń, nie piaskownicy — ale efekt jest ten sam: te
   polecenia **nie zadziałają** wywołane wprost z tego trybu.
2. **`run_program` (narzędzie do uruchamiania programów serwera)** — WŁAŚCIWE miejsce na skrypty
   klejące kilka programów, w tym te sieciowe. Uruchamia `bash -c "$PRZEKIEROWANIE" program
   argumenty…` w piaskownicy `bwrap` **bez bezpośredniej sieci** (`siec=False` po stronie
   piaskownicy) — cały ruch idzie przez pośrednika HTTP(S) na `127.0.0.1:3128`, wystawiony
   programom przez zmienne `HTTP_PROXY`/`HTTPS_PROXY`/`http_proxy`/`https_proxy`. Pośrednik
   wpuszcza tylko adresy publiczne (odmawia usług serwera i sieci prywatnych) i obsługuje
   wyłącznie `CONNECT` (HTTPS) oraz zwykłe żądania `http://` — to znaczy, że **cokolwiek, co
   otwiera surowe gniazdo TCP z pominięciem tych zmiennych (ssh po porcie 22, rsync-daemon po
   873), nie połączy się z niczym poza samą piaskownicą**. Szczegóły w skillach `curl`, `ssh`,
   `rsync`.

Skrypt bash pisany dla `run_program` zakłada **środowisko run_program**, nie tryb Kod:

- `pliki_tekstowe`: `{"praca.sh": "#!/usr/bin/env bash\nset -euo pipefail\n..."}`,
  `polecenie: "bash"`, `argumenty: ["praca.sh"]` (albo `["-eu", "-o", "pipefail", "-c",
  "polecenie1 && polecenie2"]`, jeśli skrypt jest krótki i nie warto dawać mu osobnego pliku).
- `pliki`: pliki użytkownika (`file_id`) lądują w katalogu roboczym pod swoimi nazwami —
  skrypt odwołuje się do nich ścieżkami **względnymi**, katalog roboczy to `.` (`pwd` w środku
  to katalog zadania, nie katalog domowy).
- `HOME` w środku to ukryty podkatalog katalogu roboczego (`.dom`), **nie** katalog domowy
  prawdziwego użytkownika — nie ma tam `.bashrc`, `.profile`, `.ssh/config`, `.gitconfig`.
  Skrypt, który zakłada te pliki (np. `git commit` bez `-c user.name=`), dostanie błąd — patrz
  przepis 5. `TMPDIR` NIE jest tym samym katalogiem — jest jawnie ustawiony na krótkie `/tmp`
  (świeży `tmpfs` samej piaskownicy, nie katalog roboczy zadania), właśnie po to, żeby gniazda
  uniksowe (limit 108 bajtów ścieżki — Chromium, Xvfb, ale też np. `tmux`, skill `tmux`) miały
  gdzie się zmieścić niezależnie od tego, jak głęboko zagnieżdżony jest katalog zadania.
  `mktemp -d` (przepis 6) tworzy więc katalog w tym krótkim `/tmp`, nie w `.dom`.
- `PATH` w środku to `<HOME>/.bin` (tylko podmieniony `rm`, patrz niżej) + pełna ścieżka
  systemowa (`/danaco-nexus/danaco-programs/bin`, `/usr/bin`…) — nazwa programu bez ścieżki wystarcza.
- **`rm` w `run_program` jest ZWYKŁYM `/usr/bin/rm`**, nie owijką serwera, która przenosi pliki
  do kosza `/danaco-nexus/danaco-trash`. To celowe: katalog roboczy zadania i tak znika po jego zakończeniu,
  więc kasowanie ma być kasowaniem, bez kopiowania do kosza na innym dysku. (Ta owijka-kosz
  istnieje i działa np. w sesji programistycznej — nie myl jej z zachowaniem wewnątrz
  `run_program`; szczegół udokumentowany, żeby nie tłumaczyć sobie niespójnie zachowania `rm`
  w różnych miejscach).
- Limit czasu to `limit_s` (domyślnie 600 s, maks. 3600 s) — skrypt, który czeka na wejście
  interaktywne (np. `read` bez `< /dev/null` albo bez `-t`, prompt gita o haśle, `apt` pytający
  „Yes/no”) **wisi aż do limitu**, potem zadanie kończy się przez timeout bez czytelnego błędu.
  Zawsze pisz skrypty nieinteraktywnie (przepis 9).
- Wyjście programu leci do plików (`wyjscie.log`, `bledy.log`) w katalogu domowym piaskownicy,
  nie do samego potoku odpowiedzi — do modelu wraca końcówka (ok. 6000 znaków). Długi log
  filtruj/`tail` sam w skrypcie, zamiast liczyć, że narzędzie przytnie go sensownie za ciebie.
- Kody wyjścia **wszystkie** wracają do modelu (nie tylko 0) — `run_program` nie traktuje
  niezerowego kodu jako błędu wywołania, więc `set -e` w skrypcie to i tak TWOJA jedyna
  gwarancja, że błąd kroku 2 nie zostanie przykryty sukcesem kroku 3.

## 3. Przegląd opcji i wzorców — nie cały `man bash`, tylko to, co się przydaje

| Element | Po co |
|---|---|
| `#!/usr/bin/env bash` | shebang — w `pliki_tekstowe` bez znaczenia (wywołujesz `bash skrypt.sh` wprost), ale zostaw dla `shellcheck`/czytelności i na wypadek uruchomienia bezpośrednio (`chmod +x` niepotrzebny, bo wołasz `bash plik.sh`) |
| `set -e` | zatrzymaj skrypt przy pierwszym poleceniu zakończonym niezerowym kodem (z wyjątkami: `if`, `&&`/`||`, `!`, pętla `while`/`until` z warunkiem — tam kod sprawdzany, nie przerywa) |
| `set -u` | błąd przy odwołaniu do nieustawionej zmiennej — łapie literówki w nazwach zmiennych |
| `set -o pipefail` | kod potoku `a \| b \| c` to kod **pierwszego** polecenia, które zawiodło, nie tylko ostatniego (domyślnie bash bierze kod ostatniego) |
| `set -x` (+ `PS4`) | tryb debug: każda wykonana linia trafia na stderr — do diagnozy, nie do produkcyjnego skryptu (zaśmieca `bledy.log`) |
| `trap 'polecenie' EXIT` | sprzątanie (`rm -rf tymczasowy`), wykona się ZAWSZE, także przy błędzie i `set -e` |
| `trap 'polecenie' ERR` | diagnostyka miejsca błędu (`$LINENO`, `$?`) zanim skrypt się zatrzyma |
| `local`/`readonly` w funkcji | zmienna funkcji nie wycieka do reszty skryptu — pisz funkcje, nie tylko liniowy skrypt, gdy robi więcej niż 2 kroki |
| `"$@"` / `"${tab[@]}"` | jedyna bezpieczna forma przekazania argumentów/elementów tablicy dalej — bez cudzysłowu rozbija się na spacjach (`$@`, `$*` bez cudzysłowu też) |
| `mapfile -d '' -t tab < <(...)` | wczytanie listy do tablicy z separatorem NUL — jedyny bezpieczny sposób na listę z `find -print0` |
| `getopts` | parsowanie krótkich opcji (`-i plik -v`) bez zewnętrznych zależności — `getopt` (zewnętrzny) potrafi więcej (długie opcje), ale jest mniej przenośny |
| `[[ ]]` zamiast `[ ]` | wbudowane w bash, bez rozbijania na spacjach, ma `=~` (regex) i `&&`/`\|\|` wewnątrz — używaj zawsze, gdy nie piszesz pod `sh` (`dash`) |
| `${zmienna:-domyślna}` / `${zmienna:?komunikat}` | wartość domyślna / twardy błąd z komunikatem, gdy zmienna pusta — czytelniejsze niż `if [[ -z ... ]]` w prostych przypadkach |
| `command -v program` | sprawdzenie, czy program istnieje w PATH, bez uruchamiania go — użyj zamiast `which` (nie zawsze jest) |
| `$(mktemp -d)` | katalog tymczasowy o unikalnej nazwie — zawsze z `trap … EXIT` do sprzątania |
| `flock` | blokada pliku, żeby dwa równoległe wywołania tego samego skryptu się nie zderzyły (rzadkie w jednym zadaniu, ale przydatne przy skryptach w tle) |

## 4. Przepisy (przetestowane na tym serwerze, bash 5.3.9, `.tmp/.../bash/proby/`)

### Przepis 1 — szkielet bezpiecznego skryptu (zawsze zaczynaj od tego)

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'
```
`IFS` ograniczony do nowej linii i taba (domyślnie także spacja) zabezpiecza dodatkowo pętle
`for x in $niezcytowana_lista`, choć i tak lepiej cytować zawsze. Test: `bash t1.sh` — skrypt z
`false` po `echo "przed"` zatrzymał się natychmiast, linia po `false` się nie wykonała, kod
wyjścia 1. Dokładnie to ma robić `set -e`.

### Przepis 2 — `pipefail` łapie błąd w środku potoku

```bash
set -euo pipefail
polecenie_ktore_pada | drugie_polecenie
```
Test: `false | true` pod `set -o pipefail` dał kod wyjścia potoku **1** (kod `false`), mimo że
`true` (ostatnie polecenie potoku) zwróciłoby 0. Bez `pipefail` skrypt uznałby to za sukces i
poszedł dalej z błędnymi/brakującymi danymi — klasyczna cicha awaria w łańcuchu
`program1 | program2 > wynik.txt`.

### Przepis 3 — pułapka: `grep` bez dopasowań w potoku pod `set -e -o pipefail`

`grep` (i `ugrep`/`ripgrep`) zwraca kod 1, gdy **nic nie znalazł** — to nie błąd programu, tylko
umowny sygnał „brak trafień”. Pod `set -e -o pipefail` taki `grep` w środku łańcucha zabija cały
skrypt, nawet jeśli brak trafień jest normalnym, oczekiwanym wynikiem. Test:
```bash
liczba=$(grep -c "xyz" dane.txt || true)   # liczba='0', skrypt żyje
grep "xyz" dane.txt                        # bez osłony: kod 1, set -e zabija skrypt
```
Wzorzec: **zawsze** osłaniaj `grep`/`egrep`/`fgrep` (i pochodne) w `$(...)` przez `|| true`, gdy
brak dopasowania jest dopuszczalnym wynikiem, albo jawnie testuj `if grep -q wzorzec plik; then …`
(sam `if` nie wymaga osłony — `set -e` nie przerywa warunków).

### Przepis 4 — bezpieczna pętla po plikach z dowolnymi nazwami (spacje, apostrofy, nowe linie)

```bash
while IFS= read -r -d '' f; do
  echo "przetwarzam: $f"
done < <(find katalog -type f -print0)
```
Test: katalog z plikami `plik z 'apostrofem'.txt` i plikiem z nową linią w nazwie —
`for f in $(ls katalog)` rozbił jedną nazwę na 4 fałszywe „pliki” (`plik`, `z`, `nowa`,
`linia.txt`…), `find -print0` + `while read -d ''` zwrócił dokładnie 3 prawdziwe pliki, każdy w
jednym kawałku, łącznie z tym, który ma nową linię w nazwie. **Nigdy** `for f in $(ls …)` ani
`for f in $(find …)` bez `-print0`/`-0` po drugiej stronie — to pierwsza rzecz, którą łapie
`shellcheck` (SC2045/SC2035) i pierwsza realna przyczyna „mój skrypt gubi/dubluje pliki”.

### Przepis 5 — `git`/programy bez `$HOME` z konfiguracją (środowisko `run_program`)

```bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0          # nigdy nie pytaj o hasło, od razu błąd zamiast wiszenia
git -c user.name="Agent Nexus" -c user.email="agent@nexus.local" \
    -c core.editor=true \
    commit -m "wynik zadania" --allow-empty
```
`-c` ustawia opcje gita **bez** pliku `~/.gitconfig`, którego w `run_program` nie ma. `core.editor=true`
podmienia edytor na program `true` (kod 0, nic nie robi) — gdyby coś próbowało otworzyć
interaktywny edytor (`git commit` bez `-m`, `git rebase -i`), skrypt by zawisł do `limit_s` zamiast
dostać błąd. Ten wzorzec — jawne `-c`/flagi zamiast pliku konfiguracyjnego w `$HOME` — dotyczy
każdego programu, który normalnie czyta `~/.cokolwiekrc`.

### Przepis 6 — `trap EXIT` sprząta nawet po błędzie

```bash
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
```
Test: skrypt z `trap sprzatanie EXIT` i `trap 'blad "$LINENO" "$?"' ERR`, potem `false` w środku —
najpierw wypisał `BLAD w linii 10, kod 1` (handler ERR), **potem** `sprzatniete: /tmp/tmp.XXXX`
(handler EXIT), na końcu skrypt zakończył się kodem 1. Kolejność jest zagwarantowana: ERR przed
EXIT, EXIT zawsze na końcu niezależnie od tego, jak skrypt się skończył (normalnie, `exit N`,
`set -e`, sygnał). Bez tego katalog tymczasowy zostaje śmieciem w katalogu roboczym zadania (nie
kosztuje wiele — zadanie i tak zniknie — ale zaśmieca `zwroc` przy wzorcu `*`).

### Przepis 7 — `getopts` do parsowania argumentów własnego skryptu

```bash
while getopts ":i:o:v" opt; do
  case "$opt" in
    i) wejscie="$OPTARG" ;;
    o) wyjscie="$OPTARG" ;;
    v) verbose=1 ;;
    \?) echo "nieznana opcja: -$OPTARG" >&2; exit 2 ;;
    :) echo "opcja -$OPTARG wymaga argumentu" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
```
Test: `t7.sh -i in.txt -o out.txt -v reszta1 reszta2` → `wejscie=in.txt wyjscie=out.txt verbose=1
reszta=reszta1 reszta2`. Przydatne, gdy skrypt w `pliki_tekstowe` ma zachowywać się jak mały
program wielokrotnego użytku wołany kilka razy w tym samym zadaniu z różnymi argumentami
(`argumenty: ["skrypt.sh", "-i", "a.txt", "-o", "b.txt"]`).

### Przepis 8 — równoległość z `xargs -P` zamiast ręcznego `&`/`wait`

```bash
seq 1 6 | xargs -P 3 -I{} bash -c 'polecenie_ciezkie "{}"'
```
Test: 6 zadań po 0,3 s każde, `-P 3` (trzy naraz) — czas całkowity ok. 0,61 s (2 fale po 3), nie
6×0,3 s=1,8 s. Prostsze i bezpieczniejsze niż ręczne `program &` w pętli + `wait` (trudno tam
ograniczyć liczbę równoległych procesów i zebrać kody błędów pojedynczo). **Uwaga dla Nexusa:**
programy „ciężkie” (patrz `CIEZKIE` w kodzie serwera — `sd-cpp`, `whisperx`, `demucs`, `blender`…)
i tak idą przez kolejkę jednego naraz na poziomie `run_program` — `xargs -P` ma sens dla lekkich
programów (konwersje, kompresja pojedynczych plików), nie dla ciężkich modeli.

### Przepis 9 — nigdy nie czekaj bezterminowo na wejście

```bash
if read -r -t 2 odp; then
  echo "odczytano: $odp"
else
  echo "brak wejścia w 2 s — kończę zamiast wisieć do limit_s"
fi
```
Test: `read -t 2` bez danych na wejściu zwrócił po 2 s z kodem niezerowym, gałąź `else` się
wykonała. Każde polecenie, które MOŻE czekać na terminal (bez `< /dev/null`, bez `-y`/`--yes`,
bez `--non-interactive`) w `run_program` wisi do `limit_s` (nawet 3600 s) zamiast dać błąd —
zawsze przekierowuj `< /dev/null` do poleceń, które nie powinny nigdy pytać, i szukaj flagi
non-interactive/batch w każdym programie, zanim go owiniesz w skrypt.

### Przepis 10 — `shellcheck` przed uruchomieniem, nie po błędzie

```bash
shellcheck skrypt.sh
```
Test na celowo wadliwym skrypcie (`for f in $(ls *.txt)`, `cat $f` bez cudzysłowu, `[ $x == "a" ]`
z nieużytą zmienną) — `shellcheck` znalazł **cztery** realne problemy: SC2045 (iterowanie po `ls`),
SC2035 (glob jako pierwszy argument), SC2086 (dwa razy — brak cudzysłowu = rozbicie na spacjach i
glob), SC2154 (zmienna użyta bez przypisania). Żaden z tych błędów nie daje czytelnego komunikatu
w chwili awarii — ujawniają się jako ciche złe wyniki albo błąd trzy kroki dalej. Uruchamiaj
`shellcheck` na KAŻDYM skrypcie dłuższym niż 3 linie, zanim go wywołasz przez `run_program`.

### Przepis 11 — `shfmt` do jednolitego formatu (czytelność przy przeglądzie)

```bash
shfmt -i 2 -ci skrypt.sh
```
Test: skrypt z niespójnymi wcięciami i `if [ 1 -eq 1 ];then` bez spacji sformatowany do 2-spacjowych
wcięć, `then` na końcu linii ze spacją, `fi` wyrównane z `if`. `-i 2` = wcięcie 2 spacje (styl
Google-podobny, zgodny z resztą kodu Nexusa), `-ci` = wcina `case`/`esac` (bez tego `shfmt`
domyślnie nie wcina gałęzi `case`). Użyj `-d` zamiast nadpisywać plik, gdy chcesz tylko zobaczyć
różnicę bez zmiany treści.

### Przepis 12 — `flock` do wzajemnego wykluczania (dwa uruchomienia tego samego skryptu)

```bash
(
  flock -n 9 || { echo "zajęte, kończę"; exit 1; }
  echo "mam blokadę, pracuję"
) 9>/tmp/moja-blokada.lock
```
Test: pojedyncze uruchomienie dostało blokadę natychmiast i wypisało „mam blokadę”. Przydatne w
skrypcie uruchamianym w tle wewnątrz jednego zadania `run_program` (np. serwer HTTP na czas testu
+ proces, który go odpytuje) — rzadziej potrzebne dla pojedynczych, krótkich zadań agenta, ale
warte znajomości, gdy dwa kroki mają wspólny zasób plikowy.

### Przepis 13 (dodatkowy) — pułapka `((x++))` pod `set -e`

```bash
x=0
((x++))     # !! zwraca status WYRAŻENIA (0), nie status polecenia — gdy x BYŁO 0, ((x++)) samo
            # zwraca kod 1 (bo wartość wyrażenia PRZED inkrementacją to 0 = "fałsz" w arytmetyce)
```
Test: `((x++))` przy `x=0` zabiło skrypt pod `set -e` (kod 1), mimo że `x` poprawnie zwiększyło
się do 1 — po prostu bash ocenił to jako „polecenie nieudane”. Poprawka: `x=$((x + 1))` (zawsze
bezpieczne) albo `((x++)) || true`, jeśli zależy ci na formie `++`.

### Przepis 14 (dodatkowy) — `$(< plik)` szybciej niż `$(cat plik)`

```bash
tresc="$(< dane.txt)"
```
Wbudowana substytucja bash, bez uruchamiania osobnego procesu `cat` — nieistotne dla jednego
pliku, ale zauważalne w pętli po wielu małych plikach. Test: `tresc="$(< dane.txt)"` dał
identyczny wynik do `$(cat dane.txt)`, ale bez fork/exec.

## 5. Jakość, wydajność, limity i typowe błędy

- **Zawsze `set -euo pipefail`** na początku, wyjątek: fragment, gdzie świadomie chcesz przechwycić
  błąd (`set +e … set -e`, jak w przepisie 3) — zaznacz to komentarzem, bo dla kogoś czytającego
  wygląda jak przeoczenie.
- **Zawsze cytuj rozwinięcia zmiennych** (`"$zmienna"`, `"${tab[@]}"`) — brak cudzysłowu to
  najczęstsza przyczyna, że skrypt „czasem” się psuje (działa na plikach bez spacji w nazwie,
  wywala się na pierwszym z nazwą klienta zawierającą spację).
- **Nigdy `for x in $(polecenie)`** dla list plików — `find … -print0` + `while read -d ''`/
  `mapfile -d ''` to jedyny bezpieczny wzorzec (przepis 4).
- **Wydajność:** sam bash jest szybki (interpretuje linie, nie kompiluje) — koszt w praktyce to
  liczba **uruchomionych procesów zewnętrznych**. Pętla bash wywołująca `grep`/`sed`/`cat` per
  linia na dużym pliku jest wolna (setki/tysiące forków); to samo zadanie w jednym wywołaniu
  `awk`/`sed`/`grep` na całym pliku jest rzędy wielkości szybsze. Bash niech kleji programy w
  całość, a przetwarzanie masowe tekstu niech robi jedno wywołanie właściwego narzędzia.
- **Limit czasu `limit_s`:** dla skryptu, który sam odpala coś długiego (konwersja wideo, model
  AI) dodaj wewnętrzny `timeout` na krok, żeby diagnostyka była czytelna („krok 2 przekroczył
  120 s”) zamiast całego zadania ucinanego z zewnątrz bez wskazania, który krok wisiał.
- **Pułapka cichej awarii bez `set -e`:** skrypt bez `set -euo pipefail` przechodzi przez błąd
  kroku 2, krok 3 dostaje puste/nieistniejące dane wejściowe i też się „udaje” z pustym wynikiem
  — model dostaje kod 0 i plik wynikowy 0 bajtów, myśląc że wszystko poszło dobrze. Zawsze ustawiaj
  flagi bezpieczeństwa, nawet w trzylinijkowym skrypcie.
- **Pułapka `$HOME`/`~` w `run_program`:** programy odczytujące konfigurację z katalogu domowego
  (git, npm, `.condarc`, `.wgetrc`) dostają PUSTY, nowo utworzony katalog `.dom` — brak globalnych
  ustawień z „prawdziwego” konta użytkownika. Jeśli zachowanie zależy od takiej konfiguracji, ustaw
  ją jawnie flagami/zmiennymi środowiskowymi w skrypcie, nie zakładaj, że „tak jak zwykle”.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Łańcuch typowy:** `find`/`fd` (lista plików) → pętla bash (`while read -d ''`) → wywołanie
  właściwego programu na każdym pliku (`magick`, `ffmpeg`, `pandoc`…) → `sed`/`awk` na zbiorczym
  logu → `zwroc` tylko plików wynikowych (`["wynik/*"]`), nie całego katalogu roboczego.
- **Kontrola jakości skryptu przed uruchomieniem:** `shellcheck skrypt.sh` (błędy realne) +
  `shfmt -d skrypt.sh` (styl) — oba zerokonfiguracyjne, oba na serwerze. Skrypt z ostrzeżeniami
  `error`/`warning` z `shellcheck` popraw zanim go uruchomisz na prawdziwych danych użytkownika;
  ostrzeżenia `info`/`style` — oceń kontekstowo.
- **Weryfikacja wyniku:** sprawdzaj **kod wyjścia** (`echo $?` po każdym krytycznym kroku, albo
  poleganie na `set -e`), **rozmiar/istnienie plików wynikowych** (`[[ -s wynik.plik ]]` — plik
  istnieje i nie jest pusty), a nie tylko brak komunikatu błędu na stdout — program może „po cichu”
  nie wytworzyć pliku przy złych argumentach.
- **`server_programs`** (drugie narzędzie agenta) daje przykład wywołania dla każdego programu —
  sprawdź go zanim zgadujesz flagi z pamięci; rejestr bywa dokładniejszy niż ogólna wiedza o
  programie (przykład: gitleaks 8.30.1 nie ma już `detect`, a starsza dokumentacja to sugeruje).

## 7. Licencja

Bash: **GNU GPLv3+** (wolne oprogramowanie, bez ograniczeń użycia wewnętrznego/komercyjnego).
`shellcheck`: **GPLv3**. `shfmt`: **BSD-3-Clause**. Wszystkie trzy bez licencji niekomercyjnej —
można używać swobodnie w narzędziach wewnętrznych Danaco.
