---
name: numastat
description: "numastat 2.0.19 (numactl): statystyki pamięci w węzłach NUMA: trafienia i chybienia przydziałów (numa_hit, numa_miss, numa_foreign, local_node, other_node), zajętość pamięci węzłów jak meminfo (-m), pamięć procesu albo grupy procesów po nazwie na węzłach (-p), zwięzłe kolumny (-c), pomijanie zer (-z), sortowanie (-s). Sięgaj po ten skill przy zleceniach: czy proces ma pamięć na odległym węźle NUMA, chybienia przydziałów pamięci, zajętość pamięci na węzeł, czy warto wiązać bazę albo model z węzłem, ile pamięci zajmuje proces w podziale na sterty, stosy i strony ogromne. Na danaco-nexus jest jeden węzeł NUMA."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie numastat (cudze procesy z -p przez sudo); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1230
  program: numastat
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "2.0.19"
---

# numastat — pamięć w węzłach NUMA

Na serwerach wieloprocesorowych pamięć jest podzielona na węzły NUMA; dostęp do pamięci odległego węzła
jest wolniejszy. `numastat` pokazuje, czy jądro przydziela pamięć lokalnie (`numa_hit`, `local_node`),
czy z innego węzła (`numa_miss`, `other_node`), oraz jak pamięć procesu rozkłada się na węzłach.

Najważniejsza wiedza: danaco-nexus (AMD Ryzen 9 9950X) ma **jeden węzeł NUMA** (`node0`, procesory 0–31,
128 GB). Liczniki chybień są tam zawsze zerowe i nie mówią nic o wydajności; program przydaje się do
podziału pamięci procesu (`-p`) i przeglądu zajętości (`-m`). Na serwerach z kilkoma węzłami ten sam
odczyt pokazuje rzeczywisty problem z lokalnością.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| ogólne zużycie pamięci i swap | `free -h`, `vmstat` |
| które procesy zajmują pamięć | `ps --sort=-rss`, `top -b -o %MEM` |
| liczba węzłów i procesory | `lscpu`, `numactl --hardware` |
| historia zużycia pamięci | `sar -r` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| bez opcji | liczniki `numa_hit`, `numa_miss`, `numa_foreign`, `interleave_hit`, `local_node`, `other_node` (strony, od startu) |
| `-m` | zajętość pamięci węzłów w MB (jak `/proc/meminfo`) |
| `-p PID|wzorzec` | pamięć procesu albo wszystkich procesów pasujących do nazwy (Huge, Heap, Stack, Private) |
| `-c` | zwięzłe kolumny |
| `-z` | pomiń wiersze i kolumny zer |
| `-s[węzeł]` | sortuj po sumie albo po węźle |
| `-n` | liczniki w MB |
| `-V` | wersja |

## 3. Szybki start

```bash
numastat -c -z -m
sudo numastat -c -p postgres
```

## 4. Przepisy

### Przepis 1: wersja

```bash przepis
numastat -V
# oczekiwane: numastat version: 2.0.19
```

### Przepis 2: liczniki przydziałów (jeden węzeł)

```bash przepis
numastat | head -3
# oczekiwane: node0
# oczekiwane: numa_miss                      0
```

### Przepis 3: zajętość pamięci węzła

```bash przepis
numastat -c -m | grep -E 'MemTotal|MemFree'
# oczekiwane: MemTotal
```

### Przepis 4: pamięć własnego procesu

```bash przepis
sleep 30 &
numastat -p $! | grep -E 'Per-node process memory|Private'
kill $!
# oczekiwane: for PID
# oczekiwane: Private
```

### Przepis 5: procesy innych kont

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) do odczytu /proc/PID/numa_maps innych kont
sudo numastat -c -p postgres
```

## 5. Pułapki

1. Jeden węzeł NUMA: `numa_miss` i `other_node` zawsze 0 — to nie dowód dobrej lokalności, tylko brak
   drugiego węzła.
2. Liczniki są w stronach (4 KiB) i narastające od startu; porównuj przyrosty w czasie.
3. `-p wzorzec` bez roota wypisuje dziesiątki wierszy `Can't read /proc/PID/numa_maps: Permission denied`
   dla cudzych procesów; podsumowanie obejmuje tylko czytelne.
4. `MemUsed` w `-m` zawiera pamięć podręczną stron; dostępną pamięć pokazuje `free -h` (kolumna available).
5. `numastat` nie ma opcji `-h`: pomoc pojawia się przy błędnej opcji.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Czy baza ma pamięć na odległym węźle?” | najpierw `lscpu` (liczba węzłów); przy kilku węzłach `sudo numastat -c -p postgres` |
| „Ile pamięci zajmuje model?” | `sudo numastat -c -p llama` — podział na Heap, Private, Huge |
| „Pamięć serwera” | `free -h`, `numastat -c -z -m` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `numastat` · danaco-id-1230 · plik `SKILL.md`
