---
skill: python-awatar-latentsync
danaco-id: danaco-id-1158
program: python-awatar-latentsync
plik: references/cost-and-quality.md
temat: "LatentSync: liczenie czasu przebiegu, dobór kroków dyfuzji i deepcache, praca w tle, przygotowanie wejścia"
---

# Koszt i jakość w LatentSync

## Kiedy czytać ten plik

Sięgnij po ten plik przed uruchomieniem przebiegu dłuższego niż jedna sekunda, gdy trzeba oszacować czas,
wybrać liczbę kroków albo przygotować wejście tak, żeby nie tracić minut na przebieg, który padnie na wejściu.

## Skąd się bierze czas

Dla każdej klatki model wykonuje `--inference_steps` przejść przez sieć UNet, a klatek jest 25 na sekundę.
Czas ≈ klatki × kroki × koszt jednego przejścia, ok. 3 s na CPU przy obciążeniu serwera 13–15 (pomiary
10.10.2026: 20 klatek × 2 kroki → 236 s; 02.10.2026: 50 klatek × 5 kroków → 565 s).

| Ujęcie | Kroki | Szacunek czasu |
|---|---|---|
| 1 s (25 klatek) | 2 | ok. 3–4 minuty |
| 1 s | 5 | ok. 5–9 minut |
| 3 s | 5 | ok. 15–25 minut |
| 5 s | 5 | ok. 25–40 minut |

Wartości orientacyjne; dolna granica to serwer mało obciążony. Przy `--guidance_scale` powyżej 1,0 czas rośnie
mniej więcej dwukrotnie, dlatego skrypt paczki ustawia 1,0.

## Regulatory

- `--inference_steps`: 2 wystarcza do testu koncepcji i do oceny zgrania; 5 to minimum do oddania; powyżej
  10 zysk jest mały, a czas rośnie liniowo.
- `--enable_deepcache`: skraca czas przy drobnej utracie szczegółów; włączony zawsze w skrypcie paczki.
- `--seed`: stały seed daje powtarzalny wynik, więc po zmianie tylko kroków można porównać wersje.
- Rozdzielczość wejścia: wynik ma rozmiar filmu; film 1080×1920 i 540×960 zmieniają czas ok. 2-krotnie.
  Do prób zmniejsz film, zachowując twarz większą niż ok. 100 px (zbyt mała kończy się „Face not detected”): film pionowy 1080×1920 do 540×960 — `ffmpeg -i film.mp4 -vf scale=540:-2 -c:v libx264 -an film-maly.mp4`.

## Przygotowanie wejścia

1. **Film**: jedna ciągła twarz bez cięć, 25 kl/s, bez ścieżki dźwiękowej (`-an`), przycięty do długości nagrania.
2. **Dźwięk**: WAV mono 16 kHz, długość równa długości filmu: `ffmpeg -i glos.mp3 -ar 16000 -ac 1 glos.wav`.
3. **Kontrola długości**: `ffprobe -v error -show_entries format=duration -of csv=p=0 plik` dla obu plików;
   różnica większa niż 0,1 s to najczęściej zmarnowany przebieg.
4. **Odsłuch i kadr**: odtwórz nagranie i obejrzyj jedną klatkę filmu, zanim zaczniesz liczyć.

## Praca w tle

```bash
LIMIT_S=3600 KROKI=5 bash $SKILL_DIR/scripts/latentsync.sh film.mp4 glos.wav wynik.mp4 > latentsync.log 2>&1 &
```

Skrypt ma `timeout` i sprzątanie przez `trap`, więc proces nie zostaje po sesji. Postęp widać w dzienniku
(`Sample frames`). Przerwany przebieg zostawia katalog `latentsync-*` w `$TMPDIR`; usuń go przez `rm`.

## Awaria: objaw i przyczyna

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError` przy `temp/` | uruchomienie z katalogu programu | `latentsync.sh` albo `cp -rs` do własnego katalogu |
| błąd detekcji twarzy | twarz zasłonięta, profil, cięcie w filmie | ujęcie z jedną ciągłą twarzą en face |
| wynik krótszy niż nagranie | film krótszy niż dźwięk | przytnij dźwięk albo przedłuż ujęcie |
| przebieg ginie bez wyniku | `timeout` albo brak pamięci (szczyt 22 GB) | większy `LIMIT_S`, jeden przebieg naraz |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-latentsync` · danaco-id-1158 · plik `references/cost-and-quality.md`
