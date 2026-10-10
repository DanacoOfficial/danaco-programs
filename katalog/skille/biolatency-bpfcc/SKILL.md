---
name: biolatency-bpfcc
description: "biolatency-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): histogram opóźnień operacji blokowych dysków w mikro- albo milisekundach, osobno dla każdego dysku (-D), z czasem w kolejce systemu (-Q), osobno dla flag I/O (-F), dla jednego dysku (-d nvme0n1). Pokazuje ogon opóźnień, którego nie widać w średnich iostat i sar. Nakładka sama podnosi uprawnienia przez sudo. Sięgaj po ten skill przy zleceniach: dysk odpowiada wolno, serwer zwalnia na I/O, jakie są opóźnienia zapisu i odczytu NVMe, porównaj dyski pod obciążeniem, czy wolne operacje zdarzają się rzadko, czy stale."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie biolatency-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1234
  program: biolatency-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# biolatency-bpfcc — histogram opóźnień I/O dysków

Program mierzy w jądrze czas każdej operacji blokowej (od wysłania do urządzenia do zakończenia) i po
każdym przedziale wypisuje histogram potęg dwójki. Odpowiada na pytanie „jak szybko dyski naprawdę
odpowiadają” lepiej niż średnie, bo pokazuje rzadkie, długie operacje (ogon), które psują czas
odpowiedzi baz danych i usług.

Najważniejsza wiedza:

- Polecenie `biolatency-bpfcc` na danaco-nexus to nakładka `/danaco-nexus/danaco-programs/bin/biolatency-bpfcc`
  na binarkę CO-RE z `diagnostyka/bcc-libbpf/bin/biolatency` (bcc 0.35.0). Wersja Pythona z pakietu
  `bpfcc-tools` (`/usr/sbin/biolatency-bpfcc`) nie kompiluje programu BPF na jądrze 7.0
  (`static assertion failed ... sizeof(struct filename)`), dlatego nie wolno pisać
  `sudo biolatency-bpfcc`: `sudo` szuka w `secure_path` i trafia na zepsutą wersję z `/usr/sbin`.
- Nakładka sama wywołuje `sudo -n`, więc uruchamiasz ją bez `sudo`. Konto bez prawa `sudo` dostanie odmowę.
- Zawsze podawaj `interval count` (np. `1 5`): bez nich program działa do Ctrl-C.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| które procesy i które pojedyncze operacje są wolne | `biosnoop-bpfcc` |
| średnie obciążenie, kolejka i wykorzystanie dysków | `sar -d`, `iostat` |
| I/O na proces w sumie | `pidstat -d`, `iotop-c` |
| zdrowie i błędy dysku | `smartctl`, `nvme smart-log` |
| test wydajności dysku pod sztucznym obciążeniem | `fio` |

## 2. Opcje (pomoc programu)

| Opcja | Znaczenie |
|---|---|
| `interval count` | długość przedziału w sekundach i liczba przedziałów |
| `-m` | histogram w milisekundach (domyślnie mikrosekundy) |
| `-D` | osobny histogram dla każdego dysku |
| `-d DYSK` | tylko jeden dysk (`nvme0n1`, `nvme1n1`) |
| `-Q` | wlicz czas w kolejce systemu operacyjnego |
| `-F` | osobny histogram dla zestawu flag I/O (odczyt, zapis, synchronizacja) |
| `-T` | znacznik czasu przy każdym przedziale |
| `-c ŚCIEŻKA` | tylko procesy z danej grupy cgroup |
| `-V`, `--help` | wersja (`biolatency 0.1`), pomoc |

## 3. Szybki start

```bash
biolatency-bpfcc -D -m 5 1
biolatency-bpfcc -T 1 10 > "$TMPDIR/biolat.txt"
biolatency-bpfcc -Q -d nvme0n1 10 1
```

Pierwsze: pięciosekundowy histogram w milisekundach dla każdego dysku. Drugie: dziesięć przedziałów
po sekundzie do pliku. Trzecie: jeden dysk z czasem w kolejce.

## 4. Odczyt wyniku

```text
disk = nvme1n1
     msecs               : count    distribution
         0 -> 1          : 9294     |****************************************|
         2 -> 3          : 6        |                                        |
         8 -> 15         : 5        |                                        |
```

