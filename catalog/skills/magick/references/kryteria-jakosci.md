---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/kryteria-jakosci.md
temat: "Po czym poznać obraz dobry i słaby, progi liczbowe i lista kontrolna przed oddaniem"
---
# Kryteria jakości

Kiedy czytać ten plik: przed oddaniem wyniku. Każde kryterium ma próg liczbowy albo pytanie, na które odpowiadasz oglądając obraz (`Read`).

## Progi liczbowe

| Cecha | Dobry | Granica | Słaby |
|---|---|---|---|
| SSIMULACRA2 eksportu względem wzorca | ≥ 80 (strona), ≥ 90 (portfolio, druk z bliska) | 70–80 (miniatury, tła) | < 60 |
| butteraugli eksportu | ≤ 1,0 | 1–2 | > 2 |
| kontrast tekstu pod napisem (najgorszy blok) | ≥ 4,5:1 | 3:1 (tekst duży) | < 3:1 |
| kontrast logo na tle | ≥ 3:1 | 2,5:1 | < 2,5:1 |
| szerokość względem celu | równa celowi lub `srcset` z 2× | do 20% powyżej | > 2× celu |
| bity na piksel zdjęcia WWW | 0,5–2 | do 3 | > 3 (za ciężkie) albo < 0,3 (artefakty) |
| TAC w CMYK | ≤ limit profilu (300 lub 330%) | limit + 5 | powyżej |
| rozdzielczość druku | 300 dpi (bliskie oglądanie), 150 dpi (plakat) | 200 dpi | < 150 dpi |
| prześwietlenie (czyste 255) | < 1% | 1–2% | > 2% |
| odchyłka punktu zainteresowania od trójpodziału (gdy zasada obowiązuje) | < 6% | 6–12% | > 12% |

## Pytania dla oka

1. **Orientacja**: czy zdjęcie stoi prosto, horyzont poziomo?
2. **Kadr**: czy punkt zainteresowania jest cały i na przecięciu albo celowo w środku? Czy krawędzie nie tną nadgarstków, kolan, głowy?
3. **Ostrość w 100%**: czy najważniejszy fragment jest ostry, a skalowanie nie zostawiło aureoli?
4. **Barwa**: czy skóra, niebo, produkt mają wiarygodny odcień i czy obraz nie jest wyblakły (brak profilu) albo przesycony?
5. **Gradient**: czy niebo i tło są płynne (bez pasów)?
6. **Tekst**: czy czyta się w rozmiarze 400 px? Czy polskie znaki są poprawne?
7. **Nakładki**: czy znak wodny nie zasłania najważniejszego, a gradient pod tekstem nie brudzi całego zdjęcia?
8. **Spójność kompletu**: czy kadry, tonacja, margines i krój są jednakowe we wszystkich plikach serii (arkusz)?

## Lista kontrolna przed oddaniem

- [ ] obejrzałem wynik (`Read` na pliku albo arkuszu), w tym wycinek 100%
- [ ] `-auto-orient` zrobione przed `-strip`
- [ ] wymiary zgodne ze zleceniem, bez powiększania
- [ ] jakość dobrana miarą, próg zapisany przed kodowaniem
- [ ] profil: sRGB dla ekranu, ICC papieru dla druku; `kontrola-obrazu.sh` bez ostrzeżeń
- [ ] metadane: bez GPS i danych osobowych, jeśli obraz jest publikowany
- [ ] oryginały nietknięte, licznik wejść i wyjść zgodny
- [ ] raport zawiera: ścieżki, wymiary, rozmiary, miarę, czas, wady poza zakresem

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/kryteria-jakosci.md`
