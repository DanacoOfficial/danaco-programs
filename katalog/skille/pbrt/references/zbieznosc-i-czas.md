---
skill: pbrt
danaco-id: danaco-id-0025
program: pbrt
plik: references/zbieznosc-i-czas.md
temat: "Ile próbek na piksel: pomiar szumu, czasu i progu jakości"
---

# Zbieżność renderu: próbki, szum i czas

## Kiedy czytać ten plik

Czytaj, gdy dobierasz liczbę próbek na piksel (`--spp`) do finału, szacujesz czas renderu w wyższej
rozdzielczości albo render ma „świetliki” i szum, którego nie usuwa wydłużenie renderu.

## Pomiar (01.10.2026)

Scena 480×360, `volpath`, sampler `halton`, `--nthreads 8`, wzorzec 1024 spp; błąd liczony
`pbrt-imgtool diff --metric MSE --reference r1024.exr rN.exr` i PSNR po konwersji do PNG.

| spp | Czas | MSE względem 1024 spp | PSNR (PNG) | Ocena wzrokowa |
|---|---|---|---|---|
| 4 | 0,37 s | 0,00294 | 23,4 dB | wyraźne ziarno — tylko kadrowanie i światło |
| 16 | 0,62 s | 0,00050 | 30,3 dB | szum w cieniach i na odbiciach — podgląd |
| 64 | 1,63 s | 0,000047 | 39,6 dB | czysto w 100% — typowy finał |
| 256 | 6,13 s | 0,0000056 | 46,5 dB | nieodróżnialne od wzorca |
| 1024 | 29,7 s | — | — | wzorzec |

## Wnioski

- Czas rośnie liniowo ze spp i z liczbą pikseli (powyżej narzutu startu około 0,3 s); błąd spada
  szybciej niż 1/spp dzięki samplerowi niskiej rozbieżności: 4× więcej próbek to 6–10× mniejsze MSE.
- Próg praktyczny: PSNR co najmniej 38–40 dB względem renderu 4× dłuższego — szum jest wtedy
  niewidoczny w 100%. Wyznacz spp na wycinku z najtrudniejszym fragmentem
  (`--cropwindow 0.4,0.7,0.5,0.9`), potem renderuj całość.
- Kaustyki przez szkło, małe źródła i wnętrza oświetlone przez okno potrzebują rzędu wielkości
  więcej próbek; zamiast podnosić spp spróbuj integratora `bdpt` albo `mlt`.
- Na serwerze nie ma odszumiacza dla pbrt (`imgtool denoise-optix` wymaga GPU NVIDIA); szum
  zmniejsza tylko spp. Gdy liczy się czas, a nie dokładność fizyczna, renderuj w Blenderze Cycles
  z odszumianiem.
- Pojedyncze bardzo jasne piksele usuwa `pbrt-imgtool convert --despike`, nie dłuższy render.

## Szacunek czasu finału

Zmierz czas renderu w małej rozdzielczości i niskim spp, potem przelicz liniowo: 1920×1080 to 36×
więcej pikseli niż 320×180, a 256 spp to 16× więcej próbek niż 16 spp. Uruchamiaj finał pod
`nice -n 10 timeout …` z `--nthreads` 4–8 i `--write-partial-images`, żeby długi render zostawiał
obraz częściowy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt` · danaco-id-0025 · plik `references/zbieznosc-i-czas.md`
