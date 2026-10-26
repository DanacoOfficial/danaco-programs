---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/kryteria-jakosci.md
temat: "Po czym poznać ekran z shadcn/ui dobry i słaby: progi liczbowe, trzy narzędzia kontroli, lista kontrolna przed oddaniem"
---

# Kryteria jakości

Kiedy czytać ten plik: gdy oceniasz własny ekran przed oddaniem albo cudzy przed scaleniem. Wszystkie
progi mają narzędzie, które je liczy; wynik liczbowy idzie do raportu.

## Trzy kontrole maszynowe

| Kontrola | Polecenie | Próg przejścia |
|---|---|---|
| kod ekranów | `python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py src` | `Razem błędów: 0`; ostrzeżenia uzasadnione |
| motyw | `python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py src/index.css` | `Razem par poniżej progu: 0` |
| ekran w przeglądarce | `$SKILL_DIR/scripts/zrzuty-projektu.sh PROJEKT WYNIKI` (+ `--ciemny`) | `Razem błędów we wszystkich scenariuszach: 0` |
| klawiatura | `node $SKILL_DIR/scripts/dostepnosc-klawiatury.mjs ADRES wzorzec.json` | `Razem błędów: 0` |
| typy i budowa | `npx --no-install tsc -b` i `npx --no-install vite build` | bez błędów |

## Progi pomiaru ekranu (375, 768, 1280 px)

| Kryterium | Próg | Rodzaj |
|---|---|---|
| poziome przewijanie strony | 0 px | błąd |
| kontrast WCAG tekstu | ≥ 4,5:1 (≥ 3:1 dla ≥ 24 px lub ≥ 18,66 px pogrubionego) | błąd |
| kontrast APCA (Lc) | ≥ 75 dla 14 px/400, ≥ 60 dla 16 px/700, ≥ 90 dla < 12 px | ostrzeżenie |
| cel dotyku | ≥ 24 px (z `::after`), ≥ 40 px na telefonie | błąd / ostrzeżenie |
| nazwa dostępna elementów interaktywnych | każdy | błąd |
| `h1` | dokładnie jeden | błąd |
| `lang`, tytuł strony | `lang="pl"`, tytuł produktu | błąd / ostrzeżenie |
| landmarki `main` | jeden | błąd |
| nieskończone animacje przy reduced-motion | 0 | błąd |
| ostrzeżenia Radix w konsoli | 0 | błąd |
| błędy konsoli, odpowiedzi HTTP ≥ 400 | 0 | błąd |
| obrys fokusu po Tab (40 kroków) | każdy element | błąd |
| rozmiary tekstu | ≤ 14 różnych (wzór: 5–6) | ostrzeżenie |
| odstępy poza siatką 2 px | brak wartości nieparzystych | informacja |
| wiersz akapitu | ≤ 85 znaków | ostrzeżenie |

## Progi koncepcji i kompozycji (oglądasz zrzut)

| Kryterium | Dobry wynik |
|---|---|
| pierwsze spojrzenie | tytuł strony, potem akcja główna, potem pierwszy wiersz danych |
| akcent | w 1–3 miejscach ekranu (przycisk główny, licznik, aktywna pozycja) |
| przyciski | jeden `default`; ≤ 4 warianty w pliku |
| karty | brak zagnieżdżonych; ≤ 3 w pliku, każda uzasadniona |
| tabela | kwoty wyrównane do prawej, cyfry tabelaryczne, status z tekstem, wiersz ≥ 56 px przy dwóch liniach |
| stany | 5 stanów ze zrzutem (dane, pusty, ładowanie, błąd, brak wyników) |
| tryb ciemny | tło nie czarne, powierzchnie jaśniejsze z wysokością, ta sama hierarchia |
| treść | z dziedziny, po polsku; bez „Dashboard”, bez zmyślonych wskaźników |
| tożsamość | po zasłonięciu nazwy widać branżę i charakter (nie domyślny wygląd) |

## Czerwone flagi (natychmiast wracasz do pracy)

- `Razem błędów` > 0 w którymkolwiek narzędziu.
- Ekran wygląda tak samo jak `faktury-domyslne` po zamianie tekstów.
- Ostrzeżenia APCA dotyczące tekstu głównego (nie tylko podpisów).
- Zrzut 375 px z przyciętą kwotą, statusem lub akcją.
- Zrzut ciemny z tłem `#000` albo z białym tekstem 100%.
- Brak zrzutu któregoś stanu.

## Lista kontrolna przed oddaniem

1. Karta koncepcji (5 wierszy) i odrzucone kierunki z jednym zdaniem powodu.
2. `kontrast-tokenow.py` = 0 par poniżej progu.
3. `kontrola-kodu-ui.py` = 0 błędów.
4. `zrzuty-projektu.sh` jasny i `--ciemny` = 0 błędów; zrzuty **obejrzane** (Read), z odnotowaniem, co zmieniłeś po oglądaniu.
5. `dostepnosc-klawiatury.mjs` = 0 błędów dla każdego okna, menu i listy.
6. `tsc -b` i `vite build` bez błędów; rozmiar JS i CSS podany w raporcie.
7. `shadcn add NAZWA --dry-run --diff` dla ruszanych plików: brak lokalnych zmian w `ui/*` albo uzasadnienie.
8. Dane o skrajnej długości sprawdzone (długa nazwa, wysoka kwota, brak opisu).
9. W raporcie: liczby z uruchomień, ścieżki zrzutów, ostrzeżenia zostawione z powodem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/kryteria-jakosci.md`
