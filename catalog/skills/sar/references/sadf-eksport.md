---
skill: sar
danaco-id: danaco-id-1202
program: sar
plik: references/sadf-eksport.md
temat: "Eksport plików sysstat poleceniem sadf: JSON, CSV, format do bazy, nagłówek pliku, porównanie dni i serwerów"
---

# `sadf` — eksport danych sysstat

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dane `sar` mają trafić do raportu, tabeli, wykresu albo skryptu: eksport do
JSON lub CSV, wybór okna i aktywności, porównanie kilku dni albo dwóch serwerów. `sadf` czyta te same
pliki `saDD` co `sar` i nie wymaga roota.

## Spis treści

1. Składnia
2. Formaty wyjścia
3. Struktura JSON
4. Typowe zapytania `jq`
5. Porównanie dni i serwerów
6. Pułapki

## 1. Składnia

```bash
sadf [opcje sadf] [interwał [liczba]] [plik | -N] -- [opcje raportu sar]
```

- Plik danych podajesz po opcjach `sadf`; `-1` oznacza wczoraj (jak w `sar`).
- Opcje raportu (`-u`, `-q`, `-r`, `-d`, `-n DEV`) idą po `--`. Bez nich `sadf` eksportuje tylko CPU.
- Okno: `-s 14:00:00 -e 15:00:00` (przed `--`).
- Filtry urządzeń: `--dev=nvme0n1,nvme1n1`, `--iface=enp6s0`, `--fs=`, `--int=`.
- `-P ALL` dla raportu na rdzeń.
- Czas: `-t` (lokalny pliku), `-T` (lokalny), `-U` (sekundy UTC od epoki).

## 2. Formaty wyjścia

| Opcja | Format | Locale |
|---|---|---|
| `-j` | JSON | zawsze kropka dziesiętna |
| `-d` | CSV z `;`, nagłówek `# hostname;interval;timestamp;...` | przecinek w polskim locale — użyj `LC_ALL=C` |
| `-p` | wiersz na wartość, tabulatory (`host interwał czas urządzenie pole wartość`) | jak wyżej |
| `-x` | XML | kropka |
| `-g` | wykres SVG | do oglądania |
| `-r` | surowe liczniki | do diagnozy `sysstat` |
| `-H` | nagłówek pliku: wersja, data, liczba CPU, strefa czasu, skład | bez opcji raportu |
| `-c` | konwersja starego pliku do bieżącej wersji formatu | zapis do nowego pliku |

Zmierzone na danaco-nexus 09.10.2026: `sadf -d` w `pl_PL.UTF-8` dało `...;38;2931;35,03;34,96;...`, a
`sadf -j` dla tych samych danych `"ldavg-1": 35.03`.

Nagłówek `sadf -H /var/log/sysstat/sa09` (fragment):

```text
File created by sar/sadc from sysstat version 12.7.7
Genuine sa datafile: yes (0)
File date: 2026-10-09
Timezone: UTC
```

## 3. Struktura JSON

```text
.sysstat.hosts[0]
  .nodename, ."number-of-cpus", ."file-date", .timezone
  .statistics[]
    .timestamp {date, time, tz, interval}
    ."cpu-load"[]   {cpu, user, nice, system, iowait, steal, idle}
    .queue          {"runq-sz", "plist-sz", "ldavg-1", "ldavg-5", "ldavg-15", blocked}
    .memory         {memfree, avail, memused, "memused-percent", cached, commit, "commit-percent", dirty}
    .disk[]         {"disk-device", tps, rkB, wkB, "areq-sz", "aqu-sz", await, "util-percent"}
    .network."net-dev"[] {iface, rxpck, txpck, rxkB, txkB, "ifutil-percent"}
```

Klucze z myślnikiem wymagają cudzysłowu w `jq`: `."cpu-load"`, `."ldavg-1"`. W `sadf -d` CPU „wszystkie”
ma numer `-1`, w JSON `"all"`. Restarty systemu JSON zapisuje w osobnej tablicy
`.sysstat.hosts[0].restarts[].boot` (data, czas, liczba CPU) — zmierzone dla 08.10.2026, 03:22:17 UTC.

## 4. Typowe zapytania `jq`

```bash
# load average co 10 minut jako TSV
sadf -j /var/log/sysstat/sa08 -- -q | jq -r '.sysstat.hosts[0].statistics[] | select(.queue) | [.timestamp.time, .queue."ldavg-1"] | @tsv'
# przedziały z CPU zajętym ponad 90%
sadf -j -1 -- -u | jq -r '.sysstat.hosts[0].statistics[] | select(."cpu-load") | select(."cpu-load"[0].idle < 10) | .timestamp.time'
# średni await każdego dysku w dniu
sadf -j /var/log/sysstat/sa08 -- -d | jq -r '[.sysstat.hosts[0].statistics[].disk[]?] | group_by(."disk-device")[] | [.[0]."disk-device", (map(.await) | add / length)] | @tsv'
```

Gotowe zestawienia: `scripts/szczyty-cpu.sh` i `scripts/podsumowanie-dnia.sh` (oba przez `sadf -j`).

## 5. Porównanie dni i serwerów

Podsumowanie tygodnia na danaco-nexus:

```bash
for plik in $(ls -tr /var/log/sysstat/sa[0-9][0-9]); do
  bash "$SKILL_DIR/scripts/podsumowanie-dnia.sh" "$plik" | head -3
done
```

Te same dane z danaco-kvm-gra2 (wersja sysstat zgodna, format pliku ten sam):

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'sadf -j -1 -- -u -q -r -d' > "$TMPDIR/server-wczoraj.json"
```

Można też skopiować plik binarny (`scp danaco-kvm-gra2:/var/log/sysstat/sa08 $TMPDIR/server-sa08`) i
czytać go lokalnie `sar -f` — działa, bo obie maszyny mają sysstat 12.7.7. Plik ze starszej wersji
trzeba najpierw przekonwertować `sadf -c stary > nowy`.

Przy porównaniu pamiętaj o liczbie CPU: danaco-nexus 32, danaco-kvm-gra2 24. `ldavg-1` porównuj jako
wielokrotność liczby CPU.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CSV z przecinkami w liczbach | polskie locale | `LC_ALL=C sadf -d` |
| eksport ma tylko CPU | brak opcji raportu po `--` | `sadf -j plik -- -q -r -d` |
| `jq: error ... cannot index` | klucz z myślnikiem bez cudzysłowu | `."ldavg-1"` |
| `null` w polu dysku | eksport bez `-d` po `--` | `sadf -j plik -- -d`, w `jq` `.disk[]?` |
| czas przesunięty | pliki w UTC | `-t` albo przeliczenie w raporcie |
| „Invalid system activity file” | plik z innej wersji sysstat | `sadf -c` do nowego pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sar` · danaco-id-1202 · plik `references/sadf-eksport.md`
