---
skill: model-viewer-kadr
danaco-id: danaco-id-0023
program: model-viewer-kadr
plik: references/product-framing.md
temat: "Kadr produktowy: kryteria dobrego kadru, zestawy ustawień dla karty sklepu, oferty i moodboardu, seria do galerii, dalsza kompozycja"
---

# Kadr produktowy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba zdecydować, jak ma wyglądać kadr z polecenia `model-viewer-kadr`: dla karty produktu w sklepie, oferty, moodboardu albo galerii kątów. Plik zamienia opcje z `framing-options.md` w gotowe zestawy ustawień i kryteria oceny wyniku. Praktyka pochodzi z fotografii produktowej przeniesionej na render. Nie opisuje sposobu działania poszczególnych opcji ani kompresji modeli.

## Spis treści

1. Kryteria dobrego kadru
2. Zestaw dla karty produktu w sklepie
3. Zestaw dla oferty i materiałów wizerunkowych
4. Zestaw dla moodboardu
5. Seria do galerii produktu
6. Kompozycja z innymi elementami
7. Kontrola wyniku
8. Kiedy kadr nie wystarcza

## 1. Kryteria dobrego kadru

- Kąt trzy czwarte z lekkiego nadwidoku (`--orbita "30deg 75deg auto"`) to wartość domyślna nie bez powodu: pokazuje przód, bok i górę produktu jednocześnie.
- Produkt wypełnia od 60 do 80 procent kadru. Wartość `auto` w orbicie dopasowuje dystans do wymiarów modelu, więc zwykle trzeba tylko sprawdzić wynik.
- Tło jest przezroczyste z cieniem kontaktowym (do dalszej kompozycji) albo jednolite w kolorze marki; produkt bez cienia lewituje.
- Światło jest jasne i neutralne na karcie produktu, bo kolor ma być wierny. Światło o silnym charakterze (`legacy`, własna mapa HDR, `bloom`) służy materiałom wizerunkowym.
- Rozdzielczość jest dwukrotnie większa niż miejsce na stronie; kompresję do WebP lub AVIF wykonuje się później, osobnym narzędziem.
- Cała seria kadrów jednego produktu ma te same ustawienia światła, tła i elewacji, żeby galeria wyglądała spójnie.

## 2. Zestaw dla karty produktu w sklepie

Cel: wierny kolor, czyste tło, lekkie osadzenie produktu.

```
env -u DISPLAY model-viewer-kadr produkt.glb -o karta.png --ton commerce --otoczenie neutral \
  --cien 1 --tlo transparent --szer 1200 --wys 900
```

Uzasadnienie: `commerce` jest mapowaniem tonalnym dla jasnych zdjęć katalogowych, `neutral` daje płaskie, katalogowe światło, tło przezroczyste pozwala umieścić produkt na dowolnym kolorze karty, a cień kontaktowy zdejmuje wrażenie lewitacji. Bez efektów `bloom` i `ssao` render jest szybszy, a kolor niezafałszowany. Szybkość ma znaczenie przy katalogu z dziesiątkami produktów: każde wywołanie to osobny start Chrome.

Jeśli produkt ma wnęki lub styki, które wyglądają płasko, dodaj sam `ssao` (`--efekty ssao,smaa`) i porównaj z wersją bez niego; ten efekt pogłębia cienie bez zmiany koloru światła.

## 3. Zestaw dla oferty i materiałów wizerunkowych

Cel: efektowny obraz zbliżony do profesjonalnego zdjęcia katalogowego, w którym nastrój liczy się bardziej niż wierność koloru.

```
env -u DISPLAY model-viewer-kadr produkt.glb -o oferta.png --ton commerce \
  --efekty bloom,ssao,smaa --cien 1 --tlo "#12112a" --szer 1600 --wys 900
```

Zestaw `--ton commerce --efekty bloom,ssao,smaa --cien 1` daje wygląd zbliżony do profesjonalnego zdjęcia katalogowego. Tło w kolorze marki łączy obraz z resztą materiału. Do materiałów wizerunkowych wypróbuj `--otoczenie legacy` albo własną mapę `.hdr`: cieplejsze, bardziej kontrastowe odbicia dodają charakteru, ale zmieniają postrzegany kolor produktu, więc nie używaj tego wariantu na karcie produktu, na której klient porównuje kolor.

## 4. Zestaw dla moodboardu

