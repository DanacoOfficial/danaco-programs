---
name: turbostat
description: "turbostat 2026.02.14 (linux-tools): pomiar rzeczywistego taktowania rdzeni pod obciążeniem (Bzy_MHz, Avg_MHz), zajętości (Busy%), przerwań (IRQ), stanów uśpienia i poboru mocy pakietu oraz rdzeni (PkgWatt, CorWatt) z liczników MSR i RAPL, w odstępach (--interval, --num_iterations) albo na czas wykonania polecenia; --show i --Summary zawężają wynik. Pełny pomiar wymaga roota. Sięgaj po ten skill przy zleceniach: czy procesor zwalnia z powodu temperatury albo limitu mocy, jakie jest rzeczywiste taktowanie pod obciążeniem, ile watów pobiera procesor przy renderze albo modelu AI, czy boost działa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie turbostat (pełny pomiar przez sudo, bez roota tylko --no-msr --no-perf); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1228
  program: turbostat
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "2026.02.14"
---

# turbostat — taktowanie, zajętość i moc procesora pod obciążeniem

`turbostat` czyta liczniki sprzętowe procesora (MSR, APERF/MPERF, RAPL) w odstępach czasu i wypisuje
dla każdego rdzenia oraz podsumowanie: ile czasu rdzeń był zajęty, z jaką częstotliwością pracował,
ile przerwań obsłużył i ile energii pobrał pakiet. Odpowiada na pytanie „czy procesor rzeczywiście
pracuje pełną mocą”.

Najważniejsza wiedza:

- Pełny pomiar wymaga roota (`/dev/cpu/*/msr`): `sudo turbostat ...`. Bez roota działa tylko
  `--no-msr --no-perf` (kolumny `TSC_MHz`, `IRQ`, `NMI`).
- Zawsze `--num_iterations N` (albo polecenie do zmierzenia): bez tego program działa bez końca.
- Na AMD Ryzen 9 9950X (danaco-nexus) nie ma kolumny `PkgTmp` — temperaturę czyta `sensors`
  (`Tctl`). Moc pakietu i rdzeni (`PkgWatt`, `CorWatt`) jest dostępna.
- Pomiar 10.10.2026 przy pełnym obciążeniu agentów: `Busy%` 99,8, `Bzy_MHz` ok. 4800–4900,
  `PkgWatt` ok. 140–147 W, `CorWatt` ok. 112 W.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| regulator, granice taktowania, boost | `cpupower frequency-info` |
| temperatura | `sensors` |
| kto zużywa procesor | `top -b`, `pidstat -u` |
| historia obciążenia | `sar -u` |
| profil funkcji programu | `perf` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `--interval S`, `-i S` | odstęp pomiarów w sekundach (domyślnie 5) |
| `--num_iterations N`, `-n N` | liczba pomiarów |
| `--show K1,K2`, `-s` | tylko wybrane kolumny (`Busy%,Bzy_MHz,PkgWatt,CorWatt`) |
| `--Summary`, `-S` | tylko wiersz podsumowania |
| `--quiet`, `-q` | bez informacji o procesorze na początku |
| `--list` | lista dostępnych kolumn |
| `--no-msr`, `--no-perf` | bez liczników MSR i perf (działa bez roota) |
| `POLECENIE` | zmierz czas wykonania polecenia |

## 3. Szybki start

```bash
sudo turbostat --quiet --Summary --show Busy%,Bzy_MHz,CorWatt,PkgWatt --interval 5 --num_iterations 3
sudo turbostat --quiet --Summary --show Busy%,Bzy_MHz,PkgWatt nice -n 10 ./zadanie.sh
```

Pierwsze: trzy podsumowania co 5 s. Drugie: średnie z czasu wykonania zadania.

## 4. Odczyt wyniku

| Kolumna | Znaczenie | Ocena |
|---|---|---|
| `Busy%` | odsetek czasu w C0 (praca) | blisko 100 — procesor w pełni zajęty |
| `Bzy_MHz` | średnie taktowanie w czasie pracy | spadek poniżej nominalnego 4300 MHz przy obciążeniu — dławienie (temperatura, moc) |
| `Avg_MHz` | taktowanie uśrednione z bezczynnością | = `Busy%` × `Bzy_MHz` |
| `PkgWatt`, `CorWatt` | moc pakietu i rdzeni | porównuj z limitem płyty; stała wartość przy spadku MHz to limit mocy |
| `IRQ` | przerwania w przedziale | skok przy ruchu sieciowym lub dyskowym |

## 5. Przepisy

Przepisy uruchamiane działają bez roota (`--no-msr --no-perf`); pomiar mocy i taktowania z roota jest
przepisem bez uruchomienia.

### Przepis 1: wersja

```bash przepis
turbostat --version 2>&1 | head -1
# oczekiwane: turbostat version 2026.02.14
```

### Przepis 2: przerwania bez roota

```bash przepis
turbostat --quiet --no-msr --no-perf --interval 1 --num_iterations 1 > wynik.txt 2>&1
head -1 wynik.txt
# oczekiwane: TSC_MHz	IRQ
```

### Przepis 3: czas wykonania polecenia

```bash przepis
turbostat --quiet --no-msr --no-perf --Summary sleep 1 > pomiar.txt 2>&1
grep -o 'sec' pomiar.txt | head -1
# oczekiwane: sec
```

### Przepis 4: komunikat bez roota

```bash przepis
turbostat --quiet --interval 1 --num_iterations 1 > bez-roota.txt 2>&1 || true
grep -o 'Failed to access /dev/cpu/0/msr' bez-roota.txt
# oczekiwane: Failed to access /dev/cpu/0/msr
```

### Przepis 5: pełny pomiar z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo turbostat --quiet --Summary --show Busy%,Bzy_MHz,CorWatt,PkgWatt --interval 2 --num_iterations 1
```

## 6. Pułapki

1. Bez `--num_iterations` pomiar trwa do Ctrl-C.
2. Bez roota pojawia się komunikat o `/dev/cpu/0/msr`, a kolumny taktowania i mocy znikają.
3. `PkgTmp` nie istnieje na tym procesorze AMD; nie licz na `--show PkgTmp`.
4. Pierwszy pomiar zaczyna się po pełnym przedziale — przy `--interval 5` wynik pojawia się po 5 s.
5. Pomiar całego serwera przy pracy wielu agentów pokazuje wspólne obciążenie, nie jedno zadanie;
   wpływ zadania mierz trybem `POLECENIE` i porównaj z pomiarem bez zadania.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Render zwolnił” | `sudo turbostat -q -S -s Busy%,Bzy_MHz,PkgWatt -i 5 -n 3`, równolegle `sensors`; spadek `Bzy_MHz` przy wysokim `Tctl` to dławienie termiczne |
| „Ile prądu bierze zadanie” | tryb `POLECENIE` z `--Summary`, `PkgWatt` × czas |
| „Czy boost działa” | `Bzy_MHz` powyżej 4300 pod obciążeniem; ustawienie sprawdź `cpupower frequency-info` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `turbostat` · danaco-id-1228 · plik `SKILL.md`
