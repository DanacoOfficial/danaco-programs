---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/bledy-typowe-agenta.md
temat: "czego agent zwykle nie robi albo robi źle przy audycie strony, z poprawkami"
---

# Błędy typowe agenta przy Lighthouse

Kiedy czytać ten plik: przed pierwszym audytem w zleceniu i gdy wynik „nie ma sensu”.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | Uznaje kod wyjścia 0 za sukces | Lighthouse zwraca 0 przy każdym wyniku, także 12 punktów | próg w skrypcie (`nieudane-audyty.py --prog`, `roznica.py --budzet`) albo `lhci assert` |
| 2 | Podaje wynik z jednego przebiegu | na obciążonym serwerze 31–48 dla tej samej strony | `mediana.py`, 3–5 przebiegów, rozrzut obok mediany |
| 3 | Mierzy serwer deweloperski | brak minifikacji i dzielenia kodu, wynik niższy o dziesiątki punktów, poprawki nie przenoszą się na produkcję | `vite build` i `vite preview` |
| 4 | Poprawia bez rankingu | optymalizuje to, co łatwe, nie to, co waży: TBT 30 pkt, LCP 25 pkt, CLS 25 pkt | `przyczyny.py`: od największej liczby punktów do zdobycia |
| 5 | `loading="lazy"` na wszystkich obrazach | zdjęcie główne ładowane późno, LCP rośnie; audyt `lcp-discovery-insight` zgłasza | lazy tylko poniżej pierwszego ekranu; zdjęcie główne `fetchpriority="high"` bez lazy |
| 6 | Obrazy bez `width` i `height` | CLS: układ skacze, gdy obraz się załaduje | atrybuty `width` i `height` albo `aspect-ratio` w CSS |
| 7 | Pasek lub baner wstawiany skryptem nad treścią | CLS 0,3 i więcej | miejsce zarezerwowane w CSS (`min-height`), pasek renderowany w HTML |
| 8 | Duże zadanie JS „bo na laptopie szybkie” | procesor dławiony 4×, zadanie 20 ms to 80 ms, powyżej progu 50 ms | porcje do 8–10 ms (`setTimeout`, `scheduler.yield`), mniej JS na starcie |
| 9 | Kompresuje obraz w tym samym formacie | PNG szumu schudnie o 5 %, a potrzeba 90 % | właściwy format (WebP, AVIF: `cwebp`, `avifenc`), `srcset`, rozmiar nie większy niż wyświetlany; audyt `image-delivery-insight` podaje oszczędność |
| 10 | Porównuje `lhci` z `lighthouse` | Lighthouse 12.6.1 wobec 13.4.1: inne wagi i audyty | przed i po tym samym programem |
| 11 | Zmienia profil między przed a po | telefon i komputer dają inne wyniki tej samej strony | ten sam `--preset` i liczba przebiegów |
| 12 | Nieznana flaga (`--budget-path`, `--emulated-form-factor`) | po cichu ignorowana, kod 0, brak efektu | `--form-factor`, `--preset=desktop`; budżety w `lhci` |
| 13 | Raportuje „100 z dostępności” jako zgodność z WCAG | Lighthouse sprawdza podzbiór reguł axe, nie kontrast w stanach hover ani nawigację klawiaturą | `pa11y`, `axe`, test klawiatury w `playwright` |
| 14 | Audyt strony po przekierowaniu na logowanie | wynik dotyczy formularza logowania | `--extra-headers` z sesją (plik 0600), sprawdzenie tytułu strony w raporcie |
| 15 | Poprawia wydajność kosztem wyglądu | miniatura zamiast zdjęcia, zniknięty element | zrzut po zmianach, obejrzany (`playwright`, `backstop`) |
| 16 | Chrome zostaje po pracy | wspólny serwer, zajęty port | `trap 'kill …' EXIT`; port debugowania powyżej 20000 |
| 17 | Audytuje każdą podstronę ręcznie | godziny pracy i niespójne ustawienia | `unlighthouse` dla całego serwisu |

## Przykład: złe i dobre

Zlecenie „strona sklepu jest wolna”. Zły przebieg: agent minifikuje CSS, dodaje `loading="lazy"` do
wszystkich `<img>`, kompresuje PNG zdjęcia głównego. Pomiar jednym przebiegiem: wynik 38 zamiast 31,
raportuje „poprawione”. Dobry przebieg: `przyczyny.py` pokazuje TBT 27 pkt (zadanie 1803 ms),
LCP 25 pkt (zdjęcie główne 1676 KiB bez `fetchpriority`), CLS 17 pkt (pasek wstawiany skryptem).
Trzy poprawki, każda z hipotezy, pomiar mediany przed i po: 31 → 100, tabela w
`przyklad-petli-sklep.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/bledy-typowe-agenta.md`
