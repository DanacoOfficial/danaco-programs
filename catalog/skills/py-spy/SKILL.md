---
name: py-spy
description: "Profiluje programy Pythona próbkowaniem z zewnątrz, bez zmian w kodzie i bez restartu logiki (py-spy 0.4.2, Rust): py-spy record zapisuje wykres płomieniowy SVG, plik speedscope albo surowe stosy collapsed, py-spy dump pokazuje stos wszystkich wątków zawieszonego procesu, py-spy top działa jak top dla funkcji Pythona; obejmuje procesy potomne (-s), wątki bezczynne (--idle) i ramki C (-n). Używaj zawsze, gdy pada „dlaczego ten skrypt jest wolny”, „co zjada CPU w Pythonie”, „zrób flame graph”, „gdzie wisi ten proces Pythona”, „pokaż stos działającej usługi”, także gdy użytkownik nie wymienia py-spy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0825
  program: py-spy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.4.2"
---

# py-spy

Profiler próbkujący CPythona napisany w Rust. Czyta stosy wywołań z pamięci innego procesu (ptrace),
więc profilowany program nie wie, że jest mierzony, a narzut jest pomijalny. Działa na każdym
interpreterze Pythona serwera (3.10–3.14), niezależnie od środowiska, w którym leży sam py-spy.

## 1. Kiedy py-spy, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| „gdzie skrypt traci czas CPU”, wykres płomieniowy do raportu | `py-spy record` |
| stos zawieszonego lub zapętlonego procesu Pythona w tej chwili | `py-spy dump --pid` (proces musi na to pozwolić, sekcja „Uprawnienia: ptrace na tym serwerze”) |
| programy wieloprocesowe (`multiprocessing`, pule) | `py-spy record -s` albo `austin -C` |
| czytelne drzewo z czasem zegarowym, raport HTML, profil fragmentu kodu z API | `pyinstrument` |
| czas i pamięć na wierszach z podziałem Python/kod natywny | `scalene` |
| bardzo gęste próbkowanie (do 100 µs), pamięć na wierszach | `austin` |
| alokacje pamięci, szczyt, wycieki | `memray` |
| program natywny (C, Rust, Go) | `valgrind --tool=callgrind`; `perf` tylko przez sudo |
| ile trwa cały program, porównanie wersji | `hyperfine` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/py-spy` → nakładka `exec …/kod/python-kod/srodowisko/bin/py-spy` (plik ELF z pakietu `py-spy` 0.4.2) |
| wersja | `py-spy 0.4.2` |
| jądro | `kernel.yama.ptrace_scope = 1`; `py-spy` nie ma capability `CAP_SYS_PTRACE` |
| pliki wynikowe | tylko tam, gdzie wskaże `-o`; py-spy nie ma pamięci podręcznej |

py-spy nie jest modułem Pythona: `import py_spy` nie zadziała w żadnym środowisku. Wynik zapisuj w
`$TMPDIR` albo katalogu raportów projektu, nie w repozytorium.

## 3. Uprawnienia: ptrace na tym serwerze

`ptrace_scope = 1` pozwala śledzić wyłącznie własnych potomków. Skutki (sprawdzone na koncie `danaco-official` bez
sudo):

| Sposób | Wynik |
|---|---|
| `py-spy record -- python3 skrypt.py` (py-spy uruchamia program) | działa |
| `py-spy dump --pid PID` obcego procesu tego samego konta | `Permission Denied: Try running again with elevated permissions` |
| `py-spy dump --pid PID`, gdy proces wywołał `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)` | działa (przepis 4) |
| `sudo py-spy dump --pid PID` | działa; tylko na polecenie właściciela |

Dlatego profiluj od startu, uruchamiając program jako argument py-spy. Usługom, które mają być
diagnozowane na żywo, dodaj na starcie dwa wiersze z przepisu 4 — wtedy `dump` i `record --pid`
działają bez sudo.

## 4. Zasady pracy

1. Po `--` podaj interpreter i skrypt (`-- python3 skrypt.py`), nie sam plik. Interpreter decyduje
   o pakietach: kod projektu uruchamiaj jego `python` z `.venv`.
2. Domyślnie zapisywane są tylko wątki aktywne. Program, który głównie czeka (sieć, `sleep`, baza),
   wygląda wtedy na szybki — dodaj `--idle`, żeby zobaczyć czekanie, a `--gil`, żeby zostawić tylko
   próbki trzymające GIL.
3. Domyślne 100 próbek/s wystarcza na programy od kilku sekund. Krótkie programy próbkuj gęściej
   (`-r 500`), długie usługi ograniczaj czasem (`-d 30`).
4. Wnioski wyciągaj z liczby próbek: poniżej kilkudziesięciu próbek profil jest szumem.
5. Kod wyjścia nie świadczy o profilu (pułapka 1 w sekcji „Pułapki”). Sprawdzaj wiersz
   `Wrote … Samples: N Errors: 0` i plik wynikowy.

## 5. Przepisy

### Przepis 1: wykres płomieniowy SVG programu uruchomionego przez py-spy

```bash przepis
cat > obliczenia.py <<'EOF'
import time
def kwadraty(n):
    return sum(i * i for i in range(n))