Cel: szybkie, czytelne kadry do porównywania kierunków; wierność wykończenia jest mniej ważna niż tempo.

```
env -u DISPLAY model-viewer-kadr produkt.glb -o mood.png --tlo "#12112a" --szer 800 --wys 600
```

Minimalny zestaw (tło i rozmiar) renderuje się najszybciej (około 3,2 s na kadr w pomiarze) i wystarcza do oceny proporcji i kąta. Gdy kierunek zostanie wybrany, powtórz kadr z pełnym zestawem ustawień. Tło wybierz zgodnie z paletą moodboardu, żeby produkt dało się porównać z pozostałymi kafelkami.

## 5. Seria do galerii produktu

Galeria kątów to zestaw kadrów tego samego produktu z kamerą obracaną wokół osi pionowej. Zasady:

- stała elewacja, azymut zmieniany co ustalony krok (45 stopni daje osiem kadrów, 90 stopni cztery);
- identyczne światło, tło i rozmiar we wszystkich kadrach;
- tło przezroczyste i cień, jeśli kadry będą składane na stronie;
- numer azymutu w nazwie pliku, żeby kolejność kadrów była oczywista.

Skrypt `scripts/seria-azymutow.sh` realizuje ten wzorzec: przyjmuje model, prefiks nazwy, krok i elewację, a wynik zapisuje jako `prefiks-000.png`, `prefiks-045.png` i dalej. Czas serii to liczba kadrów razy około 3 do 4 sekund; pętla nie utrzymuje Chrome między wywołaniami, więc koszt startu powtarza się przy każdym kadrze. Ośmiokadrową serię zaplanuj więc na około pół minuty, a katalog dziesiątek produktów w ośmiu kątach na godziny, i uruchamiaj ją w tle z zapisem wyników do katalogu projektu.

Jeśli galeria ma pokazywać różne elewacje (z góry, z boku), zrób osobną serię dla każdej elewacji zamiast mieszać wartości w jednej pętli; łatwiej wtedy utrzymać spójność.

## 6. Kompozycja z innymi elementami

Kadr z tłem przezroczystym i cieniem można złożyć na tle strony, w ofercie albo na plakacie bez wycinania tła. Kolejne kroki wykonują inne programy: `magick` składa warstwy i zmienia rozmiar, programy do kompresji przygotowują WebP lub AVIF dla strony. Zachowaj w nazwie pliku informację o wariancie (`karta`, `oferta`), żeby po miesiącu było jasne, do czego służy plik.

Gdy kadr ma trafić do druku, jego rozdzielczość trzeba dobrać do rozmiaru wydruku; kadr z przeglądarki to obraz rastrowy o wymiarach z `--szer` i `--wys`. Jeśli potrzebna jest bardzo wysoka rozdzielczość lub jakość fotorealistyczna, przejdź na `blender`.

## 7. Kontrola wyniku

1. Wymiary: `magick identify -format '%wx%h\n' kadr.png` zgodne z zamówionymi.
2. Obecność modelu: obraz nie jest pusty; porównaj z kadrem o innym kącie poleceniem `magick compare -metric AE a.png b.png rozni.png` (wynik większy od zera).
3. Tło: przy `transparent` kanał alfa jest zachowany; złóż kadr z kolorowym tłem i sprawdź, czy wokół produktu nie ma jasnej obwódki.
4. Kolor: na karcie produktu porównaj kolor z próbką lub zdjęciem produktu; bez `bloom` i krzywej filmowej powinien być zgodny.
5. Cień: produkt nie lewituje, a cień nie obcina się na krawędzi kadru.
6. Spójność serii: wszystkie kadry mają ten sam rozmiar i to samo światło.

## 8. Kiedy kadr nie wystarcza

Polecenie `model-viewer-kadr` daje szybki, wystarczająco dobry obraz, ale nie zastępuje pełnej sesji renderu produktowego. Gdy produkt ma szkło, silne odbicia, skomplikowane materiały albo wymaga światła studyjnego, użyj `blender` (Cycles). Gdy potrzebny jest tylko szybki podgląd bez efektów, lżejszy jest `f3d`. Gdy model nie ładuje się w kadrze, najpierw sprawdź go poleceniem `gltf-waliduj`, potem zajrzyj do `compressed-models-and-performance.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `model-viewer-kadr` · danaco-id-0023 · plik `references/product-framing.md`
