---
skill: model-viewer-kadr
danaco-id: danaco-id-0023
program: model-viewer-kadr
plik: references/opcje-kadru.md
temat: "Opcje wiersza poleceń model-viewer-kadr: tło, rozmiar, orbita, oświetlenie, ekspozycja, cień, mapowanie tonalne, efekty"
---

# Opcje kadru

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy musisz zdecydować, jaką wartość nadać konkretnej opcji polecenia `model-viewer-kadr`, albo gdy wynik różni się od oczekiwań i szukasz opcji odpowiedzialnej za różnicę. Plik opisuje każdą opcję z osobna, jej wpływ na obraz i koszt czasowy. Zasady kompozycji kadru (jaki kąt, jakie światło do jakiego materiału) są w `kadr-produktowy.md`, a sprawy modeli skompresowanych i wydajności w `modele-skompresowane-i-wydajnosc.md`.

## Spis treści

1. Pełna składnia
2. Plik wejściowy i wyjściowy
3. Rozmiar obrazu
4. Tło
5. Orbita, czyli położenie kamery
6. Oświetlenie otoczenia i ekspozycja
7. Cień kontaktowy
8. Mapowanie tonalne
9. Efekty obrazu
10. Kolejność decyzji przy ustawianiu kadru

## 1. Pełna składnia

```
model-viewer-kadr model.glb [-o kadr.png] [--szer 1200 --wys 900] [--tlo transparent|#12112a]
  [--orbita "30deg 75deg auto"] [--otoczenie neutral|legacy|plik.hdr] [--ekspozycja 1]
  [--cien 1] [--cien-miekkosc 0.8] [--ton neutral|aces|agx|commerce]
  [--efekty bloom,ssao,smaa,kolor]
```

Wszystkie opcje poza plikiem modelu są opcjonalne. Nazwy opcji są po polsku, bez polskich znaków. Wartości z kilkoma słowami (`--orbita`) podawaj w cudzysłowie, a kolory zaczynające się od `#` także w cudzysłowie, żeby powłoka nie potraktowała znaku `#` jako początku komentarza.

## 2. Plik wejściowy i wyjściowy

Pierwszy argument to model w formacie GLB albo glTF. Opcja `-o` wskazuje plik wynikowy PNG. Jedno wywołanie tworzy jeden obraz, więc dla serii nadaj każdemu kadrowi własną nazwę (skrypt `scripts/seria-azymutow.sh` robi to przez numer azymutu w nazwie). Przed kadrem sprawdź model poleceniem `gltf-waliduj`: model niezgodny ze specyfikacją może się nie załadować i wtedy polecenie zgłasza niepowodzenie ładowania modelu zamiast zapisać obraz.

## 3. Rozmiar obrazu

| Opcja | Znaczenie |
|---|---|
| `--szer` | szerokość obrazu w pikselach |
| `--wys` | wysokość obrazu w pikselach |

Pomiary pokazują, że obraz ma dokładnie podane wymiary (800 na 600 przy `--szer 800 --wys 600`). Podawaj oba wymiary jawnie w skryptach produkcyjnych, żeby układ strony nie zależał od wartości domyślnych. Dla miniatur zalecany jest rozmiar dwukrotnie większy niż miejsce na stronie (kafelek 600 px wymaga `--szer 1200`), a potem kompresja do WebP albo AVIF w osobnym kroku; ma to sens, bo nowoczesne ekrany pokazują kafelek w podwójnej gęstości pikseli.

## 4. Tło

| Wartość `--tlo` | Efekt |
|---|---|
| `transparent` | tło przezroczyste, kanał alfa zachowany w PNG; model nadaje się do dalszej kompozycji na dowolnym tle |
| `#rrggbb` | tło w stałym kolorze, na przykład kolorze marki (`#12112a`) |

Tło przezroczyste daje większy plik niż tło stałe, gdy włączone są efekty: w pomiarze kadr z przezroczystością, cieniem i efektami `bloom,ssao,smaa` miał 105 260 B, a kadr z tłem stałym i bez efektów około 64 377 B. Różnica wynika z dodatkowych szczegółów obrazu, nie z samej przezroczystości. Zaletą tła przezroczystego jest brak konieczności wycinania tła osobnym narzędziem.

## 5. Orbita, czyli położenie kamery

Opcja `--orbita` przyjmuje trzy składniki w jednym cudzysłowie: `AZYMUT ELEWACJA DYSTANS`, na przykład `"30deg 75deg auto"`.

- Azymut to kąt obrotu kamery wokół osi pionowej modelu w stopniach (`0deg`, `90deg`, `180deg`).
- Elewacja to kąt od osi pionowej: małe wartości oznaczają widok z góry, wartości około 90 stopni widok z boku.
- `auto` w miejscu dystansu oznacza, że odległość kamery jest dopasowana do wymiarów modelu; model wypełnia kadr bez ręcznego liczenia.