t = time.time()
while time.time() - t < 1.0:
    kwadraty(50_000)
EOF
py-spy record -r 200 -o profil.svg -- python3 obliczenia.py 2>&1 | grep Samples || true
grep -q 'kwadraty' profil.svg && echo "wykres zawiera kwadraty"
# oczekiwane: Wrote flamegraph data to 'profil.svg'
# oczekiwane: wykres zawiera kwadraty
```

SVG jest interaktywny w przeglądarce (najszersze pola to funkcje zjadające najwięcej czasu). Do raportu
dla człowieka wystarczy plik; do analizy przez agenta używaj formatu `raw` (przepis 2).

### Przepis 2: tabela SELF/TOTAL dla agenta

```bash przepis
cat > raport.py <<'EOF'
import json, time
def podpis(rekordy):
    return [json.dumps(r, sort_keys=True) for r in rekordy]
def main():
    dane = [{"id": i, "opis": "x" * 40} for i in range(20_000)]
    t = time.time()
    while time.time() - t < 1.0:
        podpis(dane)
main()
EOF
py-spy record -r 200 -f raw -o profil.txt -- python3 raport.py >/dev/null 2>&1 || true
"$SKILL_DIR/scripts/py-spy-podsumuj.py" profil.txt --n 5
# oczekiwane: SELF%
# oczekiwane: podpis (raport.py:3)
```

Format `raw` to stosy collapsed (`ramka;ramka;… liczba`), zgodne z `flamegraph.pl` i speedscope.
SELF to czas własny funkcji, TOTAL — razem z wywołanymi. Zaczynaj od najwyższego SELF.

### Przepis 3: program, który czeka — bez i z `--idle`

```bash przepis
cat > czeka.py <<'EOF'
import time
def licz():
    return sum(range(3_000_000))
def czekaj_na_api():
    time.sleep(0.8)
licz(); czekaj_na_api()
EOF
py-spy record -r 200 -f raw -o bez.txt -- python3 czeka.py >/dev/null 2>&1 || true
py-spy record -r 200 --idle -f raw -o idle.txt -- python3 czeka.py >/dev/null 2>&1 || true
grep -c czekaj_na_api bez.txt || true
grep -q czekaj_na_api idle.txt && echo "z --idle widać czekanie"
# oczekiwane: z --idle widać czekanie
```

Bez `--idle` czekanie na `sleep` nie trafia do profilu (licznik 0), więc wykres pokazuje tylko
obliczenia. Gdy czas zegarowy programu jest dużo dłuższy niż suma próbek, sprawdź `--idle`.

### Przepis 4: stos działającej usługi bez sudo

```bash przepis
cat > usluga.py <<'EOF'
import ctypes, time
ctypes.CDLL(None).prctl(0x59616D61, ctypes.c_ulong(-1), 0, 0, 0)
def czekaj_na_zadanie():
    time.sleep(20)
