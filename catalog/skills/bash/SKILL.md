---
name: bash
description: "Powłoka GNU bash 5.3 do skryptów sklejających kilka programów serwera: set -euo pipefail, trap EXIT i ERR do sprzątania i diagnozy, bezpieczne pętle po plikach z dowolnymi nazwami (find -print0, while read -d ''), tablice i mapfile, getopts, timeout na krok, xargs -P do równoległości. Sięgaj po ten skill zawsze, gdy piszesz lub poprawiasz skrypt .sh albo długie bash -c, gdy skrypt urywa się w połowie albo przechodzi mimo błędu, gubi pliki ze spacjami w nazwie, wisi na pytaniu o wejście albo zostawia pliki tymczasowe. Przetwarzanie kolumn tekstu robi awk, podmiany sed, logikę na JSON i obliczenia python3 lub jq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0251
  program: bash
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "5.3.9"
---

# bash

`bash` → `/usr/bin/bash`, GNU bash 5.3.9. Komunikaty powłoki są po polsku (`wersja`, `nie znaleziono
polecenia`), bo konta mają polską lokalizację — w skryptach porównuj kody wyjścia, nie teksty błędów.

## Kiedy bash, a kiedy inny program

| Zadanie | Program |
|---|---|
| kilka programów po kolei, warunki, pętla po plikach, sprzątanie | `bash` |
| kolumny, sumy, filtry liczbowe w tekście | `awk`, `mlr` |
| podmiana tekstu w plikach | `sed` |
| JSON, struktury danych, liczby zmiennoprzecinkowe | `jq`, `python3` |
| równoległe przetwarzanie wielu plików | `xargs -P`, `parallel` |
| kontrola jakości skryptu | `shellcheck`, styl `shfmt` |

## Szkielet każdego skryptu

```bash
#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
```

- `-e` zatrzymuje skrypt na pierwszym nieudanym poleceniu (poza `if`, `&&`, `||`, `!`, warunkiem `while`).
- `-u` zamienia literówkę w nazwie zmiennej w błąd zamiast pustego napisu.
- `-o pipefail` daje potokowi kod pierwszego nieudanego polecenia, nie tylko ostatniego.
- `trap … EXIT` sprząta zawsze: po sukcesie, `exit N`, błędzie pod `-e`. `mktemp -d` tworzy katalog
  w `$TMPDIR` konta; `rm` kasuje tam od razu, w projekcie przenosi do kosza.

## Przepisy

### set -e, pipefail i dwie pułapki

```bash przepis
bash -c 'set -o pipefail; false | true' || echo "pipefail kod=$?"
bash -c 'set -e; x=0; ((x++)); echo nie-dojdzie' || echo "((x++)) kod=$?"
bash -c 'set -e; x=0; x=$((x + 1)); echo "x=$x"'
bash -c 'set -euo pipefail; n=$(printf "a\n" | grep -c zzz || true); echo "trafien=$n"'
# oczekiwane: pipefail kod=1
# oczekiwane: ((x++)) kod=1
# oczekiwane: x=1
# oczekiwane: trafien=0
```

`((x++))` przy `x=0` zwraca wartość wyrażenia sprzed zwiększenia (0 = fałsz) i `set -e` kończy
skrypt. `grep` bez trafień zwraca 1 — w `$(…)` pod `pipefail` osłoń go `|| true` albo użyj `if grep -q`.

### Pętla po plikach ze spacjami, apostrofem i nową linią w nazwie

```bash przepis
mkdir dane && touch "dane/raport 2026.txt" "dane/umowa O'Neill.txt" "dane/$(printf 'dwa\nwiersze.txt')"
ile=0
while IFS= read -r -d '' f; do ile=$((ile + 1)); done < <(find dane -type f -print0)
echo "pliki=$ile"
mapfile -d '' -t lista < <(find dane -type f -name '*.txt' -print0)
echo "tablica=${#lista[@]}"
# oczekiwane: pliki=3
# oczekiwane: tablica=3
```

`for f in $(ls dane)` rozbija te nazwy na kawałki. Elementy tablicy przekazuj zawsze jako `"${lista[@]}"`.

### trap: kolejność ERR i EXIT oraz sprzątanie po błędzie

```bash przepis
cat > krok.sh <<'SH'
set -eEuo pipefail
tmp=$(mktemp -d)
trap 'echo "blad w wierszu $LINENO"' ERR
trap 'rm -rf -- "$tmp"; echo sprzatniete' EXIT
false
SH
bash krok.sh || echo "kod=$?"
# oczekiwane: blad w wierszu 5
# oczekiwane: sprzatniete
# oczekiwane: kod=1
```

`-E` przenosi pułapkę `ERR` do funkcji i podpowłok.

### getopts, timeout na krok i brak czekania na wejście

