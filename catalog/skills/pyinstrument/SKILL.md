---
name: pyinstrument
description: "Profiluje program w Pythonie próbkowaniem (pyinstrument 5.1.3): drzewo wywołań z czasem zegarowym, także czekaniem na sieć, dysk i sleep, z ukrytymi ramkami bibliotek; raport tekstowy, HTML, JSON, speedscope, pstats, oś czasu (-t), zapis i ponowne otwarcie sesji, API Profiler do profilowania fragmentu kodu, żądania albo korutyn. Używaj zawsze, gdy pada „skrypt Pythona działa za wolno”, „gdzie program traci czas”, „sprofiluj”, „wolny test”, „wolny endpoint”, przed każdą optymalizacją i do porównania wersji przed i po zmianie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0830
  program: pyinstrument
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "5.1.3"
---

# pyinstrument

Uruchamia skrypt, moduł albo fragment kodu i co ok. 1 ms zapisuje stos wywołań. Raport to drzewo:
liczba po lewej to czas zegarowy całego poddrzewa, `[self]` czas w samej funkcji, `[N frames hidden]`
ukryte ramki bibliotek. Duża różnica `Duration` i `CPU time` w nagłówku oznacza czekanie (sieć, dysk,
`sleep`) — wtedy optymalizacja pętli nic nie da.

## 1. Kiedy pyinstrument, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| dlaczego skrypt, zadanie, test albo endpoint jest wolny | `pyinstrument` |
| proces już działający, bez restartu | `py-spy`, `austin` |
| CPU i pamięć linia po linii, Python a kod natywny | `scalene` |
| alokacje i wycieki pamięci | `memray` |
| liczba wywołań każdej funkcji | `python3 -m cProfile` (duży narzut, czasy zawyżone) |
| ile trwa cały program, z rozrzutem | `hyperfine` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pyinstrument` (skrypt) → `kod/narzedzia/python-analiza-kodu/srodowisko` |
| wersja | `pyinstrument 5.1.3, on Python 3.13.15` |
| interpreter z API | `/danaco-nexus/danaco-programs/code/narzedzia/python-analiza-kodu/srodowisko/bin/python` |
| sesje | każdy przebieg zapisuje `$XDG_DATA_HOME/pyinstrument/reports/<data>.pyisession` (`/danaco-nexus/danaco-cache/accounts/<konto>/local/share/…`) |

Profilowany skrypt działa w interpreterze środowiska `python-analiza-kodu`. Pakiety innego
środowiska albo projektu (ten sam Python 3.13) dołącz przez `PYTHONPATH=…/site-packages`
(przepis „pakiety z innego środowiska serwera”); bez tego `ModuleNotFoundError`.

## 3. Zasady pracy

1. Najpierw profil, potem optymalizacja — i tylko tam, gdzie profil pokazuje czas.
2. Profiluj na danych realnej wielkości; na trzech rekordach dominuje start interpretera i importy.
3. Raporty (`-o`) zapisuj w projekcie albo w `$TMPDIR`; HTML ma ok. 100–130 KB i jest samodzielny.
4. Ten sam profil w innych widokach bez ponownego uruchamiania: `--load plik.pyisession` albo
   `--load-prev ID` z opcjami `-p time=percent_of_total`, `-p flat=true`, `-t` (oś czasu).
5. Ramki bibliotek: `--show '*/moj_pakiet/*'` (np. pod pytest), `--show-all`; krótkie funkcje:
   gęstsze próbkowanie `-i 0.0001`, długie zadania: rzadsze `-i 0.01` (mniej pamięci).
6. Wynik zmiany potwierdzaj liczbą (`hyperfine`) i testami: profil mówi „gdzie”, pomiar „ile”.
7. Katalog sesji rośnie z każdym przebiegiem — okresowo usuń stare pliki `.pyisession`.

## 4. Przepisy

### Profil skryptu w terminalu

```bash przepis
cp "$SKILL_DIR/assets/raport.py" .
pyinstrument raport.py > profil.txt 2>&1
grep -E 'czekaj_na_api|sleep|podpis|dumps|frames hidden' profil.txt | sed 's/^[^a-zA-Z\[]*//' | sort -u
# oczekiwane: czekaj_na_api  raport.py
# oczekiwane: sleep  <built-in>
# oczekiwane: dumps  json/__init__.py
# oczekiwane: frames hidden
```

`assets/raport.py`: 60 000 rekordów, normalizacja wyrażeniem regularnym, podpis SHA-256 z
`json.dumps`, symulowane czekanie na API 0,3 s. W próbie z 10.10.2026: 0,30 s czekania, 0,27 s
`podpis` (z tego 0,19 s `json.dumps`), 0,11 s `normalizuj`.

### Zapis sesji i inne widoki bez ponownego uruchamiania

```bash przepis
cp "$SKILL_DIR/assets/raport.py" .
pyinstrument -o sesja.pyisession raport.py > /dev/null
pyinstrument --load sesja.pyisession -p time=percent_of_total > procenty.txt
grep -c '%' procenty.txt
pyinstrument --load sesja.pyisession -p flat=true > plaski.txt; grep -E 'sleep' plaski.txt
# oczekiwane: sleep  <built-in>
```

Widok płaski (`flat=true`) sumuje czas funkcji niezależnie od miejsca wywołania — lista najdroższych
funkcji w ogóle.

### Raport HTML i JSON

```bash przepis
cp "$SKILL_DIR/assets/raport.py" .
pyinstrument -r html -o profil.html raport.py > /dev/null
pyinstrument -r json -o profil.json raport.py > /dev/null
python3 -c "import json; d = json.load(open('profil.json')); print(sorted(d)); print('html:', open('profil.html').read(15))"
# oczekiwane: 'cpu_time', 'duration'
# oczekiwane: 'root_frame'
# oczekiwane: html: <!DOCTYPE html>
```

Inne formaty: `-r speedscope` (wykres płomieniowy w speedscope.app), `-r pstats` (snakeviz).

### Pakiety z innego środowiska serwera

```bash przepis
printf 'import peewee\nprint("peewee", peewee.__version__)\n' > pw.py
pyinstrument pw.py > blad.txt 2>&1 || true
grep -o "No module named 'peewee'" blad.txt
PYTHONPATH=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/lib/python3.13/site-packages pyinstrument pw.py 2>&1 | grep '^peewee'
# oczekiwane: No module named 'peewee'
# oczekiwane: peewee 4.5.1
```

### Profil fragmentu programu przez API

```bash przepis
cat > fragment.py <<'EOF'
from pyinstrument import Profiler

