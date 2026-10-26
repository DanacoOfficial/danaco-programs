---
name: trace-cmd
description: "trace-cmd 3.3.3: interfejs ftrace jądra Linux: zapis zdarzeń jądra (planista sched_switch i sched_wakeup, uruchomienia sched_process_exec, przerwania, wywołania systemowe, operacje blokowe) do pliku trace.dat na czas wykonania polecenia (record -e ... POLECENIE), raport tekstowy (report), lista zdarzeń (list -e), stan ftrace (stat), czyszczenie (reset), graf wywołań funkcji jądra (record -p function_graph). Skrypt paczki zlicza zdarzenia na proces. Zapis wymaga roota. Sięgaj po ten skill przy zleceniach: co jądro robi w czasie przestoju albo opóźnienia, oś czasu przełączeń planisty, kto wybudza proces, zdarzenia jądra bez pisania programu eBPF."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie trace-cmd (record, list, stat i reset przez sudo, report pliku bez roota); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1231
  program: trace-cmd
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "3.3.3"
---

# trace-cmd — zapis zdarzeń jądra przez ftrace

`trace-cmd` steruje wbudowanym w jądro mechanizmem ftrace: włącza wybrane punkty śledzenia
(tracepointy), zapisuje zdarzenia ze wszystkich procesorów do pliku `trace.dat` i odczytuje go jako
oś czasu. Daje pełny, uporządkowany w czasie obraz tego, co jądro robiło — gdy narzędzia na poziomie
procesów (`top`, `sar`) nie tłumaczą opóźnienia.

Najważniejsza wiedza:

- `record`, `list`, `stat`, `show` i `reset` wymagają roota (`/sys/kernel/tracing`); bez niego
  `trace-cmd list -e` kończy się `Permission denied`. `report` pliku działa bez roota, jeśli plik jest
  czytelny — po `sudo trace-cmd record` oddaj plik kontu: `sudo chown "$USER" plik.dat`.
- Zawsze `-o "$TMPDIR/…"` i polecenie albo czas: bez `-o` plik `trace.dat` powstaje w bieżącym katalogu,
  a bez polecenia zapis trwa do Ctrl-C.
- Plik rośnie szybko: na danaco-nexus 0,2 s `sched_switch` dało 7,4 tys. zdarzeń, a sam plik z jednym
  zdarzeniem i 1 s zapisu ma ok. 3 MB (metadane wszystkich 32 procesorów).
- `sched:sched_process_exec` widzi wszystkie uruchomienia programów, także z powłok sesji Danaco Code CLI,
  których nie pokazuje `execsnoop-bpfcc`.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| gotowe histogramy opóźnień (dysk, kolejka planisty) | `biolatency-bpfcc`, `runqlat-bpfcc` |
| własny skrypt eBPF z agregacją w jądrze | `bpftrace` |
| profil zużycia CPU funkcjami | `perf` |
| wywołania systemowe jednego procesu | `strace` |
| czas poza procesorem ze stosami | `offcputime-bpfcc` |

## 2. Polecenia

| Polecenie | Znaczenie |
|---|---|
| `sudo trace-cmd record -e SYSTEM:ZDARZENIE -o PLIK POLECENIE` | zapis zdarzeń w czasie wykonania polecenia |
| `-e sched` | cały system zdarzeń (wszystkie `sched:*`) |
| `-P PID` | tylko zdarzenia procesu |
| `-M MASKA` | tylko procesory z maski szesnastkowej |
| `-b KB` | bufor na procesor |
| `-p function_graph -g FUNKCJA` | graf wywołań funkcji jądra |
| `trace-cmd report -i PLIK` | raport tekstowy (bez roota) |
| `report --cpu N`, `report -F 'sched_switch: prev_pid == 123'` | filtr procesora, filtr zdarzeń |
| `sudo trace-cmd list -e WZORZEC` | lista dostępnych zdarzeń |
| `sudo trace-cmd stat`, `sudo trace-cmd reset` | stan ftrace, wyłączenie i czyszczenie |

## 3. Szybki start

```bash
sudo trace-cmd record -e sched:sched_switch -e sched:sched_wakeup -o "$TMPDIR/sched.dat" sleep 2
sudo chown "$USER" "$TMPDIR/sched.dat"
trace-cmd report -i "$TMPDIR/sched.dat" > "$TMPDIR/sched.txt"
python3 $SKILL_DIR/scripts/zlicz-zdarzenia.py "$TMPDIR/sched.txt"
```

## 4. Odczyt raportu

