---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/kolor-i-widok.md
temat: "Kolor marki w renderze: transformacja widoku Filmic i Standard, ekspozycja, pomiar bieli"
---

# Kolor w renderach BlenderProc

## Kiedy czytać ten plik

Czytaj go, gdy render ma zachować kolor z księgi znaku (czerwień, błękit, żółty marki), gdy kolory
na wyniku są przesunięte (różowa czerwień, oliwkowy żółty), gdy biały papier jest przepalony albo
za ciemny, i zawsze przed ustawieniem `view_transform` oraz ekspozycji w skrypcie własnej sceny.

## Skąd bierze się przesunięcie koloru

Wywołanie `bproc.init()` zostawia w scenie transformację widoku Filmic (Blender 4.2.1). Filmic
kompresuje zakres jasności i przy okazji zmienia nasycenie oraz odcień jasnych kolorów. Dla
ujęć nastrojowych to zaleta, bo światła są miękkie. Dla grafiki, której kolor ma zgadzać się z
księgą znaku, to wada: czerwień staje się różowawa, a żółty traci jasność.

## Pomiar płaszczyzn emisyjnych

Płaszczyzny emisyjne w kolorach marki, wyrenderowane z dwiema transformacjami widoku:

| Kolor wejściowy | Filmic (domyślny) | Standard |
|---|---|---|
| #E30613 | #C40814 | #E30613 |
| #0057B8 | #0061AF | #0057B8 |
| #FFD100 | #CDBC00 | #FED100 |

Wniosek z tabeli: Standard oddaje kolor wejściowy praktycznie 1:1 (różnica #FFD100 do #FED100 to
jeden stopień w kanale zieleni), a Filmic przesuwa każdy z trzech kolorów.

## Pomiar na scenie z papierem

Mockup wizytówki: czerwony blok #E30613 na białej karcie, blat jasny, 64 próbki.

| Ustawienie | Czerwień na karcie | Papier | Ocena |
|---|---|---|---|
| Filmic, ekspozycja 0 (domyślnie) | #F15561 | #F2F2F2 | kolor marki różowieje |
| Filmic, -1 EV | #E13A44 | #E3E3E3 | nadal przesunięty ku różowi |
| Standard, 0 EV | #FF4C57 | #FFFFFF | przepalony papier, tekst się rozmywa |
| Standard, -2,5 EV | #D21E24 | #D8D8D9 | odcień marki zachowany, papier jasnoszary jak w realnym świetle |
| Standard, -3 EV | #B4181D | #B9B9BA | za ciemno |

## Reguła doboru

1. Gdy liczy się kolor marki: ustaw `Standard` i dobierz ekspozycję tak, żeby papier miał
   około #D0 do #E0 w każdym kanale. W scenie wizytówki dało to -2,5 EV.
2. Gdy liczą się nastrój i miękkie światła, a zgodność z księgą znaku jest drugorzędna: zostaw
   Filmic.
3. Nie koryguj koloru po renderze. Korekta barwy na gotowym PNG przesuwa też cienie i folię;
   poprawny kolor ustawia się w scenie.

## Ustawienie w skrypcie własnej sceny

```python
bpy.context.scene.view_settings.view_transform = "Standard"
bpy.context.scene.view_settings.exposure = -1.0      # dobierz pomiarem bieli
```

Ekspozycja z przykładu (-1,0) jest tylko punktem wyjścia. Właściwa wartość zależy od mocy świateł
w danej scenie: zmierz biel i przesuwaj ekspozycję, aż papier wejdzie w przedział z reguły 1.

## Procedura pomiaru bieli

1. Wyrenderuj próbę w małej rozdzielczości i z małą liczbą próbek (szybki przebieg).
2. Odczytaj kolor piksela na płaskim fragmencie bieli i na płaskim fragmencie koloru marki:
   `magick wynik.png -format '%[hex:p{X,Y}]' info:` (X i Y to współrzędne piksela w obrazie).
3. Jeśli biel ma 255/255/255 na dużej powierzchni, obniż ekspozycję. Jeśli jest poniżej #D0,
   podnieś.
4. Sprawdź stosunek kanałów koloru marki do papieru: ma być zbliżony do stosunku w pliku
   źródłowym. Przesunięcie ku różowi oznacza, że widok nadal jest Filmic albo ekspozycja jest za
   wysoka.
5. Dopiero po ustaleniu wartości uruchom render pełnej jakości.

## Płaszczyzny emisyjne

W próbie `bproc.material.make_emissive(...)` na nowo utworzonym materiale nie dało widocznej
emisji. Płaszczyzny emisyjne zbudowane węzłami `ShaderNodeEmission` działały poprawnie, dlatego
do wzorców kolorów i do pomiarów jak w tabeli wyżej używaj węzłów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/kolor-i-widok.md`
