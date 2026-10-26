---
skill: hunyuan3d
danaco-id: danaco-id-1272
program: hunyuan3d
plik: references/przygotowanie-zdjecia.md
temat: "Przygotowanie zdjęcia wejściowego dla hunyuan3d: widok, kadr, światło, wycięcie tła rembg, kontrola alfy i co model gubi"
---
# Przygotowanie zdjęcia

## Kiedy czytać ten plik

Sięgnij po ten plik przed uruchomieniem `hunyuan3d` na własnym zdjęciu. Siatka jest tak dobra, jak zdjęcie: model nie zgaduje drugiej strony obiektu z niczego, lecz
z tego, co widzi, i z tego, jak takie obiekty zwykle wyglądają.

## Zasady zdjęcia

| Element | Zasada | Powód |
|---|---|---|
| widok | z przodu, lekko z góry (ok. 15–30°), obiekt cały w kadrze | model zna sylwetkę z kilku stron z jednego widoku; widok z góry pokazuje też bryłę |
| tło | jednolite, jasne, bez cienia pod obiektem | rembg wycina czyściej, a cień nie staje się „bryłą” |
| światło | miękkie, równe; bez ostrego światła z boku | ostre cienie model czyta jako kształt |
| rozdzielczość | 512–1000 px dłuższy bok | model i tak skaluje obiekt do 512 px |
| obiekt | jeden, stojący, bez zasłaniania | kilka obiektów rozprasza składowe |
| błyszczące i przezroczyste | unikaj lub oczekuj dziur | szkło i chrom model rozpoznaje słabo |

## Wycięcie tła

```bash
rembg i -m isnet-general-use zdjecie.jpg obiekt.png
```

Sprawdź alfę: obiekt ma być jedną plamą bez dziur w środku i bez „obwódki” tła. Dziura w masce staje się dziurą w siatce. Gdy `isnet-general-use` zjada cienkie części
(antena, noga stołu), sprawdź `rembg` z innym modelem (`-m birefnet-general`, wolniejszy) albo domaluj maskę w `magick`.

Obraz z `comfyui` na jednolitym tle wycina się tak samo. Obraz z generatora z cieniem pod obiektem: przytnij cień przed wycięciem.

## Co model gubi

| Cecha | Zachowanie | Co robić |
|---|---|---|
| cienkie skrzydła, anteny, druty | rozerwane albo urwane (flamingi w pomiarze: siatka otwarta, dwa fragmenty) | grubsze elementy w obrazie, naprawa w Blenderze |
| tył obiektu | zgadnięty z przodu, gładszy niż przód | oceń widok z tyłu przed użyciem |
| napisy i grafika | niewidoczne w geometrii | tekstura w Blenderze albo `sf3d` |
| wnętrza i otwory | zamknięte lub wypełnione | modeluj w CAD |
| symetria | model ją lubi i często wymusza | obraz z jawną asymetrią, jeśli ma być |

## Lista kontrolna przed uruchomieniem

1. Jeden obiekt, cały w kadrze.
2. Alfa bez dziur i obwódek (`magick obiekt.png -alpha extract maska.png`, obejrzyj).
3. Brak cienia na tle i brak napisów, które mają być w geometrii.
4. Cel modelu ustalony (`references/koncepcja-modelu.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hunyuan3d` · danaco-id-1272 · plik `references/przygotowanie-zdjecia.md`
