---
skill: dssim
danaco-id: danaco-id-0961
program: dssim
plik: references/kalibracja-progow.md
temat: "Kalibracja progów dssim dla kompresji i skalowania, ograniczenia metryki oraz porównanie z ssimulacra2 i odiff"
---
# Kalibracja progów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy ustalasz próg akceptacji dla kompresji obrazów, tłumaczysz klientowi wynik pomiaru albo wybierasz między
dssim, ssimulacra2 i odiff.

## Skąd się biorą progi

Liczba dssim zależy od treści obrazu: zdjęcie z fakturą (liście, tkanina) przy tej samej jakości JPEG daje większą wartość niż gładkie
niebo. Dlatego próg ustala się na próbce reprezentatywnej dla serii i potwierdza okiem. Wartości poniżej pochodzą z serii zdjęć
portretowych i krajobrazowych 1200 px z zasobów serwera; używaj ich jako punktu wyjścia.

| Zastosowanie | Próg dssim |
|---|---|
| hero, portfolio, zdjęcia wystawowe | do 0,0010 |
| zdjęcia w treści strony | do 0,0025 |
| miniatury, tła, obrazy poglądowe | do 0,0050 |
| ostrzeżenie o zmianie treści (zrzuty UI) | powyżej 0,010 |

## Zależność od kodera (zdjęcie 1200 px)

| Koder i jakość | Rozmiar | dssim |
|---|---|---|
| MozJPEG 50 | 49,5 KB | 0,00432 |
| MozJPEG 70 | 72,7 KB | 0,00246 |
| MozJPEG 90 | 165,6 KB | 0,00070 |
| WebP 75 | 69,3 KB | 0,00236 |
| AVIF 70 | 57,9 KB | 0,00240 |

Przy podobnej jakości (0,0024) AVIF jest o ok. 20% mniejszy niż MozJPEG, co uzasadnia wybór formatu liczbami.

## Czego metryka nie pokazuje

- **Małe zmiany lokalne**: znak wodny, błąd ceny lub tekst zajmują ułamek powierzchni; liczba może być porównywalna z szumem kompresji.
  Sprawdź mapę różnic i teksty weryfikuj asercją, nie obrazem.
- **Przesunięcie o 1 px** daje dużą wartość (0,0130 w próbie), mimo że oko widzi niewiele; metryka strukturalna wymaga zgodności geometrii.
- **Drobne zmiany koloru** (odcień o 1 stopień: 0,00016) są niemal niewidoczne dla metryki; zmiany marki wymagają porównania wartości koloru.
- **Różne obrazy** nie mają wspólnej skali; nie porównuj liczb z różnych serii.

## Który program do jakiego pytania

| Pytanie | Program |
|---|---|
| czy kompresja zepsuła zdjęcie, dobór jakości | dssim (próg 0,0010 do 0,0050) |
| ocena na skali 0–100 z progami „dobry/zły” | ssimulacra2 |
| czy zrzut strony zmienił się piksel po pikselu, kod 0, 21 lub 22 | odiff |
| katalogi zrzutów z raportem HTML | reg-cli |

dssim jest wolniejszy od odiff (0,9 s wobec 0,1 s na obrazie 4K), ale zgodniejszy z oceną człowieka dla zmian rozkładu szczegółów.

## Procedura zatwierdzenia serii

1. Wybierz 3–5 zdjęć o różnej fakturze (gładkie niebo, drobne szczegóły, twarz).
2. Zmierz dssim dla kilku wartości jakości (skrypt `scripts/porownaj-obrazy.sh`) i wybierz najniższą jakość pod próg.
3. Oglądnij wariant w powiększeniu 100% dla zdjęcia o największej wartości dssim.
4. Zastosuj ustawienie do całej serii; zdjęcia, które przekraczają próg mimo ustawienia, przetwórz ponownie z wyższą jakością.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dssim` · danaco-id-0961 · plik `references/kalibracja-progow.md`