Wartość domyślna `30deg 75deg auto` daje kąt trzy czwarte z lekkiego nadwidoku. Zmiana azymutu naprawdę zmienia punkt widzenia: w pomiarze na modelu kaczki kadr z orbitą `90deg 60deg auto` różnił się od kadru domyślnego w 172 650 pikselach, czyli w około 36 procentach powierzchni. Seria kątów w galerii produktu to ta sama elewacja i azymut zmieniany co ustalony krok; skrypt `scripts/seria-azymutow.sh` przyjmuje krok i elewację jako argumenty.

## 6. Oświetlenie otoczenia i ekspozycja

| Opcja | Wartości | Działanie |
|---|---|---|
| `--otoczenie` | `neutral`, `legacy`, ścieżka do pliku `.hdr` | mapa oświetlenia używana do oświetlenia i odbić |
| `--ekspozycja` | liczba, domyślnie 1 | jasność sceny; wartości większe od 1 rozjaśniają obraz |

Dwie wbudowane mapy dają wyraźnie różny nastrój przy tej samej geometrii i ekspozycji: `neutral` to płaskie, katalogowe światło, `legacy` to światło cieplejsze i bardziej kontrastowe, z wyraźniejszymi odbiciami. W pomiarze przy ekspozycji 1,4 kadry z obu map różniły się w 142 882 pikselach (około 29,8 procent). Plik `.hdr` własny, na przykład z biblioteki zasobów 3D na serwerze, pozwala dopasować światło do kampanii; sprawdź przed użyciem, czy plik ma licencję pozwalającą na zastosowanie komercyjne.

Kadry z jawną mapą oświetlenia trwały w pomiarze około 5,6 s, wobec 3,2 do 3,9 s bez niej: mapa HDR jest kosztowniejsza niż ustawienie domyślne. Do materiałów marki przetestuj obie mapy i własny plik HDR, a potem wybierz wariant zgodny z tonacją reszty materiałów, zamiast zostawiać domyślny bez świadomej decyzji.

## 7. Cień kontaktowy

| Opcja | Działanie |
|---|---|
| `--cien 1` | włącza cień kontaktowy pod modelem |
| `--cien-miekkosc` | steruje rozmyciem cienia (przykład: `0.8`) |

Bez cienia produkt wygląda, jakby lewitował; cień osadza go na wyimaginowanej powierzchni. Cień kontaktowy dobrze współpracuje z tłem przezroczystym: na złożeniu z dowolnym tłem produkt ma zakotwiczenie. Większa miękkość daje delikatniejszy cień, mniejsza ostrzejszy; dobierz ją do stylu materiałów (ostry cień do estetyki katalogowej z twardym światłem, miękki do wizerunkowej).

## 8. Mapowanie tonalne

Opcja `--ton` wybiera krzywą mapowania jasności sceny na zakres obrazu: `neutral`, `aces`, `agx` albo `commerce`. Tryb `commerce` jest przygotowany do jasnych zdjęć produktowych w stylu katalogu sklepu. Pozostałe krzywe różnią się kontrastem i sposobem obsługi bardzo jasnych obszarów: `aces` daje mocniejszy kontrast, `agx` łagodniejsze przejścia w światłach. Do karty produktu, na której wierność koloru jest ważna, wybierz `commerce` (albo `neutral`) i porównaj kadr z fotografią lub próbką materiału; krzywe filmowe zmieniają kolor, co jest pożądane w materiale wizerunkowym, ale nie na karcie produktu.

## 9. Efekty obrazu

Opcja `--efekty` przyjmuje listę oddzieloną przecinkami:

| Efekt | Co robi | Koszt |
|---|---|---|
| `bloom` | poświata wokół jasnych miejsc i świateł | wydłuża render, zmienia kolor jasnych obszarów |
| `ssao` | zacienienie otoczenia: pogłębia cienie w zagłębieniach i stykach | wydłuża render, dodaje głębię |
| `smaa` | antyaliasing: wygładza krawędzie | niewielki koszt |
| `kolor` | korekcja koloru obrazu | zależny od ustawień |

Zestaw `bloom,ssao,smaa` w pomiarze dał kadr 800 na 600 w 3,85 s i plik 105 260 B przy tle przezroczystym i cieniu. Zestaw `--ton commerce --efekty bloom,ssao,smaa --cien 1` daje wygląd zbliżony do zdjęcia katalogowego i jest rozsądnym punktem wyjścia do materiałów marki. Przy karcie produktu rozważ pominięcie `bloom`, bo poświata zafałszowuje kolor.

## 10. Kolejność decyzji przy ustawianiu kadru

1. Ustal wymiary wynikowe (`--szer`, `--wys`) na podstawie miejsca, w którym obraz zostanie użyty.
2. Wybierz tło: przezroczyste do kompozycji, kolor marki do gotowego obrazu.
3. Ustaw kąt kamery (`--orbita`); zacznij od wartości domyślnej i zmieniaj azymut.
4. Wybierz oświetlenie (`--otoczenie`, `--ekspozycja`, `--ton`).
5. Dodaj cień (`--cien`) i, jeśli to materiał wizerunkowy, efekty.
6. Zrób kadr, obejrzyj go i porównaj z poprzednim poleceniem `magick compare -metric AE`, żeby upewnić się, że zmiana opcji miała wpływ.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `model-viewer-kadr` · danaco-id-0023 · plik `references/opcje-kadru.md`