def kwadraty(n):
    return sum(i * i for i in range(n))

p = Profiler(interval=0.0005)
with p:
    kwadraty(400000)
print(p.output_text(unicode=False, color=False))
EOF
/danaco-nexus/danaco-programs/code/narzedzia/python-analiza-kodu/srodowisko/bin/python fragment.py | grep -E 'Profile at|kwadraty'
# oczekiwane: /fragment.py:7
# oczekiwane: kwadraty  fragment.py:3
```

API profiluje tylko wybrany fragment (jedno żądanie, jedną operację), a nie start programu. Dla
asyncio `Profiler(async_mode="enabled")` przypisuje czekanie korutynie, która czekała; wzorce dla
Flask, asyncio i pytest: `references/images-and-integrations.md`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` | skrypt działa w środowisku `python-analiza-kodu` | `PYTHONPATH=…/site-packages` środowiska docelowego |
| głównie `sleep`, `recv`, `read`, `epoll.poll` | program czeka | mniej zapytań, równoległość, pamięć podręczna — nie pętle |
| duże `[self]` przy wywołaniu numpy | praca w kodzie C | `scalene`, zmiana algorytmu |
| wszystko w ukrytych ramkach (pytest, frameworki) | domyślne ukrywanie bibliotek | `--show '*/moj_pakiet/*'`, `--show-all` |
| funkcje niewidoczne, mało próbek | program krótszy niż kilka ms | `-i 0.0001` albo powtórz operację |
| `ImportError: from pyinstrument import Profiler` | inny interpreter niż środowisko pyinstrument | interpreter z sekcji „Instalacja na serwerze” |
| proces produkcyjny nie może być zrestartowany | pyinstrument sam uruchamia program | `py-spy dump --pid`, `austin -p PID` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/raport.py` | skrypt próbny z czekaniem, `json.dumps` i wyrażeniem regularnym (przepisy od „profil skryptu w terminalu” do „raport HTML i JSON”) |
| `references/images-and-integrations.md` | typowe obrazy w profilu i kierunki poprawki, wszystkie opcje, asyncio, Flask, pytest, wzorzec N+1, porównanie przed i po z `hyperfine` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyinstrument` · danaco-id-0830 · plik `SKILL.md`