```bash przepis
bash "$SKILL_DIR/scripts/getopts-wzor.sh" -i a.txt -v x y
bash "$SKILL_DIR/scripts/getopts-wzor.sh" -q 2>&1 || echo "kod=$?"
timeout 1 sleep 5 || echo "timeout kod=$?"
read -r -t 1 odp < /dev/null || echo "brak wejscia"
# oczekiwane: wejscie=a.txt gleboko=1 reszta=x y
# oczekiwane: zla opcja: -q
# oczekiwane: timeout kod=124
# oczekiwane: brak wejscia
```

Polecenie, które może pytać (hasło gita, `apt`, `read`), wisi do limitu zadania. Dawaj `< /dev/null`,
`-y`/`--non-interactive`, `GIT_TERMINAL_PROMPT=0`, a długie kroki obejmuj `timeout`, żeby błąd wskazywał krok.

### Równoległość z ograniczeniem liczby procesów

```bash przepis
start=$(date +%s%N)
seq 1 6 | xargs -P 3 -I{} sh -c 'sleep 0.3'
echo "ms=$(( ($(date +%s%N) - start) / 1000000 ))" | awk -F= '{ print ($2 < 1200) ? "rownolegle" : "szeregowo" }'
# oczekiwane: rownolegle
```

Na tym serwerze pracuje wielu agentów: ciężkie programy uruchamiaj z `nice -n 10` i małym `-P`.

### Szkielet skryptu: tryb na sucho, blokada, brak pliku

```bash przepis
printf 'a\n' > "plik ze spacja.txt"
bash "$SKILL_DIR/scripts/szkielet-skryptu.sh" -n "plik ze spacja.txt" 2>&1
bash "$SKILL_DIR/scripts/szkielet-skryptu.sh" 2>&1 || echo "kod=$?"
exec 8> "${TMPDIR:-/tmp}/szkielet-skryptu.blokada"; flock -n 8
bash "$SKILL_DIR/scripts/szkielet-skryptu.sh" "plik ze spacja.txt" 2>&1 || echo "kod=$?"
# oczekiwane: na sucho: sha256sum -- plik ze spacja.txt
# oczekiwane: podaj co najmniej jeden plik
# oczekiwane: kod=2
# oczekiwane: inna kopia skryptu już działa
# oczekiwane: kod=3
```

Blokada `flock -n` odmawia drugiej kopii, a kody 2 (zły sposób wywołania) i 3 (zajęte) pozwalają
harmonogramowi odróżnić błąd od zwykłego pominięcia.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/szkielet-skryptu.sh` | punkt wyjścia skryptu operacyjnego: opcje, tryb na sucho, dziennik, blokada `flock`, sprzątanie |
| `references/script-patterns.md` | blokada, tryb na sucho, tablice asocjacyjne, rozwinięcia parametrów, pętle a podpowłoki, równoległość z `wait -n` |
| `references/polish-characters-and-locale.md` | gdy skrypt liczy, sortuje, wyrównuje lub zmienia wielkość polskiego tekstu albo działa w środowisku bez `LANG` |
| `references/diagnosis-and-pitfalls.md` | ślad `set -x`, maskowanie kodu przez `local`, SIGPIPE, wyjątki od `set -e`, CRLF, środowisko harmonogramu |
| `scripts/getopts-wzor.sh` | wzór skryptu z opcjami (`getopts`, opcja wymagana przez `${x:?}`, reszta argumentów) do skopiowania i przerobienia |

### Polskie litery: długość, wielkość liter i sortowanie zależą od LC_ALL

```bash przepis
LC_ALL=pl_PL.UTF-8 bash -c 's=Łódź; echo "dl=${#s} duze=${s^^}"'
LC_ALL=C bash -c 's=Łódź; echo "dl=${#s}"'
printf 'Zabrze\nŁódź\nalfa\n' | LC_ALL=pl_PL.UTF-8 sort | paste -sd,
printf 'Zabrze\nŁódź\nalfa\n' | LC_ALL=C sort | paste -sd,
# oczekiwane: dl=4 duze=ŁÓDŹ
# oczekiwane: dl=7
# oczekiwane: alfa,Łódź,Zabrze
# oczekiwane: Zabrze,alfa,Łódź
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt idzie dalej mimo błędu w potoku | brak `pipefail` | `set -euo pipefail` |
| skrypt kończy się na liczniku | `((x++))` przy 0 pod `-e` | `x=$((x + 1))` |
| skrypt kończy się na `grep` | brak trafień = kod 1 | `\|\| true` albo `if grep -q` |
| pliki zgubione lub zdublowane | `for f in $(ls …)`, brak cudzysłowu | `find -print0` + `read -d ''`, `"$f"` |
| zadanie wisi do limitu | polecenie czeka na wejście | `< /dev/null`, `-y`, `timeout` |
| pliki tymczasowe zostają | brak `trap … EXIT` | szkielet wyżej |
| wolna pętla na dużym pliku | proces `sed`/`grep` na każdy wiersz | jedno wywołanie `awk`/`sed` na cały plik |
| `rm -rf` w projekcie nie zwalnia miejsca | nakładka `rm` przenosi do kosza | dane tymczasowe trzymaj w `$TMPDIR` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bash` · danaco-id-0251 · plik `SKILL.md`
