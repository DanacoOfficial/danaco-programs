---
name: scalene
description: "Profiluje program Pythona wiersz po wierszu jednocześnie w czasie CPU i pamięci (Scalene 2.3.0): rozdziela czas na kod Pythona, kod natywny (numpy, biblioteki C) i system (czekanie, wywołania jądra), pokazuje pamięć przydzieloną w każdym wierszu, przyrost pamięci i kopiowanie danych między Pythonem a C; wynik w JSON, tabeli terminalowej albo samodzielnym HTML. Używaj, gdy trzeba wiedzieć, który wiersz jest wolny i czy czas idzie w Pythonie, czy w bibliotece natywnej, oraz gdy kod z numpy lub pandas działa wolno albo zjada pamięć — „profil linia po linii”, „który wiersz jest wolny”, „czy numpy tu pomaga”, „gdzie program alokuje pamięć”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0865
  program: scalene
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.0"
---

# scalene

Profiler CPU i pamięci Pythona z dokładnością do wiersza. Łączy próbkowanie sygnałami (czas) z
własnym alokatorem (pamięć), dzięki czemu w jednym przebiegu widać czas Pythona, czas kodu natywnego,
czas systemowy i megabajty przydzielone w każdym wierszu.

## 1. Kiedy scalene, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| który wiersz jest wolny, czy czas idzie w Pythonie, czy w C | `scalene run` |
| kod z numpy, pandas — czy praca jest w bibliotece natywnej | `scalene run` (kolumna natywny%) |
| pamięć przydzielana w wierszach i kopiowanie Python↔C | `scalene run` (domyślnie z pamięcią) |
| wykres płomieniowy, stos zawieszonego procesu | `py-spy` |
| drzewo czasu zegarowego, raport HTML, profil fragmentu przez API | `pyinstrument` |
| stosy alokacji, szczyt, wycieki | `memray` |
| profil puli procesów | `austin -C`, `py-spy record -s` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/scalene` → nakładka `exec …/kod/scalene/srodowisko/bin/scalene` |
| wersja | `Scalene version 2.3.0 (2026.05.08)` |
| interpreter | profilowany program działa na Pythonie środowiska scalene (CPython 3.13.15) |
| wynik domyślny | `scalene-profile.json` w katalogu bieżącym (`-o` zmienia) |
| GPU | brak na serwerze — kolumny GPU puste |

Program z bibliotekami innego środowiska uruchamiaj z `PYTHONPATH` wskazującym jego `site-packages`
(ta sama wersja 3.13), np. numpy z `…/kod/python/srodowiska/dane/lib/python3.13/site-packages`.

## 3. Zasady pracy

1. Wynik zawsze do pliku JSON (`-o`) w `$TMPDIR`; czytaj go skryptem `scripts/scalene-wiersze.py`
   albo `scalene view --cli -r`. `scalene view` bez `--cli` próbuje otworzyć przeglądarkę.
2. Argumenty programu oddziel trzema minusami: `scalene run -o p.json prog.py --- --rok 2026`.
3. Czytanie kolumn: duży Python% — pętla interpretowana (wektoryzacja, lepsza struktura danych);
   duży natywny% — praca w bibliotece C (zmiana algorytmu, rozmiaru danych); duży system% — czekanie
   (sieć, dysk, `sleep`, wywołania jądra); duże MB i kopia MB/s — zbędne kopie i konwersje.
4. Bez pomiaru pamięci (`--cpu-only`) przebieg jest szybszy i mniej zaburza czas.
5. Domyślnie profilowany jest tylko kod programu; biblioteki — `--profile-all`, wybrane pliki —
   `--profile-only tekst`.
6. Krótkie programy (poniżej 1 s) dają mało próbek; zwiększ rozmiar danych zamiast wnioskować z szumu.

## 4. Przepisy

### Przepis 1: najcięższe wiersze — czas i pamięć

```bash przepis
cat > prog.py <<'EOF'
def petla(n):
    s = 0
    for i in range(n):
        s += i * i
    return s
def lista(n):
    return [str(i) * 20 for i in range(n)]
petla(3_000_000)
print(len(lista(400_000)))
EOF
scalene run -o profil.json prog.py >/dev/null 2>&1
"$SKILL_DIR/scripts/scalene-wiersze.py" profil.json --n 4
# oczekiwane: Python% natywny% system%
# oczekiwane: s += i * i
```

Wiersz z listą napisów ma największe MB, pętla — największy Python%. Kolumny opisuje sekcja „Zasady pracy”.

### Przepis 2: czekanie widoczne jako czas systemowy

```bash przepis
cat > czeka.py <<'EOF'
import time
def licz():
    return sum(i * i for i in range(2_000_000))
