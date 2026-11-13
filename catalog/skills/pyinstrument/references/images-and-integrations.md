---
skill: pyinstrument
danaco-id: danaco-id-0830
program: pyinstrument
plik: references/images-and-integrations.md
temat: "Typowe obrazy w profilu, opcje, asyncio, Flask, pytest, wzorzec N+1, porównanie przed i po"
---

# Obrazy w profilu i integracje

## Kiedy czytać ten plik

Sięgnij tu, gdy trzeba zinterpretować nietypowy profil, potrzebujesz opcji spoza przepisów, profilujesz
kod asynchroniczny, pojedyncze żądanie aplikacji WWW albo wolny test, albo dokumentujesz efekt
optymalizacji.

## Typowe obrazy w drzewie

| Obraz | Znaczenie | Kierunek poprawki |
|---|---|---|
| duży `sleep`, `recv`, `read`, `epoll.poll`; `CPU time` dużo mniejszy niż `Duration` | program czeka | równoległość (asyncio, wątki), mniej zapytań, pamięć podręczna |
| wiele `execute`, `fetchone`, `request` pod pętlą | zapytania N+1 | złączenie, zapytanie zbiorcze |
| `json.dumps`, `re.sub`, formatowanie w pętli na setkach tysięcy elementów | koszt na element | prostsze operacje, prekompilacja, obliczenie raz |
| duże `<module>` bibliotek na starcie (pytest ok. 0,46 s, numpy ok. 0,1 s) | koszt importu | leniwe importy w CLI; nie mieszaj startu z pomiarem pracy |
| duże `[self]` przy wywołaniu biblioteki natywnej | praca w C (numpy, BLAS) | algorytm, rozmiar danych, `scalene` |
| jedna funkcja z dużym `[self]` w czystym Pythonie | pętla interpretowana | wektoryzacja, lepsze struktury danych, `mypyc` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `pyinstrument skrypt.py [arg]`, `-m MODUŁ`, `-c 'KOD'`, `--from-path` | co uruchomić |
| `-o, --outfile PLIK` | zapis; format z rozszerzenia (`.html`, `.json`, `.pyisession`) |
| `-r, --renderer` | `text`, `html`, `json`, `speedscope`, `pyisession`, `pstats` |
| `-p, --render-option` | np. `time=percent_of_total`, `flat=true`, `processor_options.filter_threshold=0` |
| `-t, --timeline` | oś czasu: kolejność wywołań bez łączenia powtórzeń |
| `--hide`, `--hide-regex`, `--show`, `--show-regex`, `--show-all` | widoczność ramek |
| `--load PLIK`, `--load-prev ID` | ponowne otwarcie sesji |
| `-i, --interval SEK` | odstęp próbkowania (domyślnie ok. 0,001) |
| `--use-timing-thread` | osobny wątek taktujący |

## Wolne testy

```bash
pyinstrument -m pytest -q tests/test_x.py::test_wolny --show '*/moj_pakiet/*'
```

Przy krótkich testach dominuje start pytest; profiluj pojedynczy wolny test.

## Kod asynchroniczny

Z wiersza poleceń czas czekania ląduje w pętli zdarzeń (`epoll.poll`). API przypisuje go korutynie:

```python
from pyinstrument import Profiler

p = Profiler(async_mode="enabled")
with p:
    await asyncio.gather(*(pobierz(i) for i in range(5)))
print(p.output_text())
```

W próbie z 29.09.2026: `0.200 pobierz` → `sleep` → `[await]` zamiast anonimowego `epoll.poll`.

## Jedno żądanie aplikacji Flask

```python
@app.before_request
def start():
    if request.args.get("profil"):
        g.p = Profiler()
        g.p.start()

@app.after_request
def stop(odpowiedz):
    if getattr(g, "p", None):
        g.p.stop()
        open("endpoint.html", "w").write(g.p.output_html())
    return odpowiedz
```

Profil włącza `?profil=1`, więc zwykłe żądania nie ponoszą kosztu. Na produkcji tylko dla zaufanych
użytkowników — raport ujawnia strukturę kodu.

## Wzorzec N+1

20 000 faktur, dla każdej osobne zapytanie o klienta, wobec jednego złączenia (SQLite w pamięci):
`po_jednym` 0,034 s (z tego 0,022 s w `Connection.execute`), `jednym_zapytaniem` 0,008 s. Przy bazie
przez sieć każde wywołanie dokłada opóźnienie i ten sam wzorzec zajmuje minuty.

## Porównanie przed i po

```bash
pyinstrument -o przed.pyisession raport.py
pyinstrument -o po.pyisession raport_po.py
pyinstrument --load przed.pyisession -p time=percent_of_total
pyinstrument --load po.pyisession -p time=percent_of_total
hyperfine -w 1 -r 5 'python3 raport.py' 'python3 raport_po.py'
```

W próbie z 29.09.2026 zamiana `re.sub` na `split`/`join` i `json.dumps` na f-string dała 496 ms →
386 ms (1,29×); czekanie 0,3 s zostało, więc całość spadła mniej niż czas procesora. Zmiana formatu
podpisu zmienia wartości skrótów — to decyzja o zgodności danych, nie tylko optymalizacja.

## Narzut

Skrypt próbny: bez profilera 0,54 s, z pyinstrument ok. 0,69 s, rozkład czasów zgodny z rzeczywistością.
`cProfile` na tym samym: 0,79 s, a funkcja wołana 60 000 razy zawyżona prawie dwukrotnie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyinstrument` · danaco-id-0830 · plik `references/images-and-integrations.md`
