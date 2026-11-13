---
name: austin
description: "Próbkuje stosy CPythona z zewnątrz, bez zmian w kodzie i z pomijalnym narzutem (austin 4.0.0, C): czas zegarowy, sam CPU (-c), przyrosty pamięci na wierszach (-m), procesy potomne (-C), ograniczenie czasu (-x), gęste próbkowanie domyślnie co 100 µs, zrzut stosów działającego procesu (-w). Wynik w binarnym formacie MOJO czytają narzędzia austin-python (mojo2austin, austin2speedscope, austin2pprof) ze środowiska programu, bez sieci. Używaj, gdy profil ma mieć numery wierszy i tysiące próbek na sekundę, gdy program uruchamia procesy potomne, gdy trzeba porównać czas zegarowy z czasem CPU albo zobaczyć, które wiersze przyrastają pamięcią — „profil wiersz po wierszu”, „profil puli procesów”, „czy to liczenie, czy czekanie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0632
  program: austin
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.0.0"
---

# austin

Mały program w C, który co zadany odstęp (domyślnie 100 µs, ok. 5 tys. próbek na sekundę) czyta stosy
wszystkich wątków procesu Pythona i zapisuje je z numerami wierszy. Program profilowany nie jest
instrumentowany, więc rozkład czasu odpowiada rzeczywistości.

## 1. Kiedy austin, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| profil z numerami wierszy i gęstym próbkowaniem, porównanie wall/CPU | `austin`, `austin -c` |
| profil puli procesów (`multiprocessing`, pytest z xdist) | `austin -C` |
| przyrosty pamięci przypisane wierszom, bez instrumentacji | `austin -m` |
| gotowy wykres płomieniowy SVG bez dodatkowych narzędzi | `py-spy record` |
| czytelne drzewo czasu, raport HTML, profil fragmentu przez API | `pyinstrument` |
| podział czasu Python/kod natywny (numpy, C) | `scalene` |
| alokacje ze stosem, szczyt, wycieki | `memray` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/austin` → nakładka `exec …/kod/narzedzia/python-analiza-kodu/srodowisko/bin/austin` (ELF z pakietu `austin-dist`) |
| wersja | `austin 4.0.0` |
| wariant z ramkami natywnymi | `…/srodowisko/bin/austinp` (poza `PATH`; jego plików nie czyta `mojo2austin` 2.3.0) |
| narzędzia odczytu | `austin-python` 2.3.0 w środowisku programu: `/danaco-nexus/danaco-programs/code/narzedzia/python-analiza-kodu/srodowisko/bin/{mojo2austin,austin2speedscope,austin2pprof}` (ok. 0,5 s, bez sieci) |
| jądro | `kernel.yama.ptrace_scope = 1` |

Zapis `-o` to zawsze binarny MOJO (nagłówek `MOJ`), także gdy plik nazwiesz `.txt`. Bez `-o` dane MOJO
idą na stdout, a ekran powitalny i statystyki na stderr. Pliki profilu trzymaj w `$TMPDIR`.

## 3. Uprawnienia: dołączanie do działającego procesu

| Sposób | Wynik na koncie bez sudo |
|---|---|
| `austin python3 skrypt.py` (austin uruchamia program) | działa |
| `austin -p PID`, `austin -w PID` obcego procesu | `Insufficient permissions … requires the use of sudo … CAP_SYS_PTRACE` |
| `-p`/`-w`, gdy proces wywołał `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)` | działa (przepis 6) |

Profiluj więc od startu programu. Usługę, którą trzeba oglądać na żywo, przygotuj wierszem `prctl`
z przepisu 6; sudo tylko na polecenie właściciela.

## 4. Zasady pracy

1. Po opcjach austina podaj interpreter i skrypt (`austin -o p.mojo python3 skrypt.py`). Interpreter
   decyduje o pakietach — kod projektu uruchamiaj jego `.venv/bin/python`.
2. Zaczynaj od czasu zegarowego, potem `-c`. Duża różnica oznacza czekanie (sieć, dysk, `sleep`) —
   wtedy optymalizacja pętli niewiele da.
3. Programy wieloprocesowe zawsze z `-C`; bez niego widać tylko proces nadrzędny czekający na pulę.
4. Długie zadania i usługi: `-x SEKUNDY` (kod wyjścia 254 jest wtedy oczekiwany) i rzadsze próbkowanie
   `-i 1ms`, inaczej plik rośnie o setki MB.
5. Wynik czytaj skryptem `scripts/austin-podsumuj.py`: sam zamienia MOJO na tekst i liczy SELF/TOTAL.

## 5. Przepisy

### Przepis 1: czas zegarowy — najcięższe wiersze

```bash przepis
cat > raport.py <<'EOF'
import time
def kwadraty(n):
    return sum(i * i for i in range(n))
def czekaj_na_api():
    time.sleep(0.3)
for _ in range(15):
    kwadraty(200_000)
czekaj_na_api()
EOF
austin -o wall.mojo python3 raport.py 2>/dev/null
"$SKILL_DIR/scripts/austin-podsumuj.py" wall.mojo --n 4
# oczekiwane: tryb: wall
# oczekiwane: raport.py:czekaj_na_api:5
```

Ramka ma postać `plik:funkcja:wiersz`, wartości są w mikrosekundach. Tu ok. 60% czasu to czekanie na
„API” w wierszu 5 — tak wygląda program, którego nie przyspieszy szybsza pętla.

### Przepis 2: sam czas CPU

```bash przepis
cat > raport.py <<'EOF'
import time
def kwadraty(n):
    return sum(i * i for i in range(n))
for _ in range(15):
    kwadraty(200_000)
