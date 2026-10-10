---
skill: pencil2d
danaco-id: danaco-id-1151
program: pencil2d
plik: references/format-pclx.md
temat: "Format projektu Pencil2D (.pclx): archiwum ZIP, main.xml, nazewnictwo klatek, warstwy i kamera"
---

# Format .pclx

## Kiedy czytać ten plik

Czytaj, gdy trzeba zmodyfikować projekt od ilustratora (podmienić klatkę, dodać kamerę), złożyć projekt ręcznie albo
zdiagnozować projekt, którego program nie otwiera.

## Archiwum

Plik `.pclx` to ZIP (pakowany `zipfile` z Pythona bez dodatkowych opcji):

| Wpis w archiwum | Zawartość |
|---|---|
| `mimetype` | tekst `application/x-pencil2d-pclx` |
| `main.xml` | opis projektu (warstwy, klatki, kamera, ustawienia edytora) |
| `data/WWW.KKK.png` | obraz klatki kluczowej: `WWW` to numer warstwy (`001`), `KKK` numer klatki (`004`) |

Podgląd cudzego projektu: `python3 -c "import zipfile,sys; print(zipfile.ZipFile(sys.argv[1]).read('main.xml').decode())" projekt.pclx`.

## `main.xml` — wzór sprawdzony eksportem (10.10.2026)

```xml
<!DOCTYPE PencilDocument>
<document>
 <object>
  <layer name="Bitmap Layer" id="1" visibility="1" type="1">
   <image frame="1" src="001.001.png" topLeftX="-240" topLeftY="-135"/>
   <image frame="5" src="001.005.png" topLeftX="-240" topLeftY="-135"/>
  </layer>
  <layer name="Camera Layer" id="2" visibility="1" type="5" width="480" height="270">
   <camera frame="1" r="0" s="1" dx="0" dy="0"/>
   <camera frame="12" r="0" s="1.5" dx="0" dy="0"/>
  </layer>
 </object>
 <editor>
  <currentLayer value="1"/>
  <currentFrame value="1"/>
  <currentView m11="1" m12="0" m21="0" m22="1" dx="0" dy="0"/>
  <currentFps value="12"/>
  <isLoop value="false"/>
  <isRangedPlayback value="false"/>
  <markInFrame value="0"/>
  <markOutFrame value="12"/>
 </editor>
</document>
```

| Pole | Znaczenie |
|---|---|
| `layer type` | `1` bitmapowa, `5` kamera (typy wektorowa, dźwięk i film mają własne numery w interfejsie programu) |
| `image frame` | numer klatki kluczowej; obraz trwa do następnej klatki kluczowej tej warstwy |
| `topLeftX`, `topLeftY` | położenie lewego górnego rogu obrazu względem środka sceny; obraz wyśrodkowany to połowa rozmiaru ze znakiem minus |
| `camera width`, `height` | rozmiar kadru; domyślny rozmiar eksportu, gdy nie podano `--width` i `--height` |
| `camera r`, `s`, `dx`, `dy` | obrót w stopniach, skala, przesunięcie; klatki kluczowe kamery są interpolowane |
| `currentFps` | klatkaż projektu i filmu (domyślnie 12) |

Długość animacji wyznacza najpóźniejsza klatka kluczowa dowolnej warstwy, także kamery: klatka obrazu `1` i klucz
kamery `12` dają 12 klatek wyniku z przytrzymaniem obrazu (sprawdzone).

## Zachowanie przy eksporcie

- Obraz klatki kluczowej trwa do następnej klatki kluczowej: dwa rysunki na klatkach 1 i 6 dają sześć klatek wyniku.
- Kamera interpoluje liniowo między kluczami; skala 1 → 2 i obrót 0° → 45° dają płynny ruch (sprawdzone na PNG).
- Obraz mniejszy niż kadr kamery albo wysunięty poza niego odsłania puste pole, białe w domyślnym eksporcie i
  przezroczyste z `--transparency`. Dla ruchu kamery rysuj klatki większe od kadru.
- `--camera NAZWA` wybiera warstwę kamery o podanej nazwie; nieznana nazwa nie przerywa eksportu.
- Klatki o rozmiarze innym niż kadr są wycentrowane wg `topLeftX/topLeftY`, nie skalowane.

## Złożenie projektu skryptem

`scripts/zbuduj-pclx.py KATALOG WYNIK.pclx [--fps N] [--widok SZERxWYS] [--kamera SPEC]` generuje taki `main.xml` z klatek
PNG; dane kamery po przecinkach `KLATKA:SKALA:DX:DY:OBRÓT`. Własne zmiany w cudzym projekcie: rozpakuj, podmień
`data/…png`, zmień `main.xml` (np. `currentFps`) i zapakuj ponownie z `mimetype` jako pierwszym wpisem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pencil2d` · danaco-id-1151 · plik `references/format-pclx.md`
