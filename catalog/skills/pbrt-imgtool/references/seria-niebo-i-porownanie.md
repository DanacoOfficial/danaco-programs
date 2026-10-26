---
skill: pbrt-imgtool
danaco-id: danaco-id-0026
program: pbrt-imgtool
plik: references/seria-niebo-i-porownanie.md
temat: "Dobór liczby próbek miarą MSE, średnia serii, porównanie renderów, mapa nieba z makesky i jej pułapki"
---

# Próbki, seria, porównanie i niebo

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy decydujesz, ile próbek na piksel wystarczy, łączysz kilka renderów w jeden, porównujesz
dwa obrazy z progiem albo budujesz oświetlenie sceny z mapy nieba.

## Dobór liczby próbek

`bash $SKILL_DIR/scripts/dobor-spp.sh scena.pbrt 2,4,8,16` renderuje scenę dla każdego spp i wzorzec dla
czterokrotności największej wartości, po czym podaje MSE względem wzorca i czas. Zmierzone na scenie z niebem
(240×160, cztery wątki, wzorzec 64 spp):

| spp | MSE | czas |
|---|---|---|
| 2 | 0,0497 | 0,5 s |
| 4 | 0,0209 | 0,6 s |
| 8 | 0,0081 | 0,5 s |
| 16 | 0,0037 | 1,0 s |

MSE maleje około dwukrotnie przy podwojeniu spp (wariancja szumu jest odwrotnie proporcjonalna do liczby
próbek). Wybierz najmniejsze spp, przy którym MSE spada poniżej progu roboczego: 0,005 do
podglądu klienta, 0,001 do finału; potem sprawdź wynik okiem, bo MSE nie widzi plam w jednym miejscu. Czas finału
szacuj liniowo z pomiaru: piksele × spp. Pełna tabela zbieżności dla renderera: skill `pbrt`.

## Średnia serii

Kilka renderów z różnymi `--seed` uśrednia `pbrt-imgtool average --outfile srednia.exr seria-`: argumentem jest
prefiks nazw (`seria-1.exr`, `seria-2.exr`). Średnia N renderów po s próbek odpowiada jednemu renderowi po N·s
próbek, więc długi render można podzielić na części, także na kilka maszyn, a przerwany dokończyć. Każdy render
serii ma osobne ziarno, inaczej średnia nie poprawi niczego.

## Porównanie z progiem

`pbrt-imgtool diff --metric MSE --reference wzorzec.exr obraz.exr` wypisuje błąd i kończy się kodem 1 przy różnicy,
więc w skrypcie dopisz `|| true` albo sprawdź kod. Metryka FLIP ocenia różnicę tak, jak widzi ją człowiek:
render 16 spp wobec wzorca 64 spp dał FLIP 0,079 przy różnicy średniej jasności 0,005%. Wniosek: dla oceny „czy
widać różnicę” używaj FLIP, dla kontroli zbieżności MSE. `--outfile` zapisuje obraz różnic do obejrzenia, `--crop`
ogranicza porównanie do fragmentu; próg dopuszczalnej różnicy w procentach ustawia `--difftol` (opis w `pbrt-imgtool help diff`).

## Niebo z makesky

`pbrt-imgtool makesky --elevation 35 --turbidity 3 --resolution 256 --outfile niebo.exr` tworzy mapę nieba
(model Hoška-Wilkiego). Wpływ wysokości słońca (rozdzielczość 128): przy 10° maksimum 0,57 i średnia 0,032,
przy 40° maksimum 0,32 i średnia 0,054, przy 70° maksimum 0,24 i średnia 0,059 — niskie słońce daje ostre światło
i długie cienie, wysokie światło miękkie i równe. Zdecyduj o wysokości słońca z charakteru ujęcia, nie z domyślnej
wartości 10°.

Dwie pułapki, obie zmierzone:

| Pułapka | Objaw | Poprawka |
|---|---|---|
| mapa ma pionową oś Y, scena pbrt zwykle oś Z | tło nad horyzontem czarne, niebo w złym miejscu, światło z boku | `AttributeBegin`, `Rotate -90 1 0 0`, `LightSource "infinite" ...`, `AttributeEnd` |
| świecenie mapy bardzo słabe (maksimum poniżej 1) | scena ciemna, wszystko po mapowaniu szare | `"float scale" [12]` w `LightSource "infinite"`, potem sprawdź ocenę renderu |

Scena `assets/scena-niebo.pbrt` ma obie poprawki; niebo generuj w katalogu sceny:
`pbrt-imgtool makesky --elevation 35 --resolution 256 --outfile niebo.exr`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt-imgtool` · danaco-id-0026 · plik `references/seria-niebo-i-porownanie.md`
