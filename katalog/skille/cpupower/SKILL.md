---
name: cpupower
description: "cpupower 7.0.14 (linux-tools): odczyt zarządzania częstotliwością i energią procesora: sterownik (amd-pstate-epp), regulator (powersave, performance), preferencja energetyczna EPP, granice i bieżące taktowanie, stan boost, limity amd-pstate (frequency-info), stany bezczynności (idle-info) i liczniki w czasie (monitor, z roota). Zmiany regulatora i limitów (frequency-set, idle-set, set) wymagają roota i zgody właściciela. Sięgaj po ten skill przy zleceniach: czy serwer nie liczy wolniej przez tryb oszczędzania energii, jaki regulator działa, czy boost jest włączony, jakie taktowanie maksymalne, porównanie ustawień procesora po aktualizacji jądra."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie cpupower (odczyt bez roota, monitor przez sudo); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1229
  program: cpupower
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "7.0.14"
---

# cpupower — regulator, taktowanie i stany energii procesora

`cpupower` czyta i ustawia parametry podsystemów jądra `cpufreq` (częstotliwość) i `cpuidle` (stany
uśpienia). W diagnostyce odpowiada na pytanie „czy procesor może pracować pełną mocą”: jaki sterownik
i regulator decydują o taktowaniu, w jakich granicach, czy działa boost.

Stan danaco-nexus (10.10.2026): AMD Ryzen 9 9950X, 32 wątki, jeden węzeł NUMA, sterownik
`amd-pstate-epp`, regulator `powersave` na wszystkich 32 wątkach z preferencją
`balance_performance`, granice 624 MHz – 5,76 GHz (nominalnie 4,30 GHz), boost aktywny. Przy
sterowniku `amd-pstate-epp` regulator `powersave` **nie** oznacza wolnej pracy: o taktowaniu decyduje
procesor według EPP, a pod obciążeniem rdzenie pracowały z ok. 4,9 GHz.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| rzeczywiste taktowanie, obciążenie i moc pod obciążeniem | `turbostat` |
| temperatura procesora | `sensors` |
| kto zużywa procesor | `top -b`, `pidstat` |
| czy wątki czekają na procesor | `runqlat-bpfcc` |
| model, liczba rdzeni, NUMA | `lscpu` |

## 2. Polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `cpupower -c 0 frequency-info` | sterownik, regulator, EPP, granice sprzętowe, bieżące taktowanie, boost, limity amd-pstate |
| `frequency-info -p` / `-g` / `-f -m` | tylko polityka / dostępne regulatory / bieżące taktowanie czytelnie |
| `cpupower -c all frequency-info -f -m` | bieżące taktowanie każdego wątku |
| `cpupower idle-info` | sterownik `cpuidle` i stany C |
| `sudo cpupower monitor -i 1` | liczniki Mperf (C0, Cx, Freq) i RAPL (moc pakietu i rdzeni) |
| `cpupower powercap-info` | domeny limitów mocy RAPL (na tym serwerze sterownik `intel-rapl`, strefy `package-0` i `core` wyłączone) |
| `cpupower --version` | wersja (`cpupower 7.0.14`) |

Bez `-c` program analizuje procesor, na którym akurat działa (np. „analyzing CPU 10”) — do porównań
podawaj `-c 0` albo `-c all`.

## 3. Szybki start

```bash
cpupower -c 0 frequency-info
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor | sort | uniq -c
cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference
```

## 4. Przepisy

### Przepis 1: wersja

```bash przepis
# opcja-spoza-pomocy: --version — wypisywana przez program, opisana w man cpupower
cpupower --version > wersja.txt
head -1 wersja.txt
# oczekiwane: cpupower 7.0.14
```

### Przepis 2: sterownik, regulatory i boost dla CPU 0

```bash przepis
cpupower -c 0 frequency-info | grep -E 'driver|available cpufreq governors|Active'
# oczekiwane: driver: amd-pstate-epp
# oczekiwane: performance powersave
```

### Przepis 3: ten sam regulator na wszystkich wątkach

```bash przepis
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor | sort | uniq -c
# oczekiwane: 32 powersave
```

### Przepis 4: monitor bez roota

```bash przepis
cpupower monitor > monitor.txt 2>&1 || true
head -1 monitor.txt
# oczekiwane: Available monitor Mperf needs root access
```

### Przepis 5: domeny limitów mocy

```bash przepis
cpupower powercap-info > moc.txt
grep -E 'Driver|Zone' moc.txt
# oczekiwane: Driver: intel-rapl
# oczekiwane: Zone: package-0
```

### Przepis 6: liczniki i moc z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo cpupower monitor -i 1
```

## 5. Pułapki

1. `powersave` przy `amd-pstate-epp` to tryb sterowany przez procesor, nie stała niska częstotliwość;
   o zachowaniu decyduje `energy_performance_preference`.
2. „current CPU frequency: Unable to call hardware” jest normalne bez roota; wiersz „asserted by call to
   kernel” podaje wartość z jądra.
3. Taktowanie z `frequency-info` to chwila odczytu; średnie pod obciążeniem mierzy `turbostat`.
4. `frequency-set`, `idle-set` i `set` zmieniają zachowanie całego serwera (moc, temperatura) — tylko na
   polecenie właściciela, przez `sudo`; zmiana nie przetrwa restartu bez konfiguracji systemowej.
5. `idle-info` na tym serwerze pokazuje „CPUidle driver: none” i „No idle states” — stany C obsługuje
   oprogramowanie płyty, nie `cpuidle`.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Render liczy wolniej niż zwykle” | `frequency-info` (boost, granice), potem `turbostat` pod obciążeniem i `sensors` |
| „Po aktualizacji jądra serwer zwolnił” | porównanie sterownika i EPP z zapisem w tym skillu |
| „Ustaw performance” | przedstaw skutki (moc, temperatura); zmiana tylko na polecenie właściciela |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cpupower` · danaco-id-1229 · plik `SKILL.md`