licz()
time.sleep(0.5)
EOF
scalene run --cpu-only -o czeka.json czeka.py >/dev/null 2>&1
"$SKILL_DIR/scripts/scalene-wiersze.py" czeka.json --n 2
# oczekiwane: czeka.py:5 time.sleep(0.5)
```

`sleep` trafia do system% — tak samo wygląda czekanie na sieć i dysk. `--cpu-only` pomija pomiar
pamięci (kolumna MB wynosi 0).

### Przepis 3: podsumowanie funkcji i widok terminalowy

```bash przepis
printf 'def a():\n    return sum(i * i for i in range(3_000_000))\ndef b():\n    return [i for i in range(1_000_000)]\na(); b()\n' > f.py
scalene run -o f.json f.py >/dev/null 2>&1
"$SKILL_DIR/scripts/scalene-wiersze.py" f.json --funkcje
scalene view --cli -r f.json | grep -c 'Function summaries'
# oczekiwane: f.py:1 a
# oczekiwane: 1
```

`view --cli` rysuje kolorową tabelę (kody ANSI) — dobra dla człowieka; do dalszej obróbki parsuj JSON.

### Przepis 4: argumenty programu i raport HTML

```bash przepis
printf 'import sys\nprint("argumenty:", sys.argv[1:])\ns = sum(i * i for i in range(2_000_000))\n' > arg.py
scalene run -o arg.json arg.py --- --rok 2026 2>/dev/null | grep argumenty
scalene view --standalone arg.json
test -s scalene-profile.html && echo "raport HTML gotowy"
# oczekiwane: argumenty: ['--rok', '2026']
# oczekiwane: raport HTML gotowy
```

`--standalone` zapisuje jeden plik HTML z wbudowanymi zasobami (ok. 1,8 MB) do przekazania dalej;
`--html` — lżejszy plik obok profilu.

### Przepis 5: kod z biblioteką innego środowiska

```bash przepis
printf 'import numpy as np\na = np.random.rand(1500, 1500)\nb = a @ a\nprint(b.shape)\n' > np_prog.py
PYTHONPATH=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/lib/python3.13/site-packages \
  scalene run --cpu-only -o np.json np_prog.py 2>/dev/null | grep -o '(1500, 1500)'
python3 -c "import json; d=json.load(open('np.json')); print('profil ma', len(d['files']), 'plik')"
# oczekiwane: (1500, 1500)
# oczekiwane: profil ma 1 plik
```

Bez `PYTHONPATH` skrypt kończy się `ModuleNotFoundError: numpy`, bo działa na interpreterze środowiska
scalene. Przy wielowątkowym BLAS czas natywny bywa przypisany sąsiednim wierszom — oceniaj go dla
funkcji (`--funkcje`), nie pojedynczego wiersza.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` w profilowanym programie | interpreter środowiska scalene | `PYTHONPATH` z site-packages środowiska lub projektu (3.13) |
| `scalene view` nic nie pokazuje, próbuje przeglądarki | widok domyślny to przeglądarka | `scalene view --cli`, `--html`, `--standalone` |
| tabela w logu pełna `^[[32m` | `view --cli` koloruje | parsuj JSON albo `scripts/scalene-wiersze.py` |
| argumenty trafiają do scalene, nie do programu | brak separatora | `prog.py --- argumenty` |
| `scalene-profile.json` w repozytorium | domyślna nazwa w katalogu bieżącym | `-o $TMPDIR/profil.json` |
| natywny% przy wierszu, który nic nie liczy | wątki biblioteki natywnej (BLAS) | oceniaj funkcje, porównaj z `py-spy -n` |
| program wolniejszy pod profilerem | pomiar pamięci własnym alokatorem | `--cpu-only` do pomiaru czasu |
| puste kolumny GPU | serwer bez GPU | ignoruj |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/scalene-wiersze.py` | po `scalene run -o profil.json`: tabela najcięższych wierszy (albo funkcji, `--funkcje`) z czasem Python/natywny/system, MB i kopiowaniem, bez kodów ANSI |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scalene` · danaco-id-0865 · plik `SKILL.md`
