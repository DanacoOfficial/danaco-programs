---
name: uvq
description: "Ocenia jakość wideo bez pliku wzorcowego modelem Google UVQ (1.5 domyślnie, 1.0 z ocenami cząstkowymi kompresji, treści i zniekształceń) na CPU: jedna liczba w skali 1–5 jak średnia ocena widzów, oceny próbek klatek, wsad listy plików do CSV. Używaj zawsze, gdy pada „oceń jakość filmu”, „czy ten materiał nadaje się do publikacji”, „który wariant kodowania wygląda lepiej”, „dobierz CRF bez oryginału”, „sprawdź nagranie od klienta”, „znajdź słabe fragmenty”, a także gdy nie ma oryginału do porównania VMAF."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, środowisko python-wideo); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1262
  program: uvq
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "UVQ 1.5 i 1.0 (google/uvq, PyTorch)"
---

# uvq — jakość wideo bez wzorca

`uvq` to nakładka na `uvq_inference.py` z repozytorium Google UVQ
(`/danaco-nexus/danaco-programs/wideo/uvq/program`), uruchamiana interpreterem środowiska
`python-wideo` (torch CPU). Model ogląda sam film — bez oryginału — i przewiduje średnią ocenę widzów
(MOS) w skali 1–5. Wagi obu wersji leżą w katalogu programu, nic nie jest pobierane.

## Kiedy uvq, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jakość materiału bez oryginału (od klienta, z telefonu, z sieci) | `uvq` |
| wybór między wariantami kodowania tej samej treści | `uvq` (porównanie wariantów), przy oryginale także VMAF |
| wierność kopii względem oryginału | `ffmpeg-quality-metrics` (VMAF, SSIM, PSNR) |
| automatyczny dobór parametrów AV1 pod VMAF | `ab-av1`, `av1an --target-quality` |
| szum, nieostrość, drgania w nagraniu | `uvq --model_version 1.0` (ocena `distortion`) |

## Wywołanie

```bash
uvq film.mp4                                   # UVQ 1.5, jedna liczba
uvq film.mp4 --output_all_stats                # JSON: ocena, oceny próbek, indeksy klatek
uvq film.mp4 --model_version 1.0 --output_all_stats   # oceny cząstkowe
uvq lista.txt --output wyniki.csv              # wsad: ścieżka w wierszu, wynik nazwa,ocena
```

| Opcja | Działanie |
|---|---|
| `--model_version 1.5` (domyślnie) albo `1.0` | wersja modelu; 1.0 daje `compression`, `content`, `distortion` |
| `--fps N` | (1.5) próbki na sekundę, domyślnie 1; `-1` — każda klatka |
| `--output_all_stats` | pełny JSON na wyjściu (pomijane we wsadzie) |
| `--output PLIK` | wymagane przy liście `.txt`; wynik `nazwa_pliku,ocena` |
| `--transpose` | obraca film przed oceną (materiał pionowy) |
| `--device cpu` | jedyna sensowna wartość na tym serwerze (bez GPU) |

Ustaw `OMP_NUM_THREADS` (8 wystarcza); bez tego torch zajmuje wszystkie rdzenie współdzielonego serwera.
Komunikaty postępu idą na stderr — w skryptach odcinaj je `2>/dev/null` i bierz ostatni wiersz stdout.

## Przepisy

### Ocena dwóch wersji tej samej treści

```bash przepis
# limit: 300
ffmpeg -v error -f lavfi -i testsrc2=size=1280x720:rate=25:duration=5 -c:v libx264 -crf 18 -pix_fmt yuv420p dobry.mp4
ffmpeg -v error -i dobry.mp4 -vf scale=160:90,scale=1280:720 -c:v libx264 -crf 45 zly.mp4
a=$(OMP_NUM_THREADS=8 uvq dobry.mp4 2>/dev/null | tail -1)
b=$(OMP_NUM_THREADS=8 uvq zly.mp4 2>/dev/null | tail -1)
python3 -c "print('dobry lepszy' if $a > $b + 0.5 else 'brak roznicy', round($a,2), round($b,2))"
# oczekiwane: dobry lepszy
```

Pomiar 10.10.2026: 3,13 wobec 1,89, ok. 12–28 s na film 5 s.

### Oceny cząstkowe UVQ 1.0 — szum, którego 1.5 nie widzi

```bash przepis
# limit: 300
ffmpeg -v error -f lavfi -i "testsrc2=size=1280x720:rate=25:duration=5,noise=alls=40:allf=t" -c:v libx264 -crf 18 -pix_fmt yuv420p szum.mp4
OMP_NUM_THREADS=8 uvq szum.mp4 --model_version 1.0 --output_all_stats 2>/dev/null | tail -1 > szum.json
python3 -c "import json; d=json.load(open('szum.json')); print('distortion', 'niski' if d['distortion'] < 2 else 'wysoki')"
# oczekiwane: distortion niski
```

