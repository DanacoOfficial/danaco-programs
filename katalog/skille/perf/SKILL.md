---
name: perf
description: "Profilowanie wydajności od objawu do przyczyny z perf 7.0.14: najpierw pomiar (perf stat: cykle, instrukcje, IPC, chybienia pamięci podręcznej, przełączenia kontekstu) i hipoteza — procesor, pamięć czy czekanie; potem perf record -g (ramka albo DWARF), perf report od najgorętszych ścieżek, wykres płomieniowy, symbole dla C, Go, Rusta, Pythona (-X perf) i Node (--perf-basic-prof); czekanie przez offcputime-bpfcc; dowód zysku przed i po z rozrzutem. Używaj zawsze, gdy program albo usługa jest wolna, zjada procesor, zwolniła po zmianie, ma pytanie „gdzie ucieka czas”, „dlaczego niskie IPC”, „czemu cache-miss”, także gdy nikt nie wspomina o perf. Na danaco-nexus profil wymaga sudo (perf_event_paranoid=4), tylko dla perf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; record, stat, top tylko z sudo (perf_event_paranoid=4); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0812
  program: perf
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "7.0.14"
---

# perf: od objawu do zysku w liczbach

Profil to dowód, nie zgadywanie. Model zapytany „dlaczego wolne” zwykle czyta kod, wybiera pętlę,
która wygląda na wolną, przepisuje ją i ogłasza zysk. Profile prób tej paczki pokazują, że to zawodzi:
w Go 44% czasu zjadało zbieranie nieużytków, w Node 89% własnego czasu szło w wbudowany `includes`, w
Rust 99,6% w `memmove` z libc ukryty pod pętlą wołającą. Ta paczka uczy czterech rzeczy, których model
sam nie robi:

1. **Najpierw pomiar i hipoteza.** `perf stat` w trzech liczbach (wykorzystanie procesora, IPC, chybienia
   na 1000 instrukcji) rozstrzyga, czy szukać pracy procesora, pamięci czy czekania, zanim zaczniesz profil.
2. **Czytać profil od gorącej ścieżki**, czas własny obok łącznego, z widocznymi nazwami własnych funkcji.
3. **Dowód zysku w liczbach z rozrzutem**: cykle, instrukcje, czas procesora wobec szumu serwera
   (obciążenie 100+), a przy czekaniu czas zegarowy.
4. **Raport**: objaw, pomiar, gorąca ścieżka, poprawka, zysk (`assets/szablon-raportu-wydajnosci.md`).

## 1. Kiedy `perf`, a kiedy inny program

| Pytanie | Program |
|---|---|
| gdzie program natywny lub jądro spędza CPU; liczniki sprzętowe; IPC | **`perf`** (ta paczka) |
| program czeka (sen, I/O, blokady), CPU prawie nie pracuje | `offcputime-bpfcc`, `bpftrace` |
| szybki profil Pythona bez sudo, gotowy SVG | `py-spy` |
| profil Pythona z numerami wierszy, pula procesów | `austin` (uwaga: zalew dziennika, `references/integracje.md`) |
| porównanie czasu poleceń, wiele wariantów | `hyperfine` |
| wywołania systemowe procesu | `strace -c -f` |
| co się działo w przeszłości (awarie, restarty) | `journalctl` |
| stan serwera na start diagnozy | `danaco-diagnostic` |
| wykres płomieniowy z gotowych danych | `flamegraph` |

## 2. Uprawnienia i granice (danaco-nexus)

`perf_event_paranoid=4`: bez sudo działają tylko `perf list`, `perf bench`, `perf --version`. Profil
(`stat`, `record`, `top`) przez `sudo perf …`; **sudo wyłącznie do perf**. Profiluj własne programy próbne
w `$TMPDIR`; usług produkcyjnych nie ruszaj, na działającym systemie wolno najwyżej `perf stat -a` lub
`perf top` w trybie odczytu do 10 s (`references/system-tylko-odczyt.md`). Plik `perf.data` zapisany przez
roota należy do roota: raport przez `sudo perf report`, potem `sudo chown "$USER:" perf.data`.

