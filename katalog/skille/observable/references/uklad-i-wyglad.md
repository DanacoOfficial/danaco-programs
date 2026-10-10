---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/uklad-i-wyglad.md
temat: "Układ siatki, typografia, karty KPI, nawigacja i motyw raportu bez szablonowej estetyki"
---

# Układ i wygląd raportu

## Kiedy czytać ten plik

Przy układaniu strony i stylu. Wzorzec: `assets/wzorzec-raportu`. Przegląd galerii wzorców (`wzorce-przegladaj`: arkusze
sekcji stron i interfejsów aplikacji) dał trzy cechy wspólne najlepszych i trzy banały do uniknięcia; reguły niżej to ich
przeniesienie na raport danych.

## Czego uczą najlepsze wzorce

1. **Jedna idea na ekran i wyraźna hierarchia.** Tytuł-wniosek 32 px, zdanie wprowadzające 17–18 px w szarości
   `#5b6573`, potem liczby, potem wykresy. Nigdy dwa równorzędne punkty ciężkości.
2. **Powściągliwa paleta z jednym akcentem** zamiast kolorów dla każdej sekcji.
3. **Rytm i odstępy:** stały moduł (1 rem), sekcje oddzielone przestrzenią, nie liniami.

Banały do uniknięcia: domyślny motyw Frameworka z serifowym krojem i niebieskimi linkami; gradienty i cienie
dekoracyjne; „trzy karty z ikoną-emoji” zamiast liczb, które niosą treść.

## Szkielet strony

| Warstwa | Rozwiązanie we wzorcu |
|---|---|
| Nagłówek | własny pasek `header` w konfiguracji: nazwa raportu po lewej, linki stron po prawej; `sidebar: false`, `pager: false`, `toc: false` |
| Wniosek | `# Tytuł-wniosek` i `<p class="lead">` z liczbami wyliczonymi z danych |
| Liczby kluczowe | `.kpi`: `grid` z `repeat(auto-fit, minmax(11rem, 1fr))`, 3 karty; etykieta małymi literami, wartość 1,9 rem, zmiana pod spodem |
| Wykresy | `.grid.grid-cols-2` Frameworka z kartą `.karta-wykresu`; na wąskim ekranie Framework składa kolumny w jedną |
| Stopka | `footer` z źródłem danych, okresem i jednostką |

## Motyw i style

- **`style` zastępuje motyw.** Plik z `style: "style.css"` wyłącza `theme`. Aby dołożyć własne reguły do motywu, zacznij
  `style.css` od `@import url("observablehq:default.css"); @import url("observablehq:theme-air.css");`. Bez tego strona
  wyświetla się bez żadnych stylów (zrzut: lista numerowana z linkami w kolorze domyślnym). Zmierzone na wersji 1.13.4.
- **Czcionki z Google Fonts** Framework dokłada domyślnie (`globalStylesheets`). To zapytanie do obcego hosta przy każdym
  otwarciu raportu: problem dla prywatności i pracy offline. We wzorcu `globalStylesheets: []` i stos systemowy
  `system-ui, -apple-system, "Segoe UI", Roboto`; kontrola `kontrola-raportu.mjs` zgłasza każdy obcy host.
- **Własny krój** (jeśli marka go ma): plik WOFF2 w `src/` z `@font-face` i `font-display: swap`; podzbiór z
  programów grafiki (`pyftsubset`), nie pełny plik. Przy liczbach `font-feature-settings: "tnum" 1` (cyfry o stałej
  szerokości), żeby kolumny liczb się wyrównywały.
- **Skala pisma:** 13 px (podpisy wykresu, minimum), 15 px (opis), 17–18 px (zdanie), 1,9 rem (liczba KPI), 32 px
  (tytuł). Sześć rozmiarów to maksimum.
- **Wąski ekran:** `.observablehq-header-anchor` (link-kotwica obejmujący cały nagłówek) ma min. 24×24 px, inaczej audyt
  celów dotyku zgłasza błąd (WCAG 2.5.8). Nie dawaj tej regule `text-align: center`: wyśrodkuje wielowierszowe nagłówki
  (zrzut 375 px to pokazał).
- **`html lang`:** Framework go nie ustawia; wzorzec dodaje `<script>document.documentElement.lang = "pl"</script>` w `head`
  konfiguracji. Bez tego czytniki ekranu wymawiają polski tekst po angielsku.
- **Ciemny motyw:** tylko jeśli raport ma go potrzebować; wtedy cała paleta (`akcent`, szarość słupków, tło mapy
  cieplnej) wymaga ponownego pomiaru kontrastu.

## Koncepcja przed wykonaniem

Raport dla klienta ma charakter wynikający z tematu: dla finansów chłód i liczby, dla ekologii papier i ziemia, dla
logistyki mapa i rytm. Zapisz jedno zdanie rdzenia („co ten raport ma sprawić, że odbiorca zrobi?”) i trzy cechy
wizualne, które z niego wynikają (kolor akcentu, krój, gęstość), zanim ruszysz `style.css`. Błąd typowy: poprawny
technicznie raport w domyślnym motywie, bez wyboru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/uklad-i-wyglad.md`