UVQ 1.5 dał temu materiałowi 3,33 (więcej niż czystemu), a `distortion` z 1.0 — 1,43. Materiał
z kamer i nagrania przy słabym świetle oceniaj obiema wersjami.

### Ranking CRF bez oryginału

```bash przepis
# limit: 400
ffmpeg -v error -f lavfi -i testsrc2=size=1280x720:rate=25:duration=5 -c:v libx264 -crf 12 -pix_fmt yuv420p zrodlo.mp4
sh "$SKILL_DIR/scripts/ranking-wariantow.sh" zrodlo.mp4 warianty 20 51 > ranking.csv
cat ranking.csv
python3 -c "import csv; r=list(csv.DictReader(open('ranking.csv'))); print('spadek' if float(r[0]['uvq']) > float(r[-1]['uvq']) + 0.5 else 'brak')"
# oczekiwane: crf,rozmiar_bajtow,uvq
# oczekiwane: spadek
```

Na tej treści: CRF 20 — 3,09, CRF 35 — 2,74, CRF 51 — 2,18. Wybieraj najmniejszy plik, którego ocena
nie spada o więcej niż 0,1 wobec najlepszego wariantu.

### Wsad katalogu do CSV

```bash przepis
# limit: 300
ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=25:duration=3 -c:v libx264 -pix_fmt yuv420p a.mp4
ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=25:duration=3 -c:v libx264 -crf 50 -pix_fmt yuv420p b.mp4
realpath a.mp4 b.mp4 > lista.txt
OMP_NUM_THREADS=8 uvq lista.txt --output wyniki.csv > /dev/null 2>&1
cut -d, -f1 wyniki.csv
# oczekiwane: a.mp4
# oczekiwane: b.mp4
```

We wsadzie `--output_all_stats` jest pomijane, a wynik zawiera nazwę pliku bez katalogu — pliki
o tej samej nazwie z różnych katalogów rozróżnisz po kolejności listy.

### Najsłabsze fragmenty filmu

```bash przepis
# limit: 300
ffmpeg -v error -f lavfi -i testsrc2=size=1280x720:rate=25:duration=4 -f lavfi -i testsrc2=size=1280x720:rate=25:duration=4 -filter_complex "[1]scale=96:54,scale=1280:720[z];[0][z]concat=n=2:v=1[v]" -map "[v]" -c:v libx264 -crf 18 -pix_fmt yuv420p film.mp4
OMP_NUM_THREADS=8 uvq film.mp4 --output_all_stats 2>/dev/null | python3 "$SKILL_DIR/scripts/najslabsze-fragmenty.py" --fps-zrodla 25 --prog 2.5
# oczekiwane: ocena_filmu
# oczekiwane: 7.00 s
```

Ocena próbki uwzględnia sąsiedztwo, więc granica bywa przesunięta o 1–2 s — obejrzyj klatkę w tym miejscu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer obciążony do 100 % | torch bierze wszystkie rdzenie | `OMP_NUM_THREADS=8`, `nice -n 10` |
| porównanie filmów o różnej treści nic nie mówi | ocena zależy od treści | porównuj warianty tej samej treści |
| szum i nieostrość z wysoką oceną | UVQ 1.5 słabo je karze | `--model_version 1.0`, pole `distortion` |
| wynik długiego filmu po kilku minutach | `--fps -1` ocenia każdą klatkę | domyślne `--fps 1` albo 2 |
| `Error: --output must be specified when input is a .txt file list.` (kod 0) | lista `.txt` bez `--output`; kod wyjścia nie sygnalizuje błędu | dodaj `--output wyniki.csv`, w skrypcie sprawdzaj istnienie pliku wyniku |
| pionowy film z zaniżoną oceną | model uczony na obrazie poziomym | `--transpose` (pionowa próbka: 3,13 bez, 3,51 z obrotem) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/interpretacja-wynikow.md` | gdy liczbę trzeba zamienić na decyzję, porównać wersje 1.5 i 1.0 albo odczytać oceny cząstkowe i próbki klatek |
| `references/metryki-z-wzorcem.md` | gdy istnieje oryginał i trzeba wybrać lub połączyć UVQ z VMAF, SSIM albo PSNR |
| `scripts/ranking-wariantow.sh` | gdy trzeba dobrać CRF: koduje warianty, ocenia je i wypisuje CSV z rozmiarem i oceną |
| `scripts/najslabsze-fragmenty.py` | gdy trzeba wskazać sekundy filmu o najniższej ocenie z wyniku `--output_all_stats` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvq` · danaco-id-1262 · plik `SKILL.md`