## 3. Przepływ w siedmiu krokach

| # | Krok | Skrypt lub narzędzie |
|---|---|---|
| 1 | objaw w liczbie, polecenie odtwarzające | `scripts/pomiar.py` |
| 2 | hipoteza: procesor, pamięć, czekanie | wynik `pomiar.py`, `references/pomiar-i-hipoteza.md` |
| 3 | profil właściwego rodzaju | `scripts/profil.sh` (CPU), `offcputime-bpfcc` (czekanie) |
| 4 | sprawdzenie symboli: widać nazwy własnych funkcji | `references/profil-i-raport.md` |
| 5 | jedna poprawka naraz | edycja kodu |
| 6 | pomiar po tym samym poleceniem, istotność | `scripts/porownaj-pomiary.py`, `scripts/porownaj-profile.py` |
| 7 | raport | `assets/szablon-raportu-wydajnosci.md` |

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
python3 "$SKILL_DIR/scripts/pomiar.py" -r 5 --json "$TMPDIR/k4-przed.json" -- ./program wolny
bash "$SKILL_DIR/scripts/profil.sh" "$TMPDIR/k4-profil" -- ./program wolny
python3 "$SKILL_DIR/scripts/pomiar.py" -r 5 --json "$TMPDIR/k4-po.json" -- ./program szybki
python3 "$SKILL_DIR/scripts/porownaj-pomiary.py" "$TMPDIR/k4-przed.json" "$TMPDIR/k4-po.json"
```

## 4. Hipoteza z trzech liczb (progi robocze, z prób paczki)

| Wykorzystanie (task-clock / zegar) | IPC | Chybień / 1000 instr. | Wniosek | Dalej |
|---|---|---|---|---|
| poniżej 0,3 | dowolne | dowolne | czekanie | `references/off-cpu-i-czekanie.md` |
| powyżej 0,3 | poniżej 0,8 | powyżej 10 | pamięć (układ danych, kolejność dostępu) | profil, `references/jezyki-natywne.md` |
| powyżej 0,3 | 1,5 i więcej | poniżej 10 | procesor liczy za dużo (algorytm, struktura danych) | profil |

Próby: C po kolumnach 0,73 / 0,33 / 116 (pamięć); Python `in` na liście 3,3 / 0,1 (procesor); `sleep`
0,02 (czekanie). To hipoteza do potwierdzenia profilem. IPC po poprawce może spaść mimo wielokrotnego
zysku: oceniaj cykle i instrukcje.

## 5. Zasady profilu, które oszczędzają godziny

- **Symbole i ramki przed nagraniem**: `-g`, `-fno-omit-frame-pointer`; bez `strip`, bez `-s -w`.
- **Liść w bibliotece (libc) ukrywa wołającego**: nagraj z `-d` (DWARF). W Rust pod `-g` było 99,7% w
  adresach libc pod `main`, pod `-d` pełny łańcuch `przetworz_wolno → remove → memmove`.
- **Python:** `python3 -X perf` i pełna ścieżka interpretera (`sudo` ma inny `PATH`); raport przez `sudo perf report`.
  **Node:** `--perf-basic-prof`. Szczegóły: `references/jezyki-interpretowane.md`.
- **Minimum 300 próbek**: krótkie programy `-F 4999`.
- **Własny czas** wskazuje liść, **łączny** twoją funkcję; czytaj oba.
- **Serwer jest przeciążony** (obciążenie 100+ przy 32 rdzeniach): ufaj `task-clock`, cyklom i instrukcjom, nie zegarowi.
- **`LC_ALL=C`** przy parsowaniu CSV z `perf stat -x,` (separator dziesiętny konta to przecinek).

## 6. Przepisy

### Przepis 1. Wersja i poziom uprawnień

```bash przepis
perf --version
echo "paranoid=$(cat /proc/sys/kernel/perf_event_paranoid)"
# oczekiwane: perf version 7.0
# oczekiwane: paranoid=4
```

### Przepis 2. Zdarzenia programowe dostępne w jądrze

```bash przepis
perf list sw 2>&1 | grep -E '^ +(context-switches|page-faults|cpu-migrations)' | head -3
# oczekiwane: context-switches
```

### Przepis 3. Opóźnienie komunikacji między procesami (bez sudo)

```bash przepis
perf bench sched pipe -l 20000 2>&1 | grep -E 'usecs/op'
# oczekiwane: usecs/op
```

### Przepis 4. Ranking funkcji z zwiniętych stosów (profil z assets)

```bash przepis
python3 "$SKILL_DIR/scripts/ranking-stosow.py" "$SKILL_DIR/assets/stosy-przed.folded" --ile 3 --pomin '^(\[unknown\]|0x)'
# oczekiwane: suma_kolumnami
# oczekiwane: main
```

### Przepis 5. Różnica profili przed i po poprawce

```bash przepis
python3 "$SKILL_DIR/scripts/porownaj-profile.py" "$SKILL_DIR/assets/stosy-przed.folded" "$SKILL_DIR/assets/stosy-po.folded" --ile 3
# oczekiwane: suma_kolumnami
# oczekiwane: zniknęła
```

### Przepis 6. Porównanie pomiarów z wynikiem istotności

```bash przepis
python3 "$SKILL_DIR/scripts/porownaj-pomiary.py" "$SKILL_DIR/assets/pomiar-przed.json" "$SKILL_DIR/assets/pomiar-po.json"
# oczekiwane: czas procesora
# oczekiwane: istotna
# oczekiwane: IPC: 0.33 -> 2.78
```

### Przepis 7. Próbny program z celowo wolnym kodem i porównanie czasu

```bash przepis
# limit: 240
gcc -O1 -g -fno-omit-frame-pointer -fno-inline -o macierz "$SKILL_DIR/assets/obciazenia/macierz.c"
./macierz wolny > wolny.txt && ./macierz szybki > szybki.txt
sed 's/^[a-z]* //' wolny.txt | sort -u > a.txt; sed 's/^[a-z]* //' szybki.txt | sort -u > b.txt
cmp a.txt b.txt && echo "ten sam wynik"
hyperfine -N --warmup 1 --runs 3 './macierz wolny' './macierz szybki' 2>&1 | grep -E 'faster|Benchmark 2'
# oczekiwane: ten sam wynik
# oczekiwane: faster
```

## 7. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No supported events found` | `perf_event_paranoid=4` | `sudo perf …` |
| `File perf.data not owned by current user or root` | właściciel pliku | `sudo perf report` przed `chown`, potem czytaj bez sudo |
| raport z adresami `0x0000…` | brak symboli, strip, liść w libc | `-g` przy budowie, `-d` przy nagraniu |
| Python pokazuje tylko `_PyEval_EvalFrameDefault` | brak `-X perf` | `-X perf`, `sudo perf report` |
| `sudo python3` to inna wersja | `secure_path` | `"$(command -v python3)"` |
| liczby z przecinkiem w CSV | ustawienia regionalne | `LC_ALL=C` |
| licznik liczony 74% czasu | zbyt wiele zdarzeń | najwyżej 4 sprzętowe |
| zysk znika w szumie | obciążenie serwera 100+ | `-r 5`, liczniki, `porownaj-pomiary.py` |
| `austin` zalał dziennik | błąd odczytu przy każdej próbce, syslog | `-i 1ms -x SEK`, `timeout` (`references/integracje.md`) |
| profil CPU nic nie wskazuje | program czeka | `offcputime-bpfcc` |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | na początku każdego zlecenia: siedem kroków i decyzje po hipotezie |
| [references/pomiar-i-hipoteza.md](references/pomiar-i-hipoteza.md) | gdy mierzysz `perf stat`: liczniki, progi, rozrzut, multipleksowanie |
| [references/profil-i-raport.md](references/profil-i-raport.md) | gdy nagrywasz i czytasz raport: ramka czy DWARF, czas własny i łączny, raport nieczytelny |
| [references/wykres-plomieniowy.md](references/wykres-plomieniowy.md) | gdy profil ma trafić do raportu jako obraz albo ranking tekstowy |
| [references/jezyki-natywne.md](references/jezyki-natywne.md) | gdy profilujesz C, Go, Rust: flagi, inline, libc, przykłady cache-miss |
| [references/jezyki-interpretowane.md](references/jezyki-interpretowane.md) | gdy profilujesz Pythona lub Node, albo wybierasz py-spy i austin |
| [references/off-cpu-i-czekanie.md](references/off-cpu-i-czekanie.md) | gdy wykorzystanie procesora jest niskie: czekanie, off-CPU, dowód zysku |
| [references/przed-i-po.md](references/przed-i-po.md) | po poprawce: reguły dowodu, istotność, perf diff, hyperfine |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | zanim napiszesz polecenia i raport: 20 błędów i naprawy |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | przed oddaniem raportu: progi i lista kontrolna |
| [references/diagnoza.md](references/diagnoza.md) | gdy perf zwraca błąd, pusty albo nieczytelny wynik |
| [references/integracje.md](references/integracje.md) | gdy potrzebny inny program; pułapka austin i bezpieczne uruchomienie |
| [references/przyklady-rozpracowane.md](references/przyklady-rozpracowane.md) | gdy chcesz zobaczyć cztery pełne diagnozy z liczbami |
| [references/system-tylko-odczyt.md](references/system-tylko-odczyt.md) | przed pierwszym `sudo perf`: granice na serwerze produkcyjnym |
| [scripts/pomiar.py](scripts/pomiar.py) | pomiar `perf stat -r` z rozrzutem, IPC, hipotezą i zapisem JSON |
| [scripts/porownaj-pomiary.py](scripts/porownaj-pomiary.py) | porównanie przed i po z werdyktem istotności |
| [scripts/profil.sh](scripts/profil.sh) | profil jednym poleceniem: nagranie, raport własny i łączny, zwinięte stosy, wykres |
| [scripts/ranking-stosow.py](scripts/ranking-stosow.py) | ranking funkcji z zwiniętych stosów (własny i łączny) |
| [scripts/porownaj-profile.py](scripts/porownaj-profile.py) | różnica dwóch profili: co zniknęło, co się pojawiło |
| [scripts/zbuduj-obciazenia.sh](scripts/zbuduj-obciazenia.sh) | zbudowanie próbnych programów z wolnym kodem w `$TMPDIR` |
| [assets/obciazenia/macierz.c](assets/obciazenia/macierz.c) | próba pamięci (chybienia cache), wariant `wolny` i `szybki` |
| [assets/obciazenia/raport_zamowien.py](assets/obciazenia/raport_zamowien.py) | próba procesora w Pythonie (`in` na liście), do `-X perf` |
| [assets/obciazenia/sklejanie.go](assets/obciazenia/sklejanie.go) | próba Go: kwadratowe sklejanie napisów i narzut GC |
| [assets/obciazenia/kolejka.rs](assets/obciazenia/kolejka.rs) | próba Rust: `Vec::remove(0)` i memmove w libc |
| [assets/obciazenia/wyszukiwanie.js](assets/obciazenia/wyszukiwanie.js) | próba Node: `includes` w pętli, do `--perf-basic-prof` |
| [assets/obciazenia/czekanie.py](assets/obciazenia/czekanie.py) | próba czekania: sen po kolei albo w puli wątków |
| [assets/stosy-przed.folded](assets/stosy-przed.folded) | wzorcowy profil „przed” (zwinięte stosy) do skryptów bez sudo |
| [assets/stosy-po.folded](assets/stosy-po.folded) | wzorcowy profil „po” poprawce |
| [assets/pomiar-przed.json](assets/pomiar-przed.json) | wzorcowy pomiar „przed” z `pomiar.py` |
| [assets/pomiar-po.json](assets/pomiar-po.json) | wzorcowy pomiar „po” z `pomiar.py` |
| [assets/szablon-raportu-wydajnosci.md](assets/szablon-raportu-wydajnosci.md) | gdy zaczynasz raport: objaw, pomiar, ścieżka, poprawka, zysk |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `SKILL.md`
