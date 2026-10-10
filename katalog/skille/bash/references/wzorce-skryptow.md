---
skill: bash
danaco-id: danaco-id-0251
program: bash
plik: references/wzorce-skryptow.md
temat: "Wzorce skryptów operacyjnych: blokada flock, tryb na sucho, dziennik, tablice asocjacyjne, rozwinięcia parametrów, proces w tle, wait -n"
---

# Wzorce skryptów operacyjnych

## Kiedy czytać ten plik

Gdy piszesz skrypt dłuższy niż kilka wierszy, uruchamiany cyklicznie, przez kilka osób albo na wielu
plikach. Podstawy (`set -euo pipefail`, `trap`, `find -print0`, `getopts`) są w `SKILL.md`.
Gotowy szkielet: `scripts/szkielet-skryptu.sh` — skopiuj go i zmień tylko część po sprawdzeniu bloków.

## Blokada przed równoległym uruchomieniem

```bash
exec 9>"${TMPDIR:-/tmp}/nazwa.blokada"
flock -n 9 || { echo "inna kopia już działa" >&2; exit 3; }
```

Deskryptor 9 trzyma blokadę do końca procesu, a `-n` kończy od razu zamiast czekać. Blokada pliku
jest zwalniana także po awarii skryptu, więc nie zostaje „martwy” plik blokady. Podpowłoka z tym samym
plikiem blokady dostaje odmowę, nawet jeśli plik jest otwarty w tym samym skrypcie — sprawdzono w obu układach.

## Tryb na sucho i dziennik

Jedna funkcja `wykonaj` wywołuje polecenia albo tylko je wypisuje; dzięki temu tryb `-n` nie wymaga
oddzielnej ścieżki kodu. Komunikaty idą na stderr (`>&2`), dane na stdout, żeby wynik skryptu dało się
przekazać potokiem. Polecenia niszczące najpierw pokaż w trybie na sucho z tą samą listą plików.

## Tablice i słowniki

```bash
declare -A ilosci=([a]=1 [b]=2)
for k in "${!ilosci[@]}"; do echo "$k=${ilosci[$k]}"; done | sort
```

Kolejność kluczy słownika jest nieokreślona — sortuj wynik. `mapfile -t wiersze < <(polecenie)` wczytuje
wiersze do tablicy; dla nazw plików użyj `-d ''` z `find -print0`. Tablicę przekazuj jako `"${lista[@]}"`.

## Rozwinięcia parametrów zamiast sed i basename

Na `s="Łódź.tar.gz"`:

| Zapis | Wynik |
|---|---|
| `${s%%.*}` | `Łódź` (obcina najdłuższy sufiks od pierwszej kropki) |
| `${s#*.}` | `tar.gz` |
| `${s##*.}` | `gz` |
| `${s^^}` | `ŁÓDŹ.TAR.GZ` |
| `${#s}` | `11` (znaki, nie bajty) |
| `${1:-domyslny}` | wartość domyślna, gdy brak argumentu (działa pod `set -u`) |
| `${x:?brak x}` | zatrzymuje skrypt z komunikatem, gdy `x` puste; w `bash -c` kod wyjścia to 127 |

`${zmienna:?}` w ścieżce przy `rm` chroni przed skasowaniem `/*` przy pustej zmiennej; na serwerze `rm`
w projekcie i tak przenosi do kosza, ale `/usr/bin/rm` i systemy klientów kasują od razu.

## Pętle a podpowłoki

Pętla na końcu potoku działa w podpowłoce, więc zmiana zmiennej w niej znika:

| Zapis | `n` po pętli |
|---|---|
| `printf "a\nb\n" \| while read -r l; do n=$((n+1)); done` | `0` |
| z `shopt -s lastpipe` (tylko skrypt, nie sesja interaktywna) | `2` |
| `while read -r l; do n=$((n+1)); done < <(printf "a\nb\n")` | `2` |

Domyślnie wybieraj przekierowanie z podstawieniem procesu `< <(…)`.

## Równoległość i czekanie

`xargs -P` wystarcza do prostych przypadków. Gdy zadania są funkcjami skryptu, uruchamiaj je w tle
i ogranicz liczbę naraz przez `wait -n` (czeka na dowolne zakończone zadanie i zwraca jego kod):

```bash
for plik in "$@"; do
    przetworz "$plik" &
    while [ "$(jobs -rp | wc -l)" -ge 4 ]; do wait -n || blad=1; done
done
wait
```

Maksimum 4 zadania odpowiada limitowi obciążenia na wspólnym serwerze; cięższe programy uruchamiaj
z `nice -n 10`. Kod `wait` bez argumentów jest zawsze 0 — kody zadań zbieraj przez `wait -n` albo `wait PID`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bash` · danaco-id-0251 · plik `references/wzorce-skryptow.md`
