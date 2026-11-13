---
skill: python-awatar-latentsync
danaco-id: danaco-id-1158
program: python-awatar-latentsync
plik: references/synchronization-metrics.md
temat: "Ocena wyniku synchronizacji ust: kontrola wzrokowa, pomiar SyncNet, kryteria przyjęcia i porównanie z MuseTalk"
---

# Ocena synchronizacji ust

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba zdecydować, czy wynik nadaje się do oddania, albo porównać LatentSync z
MuseTalkiem na tym samym ujęciu.

## Kontrola wzrokowa (obowiązkowa)

Obejrzyj wynik na docelowym rozmiarze, trzy razy: z dźwiękiem, bez dźwięku (same usta) i klatka po klatce
przy głoskach p, b, m, w, f. Zapisz do oceny:

- zamknięcie warg przy p, b, m widoczne w tej samej klatce, w której słychać głoskę;
- brak migotania krawędzi obszaru ust i brody między klatkami;
- zgodność koloru i ziarna obszaru ust z resztą twarzy;
- brak „drugich ust” na brodzie przy szybkiej mowie.

Podgląd klatek: `ffmpeg -v error -i wynik.mp4 -vf "fps=8,crop=iw/2:ih/3:iw/4:ih/2,tile=4x2" -frames:v 1 arkusz.png`
(wycinek ust; dobierz `crop` do kadru).

## Pomiar SyncNet

W katalogu `/danaco-nexus/danaco-programs/video/awatary/syncnet/program` leży SyncNet; pomiary wykonano
2.10.2026 środowiskiem LatentSync (kopia dowiązań programu przez `cp -rs`, `run_pipeline.py --min_track 25`,
potem `run_syncnet.py`). Dla ujęcia demonstracyjnego:

| Wersja | Przesunięcie AV (klatki) | Odległość | Pewność |
|---|---|---|---|
| film oryginalny | 1 | 10,33 | 2,95 |
| ten sam film z obcym dźwiękiem | 13 | 11,88 | 2,34 |
| po LatentSync | 0 | 9,47 | 3,98 |

Kryteria przyjęcia: przesunięcie |AV| nie większe niż 1 klatka, pewność wyższa niż dla filmu z obcym dźwiękiem,
odległość niższa. Ostrość ust (wariancja Laplasjanu wycinka ust) wyniosła 80% oryginału; spadek poniżej 70% widać
na zbliżeniu i jest powodem do podniesienia liczby kroków.

## Porównanie z MuseTalkiem

| Kryterium | LatentSync | MuseTalk |
|---|---|---|
| czas na 1 s filmu | 3–9 minut | ok. 30 s |
| ostrość ust | wyższa | mniejsza, widoczne wygładzenie |
| ujęcie na zbliżeniu | tak | tylko przy dobrym świetle |
| wsad wielu ujęć | nieopłacalny | wsad w jednym YAML |
| dłuższy film | nie | tak |

Reguła: cały film przez `python-awatar-musetalk`, a 2–3 kluczowe ujęcia przez LatentSync; obie wersje jednego
ujęcia porównaj obok siebie i wybierz tę, w której usta nie rozpraszają.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-latentsync` · danaco-id-1158 · plik `references/synchronization-metrics.md`
