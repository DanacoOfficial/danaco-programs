---
name: pv
description: "Pokazuje postęp, przepustowość i szacowany czas danych płynących przez potok, liczy wiersze, ogranicza prędkość i podgląda postęp już działającego procesu (pv 1.10.3, Pipe Viewer). Używaj zawsze, gdy import dużego zrzutu bazy, kompresja, archiwizacja tar albo kopiowanie strumieniem trwa długo i trzeba wiedzieć, ile zostało, gdy transfer ma nie zapchać dysku lub sieci współdzielonego serwera, gdy skrypt ma raportować postęp liczbami w procentach, a także gdy trzeba sprawdzić, jak daleko jest proces czytający plik."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0320
  program: pv
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.10.3"
---

# pv

`pv` przepuszcza dane ze stdin (albo z plików podanych jak w `cat`) na stdout bez zmian, a na
stderr rysuje pasek: przesłane bajty, czas, prędkość, procent i ETA. Wstawiasz go między polecenia
potoku albo zamiast `cat` na początku.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pv` → nakładka `/danaco-nexus/danaco-programs/bin/pv` (pakiet Ubuntu w `narzedzia-systemowe/parallel-pv/program`) |
| wersja | pv 1.10.3 |
| język | komunikaty po polsku, liczby z przecinkiem (`1,91MiB`) |

Kiedy co innego: postęp kopiowania drzew katalogów — `rsync --info=progress2`; pobieranie — pasek
`curl` albo `aria2c`; postęp partii wielu zadań — `parallel --joblog`; czas wykonania polecenia —
`hyperfine` albo `time`.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-s ROZMIAR` | znany rozmiar całości; bez niego przy stdin nie ma procentu ani ETA |
| `-n` | same liczby (procent) w osobnych wierszach — do skryptów i dzienników |
| `-q` | bez paska (np. tylko ograniczenie `-L`) |
| `-L 5m` | limit prędkości (przyrostki `k`, `m`, `g`; z `-k` potęgi 1000) |
| `-l` | liczy wiersze zamiast bajtów; `-s` podawaj wtedy w wierszach |
| `-f` | rysuj pasek także, gdy stderr nie jest terminalem (dziennik, `tmux` z przekierowaniem) |
| `-F '%b %t %r %e'` | własny układ paska |
| `-N NAZWA` | etykieta przy kilku `pv` w jednym potoku |
| `-S` | zakończ po `-s` bajtach (przycięcie strumienia) |
| `-d PID` | podgląd postępu plików otwartych przez działający proces |
| `-v` | statystyki na końcu |

## Przepisy

### Procent do skryptu (-n, -s)

```bash przepis
head -c 2000000 /dev/zero > dane.bin
pv -n -s "$(stat -c %s dane.bin)" dane.bin 2> postep.txt > kopia.bin
tail -1 postep.txt
cmp dane.bin kopia.bin && echo identyczne
# oczekiwane: 100
# oczekiwane: identyczne
```

`-n` wypisuje procent co sekundę w osobnym wierszu — dziennik zadania można czytać `tail -1`.

### Ograniczenie prędkości

```bash przepis
head -c 2000000 /dev/zero > dane.bin
start=$(date +%s.%N)
pv -q -L 1m dane.bin > /dev/null
awk -v s="$start" -v k="$(date +%s.%N)" 'BEGIN{ if (k-s >= 1.5) print "ograniczone"; else print "za szybko" }'
# oczekiwane: ograniczone
```

2 MB przy `-L 1m` trwa około 2 s. Gdy wychodzi szybciej, zwykle zabrakło przyrostka (`-L 1000` to
1000 B/s, `-L 1m` to 1 MiB/s).

### Wiersze zamiast bajtów i przycięcie strumienia

```bash przepis
seq 1000 | pv -l -q | wc -l
head -c 5000 /dev/zero | pv -q -S -s 1000 | wc -c
# oczekiwane: 1000
# oczekiwane: 1000
```

### Pasek w pliku dziennika, własny format

```bash przepis
head -c 2000000 /dev/zero > dane.bin
LC_ALL=C pv -f -F 'przeslano %b w %t' dane.bin 2> dziennik.txt > /dev/null
tr '\r' '\n' < dziennik.txt | grep -v '^$' | tail -1
# oczekiwane: przeslano 1.91MiB w 0:00:00
```

Bez `-f` pv nie rysuje paska, gdy stderr nie jest terminalem. Pasek odświeża się znakiem `\r`,
więc w pliku są wszystkie stany w jednym wierszu — do czytania zamień `\r` na `\n`. `LC_ALL=C` daje kropkę
dziesiętną; w polskim locale pv pisze `1,91MiB`.

## Wzorce

```bash
pv zrzut.sql.gz | gunzip | psql baza_projektu                      # import zrzutu z ETA
tar -cf - katalog | pv -s "$(du -sb katalog | cut -f1)" | zstd -T4 > katalog.tar.zst
pv -L 20m duzy.iso | ssh danaco-kvm-gra2 'cat > /dane/duzy.iso'           # bez zapchania łącza
pv -d "$(pgrep -n pg_restore)"                                         # jak daleko jest działający proces
```

`du -sb` liczy rozmiar przed startem `tar`, więc procent jest szacunkiem (nagłówki tar dodają
kilka procent).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak procentu i ETA | dane ze stdin bez `-s` | `-s "$(stat -c %s plik)"` albo podaj plik jako argument |
| śmieci w dzienniku | pasek na stderr z `\r` | `-n` albo `-q` |
| brak paska w pliku | stderr nie jest terminalem | `-f` |
| `1,91MiB` w parsowaniu | polskie locale | `LC_ALL=C pv …` |
| `-l` pokazuje złe procenty | `-s` w bajtach | `-s` w wierszach (`wc -l`) |
| `pv -d` bez wyniku | proces innego konta | `sudo pv -d PID` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pv` · danaco-id-0320 · plik `SKILL.md`
