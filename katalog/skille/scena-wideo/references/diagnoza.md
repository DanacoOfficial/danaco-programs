---
skill: scena-wideo
danaco-id: danaco-id-1168
program: scena-wideo
plik: references/diagnoza.md
temat: "Diagnoza scena-wideo: objaw, przyczyna, naprawa, lista kontrolna i łączenie z innymi programami"
---

# Diagnoza i łączenie

## Kiedy czytać ten plik

Czytaj, gdy render kończy się błędem, film jest pusty lub czarny, nie zapętla się albo wymaga dalszej obróbki.

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program czeka i kończy się błędem po limicie | strona nie ustawia `window.gotowe = true` albo moduł się nie ładuje | konsola strony i błędy trafiają na stderr (`[strona]`, `[blad strony]`); sprawdź ścieżki importów |
| `[blad strony]` z `Failed to resolve module` | brak wpisu w importmapie albo zła ścieżka względna | importmapa z szablonu, ścieżki względne do katalogu HTML |
| czarny film, brak błędu | brak światła dla materiałów standardowych albo kamera w bryle | światło punktowe lub otoczenia, `kamera.position.z` większe niż promień sceny |
| kontekst WebGL niedostępny | ustawiony `DISPLAY` | `env -u DISPLAY` (robi to `scena.sh`) |
| `petla-ze-skokiem` | zmienna bez pełnego okresu w `sekundy` | pełna liczba okresów (`wlasna-scena.md`) |
| wynik zawsze 1280×720 | szablon serwera z rozmiarem w `<canvas>` | sceny paczki z `szerokosc` i `wysokosc` |
| kolejny render nadpisał poprzedni | stałe nazwy `scena.mp4`, `kadr.png` | osobny katalog `-o` na każdy render |
| `brak kodera WebCodecs dla tego rozmiaru` | rozmiar poza zakresem kodera | wymiary parzyste, do 3840×2160 |
| film szarpie po wgraniu na stronę | zbyt duży plik albo brak `faststart` | `ffmpeg -c copy -movflags +faststart` |
| bardzo wolny render | duża siatka lub rozdzielczość | mniejsze `gestosc` i `ilosc`, próba w 640×360 |

## Lista kontrolna

Przed renderem: rozmiar i format dostawy ustalone, miejsce na tekst zaplanowane, czas filmu całkowity wielokrotnie
okresów ruchu, próba 640×360.
Po renderze: `petla-ok`, siatka klatek obejrzana narzędziem Read, `ffprobe` (kodek, wymiary, liczba klatek), plik
nie większy niż potrzeba.

## Łączenie z innymi programami

- Napis, logo, podkład: `ffmpeg` (`drawtext` z krojem z `zasoby/kroje` i `textfile=…:expansion=none`, `overlay`, `-shortest`).
- Dostawa na stronę: `ffmpeg -i scena.mp4 -c:v libx264 -crf 24 -pix_fmt yuv420p -movflags +faststart -an tlo.mp4`;
  w HTML `<video autoplay loop muted playsinline>`.
- Zdjęcie jako tekstura sceny: `depthflow` i `glebia` dla ruchu zdjęcia, nie `scena-wideo`.
- Animacja tekstu i danych: `hyperframes`; model 3D z materiałami fotorealistycznymi: `blender`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scena-wideo` · danaco-id-1168 · plik `references/diagnoza.md`
