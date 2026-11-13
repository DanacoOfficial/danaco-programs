---
name: rr
description: "rr 5.9 nagrywa wykonanie programu C, C++ albo Rust i odtwarza je deterministycznie w gdb, także wstecz: reverse-continue, reverse-step, reverse-finish i watchpoint cofany do miejsca zapisu. Na tym serwerze nagrywa tylko przez sudo z pełną ścieżką (perf_event_paranoid=4). Używaj zawsze, gdy błąd pojawia się raz na kilka uruchomień, gdy trzeba ustalić, kto i kiedy zepsuł wartość zmiennej, gdy pada „cofnij wykonanie”, „nagraj awarię i odtwórz”, „debugowanie wstecz”, „wyścig, którego nie da się powtórzyć”. Zwykła awaria z powtarzalnym stosem to gdb, wycieki i błędy pamięci valgrind lub ASan, Go to dlv."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, nagrywanie i odtwarzanie przez sudo (konto `danaco-official`); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0852
  program: rr
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "5.9.0"
---

# rr

rr zapisuje jedno wykonanie programu (wywołania systemowe, sygnały, przeplot wątków) i potem
odtwarza je bit w bit tyle razy, ile trzeba, pod gdb, które umie wtedy iść wstecz. Błąd złapany
raz staje się deterministyczny. Ten plik opisuje, jak to zrobić na danaco-nexus, gdzie zwykłe
konto nie ma dostępu do liczników wydajności.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rr` → `/danaco-nexus/danaco-programs/bin/rr` (nakładka na pakiet Ubuntu w `kod/rr/program`) |
| wersja | rr 5.9.0; procesor AMD Ryzen 9 9950X (Zen 5) — nagrywanie i cofanie działają |
| warunek jądra | `kernel.perf_event_paranoid = 4`, rr wymaga ≤ 3 — bez sudo `record` i `replay` kończą się błędem |
| droga, która działa | `sudo /danaco-nexus/danaco-programs/bin/rr …` (sudo nie widzi `bin/` w PATH) i `-d /danaco-nexus/danaco-programs/bin/gdb` przy `replay` |
| polecenia pakietu | `rr-collect-symbols`, `signal-rr-recording` (nakładki w `bin/`, bez własnych wpisów) |

Zmiana `perf_event_paranoid` to decyzja właściciela serwera — nie zmieniaj jej sam. Konta `danaco-official`
i agent mają sudo bez hasła, więc nagrywanie jest dostępne dla obu; sprawdź to skryptem niżej.

Kiedy co innego: awaria z powtarzalnym stosem — `gdb -batch -ex run -ex bt --args …`; wycieki,
odczyt poza tablicą — `valgrind` albo kompilacja z `-fsanitize=address`; Go — `dlv` (rr nie zna
gorutyn); wolny program — profilery (`perf`, `samply`), nie rr.

## Przepisy

### Warunki nagrywania na bieżącym koncie

```bash przepis
bash "$SKILL_DIR/scripts/sprawdz-warunki.sh"
# oczekiwane: wersja: rr version 5.9.0
# oczekiwane: nagrywanie zwykłym kontem:
```

Skrypt mówi, czy wystarczy zwykłe `rr record`, czy potrzebne jest sudo, i czy sudo działa bez hasła.

### Objaw błędu uprawnień bez sudo

```bash przepis
printf 'int main(void){return 0;}\n' > p.c && gcc -g -O0 -o p p.c
rr record -o nagranie ./p > wynik.txt 2>&1 || echo "rr record zakończył się kodem $?"
grep -o 'perf_event_paranoid <= 3' wynik.txt | head -1
# oczekiwane: rr record zakończył się kodem
# oczekiwane: perf_event_paranoid <= 3
```

Ten komunikat nie oznacza awarii rr — to ograniczenie jądra. Nie szukaj obejścia w opcjach rr
(`--force-things` nie pomaga); przejdź na sudo z pełną ścieżką.

### Opcje nagrywania, które się przydają

```bash przepis
rr help record 2>&1 | grep -E -- '--output-trace-dir|--chaos|--num-cores' | sed 's/^ *//' | cut -c1-40
# oczekiwane: -o, --output-trace-dir
# oczekiwane: -h, --chaos
```

- `-o KATALOG` — nagranie w `$TMPDIR` zamiast w `~/.local/share/rr` roota.
- `--chaos` — losowe decyzje planisty: wyścig, który wychodzi raz na sto uruchomień, przy
  nagrywaniu wychodzi częściej. Nagrywaj w pętli, aż kod wyjścia programu pokaże błąd.
- `--num-cores=N` — program widzi N rdzeni; rr i tak wykonuje wątki po kolei na jednym.

### Maska CPUID dla nagrania przenośnego

```bash przepis
rr cpufeatures
# oczekiwane: --disable-cpuid-features
```

Nagranie odtwarza się na procesorze tej samej mikroarchitektury. Gdy ma być odtworzone na innej
maszynie, dodaj do `rr record` opcje wypisane przez `rr cpufeatures` na maszynie docelowej.

### Nagranie i cofnięcie do miejsca zapisu (sudo)

```bash przepis-bez-uruchomienia
# powód: nagrywanie wymaga sudo (perf_event_paranoid=4), a sudo jest zakazane w przepisie uruchamianym
gcc -g -O0 -o licznik "$SKILL_DIR/assets/licznik.c"
bash "$SKILL_DIR/scripts/nagraj-i-cofnij.sh" "$TMPDIR/rr-nagranie" "$SKILL_DIR/assets/cofnij.gdb" -- ./licznik
# oczekiwane: Old value = 42
# oczekiwane: New value = 10
# oczekiwane: in psuj
```

Wynik sprawdzony 10.10.2026: watchpoint cofnięty od końca `main` zatrzymał się w `psuj` (licznik.c:7),
`rr ps` pokazał kod wyjścia 3. Skrypt nagrywa przez sudo, pakuje nagranie (`rr pack`), wypisuje
`rr ps` i odtwarza w gdb wsadowo; bez `-- program` tylko odtwarza istniejące nagranie z nowymi
poleceniami — tak zadajesz kolejne pytania temu samemu wykonaniu.

### Odtworzenie bez debugera i wybór procesu

```bash przepis-bez-uruchomienia
# powód: odtwarzanie także wymaga liczników wydajności, czyli sudo
RR=/danaco-nexus/danaco-programs/bin/rr
sudo $RR ps "$TMPDIR/rr-nagranie"                 # procesy nagrania z kodami wyjścia
sudo $RR replay -a "$TMPDIR/rr-nagranie"          # autopilot: odtwarza wyjście programu
sudo $RR replay -d /danaco-nexus/danaco-programs/bin/gdb -p 12345 "$TMPDIR/rr-nagranie" -- -q -batch -ex bt
# oczekiwane: EXIT
```

`-p PID` (albo nazwa polecenia) startuje debuger w chwili `exec` wskazanego procesu potomnego,
`-e` — na końcu nagrania, `-g NUMER` — przy zdarzeniu o numerze z `rr dump`.

## Polecenia gdb w odtwarzaniu

| Polecenie | Działanie |
|---|---|
| `reverse-continue` (`rc`) | wstecz do poprzedniego breakpointu albo watchpointu |
| `reverse-step` / `reverse-next` | krok wstecz z wejściem do funkcji / bez wejścia |
| `reverse-finish` | wstecz do miejsca wywołania bieżącej funkcji |
| `watch -l wyrazenie` + `rc` | ostatni zapis pod adresem przed bieżącym punktem — sedno pracy z rr |
| `when` | numer bieżącego zdarzenia (do `rr replay -g`) |
| `run` | restart odtwarzania od początku bez ponownego nagrywania |

Agent pracuje bez terminala: polecenia podawaj przez `-ex` po `--` (skrypt robi to z pliku).
Plik podany przez `-x` gdb wykonuje, zanim rr podłączy proces — sprawdzone: „The program is not
being run”.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `rr needs /proc/sys/kernel/perf_event_paranoid <= 3, but it is 4` | ograniczenie jądra | `sudo /danaco-nexus/danaco-programs/bin/rr …` |
| `sudo: rr: command not found` | sudo nie ma `bin/` w PATH | pełna ścieżka nakładki |
| `Failed to exec gdb` przy `replay` | jak wyżej, dla gdb | `replay -d /danaco-nexus/danaco-programs/bin/gdb` |
| `Permission denied` przy czytaniu nagrania | nagranie roota, prawa `0700` | czytaj przez `sudo rr ps`, `sudo rr replay` |
| pliki programu zmieniły właściciela po `chown -R` nagrania | nieupakowane nagranie trzyma twarde dowiązania do bibliotek (`librrpreload.so`) | najpierw `sudo rr pack`, nigdy `chown -R` na świeżym nagraniu; po błędzie: `sudo chown root:root` na plikach w `kod/rr/program` |
| `[ERROR … Metadata of … changed: replay divergence likely]` | plik z nagrania zmienił metadane | po `rr pack` nagranie używa własnych kopii; komunikat o samych prawach jest niegroźny |
| program wielowątkowy kilka razy wolniejszy | rr wykonuje wątki po kolei | nagrywaj najmniejszy przypadek; wyścigi wywołuj `--chaos` |
| nagranie z innej maszyny się rozjeżdża | inna mikroarchitektura procesora | `rr cpufeatures` na maszynie docelowej i opcje `--disable-cpuid-features…` przy nagrywaniu |

Nagrania zajmują od setek KB do GB. Trzymaj je w `$TMPDIR` i usuwaj po analizie
(`sudo /danaco-nexus/danaco-programs/bin/rr rm` albo `rm`).

## Pliki paczki

- `scripts/sprawdz-warunki.sh` — uruchom pierwszy: wersja, `perf_event_paranoid`, dostępność sudo.
- `assets/licznik.c`, `assets/cofnij.gdb` — program próbny i polecenia gdb do przepisu z nagraniem;
  skopiuj `cofnij.gdb` jako wzór pliku poleceń dla własnego programu.
- `scripts/nagraj-i-cofnij.sh` — nagranie przez sudo, `rr pack`, `rr ps` i odtworzenie w gdb
  z poleceniami z pliku; sięgnij po niego przy każdym nagraniu zamiast składać polecenia ręcznie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rr` · danaco-id-0852 · plik `SKILL.md`
