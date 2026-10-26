---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry i słaby raport: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości raportu

## Kiedy czytać ten plik

Po pierwszej budowie i przed oddaniem. Maszynowe progi sprawdza `scripts/kontrola-raportu.mjs`; resztę oceniasz na
zrzutach (Read na PNG, szerokości 1280 i 375 px).

## Progi maszynowe

| Miara | Próg | Skąd |
|---|---|---|
| pismo w wykresach SVG | najmniej 12 px (we wzorcu 13) | czytelność; Plot domyślnie 10 px |
| przewijanie poziome strony | 0 px (dopuszczone 1) przy 375, 768, 1280 | układ responsywny |
| błędy konsoli | 0 | zepsuty wykres, brak danych, ujemne szerokości |
| zapytania do obcych hostów | 0 | czcionki Google i CDN łamią prywatność i pracę offline |
| `html lang` | ustawiony (`pl`) | czytniki ekranu |
| wykres bez znaczników | 0 | pusty wykres to błąd danych lub filtra |
| cele dotyku | ≥ 24 × 24 px | WCAG 2.5.8 |
| kontrast tekstu | ≥ 4,5:1; grafika niosąca znaczenie ≥ 3:1 | WCAG AA |
| paleta kategorii | ΔE2000 ≥ 10 dla każdej wady widzenia | `paleta-cvd.py` |
| rozmiar `dist/` | strona do 1 MB poza silnikami; surowe dane nieobecne | czas ładowania |

## Ocena wzrokiem (zrzut)

Słaby raport: tytuł jako nazwa tabeli; wykresy różnej wysokości bez powodu; legenda daleko od linii; pięć kolorów bez
znaczenia; siatka gęstsza niż dane; napisy nachodzące na siebie przy 375 px; liczby bez jednostki; domyślny serifowy
motyw. Dobry raport: wniosek w tytule, trzy liczby kluczowe, każdy wykres odpowiada na jedno pytanie, jeden akcent,
podpisy przy danych, czytelny na telefonie.

## Lista kontrolna przed oddaniem

1. Każdy wykres ma pytanie, na które odpowiada, i tytuł-wniosek zgodny z danymi (liczby wyliczone, nie wpisane).
2. Forma dobrana do pytania (`dobor-formy-wykresu.md`); słupki od zera; sortowanie zgodne z celem.
3. Polskie liczby, odmiany, daty i jednostki także na osiach; `1 000`, nie `1,000`.
4. Paleta zmierzona `paleta-cvd.py`; kolor nie jest jedynym nośnikiem.
5. `kontrola-raportu.mjs` = 0 błędów; zrzuty 1280 i 375 px obejrzane (opisz w raporcie, co poprawiłeś po zrzucie).
6. Suma kontrolna wejścia równa sumie na stronie; cache ładowarek wyczyszczony przed budową.
7. `dist/` bez danych osobowych i bez surowych rekordów, których odbiorca nie ma widzieć.
8. `base` ustawiony, jeśli hosting pod podkatalogiem; podgląd zatrzymany; stopka ze źródłem i okresem.
9. Brak tekstu zastępczego, komunikatów deweloperskich i nazw technicznych w interfejsie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/kryteria-jakosci.md`
