---
skill: pbrt-imgtool
danaco-id: danaco-id-0026
program: pbrt-imgtool
plik: references/polecenia-uzupelniajace.md
temat: "falsecolor, bloom, error, cat, info i assemble: opcje, sprawdzone zachowania, błędy i skrypt progu poświaty"
---

# Polecenia uzupełniające pbrt-imgtool

## Kiedy czytać ten plik

Czytaj go, gdy diagnoza renderu wymaga mapy jasności (`falsecolor`), gdy do obrazu ma dojść poświata
(`bloom`), gdy trzeba oszacować błąd serii renderów względem wzorca (`error`) albo wypisać wartości pikseli
(`cat`). Zapisy sprawdzono na serwerze na renderze `assets/scena-kula.pbrt` (160 × 120, 16 próbek, EXR połówkowy,
maksymalna jasność składowej 0,610).

## falsecolor

`pbrt-imgtool falsecolor --outfile fc.png render.exr` zapisuje PNG 160 × 120 z mapą kolorów jasności; skala
kończy się na największej wartości piksela albo na `--maxvalue V`. `--plusminus` pokazuje wartości dodatnie na
zielono i ujemne na czerwono (przydatne dla obrazu różnicy). `falsecolor --ramp --outfile rampa.png` zapisuje
samą legendę skali (PNG 10 × 300), bez pliku wejściowego.

## bloom

`pbrt-imgtool bloom --level P [--scale S] [--width W] [--iterations N] --outfile wynik.exr render.exr`
rozmywa piksele jaśniejsze od progu `P` i dodaje je do sąsiedztwa. Domyślny próg to nieskończoność, czyli
brak efektu.

| Wywołanie | Zachowanie |
|---|---|
| bez `--level` | komunikat `No pixels were above bloom threshold Inf`, **plik wynikowy nie powstaje** |
| `--level 0.8` przy maksimum 0,61 | ten sam komunikat, plik nie powstaje |
| `--level 0.5` | plik powstaje; MSE wobec oryginału 0,0013 |

Próg wyższy od największej jasności obrazu nie kończy się błędem, więc kolejny krok łańcucha dostaje brak pliku
(`Unable to read image file`). `scripts/bloom-z-progiem.sh render.exr wynik.exr [UŁAMEK] [SKALA]` odczytuje
maksimum z `info`, ustawia próg na ułamek maksimum (domyślnie 0,8) i kończy się kodem 1, jeśli wynik nie
powstał. Dla przykładu: maksimum 0,610, próg 0,488, MSE wobec oryginału 0,0016.

## error

`pbrt-imgtool error --metric MSE --reference wzorzec.exr [--errorfile blad.exr] prefiks-` liczy średni błąd
serii obrazów o wspólnym prefiksie względem wzorca; dla dwóch renderów 4 spp wobec renderu 16 spp wypisał
`MSE estimate = 0.00598902744`. Metody: `MAE`, `MSE`, `MRSE` (FLIP jest tylko w `diff`). `--errorfile` zapisuje
obraz uśrednionego błędu. Do porównania pojedynczych obrazów używaj `diff`.

## diff z obrazem różnicy

`pbrt-imgtool diff --metric MAE --reference wzorzec.exr --outfile roznica.exr render.exr` wypisuje średnie
jasności i błąd (`avg = … MAE = 0.029`) i zapisuje obraz różnicy, który `convert --aces-filmic` zamienia na PNG.

## cat

| Opcja | Efekt |
|---|---|
| bez opcji | wiersze `(x, y): R,G,B` |
| `--csv` | trzy wartości w wierszu, bez współrzędnych |
| `--sort` | piksele posortowane po luminancji (największa na końcu); nie łączy się z `--csv` (`--sort and --csv don't make sense to use together`) |
| `--list` | lista w składni Mathematica, tylko dla obrazów jednokanałowych; dla RGB program kończy się `FATAL Check failed: image.NChannels() == 1` i śladem stosu |

## info i assemble

`info` wypisuje rozdzielczość, format pikseli (`Half`), przestrzeń barw (dla EXR z pbrt `unspecified`), czas
renderu, macierze kamery i liczbę próbek, a potem dla każdego kanału minimum, maksimum i średnią z liczbą
wartości nieskończonych i NaN. Z tych wierszy korzysta `ocena-renderu.sh`. `assemble --outfile całość.exr
części...` składa kadry wyrenderowane osobno (`pbrt --cropwindow`); wywołanie z jednym plikiem zapisuje obraz
identyczny z wejściem (`diff` nie zgłasza różnicy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt-imgtool` · danaco-id-0026 · plik `references/polecenia-uzupelniajace.md`