czekaj_na_zadanie()
EOF
python3 usluga.py & PID=$!
sleep 1
py-spy dump --pid "$PID"
kill "$PID"
# oczekiwane: (idle): "MainThread"
# oczekiwane: czekaj_na_zadanie (usluga.py:4)
```

Drugi wiersz usługi to `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)`: proces sam pozwala się śledzić
procesom tego samego konta mimo `ptrace_scope = 1`. Bez niego `dump` kończy się `Permission Denied`.
`dump --json` daje strukturę do parsowania, `dump --locals` dokłada zmienne lokalne,
`record --pid PID -d 10` nagrywa wycinek pracy usługi.

### Przepis 5: plik speedscope i procesy potomne

```bash przepis
cat > pula.py <<'EOF'
from multiprocessing import Pool
def praca(n):
    return sum(i * i for i in range(n))
if __name__ == "__main__":
    with Pool(3) as p:
        print(sum(p.map(praca, [8_000_000] * 6)))
EOF
py-spy record -s -f speedscope -o pula.json -- python3 pula.py >/dev/null 2>&1 || true
python3 -c "import json; d=json.load(open('pula.json')); print(len(d['profiles']), 'profili;', 'praca' in str(d['shared']))"
# oczekiwane: True
```

Z `-s` każdy proces roboczy puli ma własny profil (wątek w speedscope); bez `-s` widać tylko proces
nadrzędny czekający na wyniki. py-spy wykrywa nowe podprocesy okresowo, więc proces roboczy żyjący
krócej niż sekundę może nie trafić do profilu (zwłaszcza na obciążonym serwerze). Plik `.json` otwiera speedscope (aplikacja przeglądarkowa, plik lokalny).

### Przepis 6: co py-spy potrafi w tej wersji

```bash przepis
py-spy --version
py-spy record --help | grep -E -- '--(format|idle|gil|subprocesses|native|nonblocking)'
# oczekiwane: py-spy 0.4.2
# oczekiwane: --subprocesses
```

`--native` dokłada ramki C, ale interpretery uv na serwerze są bez symboli: zobaczysz adresy
`0x19daa07 (python3.13)`. Do rozbicia czasu Python/kod natywny używaj `scalene`.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod wyjścia 1 i `Error: No child process (os error 10)` po `Wrote … Samples: N` | wyścig py-spy 0.4.2 przy kończeniu procesu potomnego (ok. 1 na 4 przebiegi) | sprawdzaj plik i liczbę próbek, nie kod wyjścia (w skryptach kończ polecenie alternatywą z `true`); przy `Samples: 1` powtórz nagranie |
| `Permission Denied: Try running again with elevated permissions` | `ptrace_scope = 1`, proces nie jest potomkiem py-spy | uruchom program przez `py-spy record --`; usługa: `prctl` z przepisu 4; sudo tylko na polecenie właściciela |
| profil pusty albo kilka próbek | program krótszy niż odstęp próbkowania albo głównie czeka | `-r 500`, `--idle`, dłuższe dane wejściowe |
| `ModuleNotFoundError` w profilowanym programie | po `--` podany zły interpreter | `-- .venv/bin/python skrypt.py` albo właściwe środowisko serwera |
| brak pliku SVG po przerwaniu | `kill -9` przerywa przed zapisem | zatrzymuj `Ctrl-C` (SIGINT) albo ustaw `-d` |
| ramki natywne jako adresy | interpreter bez symboli | `scalene` albo profil na interpreterze z symbolami |
| `error: unexpected argument` przy `py-spy dump -- python3 …` | `dump` nie uruchamia programów | `dump` tylko z `--pid` |
| `py-spy top` w skrypcie nic nie zwraca | widok interaktywny, wymaga terminala | `record -f raw` + `scripts/py-spy-podsumuj.py` |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/py-spy-podsumuj.py` | po `py-spy record -f raw`: tabela SELF/TOTAL najdroższych ramek (`--n`, `--filtr moj_modul`) zamiast czytania SVG |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `py-spy` · danaco-id-0825 · plik `SKILL.md`
