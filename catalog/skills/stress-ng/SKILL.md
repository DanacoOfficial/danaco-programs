---
name: stress-ng
description: "Obciąża procesor, pamięć, dysk, pamięć podręczną, planistę i jądro systemu kontrolowanym zestawem ponad 300 obciążników (stress-ng 0.22.01) i podaje metryki bogo ops, a opcjonalnie sprawdza poprawność wyników. Używaj zawsze, gdy pada: test obciążeniowy serwera, test stabilności po zmianie sprzętu albo ustawień, wyzwól wysokie obciążenie CPU żeby sprawdzić alarmy i chłodzenie, sprawdź zachowanie przy braku pamięci lub dysku, porównaj wydajność dwóch maszyn, także gdy użytkownik nie wymienia stress-ng. Wydajność samego dysku mierzy fio, a obciążenie sieci iperf3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/stress-ng), bez roota i bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1258
  program: stress-ng
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.22.01"
---

# stress-ng — kontrolowane obciążenie systemu

stress-ng uruchamia **obciążniki** (stressory): małe programy, z których każdy intensywnie ćwiczy jeden
podsystem — procesor (`cpu`, `matrix`), pamięć (`vm`, `stream`, `memcpy`), dysk (`hdd`, `fsync`),
pamięć podręczną (`cache`), planistę (`switch`, `pipe`), jądro (`sock`, `mmap`, `futex`). Wynik to
liczba **bogo operacji** i bogo operacji na sekundę; służy do porównań tej samej maszyny przed i po
zmianie albo dwóch maszyn, nie do bezwzględnego benchmarku.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/stress-ng` → `diagnostyka/stress-ng/bin/stress-ng` |
| wersja | `stress-ng 0.22.01 (gcc 15.2.0)` |
| maszyna | danaco-nexus: 32 wątki procesora, ok. 128 GB RAM, 16 GB swap |
| klasy | compute, cpu, cpu-cache, device, filesystem, io, memory, network, os, pipe, scheduler, security, vm i inne (`stress-ng --class '?'`) |

## Zasady bezpiecznego użycia na serwerze

Serwer pracuje i ma kopie zapasowe; nadmierne obciążenie psuje usługi i opóźnia innych użytkowników.

- **Zawsze `--timeout`.** Bez niego stress-ng pracuje **jeden dzień** na obciążnik (komunikat „defaulting to a
  1 day run per stressor”). Podawaj `--timeout 2s`–`30s`.
- **Mało instancji.** `--cpu 1` obciąża jeden wątek; `--cpu 0` oznacza wszystkie 32 i zatrzymuje inne
  usługi. Do pomiaru wystarczy 1–4 instancje; więcej tylko za zgodą właściciela.
- **Pamięć.** `--vm-bytes` podawaj w MB (`64M`) i nigdy jako procent pamięci bez zgody właściciela;
  `--vm-bytes 90%` z `--oom-avoid` także zajmuje dziesiątki GB.
- **Dysk.** `--hdd` i `--temp-path` zapisują pliki w podanym katalogu: wskaż `$TMPDIR` albo katalog
  w projekcie, z małym `--hdd-bytes` (`8M`) i `--hdd-ops`.
- **Bez opcji agresywnych.** Nie używaj `--maximize`, `--aggressive`, `--sequential` na całej klasie ani
  `--oom-pipe`, `--oom-avoid-bytes` bez polecenia właściciela: wyłączają zabezpieczenia i potrafią
  zabić procesy.
- Poprzedzaj `nice -n 10` i pilnuj, żeby pomiary nie wypadały w oknie kopii 21:50–04:00 UTC.

## Kiedy stress-ng, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| jak system zachowa się pod obciążeniem CPU, pamięci, dysku | `stress-ng` |
| ile IOPS i jakie opóźnienia daje dysk | `fio` |
| przepustowość i opóźnienia sieci | `iperf3`, `mtr` |
| kto teraz obciąża serwer | `top`, `htop`, `pidstat`, `sar` |
| zdrowie dysku | `smartctl` |

## Najczęstsze polecenia

```bash
stress-ng --cpu 1 --cpu-method matrixprod --timeout 10s --metrics
stress-ng --vm 1 --vm-bytes 256M --vm-method flip --timeout 10s --verify
stress-ng --hdd 1 --hdd-bytes 64M --temp-path "$TMPDIR" --timeout 10s
stress-ng --cpu 2 --cpu-load 30 --timeout 30s --metrics-brief
```

`--cpu-load 30` utrzymuje około 30% obciążenia zamiast 100%, co jest bezpieczniejszą próbą alarmów i
chłodzenia. `--verify` sprawdza poprawność obliczeń (wykrywa błędy pamięci i procesora); nie każdy
obciążnik to wspiera. Przegląd obciążników i metryk: `references/load-generators-and-metrics.md`.

## Przepisy

### Obciążenie jednego wątku procesora z metrykami

```bash przepis
stress-ng --cpu 1 --cpu-method matrixprod --timeout 2s --metrics 2>&1 | grep -E 'passed|successful|matrixprod|cpu  '
# oczekiwane: passed: 1: cpu (1)
# oczekiwane: successful run completed
# opcja-spoza-pomocy: --cpu-method — opis w stress-ng --cpu-method help
```

Wiersz z `cpu` zawiera `bogo ops`, czasy `real`, `usr`, `sys` oraz `bogo ops/s`. Przy jednym wątku
`CPU used per instance` zbliża się do 100%.

### Pamięć z kontrolą poprawności

```bash przepis
stress-ng --vm 1 --vm-bytes 64M --vm-method flip --vm-ops 50 --timeout 5s --verify 2>&1 | grep -E 'passed|failed'
# oczekiwane: passed: 1: vm (1)
# oczekiwane: failed: 0
```

`--vm-ops 50` kończy próbę po 50 przebiegach, zanim minie `--timeout`. Wynik `failed: 0` przy `--verify` znaczy,
że odczytane dane zgadzają się z zapisanymi.

### Dysk w katalogu roboczym

```bash przepis
stress-ng --hdd 1 --hdd-bytes 8M --hdd-ops 20 --temp-path . --timeout 5s 2>&1 | grep -E 'passed|failed'
# oczekiwane: passed: 1: hdd (1)
# oczekiwane: failed: 0
```

Obciążnik tworzy podkatalog roboczy w `--temp-path` i sprząta po sobie po zakończeniu.

### Wynik w YAML do skryptów

```bash przepis
stress-ng --cpu 1 --cpu-method matrixprod --timeout 2s --metrics --yaml wynik.yaml > /dev/null 2>&1
grep -E 'stressor: cpu|stress-ng-version' wynik.yaml
# oczekiwane: stress-ng-version: '0.22.01'
# oczekiwane: stressor: cpu
```

Plik YAML ma sekcje `system-info` (maszyna, jądro, pamięć, liczba procesorów) i `metrics` (na obciążnik:
`bogo-ops`, `bogo-ops-per-second-real-time`, `wall-clock-time`, `user-time`, `system-time`). Do porównań
używaj `bogo-ops-per-second-real-time`.

### Lista obciążników klasy

```bash przepis
stress-ng --class 'cpu?' > klasa.txt 2>&1
head -c 120 klasa.txt
# oczekiwane: class 'cpu' stressors:
```

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | wszystkie obciążniki przeszły |
| 1 | nieznana opcja albo niepoprawna wartość parametru (sprawdzone) |
| 2 i wyższe | obciążnik zgłosił błąd, brak zasobów albo brak implementacji; znaczenie w `man stress-ng` |

Pełny wynik czytaj z końcowych wierszy `passed`, `failed`, `skipped`, `metrics untrustworthy`.
`metrics untrustworthy: 1` oznacza, że czas próby był za krótki, by liczby były wiarygodne.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie trwa całą dobę | brak `--timeout` | zawsze podawaj `--timeout` |
| serwer zwalnia, inne usługi głodują | `--cpu 0` albo duża liczba instancji | `--cpu 1`, `nice -n 10`, krótki czas |
| `skipped: 1` | obciążnik wymaga uprawnień roota albo funkcji jądra | pomiń, nie wymuszaj `sudo` |
| `metrics untrustworthy: 1` | zbyt krótki pomiar | wydłuż `--timeout` do 10–30 s |
| pliki `stress-ng-*` w katalogu | przerwane `--hdd` | usuń przez `rm` z pełną ścieżką |
| bogo ops nie zgadzają się między obciążnikami | bogo ops to jednostka względna dla obciążnika | porównuj ten sam obciążnik na dwóch maszynach |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/load-generators-and-metrics.md](references/load-generators-and-metrics.md) | gdy wybierasz obciążnik do pytania (CPU, pamięć, dysk, pamięć podręczna, planista, jądro) i czytasz metryki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stress-ng` · danaco-id-1258 · plik `SKILL.md`
