---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/integracje.md
temat: "Współpraca perf z innymi programami serwera: py-spy, austin (zalew dziennika), bpftrace, offcputime-bpfcc, hyperfine, strace, journalctl, danaco-diagnostic"
---

# Integracje: co z czym

## Kiedy czytać ten plik

Gdy pytanie wykracza poza profil CPU albo `perf` nie jest właściwym programem. Odsyłamy do osobnych
paczek, nie powtarzamy ich treści.

## Mapa

| Pytanie | Program | Granica z `perf` |
|---|---|---|
| od czego zacząć diagnozę serwera | `danaco-diagnostic` | zbiorczy stan; `perf` dopiero na konkretny proces lub program |
| co się działo w czasie (awarie, restarty, OOM) | `journalctl` | `perf` mierzy teraz; przeszłość to dziennik |
| gdzie program czeka | `offcputime-bpfcc`, `bpftrace` | `perf record` nie widzi snu ani I/O |
| kolejka na procesor | `runqlat-bpfcc` | przeciążenie serwera, nie wina programu |
| własna sonda, histogram opóźnień, liczba wywołań | `bpftrace` | `perf` zlicza próbki, nie wywołania |
| wywołania systemowe procesu | `strace -c -f` | krótko, własny program; spowalnia |
| profil Pythona bez sudo | `py-spy` | `perf` gdy potrzebny widok z kodem C lub licznikami |
| czas poleceń, wiele wariantów | `hyperfine` | tylko zegar, bez liczników |
| wykres płomieniowy | `flamegraph` | `perf` dostarcza dane |
| pamięć, alokacje, wycieki | `heaptrack`, `memray` | `perf` mierzy chybienia, nie alokacje |
| częstotliwości, stany C rdzeni | `turbostat` | zegary procesora |
| Rust przez cargo | `cargo-flamegraph` | ta sama metoda |

## austin: pułapka zalewu dziennika systemd i bezpieczne uruchomienie

W dzienniku danaco-nexus z 10.10.2026 jest 61 514 wpisów `err` od programu `austin` (sesja
`session-412.scope`, 03:08–03:23). Przyczyna **odtworzona próbą 11.10.2026**:

1. `austin` zapisuje komunikaty nie tylko na `stderr`, ale też przez **syslog** (`_TRANSPORT=syslog`);
   `2>/dev/null` ich nie wycisza i każdy trafia do dziennika.
2. Gdy profilowany proces staje się nieczytelny dla `austin` w trakcie próbkowania (w próbie: proces
   ustawił `prctl(PR_SET_DUMPABLE, 0)`; tak samo zachowują się procesy zmieniające uprawnienia),
   `austin` powtarza błąd `Permission error: Cannot read from procfs` oraz ślad stosu przy
   **każdej próbce**, co 100 µs.
3. Pomiar: ten sam program, 3 s, domyślne `-i` (100 µs): **20 003 wpisów** w dzienniku. Ten sam
   program z `-i 1ms`: 3 wpisy (nagłówek). Z `-x 1`, gdy utrata dostępu następuje po 1 s: 3 wpisy.
   Z `-P`: 1 wpis. Zwykły przebieg poprawnego programu: 3 wpisy.

Bezpieczne uruchomienie:

```bash
timeout 120 austin -i 1ms -x 60 -o "$TMPDIR/profil.mojo" "$(command -v python3)" skrypt.py
journalctl --since "-2min" -t austin -q --no-pager | wc -l    # powinno być kilka wierszy
```

- zawsze `-i 1ms` (lub rzadziej) i `-x SEKUNDY` oraz `timeout`; domyślne 100 µs tylko na krótką próbę;
- nigdy w pętli ani w usłudze bez limitu; nie dołączaj `-p` do cudzych procesów w pętli ponowień;
- po pierwszym przebiegu policz wpisy `-t austin` w dzienniku; więcej niż kilkanaście oznacza zalew,
  przerwij (własny PID, nie `pkill`);
- gdy wystarczy gotowy wykres, użyj `py-spy record`, który nie pisze do dziennika.

Pomiar liczby wpisów w dzienniku: `journalctl`, osobna paczka.

## Zazębienie z `journalctl`

Gdy po profilowaniu dziennik rośnie, policz wpisy według źródła (`statystyka-bledow.sh` z paczki
`journalctl`) zanim uznasz, że winny jest profilowany program: w przypadku z 10.10.2026 sprawcą był
profiler, a nie badany kod.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/integracje.md`