time.sleep(0.3)
EOF
austin -c -o cpu.mojo python3 raport.py 2>/dev/null
"$SKILL_DIR/scripts/austin-podsumuj.py" cpu.mojo --n 3 --filtr raport.py
# oczekiwane: tryb: cpu
# oczekiwane: raport.py:kwadraty
```

W trybie `-c` czekanie znika z profilu; zostaje to, co realnie liczy procesor.

### Przepis 3: przyrosty pamięci na wierszach

```bash przepis
cat > pamiec.py <<'EOF'
def buduj(n):
    return [str(i) * 10 for i in range(n)]
dane = buduj(200_000)
print(len(dane))
EOF
austin -m -o mem.mojo python3 pamiec.py >/dev/null 2>&1
"$SKILL_DIR/scripts/austin-podsumuj.py" mem.mojo --n 2 --filtr pamiec.py
# oczekiwane: tryb: memory
# oczekiwane: pamiec.py:buduj:2
```

Wartości są w bajtach przyrostu pamięci procesu w chwili próbki; skrypt sumuje tylko przyrosty.
`-f` zapisuje osobno czas, przyrosty i spadki. Szczyt pamięci, stosy alokacji i wycieki — `memray`.

### Przepis 4: pula procesów

```bash przepis
cat > pula.py <<'EOF'
from multiprocessing import Pool
def praca(n):
    return sum(i * i for i in range(n))
if __name__ == "__main__":
    with Pool(3) as p:
        print(sum(p.map(praca, [8_000_000] * 6)))
EOF
austin -C -o pula.mojo python3 pula.py >/dev/null 2>&1
"$SKILL_DIR/scripts/austin-podsumuj.py" pula.mojo --procesy | grep -c '^P'
# oczekiwane: 4
```

Cztery procesy: nadrzędny i trzy robocze. Bez `-C` w pliku byłby tylko proces nadrzędny.

### Przepis 5: wycinek długiego programu

```bash przepis
austin -x 1 -i 1ms -o wycinek.mojo python3 -c "
def petla():
    while True: sum(range(10_000))
petla()" 2>/dev/null || echo "kod=$?"
"$SKILL_DIR/scripts/austin-podsumuj.py" wycinek.mojo --n 1
# oczekiwane: kod=254
# oczekiwane: <string>:petla:3
```

`-x 1` kończy próbkowanie po sekundzie i zatrzymuje program (kod 254). Tak profilujesz pierwszą minutę
usługi pod obciążeniem bez gromadzenia gigabajtów próbek.

### Przepis 6: stos i profil działającej usługi bez sudo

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
austin -w "$PID" 2>&1 | grep -a -o 'czekaj_na_zadanie' | head -1
austin -p "$PID" -x 1 -o usluga.mojo >/dev/null 2>&1 || echo "kod=$?"
kill "$PID"
# oczekiwane: czekaj_na_zadanie
# oczekiwane: kod=254
```

Wiersz `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)` pozwala procesom tego samego konta śledzić usługę
mimo `ptrace_scope = 1`. `-w` wypisuje stosy wszystkich wątków (kolorowo, z emoji stanu), `-p` próbkuje
działający proces przez czas `-x`.

### Przepis 7: speedscope i pprof

```bash przepis
printf 'def f():\n    return sum(range(3_000_000))\nfor _ in range(5): f()\n' > s.py
austin -o s.mojo python3 s.py 2>/dev/null
A=/danaco-nexus/danaco-programs/code/narzedzia/python-analiza-kodu/srodowisko/bin
"$A/mojo2austin" s.mojo s.txt
"$A/austin2speedscope" s.txt s.speedscope.json
head -c 60 s.speedscope.json; echo
# oczekiwane: speedscope
```

Konwertery `austin2speedscope` i `austin2pprof` przyjmują tekst z `mojo2austin`, nie plik MOJO
(`UnicodeDecodeError … 0x9b`). Pakiet `austin-python` leży w środowisku programu `austin`, więc działa bez
sieci i nie zależy od pamięci podręcznej konta.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Insufficient permissions … sudo … CAP_SYS_PTRACE` | `-p`/`-w` na procesie, który nie jest potomkiem | uruchom program przez austin albo dodaj `prctl` (przepis 6) |
| plik `-o` zaczyna się od `MOJ`, nieczytelny | format binarny MOJO | `scripts/austin-podsumuj.py` albo `mojo2austin` |
| `UnicodeDecodeError … 0x9b` w konwerterze | podany MOJO zamiast tekstu | najpierw `mojo2austin` |
| w profilu tylko czekanie na pulę | brak `-C` | `austin -C` |
| kod wyjścia 254 | zakończenie po `-x` | oczekiwane |
| ogromne pliki próbek | długi program, próbkowanie co 100 µs | `-i 1ms`, `-x` |
| `ModuleNotFoundError` w profilowanym programie | podany zły interpreter | `.venv/bin/python` projektu albo właściwe środowisko |
| `MojoParseError: Invalid byte sequence` | plik z `austinp` | do ramek C użyj `scalene` albo `py-spy record -n` |
| przy `-P` brak wyjścia `print` programu | w trybie potoku stdout programu nie jest przekazywany | zapisuj do pliku `-o` |
| `mojo2austin: command not found` | narzędzia odczytu nie są w `PATH` | pełna ścieżka ze środowiska programu (tabela w rozdziale „Instalacja na serwerze”) |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/austin-podsumuj.py` | po każdym nagraniu: tabela SELF/TOTAL ramek `plik:funkcja:wiersz` z pliku MOJO albo tekstu (`--n`, `--filtr`, `--procesy` — suma na proces) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `austin` · danaco-id-0632 · plik `SKILL.md`