Przedziały to `[2^n, 2^(n+1)-1]`. Na NVMe danaco-nexus (10.10.2026, obciążenie ok. 80) prawie wszystkie
operacje mieszczą się w 0–1 ms, a pojedyncze sięgają 8–15 ms. Ocena: liczy się nie szczyt, lecz
odsetek operacji w przedziałach powyżej kilku milisekund; dla NVMe więcej niż ułamek procenta powyżej
10 ms to sygnał kolejki albo przeciążenia urządzenia. Skrypt `scripts/podsumuj-histogram.py` liczy
odsetek operacji powyżej progu dla każdego dysku.

## 5. Przepisy

Przepisy uruchamiają nakładkę, która podnosi uprawnienia przez `sudo -n`; na koncie bez sudo zakończą
się odmową.

### Przepis 1: wersja i pomoc

```bash przepis
biolatency-bpfcc -V
biolatency-bpfcc --help | grep -E -- '-D, --disk'
# oczekiwane: biolatency 0.1
# oczekiwane: Print a histogram per disk device
```

### Przepis 2: jeden przedział w milisekundach

```bash przepis
biolatency-bpfcc -m 1 1 > wynik.txt
grep -c 'msecs' wynik.txt
# oczekiwane: 1
```

### Przepis 3: osobno dla dysków i odsetek wolnych operacji

```bash przepis
biolatency-bpfcc -D -m 2 1 > wynik.txt
python3 $SKILL_DIR/scripts/podsumuj-histogram.py --prog-ms 8 wynik.txt
# oczekiwane: nvme0n1
# oczekiwane: operacji
```

### Przepis 4: podsumowanie histogramu zapisanego wcześniej

```bash przepis
cat > zapis.txt <<'TXT'
disk = nvme1n1
     msecs               : count    distribution
         0 -> 1          : 9294     |****************************************|
         2 -> 3          : 6        |                                        |
         4 -> 7          : 6        |                                        |
         8 -> 15         : 5        |                                        |
TXT
python3 $SKILL_DIR/scripts/podsumuj-histogram.py --prog-ms 8 zapis.txt
# oczekiwane: nvme1n1: 9311 operacji, powyżej 8 ms: 5 (0.05%)
```

### Przepis 5: nieznany dysk

Program zgłasza błąd komunikatem z literówką z oryginału i mimo to kończy się kodem 0.

```bash przepis
biolatency-bpfcc -d brakdysku 1 1 2>&1; echo "kod=$?"
# oczekiwane: invaild partition name: not exist
# oczekiwane: kod=0
```

## 6. Pułapki

1. `sudo biolatency-bpfcc` uruchamia zepsutą wersję Pythona z `/usr/sbin` — pisz bez `sudo`.
2. Bez `interval count` program nie kończy się sam.
3. Odczyty z pamięci podręcznej stron nie docierają do warstwy blokowej i nie ma ich w histogramie.
4. Macierz `md` (`md0`, `md1`) nie jest osobnym dyskiem w `-D`: operacje widać na urządzeniach
   składowych `nvme0n1` i `nvme1n1`.
5. Histogram mikrosekundowy (domyślny) ma wiele wierszy; do raportu używaj `-m`, chyba że badasz
   operacje krótsze niż 1 ms.
6. Nieznana nazwa dysku w `-d` daje komunikat `invaild partition name: not exist` i kod 0 — w skryptach
   sprawdzaj wyjście, nie kod.
7. Pomiar w czasie dużego obciążenia innych agentów pokazuje stan współdzielony — opisz w raporcie
   load average (`cat /proc/loadavg`) z chwili pomiaru.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Baza odpowiada wolno, czy to dysk?” | `biolatency-bpfcc -D -m 10 1`, potem `biosnoop-bpfcc -m 10 10` dla operacji powyżej 10 ms |
| „Porównaj dyski macierzy” | `-D` i porównanie odsetka wolnych operacji skryptem |
| „Czy kolejka w systemie dokłada opóźnienia?” | ten sam pomiar z `-Q` i bez `-Q` |
| „Ogon opóźnień w czasie” | `-T 1 60 > plik` i przegląd przedziałów z dużym ogonem |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/podsumuj-histogram.py](scripts/podsumuj-histogram.py) | gdy chcesz z histogramu policzyć liczbę operacji i odsetek powyżej progu dla każdego dysku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biolatency-bpfcc` · danaco-id-1234 · plik `SKILL.md`