```text
   valkey-server-4660  [023] d..2. 177425.088108: sched_switch: valkey-server:4660 [120] S ==> sd-cpp:2833926 [130]
```

Kolumny: proces-PID, `[procesor]`, flagi (`d` przerwania wyłączone, liczba — głębokość wywłaszczenia),
znacznik czasu w sekundach od startu, zdarzenie i jego pola. W `sched_switch` stan `S` oznacza sen,
`R` — wywłaszczenie mimo gotowości (rywalizacja o procesor), `D` — oczekiwanie nieprzerywalne (I/O).

## 5. Przepisy

Przepisy uruchamiane działają bez roota; zapis zdarzeń jest przepisem bez uruchomienia.

### Przepis 1: wersja

Polecenie `version` wypisuje pusty wiersz, wersję i kończy się kodem 255.

```bash przepis
trace-cmd version > wersja.txt 2>&1 || echo "kod=$?"
grep 'trace-cmd version' wersja.txt
# oczekiwane: trace-cmd version 3.3.3
# oczekiwane: kod=255
```

### Przepis 2: opcje zapisu i raportu w pomocy

```bash przepis
trace-cmd record -h > pomoc-record.txt 2>&1 || true
trace-cmd report -h > pomoc-report.txt 2>&1 || true
grep -E '^\s+-e ' pomoc-record.txt
grep -E '^\s+-i ' pomoc-report.txt
# oczekiwane: -e run command with event enabled
# oczekiwane: -i input file
```

### Przepis 3: bez roota brak dostępu do ftrace

```bash przepis
trace-cmd list -e > lista.txt 2>&1 || true
grep -o 'Permission denied' lista.txt | head -1
# oczekiwane: Permission denied
```

### Przepis 4: zliczanie zdarzeń z raportu

```bash przepis
cat > raport.txt <<'TXT'
cpus=32
          <idle>-0     [018] d..2. 177425.087994: sched_switch:         swapper/18:0 [120] R ==> worker:2942791 [130]
          worker-2942791 [018] d..2. 177425.088000: sched_switch:         worker:2942791 [130] S ==> swapper/18:0 [120]
   valkey-server-4660  [023] d..2. 177425.088108: sched_switch:         valkey-server:4660 [120] S ==> sd-cpp:2833926 [130]
          worker-2942791 [018] d..2. 177425.089000: sched_switch:         worker:2942791 [130] R ==> swapper/18:0 [120]
TXT
python3 $SKILL_DIR/scripts/zlicz-zdarzenia.py raport.txt
# oczekiwane: worker-2942791  sched_switch  2
# oczekiwane: wywłaszczenia (R) w sched_switch: 2
```

### Przepis 5: zapis planisty z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo trace-cmd record -e sched:sched_switch -o "$TMPDIR/sched.dat" sleep 1 && sudo chown "$USER" "$TMPDIR/sched.dat"
```

## 6. Pułapki

1. Przerwany `record` (Ctrl-C w złym momencie, upływ `timeout -s KILL`) może zostawić włączone
   zdarzenia w jądrze: sprawdź `sudo trace-cmd stat`, a w razie potrzeby `sudo trace-cmd reset`.
2. `-p function` bez filtra śledzi każdą funkcję jądra — ogromny narzut na zajętym serwerze; zawsze
   `-g FUNKCJA` albo `-l wzorzec` i krótki czas.
3. Bez `-o` plik `trace.dat` ląduje w bieżącym katalogu (także w `~`, gdzie nie wolno zapisywać).
4. Plik z `sudo` należy do roota; `report` bez roota wymaga `chown`.
5. `version` i `-h` podpoleceń kończą się kodem 255 — sprawdzaj tekst, nie kod; `trace-cmd help record`
   pokazuje tylko ogólną pomoc.
6. Raport zawiera nazwy i PID procesów wszystkich kont — trzymaj go w `$TMPDIR`.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Usługa ma przestoje po kilkadziesiąt ms” | `record -e sched:sched_switch -e sched:sched_wakeup -P PID sleep 10`, szukanie przerw między `sched_wakeup` a `sched_switch` do procesu |
| „Kto uruchamia programy” | `record -e sched:sched_process_exec sleep 30` (pełne pokrycie) |
| „Co robi jądro w funkcji X” | `record -p function_graph -g X sleep 1`, raport z czasem funkcji |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zlicz-zdarzenia.py](scripts/zlicz-zdarzenia.py) | gdy chcesz z raportu `trace-cmd report` policzyć zdarzenia na proces i wywłaszczenia w `sched_switch` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `trace-cmd` · danaco-id-1231 · plik `SKILL.md`
