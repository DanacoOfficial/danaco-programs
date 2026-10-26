---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/kryteria-jakosci.md
temat: "Po czym poznać interfejs dobry i słaby: progi liczbowe, przegląd wzrokiem, lista kontrolna przed oddaniem"
---

# Kryteria jakości

Kiedy czytać ten plik: przed oddaniem każdego wyniku wizualnego i za każdym razem, gdy trzeba
zdecydować, który wariant jest lepszy. Progi są liczbowe, bo „czysto”, „nowocześnie” i „profesjonalnie”
nie dają się zmierzyć, a model skłania się do oceniania własnego wyniku zbyt łaskawie.

## Co mierzy skrypt, a co trzeba obejrzeć

`scripts/zrzuty-i-pomiar.mjs` robi zrzuty (375, 768, 1280 px) i mierzy z DOM po wyrenderowaniu.
Każdy błąd zatrzymuje oddanie (kod wyjścia 1); ostrzeżenie wymaga decyzji i wpisu w raporcie.

| Pomiar | Błąd (blokuje) | Ostrzeżenie | Uwagi |
|---|---|---|---|
| poziome przewijanie | strona szersza niż okno | — | wskazuje winne elementy, także pozycjonowane absolutnie w kontenerze przewijanym |
| treść przycięta (`overflow: hidden`) | `scrollWidth` > `clientWidth` | — | tabela lub etykieta ucięta po cichu |
| kontrast WCAG 2 | < 4,5:1 (tekst), < 3:1 (≥ 24 px lub ≥ 18,66 px pogrubiony) | — | tekst półprzezroczysty mieszany z tłem |
| kontrast APCA (Lc) | — | poniżej progu rozmiaru i grubości | próg: ≥ 45 (≥ 36 px), ≥ 60 (≥ 24 px lub ≥ 16 px/700), ≥ 75 (reszta), ≥ 90 (< 12 px) |
| tło złożone (obraz, gradient) | — | kontrast do sprawdzenia wzrokiem | zmierz najgorsze miejsce pod tekstem |
| cel dotyku | < 24 × 24 px | < 40 px na ≤ 640 px | linki w akapicie wyłączone; kontrolka w `label` liczona jako cały `label` |
| fokus klawiatury | element bez obrysu i cienia po `Tab` | — | typowy skutek `outline-none` |
| nazwa dostępna | przycisk, link lub pole bez nazwy | — | etykieta, `aria-label`, tekst |
| `h1` | liczba ≠ 1 (pomijana przy `--sekcja`) | pominięty poziom nagłówka | — |
| `lang` na `<html>` | brak | — | polska strona: `lang="pl"` |
| obraz | brak `alt` | brak `width` i `height` | przeskok układu (CLS) |
| pole formularza | — | font < 16 px na ≤ 640 px | iOS przybliża stronę po wejściu w pole |
| rozmiary tekstu | — | > 14 różnych rozmiarów (obliczonych) | skala bez dyscypliny; jeden ekran ma 5–9, cała witryna do 14, bo `clamp()` daje inną wartość w każdej szerokości |
| tekst < 12 px | — | każdy | drobny druk bywa zbędny |
| długość wiersza akapitu | — | > 85 znaków | zalecane 45–75 |
| animacje nieskończone przy `prefers-reduced-motion: reduce` | działa choć jedna | — | spinner i szkielet tylko pod `motion-safe:` |
| błędy konsoli, HTTP ≥ 400 | każdy | — | brakujące czcionki, obrazy |

Odstępy poza siatką 2 px skrypt wypisuje informacyjnie (np. `13.6px ×4`): pojedyncze wartości z
`clamp()` są dopuszczalne, a wiele różnych liczb nieparzystych oznacza odstępy wpisane „na oko”.

Skrypt **nie** ocenia: hierarchii, rytmu, proporcji, jakości obrazów, spójności, tego, czy treść ma
sens. To jest przegląd wzrokiem.

## Przegląd wzrokiem: osiem pytań

Otwórz zrzut narzędziem Read i odpowiedz na każde pytanie zdaniem; odpowiedź „chyba tak” znaczy „nie”.

1. **Test mrużenia.** Przymruż oczy (albo zmniejsz zrzut do 300 px): czy widać trzy poziomy — nagłówek,
   główne działanie, reszta? Jeśli wszystko ma tę samą wagę, brakuje hierarchii (`hierarchia-i-kompozycja.md`).
