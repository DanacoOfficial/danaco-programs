---
skill: colmap
danaco-id: danaco-id-0012
program: colmap
plik: references/jakosc-i-pomiary.md
temat: "Ocena modelu rzadkiego: progi z pomiarów, tabela wyników na teksturowanym obiekcie, wnioski o liczbie zdjęć"
---

# colmap: ocena jakości i wyniki pomiarów

## Kiedy czytać ten plik

Czytaj ten plik po każdej rekonstrukcji, żeby zdecydować, czy model nadaje się do dalszej pracy, a przed
sesją zdjęciową, żeby ustalić, ile zdjęć i z jakich kątów potrzeba. Plik zawiera pomiary wykonane
na serwerze danaco-nexus 1 października 2026 w wersji 3.12.6 bez CUDA oraz progi praktyczne wynikające
z tych pomiarów i z wcześniejszych prób na obiekcie o ubogiej fakturze.

## Co drukuje model_analyzer

Polecenie `colmap model_analyzer --path KATALOG_MODELU` podaje pięć liczb, które trzeba czytać razem:

| Pole | Znaczenie |
|---|---|
| `Cameras` | liczba osobnych modeli kamery; przy `--ImageReader.single_camera 1` powinna wynosić 1 |
| `Registered images` | ile zdjęć udało się umieścić w modelu |
| `Points` | liczba punktów 3D w chmurze rzadkiej |
| `Mean track length` | średnia liczba zdjęć, na których widać jeden punkt |
| `Mean reprojection error` | średni błąd w pikselach między punktem 3D rzutowanym na zdjęcie a wykrytą cechą |

## Progi akceptacji

- **Zarejestrowane obrazy: co najmniej 90% wejścia w jednym modelu.** Kilka modeli podobnej wielkości
  w katalogu wyników (w pomiarze 19 i 23 obrazy przy 24 zdjęciach) oznacza słabe powiązania między
  grupami ujęć. Nie próbuj sklejać takich modeli. Dołóż zdjęcia mostkujące, czyli ujęcia widoczne
  jednocześnie z obu grup.
- **Średnia długość śladu: co najmniej 4 do 5.** Wartość 2,0 to minimum, czyli punkt zobaczony tylko
  w jednej parze zdjęć; model o takiej wartości jest niestabilny. Dodanie drugiej wysokości aparatu
  podniosło ją w pomiarze z 3,76 do 5,58.
- **Błąd reprojekcji poniżej 1 piksela.** Syntetyczne widoki dały 0,3 do 0,4 px, a dobre zdjęcia
  z aparatu mieszczą się zwykle w zakresie 0,5 do 1 px. Powyżej 2 px kalibracja jest podejrzana. Błąd
  bardzo niski przy dwóch obrazach (0,08 px w odrzuconym modelu pomiaru) nic nie znaczy, więc zawsze
  czytaj go razem z liczbą zarejestrowanych obrazów.
- **Liczba punktów rośnie z pokryciem.** Do gęstej rekonstrukcji w OpenMVS bierz model z największą
  liczbą zarejestrowanych obrazów, a nie model o najniższym błędzie.

## Tabela pomiarów na obiekcie z bogatą teksturą

Obiekt `DamagedHelmet.glb`, widoki z `f3d` w rozdzielczości 800x600, azymut co 15 stopni, COLMAP
3.12.6 bez CUDA, `--SiftExtraction.num_threads 8`, uruchomienie z `nice -n 19 ionice -c3`:

| Zestaw | Czas całego potoku | Modele w katalogu sparse | Najlepszy model: obrazy, punkty, długość śladu, błąd |
|---|---|---|---|
| 24 zdjęcia, jedna elewacja (10 stopni) | 58 s | 2 rozłączne (19 i 23 obrazy) | 23 z 24, 1727, 3,76, 0,32 px |
| 48 zdjęć, dwie elewacje (10 i 40 stopni) | 131 s | 1 główny i odrzut 2 obrazów | 47 z 48, 3564, 5,58, 0,36 px |

Wniosek: ta sama liczba zdjęć na jednej wysokości daje dwa rozłączne modele, a dodanie drugiej wysokości
łączy je w jeden. Pokrycie z różnych wysokości jest ważniejsze niż samo zagęszczenie kroku w azymucie.

## Wcześniejsze próby na obiekcie bez faktury

Na gładkim modelu `Fox.glb` pełny obrót co 15 stopni przez `automatic_reconstructor` (24 zdjęcia, 18
dopasowanych par) zakończył się komunikatem `No good initial image pair found`. Zawężenie do łuku 60
stopni co 5 stopni (13 zdjęć) dało 2 zarejestrowane obrazy i 44 punkty 3D, ze średnim błędem 0,81 px,
średnią długością śladu 2,0 i jedną kamerą. Taki wynik potwierdza, że potok działa, ale model jest
bezużyteczny do dalszych etapów, bo zarejestrowano 2 z 13 obrazów. Przyczyną była ubogość cech SIFT:
od 400 do 700 cech na obraz na gładkich powierzchniach. Rendery syntetyczne o słabej fakturze dają dużo
mniej punktów charakterystycznych niż prawdziwe fotografie, więc nie wyciągaj z nich wniosków o jakości
rzeczywistych zdjęć.

## Jak sprawdzić model w trzech krokach

1. Policz zdjęcia wejściowe i porównaj z `Registered images` w największym modelu. Wynik poniżej 90%
   to model niekompletny, nawet jeśli program zakończył się bez błędu.
2. Odczytaj `Mean track length` i `Mean reprojection error` i zestaw je z progami powyżej.
3. Wyeksportuj PLY poleceniem `model_converter` i obejrzyj chmurę w `f3d`: punkty powinny odwzorowywać
   kształt obiektu, a nie tworzyć chaotyczny szum. Liczby mogą być poprawne przy złym kształcie, gdy
   dopasowania były błędne, więc podgląd jest częścią kontroli, a nie dodatkiem.

## Skala wyniku

Model SfM powstaje w nieznanej skali. Jednostki chmury nie odpowiadają milimetrom ani metrom, dopóki
w kadrze nie ma obiektu o znanym rozmiarze albo danych GPS w EXIF. Do pomiarów z gwarantowaną dokładnością
metryczną nie używaj samego `colmap`: potrzebny jest skaner strukturalny albo markery kalibracyjne
o znanych wymiarach. Wynik rzadki nadaje się do przybliżonej geometrii, położeń kamer i weryfikacji
zestawu zdjęć, a nie do pomiaru rzeczywistego.

## Skalowanie czasu

Czas rośnie szybciej niż liczba zdjęć, bo `exhaustive_matcher` porównuje każdą parę: podwojenie liczby
zdjęć w pomiarze (24 do 48) dało około 2,3 razy dłuższy przebieg. Powyżej 100 do 200 zdjęć użyj
`sequential_matcher` dla serii uporządkowanej albo `vocab_tree_matcher` dla zbioru bez kolejności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `references/jakosc-i-pomiary.md`
