---
skill: ocrmypdf
danaco-id: danaco-id-0423
program: ocrmypdf
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy OCR skanów i jak je naprawić"
---

# Błędy typowe agenta przy OCR skanów

Kiedy czytać ten plik: gdy wynik OCR „zapisał się”, a nie masz dowodu, że jest dobry.

| Co agent robi | Dlaczego to błąd | Co zamiast |
|---|---|---|
| Uznaje OCR za udany, bo `ocrmypdf` zwrócił kod 0 | Strona prawie pusta albo z bełkotem też kończy się kodem 0 (w pomiarze strona obrócona o 4° i blada: 0 znaków, kod 0, CER 100 %) | Po każdym przebiegu `scripts/ocena-stron.py` na pliku `--sidecar` i `pdftotext` na stronie podejrzanej |
| Włącza `--deskew --clean --oversample 300` na całej partii „dla pewności" | Przy lekkim przekrzywieniu nie poprawia, a wydłuża pracę do sześciu razy (pomiar 01.10.2026) | Szybki przebieg bez ulepszeń, potem tylko słabe strony drugim silnikiem |
| Zostaje przy Tesseract, bo „to jest ocrmypdf" | Na słabych skanach Tesseract przegrywa wielokrotnie (`references/pomiar-silnikow.md`) | Silnik wybierasz z pomiaru na własnych stronach, nie z nazwy programu |
| Puszcza `ocr-vlm` na setki stron | Około 2 minut na stronę przy obciążonym serwerze i ryzyko zmyślonego zdania | `ocr-vlm` tylko na pojedyncze wycinki: pismo odręczne, jedna data, jedna kwota |
| Ponawia OCR na pliku z tekstem i dostaje kod 6 | Program nie dubluje warstwy tekstu | `--skip-text` (mieszane), `--redo-ocr` (wymiana warstwy), `--force-ocr` (od zera) |
| Pomija `-l pol` albo daje `-l eng` | „Łódź" staje się „£6dz", „ł" — „t" | Zawsze `-l pol` lub `-l pol+eng` |
| Ocenia jakość „na oko" po kilku zdaniach | Błąd siedzi w kwotach, numerach kont, NIP, datach | Wyrażenia regularne na pola krytyczne i drugi silnik na tych liniach |
| Uruchamia `--jobs` równe liczbie rdzeni obok innych zadań | Serwer jest współdzielony; strony Tesseract skalują się, ale modele paddleocr i ocr-vlm ładują się przy każdym wywołaniu | `--jobs 4` dla Tesseract, `--jobs 1` z wtyczką paddleocr |
| Wynik drugiego silnika wkleja jako osobny plik tekstu obok PDF | PDF zostaje z warstwą Tesseract, więc wyszukiwanie w PDF daje stare błędy | Wtyczka `scripts/silnik-paddleocr.py`: nowa warstwa wraca do PDF/A |
| Rozdziela strony sidecara przez `split('\f')` i zakłada, że ostatnia pusta pozycja to nadmiar | Pusta ostatnia strona skanu nie ma własnego separatora, strony „znikają" z oceny | Znaj liczbę stron z `pdfinfo` (`ocena-stron.py --stron N`) |
| Obraca strony przez `--rotate-pages` i nie czyta logu | Przy niskiej pewności strona zostaje nieobrócona, kod 0 | `grep 'confidence too low'` w logu; takie strony obróć (`pdfcpu rotate`) i powtórz |

## Wzór myślenia

Pytanie kontrolne przed oddaniem partii: „czy mam liczbę, która mówi, ile stron jest słabych, i dowód, że poprawiłem
właśnie te?" Jeśli odpowiedź to „kod 0 i pierwsze zdanie wygląda dobrze", partia nie jest sprawdzona.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `references/bledy-typowe-agenta.md`
