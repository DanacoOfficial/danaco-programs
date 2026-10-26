---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/kolor-marki-i-probki.md
temat: "Wierność koloru marki (transformacja widoku, ΔE2000) oraz dobór liczby próbek i odszumiania w Cycles na CPU"
---

# Kolor marki, próbki i odszumianie

## Kiedy czytać ten plik

Czytaj, gdy klient oczekuje dokładnego koloru marki, gdy kolor na renderze jest wyblakły albo
przepalony, gdy trzeba zdecydować, ile próbek wystarczy na podgląd, a ile na wynik, oraz gdy czas
renderu na CPU jest za długi. Pomiary wykonano 2 października 2026 na Blenderze 5.2.1.

## Spis treści

1. Transformacja widoku a kolor marki
2. Wniosek praktyczny
3. Przepalenia w widoku Standard
4. Konwersja koloru marki do przestrzeni liniowej
5. Próbki i odszumianie
6. Jak oceniać szum

## 1. Transformacja widoku a kolor marki

Płaszczyzny emisyjne w pięciu kolorach wyrenderowano w czterech widokach. Tabela podaje ΔE2000 między
kolorem wejściowym a pikselem PNG. Im mniej, tym wierniej:

| Widok | #E30613 czerwień | #0057B8 niebieski | #FFD100 żółty | #00A651 zieleń | #808080 szary |
|---|---|---|---|---|---|
| Standard | 0,2 | 0,1 | 0,3 | 0,3 | 0,4 |
| Khronos PBR Neutral | 0,4 | 0,4 | 3,1 | 0,3 | 4,7 |
| AgX (domyślny w 5.x) | 4,2 | 4,8 | 13,8 | 4,1 | 0,4 |
| Filmic | 6,7 | 4,0 | 9,4 | 2,0 | 2,9 |

Widok wybierasz opcją `--widok` skryptu `scena_produkt.py` (nazwy: `Standard`, `AgX`,
`"Khronos PBR Neutral"`), w Pythonie przez `scene.view_settings.view_transform`.

## 2. Wniosek praktyczny

- Kolor marki i zgodność z katalogiem: widok `Standard`. Alternatywa to `Khronos PBR Neutral`, gdy
  potrzebny jest łagodny zjazd świateł, a w palecie nie ma żółci i szarości (ΔE 3,1 i 4,7).
- AgX odbarwia nasycone kolory. Żółty #FFD100 wychodzi jako #CBAD59, czyli oliwkowy, a klient
  zauważy to od razu. AgX stosuj w ujęciach wizerunkowych, przy mocnym świetle, gdzie ważniejsze są
  miękkie światła niż wierność koloru.
- Filmic nie jest najlepszy w żadnym z pięciu kolorów testu.

## 3. Przepalenia w widoku Standard

Widok `Standard` nie ma miękkiego zjazdu świateł. Przy oświetleniu użytym wcześniej w AgX aż 97% pikseli
produktu miało kanał równy 255, czyli czerwień była płaska i przepalona. Po przejściu na `Standard`:

1. zmniejsz moc świateł albo ustaw `--ekspozycja -1` (w Pythonie `view_settings.exposure`);
2. zmierz odsetek przepalonych pikseli poleceniem z `references/kontrola-jakosci.md`;
3. powtarzaj, aż odsetek na produkcie, poza odblaskami, spadnie do 2% lub mniej.

## 4. Konwersja koloru marki do przestrzeni liniowej

Materiał w Blenderze przyjmuje kolor liniowy, a kolor marki jest zapisany w sRGB. Skrypt używa wzoru
dla każdego kanału c w zakresie 0–1:

```
c ≤ 0,04045 :  c / 12,92
c > 0,04045 :  ((c + 0,055) / 1,055) ^ 2,4
```

Przykład ze skryptu: #E30613 zapisano jako (0,768; 0,0; 0,0065; 1). Wartości marki bierz z tokenów
projektowych klienta, nie z pamięci.

## 5. Próbki i odszumianie

Pomiar: 512 × 512 px, 8 wątków CPU, odniesienie to 2048 próbek bez odszumiania (101 s).

| Próbki | Odszumianie | Czas | PSNR [dB] | SSIMULACRA2 |
|---|---|---|---|---|
| 16 | nie | 0,8 s | 34,1 | 57,2 |
| 16 | tak | 1,1 s | 50,6 | 85,8 (plamy na gładkich powierzchniach) |
| 64 | nie | 3,0 s | 41,2 | 78,0 |
| 64 | tak | 3,3 s | 52,5 | 89,8 |
| 256 | tak | 12,0 s | 53,8 | 91,3 |
| 1024 | tak | 52,8 s | 54,5 | 91,6 |

Zalecenia:

- Podgląd: 16–32 próbki z odszumianiem.
- Wynik: 128–256 próbek z odszumianiem. Powyżej 256 zysk jest znikomy.
- Czas rośnie liniowo z liczbą próbek i z liczbą pikseli. Render 2048 × 2048 trwa 16 razy dłużej niż
  512 × 512 przy tych samych ustawieniach.
- Opcje skryptu: `--probki N` i `--odszum 0|1` (domyślnie 64 próbki i odszumianie włączone).

## 6. Jak oceniać szum

Sam PSNR mylnie wygląda dobrze: odszumione 16 próbek ma 50,6 dB, a w obrazie widać akwarelowe plamy na
gładkim plastiku. Oceniaj miarą SSIMULACRA2 (wynik czysty to co najmniej 88) i oglądaj powiększenie
gładkich płaszczyzn. Wycinek renderu porównuj z wycinkiem renderu o czterokrotnie większej liczbie
próbek. Polecenie porównania jest w `references/kontrola-jakosci.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/kolor-marki-i-probki.md`