2. **Gdzie ląduje wzrok?** Pierwsze miejsce ma być nagłówkiem lub głównym działaniem, nie dekoracją.
3. **Jeden akcent.** Ile elementów ma kolor akcentu na ekranie? Cel: 1–3. Gdy akcent jest wszędzie, nie
   ma go nigdzie.
4. **Grupowanie odstępami.** Czy odstęp wewnątrz grupy jest wyraźnie mniejszy niż między grupami
   (co najmniej 1:2)? Gdy odstępy są równe, układ się „rozpływa”.
5. **Wyrównania.** Czy lewe krawędzie tekstu, kart i przycisków leżą na kilku wspólnych liniach?
   Dwa prawie równe przesunięcia (12 i 14 px) wyglądają jak błąd.
6. **Ucięcia i łamania.** Czy któryś napis łamie się po jednym słowie, zostawia sierotę („w” na końcu
   wiersza), ma zachodzące elementy, przycięty przycisk?
7. **Powtarzalność.** Czy karty, wiersze i przyciski tego samego rodzaju wyglądają identycznie
   (promień, cień, padding, ikona)? Rozjazd 2 px jest widoczny.
8. **Czy to wygląda jak szablon?** Porównaj z listą z `bledy-typowe-agenta.md`: fioletowo-niebieski
   gradient, trzy równe karty z ikonami w emoji, wyśrodkowany `h1` z hasłem, `shadow-lg` wszędzie,
   szare tło sekcji na przemian. Dwa trafienia — wróć do kroku kierunku.

## Progi wyglądu, których nie da się zmierzyć jedną liczbą

| Cecha | Słabo | Dobrze |
|---|---|---|
| Skala pisma | rozmiary 13, 14, 15, 17, 19, 22 px | 5–7 ról o stałym stosunku (1,2–1,333), nagłówek ≥ 2,5 × treść |
| Interlinia | 1,5 dla wszystkiego | treść 1,55–1,7; nagłówki 1,05–1,2; napisy małe 1,4–1,5 |
| Długość wiersza | 110 znaków na pełną szerokość | 45–75 znaków (`max-w-[65ch]`) |
| Odstępy | wszędzie `p-6` i `gap-4` | skala 4/8/12/16/24/32/48/64/96; sekcje 80–128 px na komputerze |
| Kolor | 6 odcieni niebieskiego i szarości bez barwy | 1 akcent, neutralne z odcieniem marki, kolory stanów |
| Promienie | `rounded-2xl` na wszystkim | 2–3 wartości z logiki (pole < karta < okno) |
| Cienie | `shadow-lg` na każdej karcie | cień tylko dla elementów unoszących się (menu, okno); reszta obrysem |
| Ikony | emoji lub mieszane zestawy | jeden zestaw liniowy, grubość 1,5–2 px, rozmiary 16/20/24 |
| Obraz | losowe zdjęcie stockowe | obraz niosący treść: rysunek, wykres, zdjęcie produktu; w razie braku — typografia |
| Treść | „Odkryj nowe możliwości” | konkret: liczba, nazwa, termin, cena |

## Lista kontrolna przed oddaniem

- [ ] Pomiar w 375, 768 i 1280 px: **0 błędów**; ostrzeżenia wypisane w raporcie z decyzją.
- [ ] Wariant ciemny, jeśli jest w zakresie: ten sam pomiar z `--ciemny --klasa-ciemna dark`.
- [ ] Zrzuty obejrzane (Read), osiem pytań z przeglądu bez „nie”.
- [ ] Macierz stanów: hover, `focus-visible`, `active`, `disabled`, ładowanie, pusty, błąd, sukces
      tam, gdzie występują (`stany-komponentow.md`).
- [ ] Wszystkie kolory i rozmiary z tokenów `@theme`; w HTML brak wartości `#hex` i `[13px]` poza
      uzasadnionymi wyjątkami.
- [ ] Treść po polsku, bez tekstu zastępczego, ze spacjami twardymi po jednoliterowych spójnikach
      (`w&nbsp;domu`) i cudzysłowami „…”.
- [ ] `tailwindcss canonicalize` na zapisie klas nie zmienia nic istotnego; brak klas składanych w kodzie.
- [ ] CSS produkcyjny z `--minify`; rozmiar sprawdzony (typowa strona: 10–30 KB).
- [ ] Procesy w tle (serwery podglądu) zakończone, pliki robocze usunięte.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/kryteria-jakosci.md`
