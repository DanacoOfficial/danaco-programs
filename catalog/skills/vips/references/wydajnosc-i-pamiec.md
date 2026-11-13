---
skill: vips
danaco-id: danaco-id-0997
program: vips
plik: references/wydajnosc-i-pamiec.md
temat: "vips: pomiary, pamięć i pliki tymczasowe"
---

# vips: pomiary, pamięć i pliki tymczasowe

Kiedy czytać ten plik: planujesz wsad tysięcy zdjęć albo obróbkę bardzo dużego obrazu, wybierasz
format i wysiłek kodera pod czas, albo obraz wyczerpuje miejsce w `$TMPDIR`.

## Konwersje jednego zdjęcia (1920×3417, 2,1 MB, 10.10.2026)

Serwer był obciążony przez innych agentów (średnie obciążenie 240 na 32 rdzeniach), więc czasy są
2–3× wyższe niż na wolnym serwerze (pomiar 29.09.2026 w nawiasie). Rozmiary i pamięć są stałe.

| Wyjście | Rozmiar | Czas | RAM |
|---|---|---|---|
| `w.jpg[Q=80]` | 2 020 964 B | 2,48 s (0,11 s) | 100 MB |
| `w.webp[Q=80]` | 1 724 944 B | 2,44 s (0,83 s) | 152 MB |
| `w.avif[Q=50]` | 968 798 B | 4,65 s (0,81 s) | 371 MB |
| `w.avif[Q=50,effort=2]` | 1 014 511 B | 4,17 s (0,26 s) | 285 MB |
| `w.jxl[Q=80]` | 1 220 721 B | 4,17 s (0,73 s) | 440 MB |
| `w.png` | 17 716 946 B | 1,69 s (0,51 s) | 110 MB |

AVIF daje najmniejszy plik na zdjęciach; `effort=2` przyspiesza go kosztem 5% rozmiaru. PNG nie
nadaje się do zdjęć.

## Duży obraz (7680×10251, 78 Mpx, JPEG 36,5 MB)

| Operacja | vips | ImageMagick |
|---|---|---|
| miniatura 800 px (`vipsthumbnail` / `magick -thumbnail`) | 0,48 s, 128 MB | 1,56 s, 549 MB |
| obrót o 90° (`vips rot` / `magick -rotate 90`) | 2,90 s, 515 MB | 4,22 s, 932 MB |
| kafelki DeepZoom zdjęcia 1920×3417 (`dzsave`) | 1,25 s, 105 MB | — |

`vipsthumbnail` jest najtańszy, bo JPEG zmniejsza już podczas dekodowania (`shrink`). `resize` wymaga
mnożnika; do rozmiaru w pikselach używaj `thumbnail`.

## Wsad: 20 zdjęć 1920 px → WebP 800 px Q80

| Sposób | Czas |
|---|---|
| `vipsthumbnail` w pętli, proces na zdjęcie | 7,0 s |
| `scripts/miniatury-wsad.sh` (8 procesów, `VIPS_CONCURRENCY=1`) | 0,8–1,1 s |
| `sharp -i 'we/*.jpg'` (jeden proces Node) | 2,8 s |
| `magick` w pętli | 14,3 s |

Wyniki mają praktycznie tę samą jakość (PSNR wobec wzorca 36,8–37,4 dB) i rozmiar (964–1020 KB).
Na współdzielonym serwerze nie przekraczaj 8–16 procesów i dodaj `nice -n 10`.

## Pliki tymczasowe i pamięć

- Operacje z dostępem losowym na formatach bez kafelków (np. `vips rot` na dużym PNG) dekompresują
  obraz na dysk, gdy jest większy niż `VIPS_DISC_THRESHOLD`. Plik anonimowy (`O_TMPFILE`) powstaje
  w `$TMPDIR` (`/danaco-nexus/danaco-cache/accounts/$USER/tmp`) i znika po zakończeniu; przy bardzo
  dużych obrazach sprawdź `df -h "$TMPDIR"`.
- `vipsthumbnail` czyta sekwencyjnie i nie tworzy pliku tymczasowego.
- Pamięć podręczna operacji jest tylko w procesie (`--vips-cache-max-memory`); trwałego cache brak.
- Obraz używany wielokrotnie zapisz raz do `.v` (natywny, nieskompresowany: 4000×3000×3 = 36 MB)
  albo kafelkowego TIFF i dalej czytaj z niego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `.` · danaco-id-0997 · plik `references/wydajnosc-i-pamiec.md`
