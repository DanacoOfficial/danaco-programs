---
name: atop
description: "atop 2.12.1: monitor zasobów i procesów z zapisem historii. Na danaco-nexus usługa atop zapisuje co 10 minut pełny stan systemu i każdego procesu do /var/log/atop/atop_RRRRMMDD (14 dni), więc można odtworzyć, który proces obciążał procesor, pamięć, dysk albo sieć o konkretnej godzinie w nocy; atop -r PLIK -b -e czyta okno czasu, -P CPU,PRC,PRM,PRD daje wynik do skryptów, atopsar raporty jak sar. Skrypt paczki robi ranking procesów po czasie procesora. Sięgaj po ten skill przy zleceniach: kto obciążał serwer o 3:00, co działo się w nocy, który proces zjadał pamięć przed awarią, historia procesów z ostatnich dni, czego sar nie pokazuje dla procesów."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie atop i atopsar (odczyt historii bez roota); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1253
  program: atop
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "2.12.1"
---

# atop — historia obciążenia na poziomie procesów

`sar` przechowuje historię całego systemu, ale nie mówi, **który proces** obciążał serwer. `atop`
zapisuje co przedział pełny obraz: procesor, pamięć, dyski, sieć oraz wszystkie procesy z ich zużyciem.
Odczyt pliku dziennika pozwala odtworzyć stan z dowolnej zapisanej chwili.

Stan danaco-nexus (pakiet `atop` 2.12.1 zainstalowany 10.10.2026, decyzja właściciela):

| Rzecz | Wartość |
|---|---|
| usługi | `atop.service` (zapis), `atopacct.service` (rozliczanie procesów zakończonych) |
| dziennik | `/var/log/atop/atop_RRRRMMDD`, odczyt dla wszystkich (`-rw-r--r--`) |
| przedział i retencja | `LOGINTERVAL=600` (10 min), `LOGGENERATIONS=14` (14 dni) w `/etc/default/atop` |
| rozmiar | ok. 11 MB w pierwszych 1,7 h przy obciążeniu ok. 80 — rzędu 150 MB na dobę na dysku systemowym `/` |

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| obciążenie systemu w czasie (CPU, pamięć, I/O), bez procesów | `sar` |
| stan teraz | `top -b -n 1`, `ps`, `danaco-diagnostic` |
| I/O na proces na żywo | `iotop-c` |
| ruch sieciowy na proces na żywo | `nethogs` |
| dziennik zdarzeń (awarie, OOM) | `journalctl` |

## 2. Polecenia

| Polecenie | Znaczenie |
|---|---|
| `atop -r PLIK -b HH:MM -e HH:MM` | odczyt okna czasu z dziennika (tryb tekstowy, gdy wyjście nie jest terminalem) |
| `atop -r PLIK -b … -e … -P CPU,MEM,DSK,NET` | wynik parsowalny: jeden wiersz na zasób i próbkę |
| `-P PRC`, `-P PRM`, `-P PRD`, `-P PRN` | procesy: procesor, pamięć, dysk, sieć |
| `atopsar -r PLIK -c -b … -e …` | raport procesora jak `sar -u` (też `-m` pamięć, `-d` dyski, `-O` najwięksi zjadacze procesora) |
| `atop -P CPU 1 1` | pomiar na żywo (jedna próbka po 1 s) |
| `atop -V` | wersja |

Format `-P PRC`: `PRC host epoka data godzina przedział PID (nazwa) stan takty/s użytkownik system …`
— takty to setne sekundy procesora w przedziale; wiersze z `y` w polu „proces” to procesy, z `n` — wątki.

## 3. Szybki start

```bash
F=/var/log/atop/atop_$(date +%Y%m%d)
atop -r "$F" -b 03:00 -e 03:30 -P PRC | python3 $SKILL_DIR/scripts/ranking-cpu.py
atopsar -r "$F" -O -b 03:00 -e 03:30
```

Pierwsze dwa: ranking procesów po czasie procesora między 3:00 a 3:30. Trzecie: najwięksi zjadacze
procesora w każdym przedziale.

## 4. Przepisy

### Przepis 1: wersja

```bash przepis
atop -V
# oczekiwane: Version: 2.12.1
```

### Przepis 2: procesor z dzisiejszego dziennika

```bash przepis
atop -r /var/log/atop/atop_$(date +%Y%m%d) -P CPU > cpu.txt 2>/dev/null
grep -m1 '^CPU ' cpu.txt
# oczekiwane: CPU danaco-nexus
```

### Przepis 3: ranking procesów z dzisiejszego dziennika

```bash przepis
atop -r /var/log/atop/atop_$(date +%Y%m%d) -P PRC > prc.txt 2>/dev/null
python3 $SKILL_DIR/scripts/ranking-cpu.py prc.txt --ile 3
# oczekiwane: próbki:
# oczekiwane: s procesora
```

### Przepis 4: ranking z danych przykładowych

```bash przepis
cat > prc.txt <<'TXT'
PRC danaco-nexus 1791606081 2026/10/10 04:21:21 600 2754136 (sd-cpp) R 100 180000 9300 0 120 0 0 8 0 2754136 y 0 () 0 -1 -2 0 0
PRC danaco-nexus 1791606081 2026/10/10 04:21:21 600 2427 (rs:main Q:Reg) S 100 12 4 0 120 0 0 8 0 2368 n 0 () 0 -2 -2 0 0
PRC danaco-nexus 1791606081 2026/10/10 04:21:21 600 4660 (valkey-server) S 100 900 300 0 120 0 0 3 0 4660 y 0 () 0 -1 -2 0 0
TXT
python3 $SKILL_DIR/scripts/ranking-cpu.py prc.txt
# oczekiwane: sd-cpp: 1893 s procesora
# oczekiwane: valkey-server: 12 s procesora
```

### Przepis 5: atopsar dla procesora

```bash przepis
atopsar -r /var/log/atop/atop_$(date +%Y%m%d) -c > sar.txt 2>&1
grep -m1 -E 'cpu +%usr' sar.txt
# oczekiwane: %usr
```

## 5. Pułapki

1. Dziennik powstaje co 10 minut: zdarzenie krótsze niż przedział rozmywa się w średniej; proces, który
   żył krócej niż przedział, widać dzięki `atopacct` jako zakończony.
2. Plik z dnia to `atop_RRRRMMDD` w strefie UTC (serwer pracuje w UTC); `-b` i `-e` też w UTC.
3. Bez `-b`/`-e` odczyt obejmuje cały dzień — przy `-P PRC` to ponad 100 tys. wierszy na godzinę.
4. Dziennik leży na dysku systemowym `/` (30 GB); przy obecnym rozmiarze 14 dni to kilka GB —
   zmianę przedziału albo retencji w `/etc/default/atop` zgłoś właścicielowi, nie zmieniaj sam.
5. `atop` w terminalu jest interaktywny; agent używa `-r` z przekierowaniem albo `-P`.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Kto obciążał serwer o 3:00?” | ranking `-P PRC` z okna 02:50–03:20, potem `atopsar -O` |
| „Co zjadało pamięć przed OOM?” | czas OOM z `journalctl -k`, potem `atop -r F -b … -e … -P PRM` |
| „Który proces mielił dyskiem w nocy?” | `-P PRD` w oknie nocnym |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/ranking-cpu.py](scripts/ranking-cpu.py) | gdy chcesz z wyniku `atop -r … -P PRC` dostać ranking procesów po czasie procesora |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `atop` · danaco-id-1253 · plik `SKILL.md`
