---
skill: logo-marki
danaco-id: danaco-id-0580
program: logo-marki
plik: references/logo-na-stronie.md
temat: "Logotypy partnerów i integracji na stronie: wybór wariantu, eksport, HTML, kolor, wyrównanie i dostępność"
---

# Logo na stronie

## Kiedy czytać ten plik

Czytaj go, gdy logotypy marek wyeksportowane programem `logo-marki` mają trafić na stronę lub do aplikacji (pasek
integracji, karty partnerów, metody płatności), gdy logo wychodzi czarne w znaczniku `img` albo gdy trzeba
ujednolicić wygląd logotypów o różnych proporcjach.

## Spis treści

1. Procedura dla paska integracji
2. Wybór wariantu
3. Kolor i wytyczne marki
4. HTML
5. Wyrównanie optyczne
6. Dostępność
7. Czego nie robić
8. Pliki z licencją

## 1. Procedura dla paska integracji

1. Wyszukaj każdą markę poleceniem `logo-marki <marka>` i zapisz referencję `iconify:<zestaw>:<slug>` wybranego
   wariantu.
2. Wyeksportuj pliki do katalogu projektu: `logo-marki --svg iconify:simple-icons:<slug> -o public/logos/<slug>.svg`.
   Wiele marek naraz eksportuje `scripts/eksport-logotypow.sh`.
3. Brak lokalnie: `logo-marki <marka> --online`. Z Commons bierz SVG z licencją „Public domain” albo CC0 lub
   CC BY i zanotuj licencję w opcji `--licencja`. Z kluczem działa `logo-marki --domena <domena>`.
4. Wstaw logotypy do HTML (sekcja 4), nadaj stałe wymiary i tekst alternatywny.
5. Sprawdź wytyczne marki przed zmianą koloru lub układu.

## 2. Wybór wariantu

| Miejsce | Wariant |
|---|---|
| pasek „integracje” | mono: Simple Icons lub theSVG |
| karty integracji | kolorowy: gilbarbara `logos:` lub svgl |
| ciemne tło | wariant svgl przeznaczony na ciemne tło (pliki z odmianami jasną i ciemną, na przykład `vercel_dark.svg`) |
| ikona bez nazwy | wariant `-icon` z gilbarbara |
| nazwa marki jako obraz | wordmark |

## 3. Kolor i wytyczne marki

Plik SVG z Simple Icons ma `fill="currentColor"`, więc w znaczniku `<img>` wychodzi czarny. Kolor marki z wyniku
(kolumna `kolor_hex`, na przykład `#FF5A00`) nadaj opcją `--kolor` podczas eksportu:

```bash
logo-marki --svg iconify:simple-icons:allegro --kolor '#FF5A00' -o allegro.svg
```

Wersję monochromatyczną i zmianę koloru stosuj tylko wtedy, gdy wytyczne marki na to pozwalają. Simple Icons podaje
odsyłacz do wytycznych w kolumnie `wytyczne`. Pasek jednolity można uzyskać w CSS: `filter: grayscale(1);
opacity: .7`, a pełny kolor na `:hover`.

## 4. HTML

```html
<img src="/logos/allegro.svg" alt="Allegro" width="120" height="32" loading="lazy">
```

Zasady:

- `alt` to nazwa marki,
- stałe wymiary `width` i `height` zapobiegają przesunięciom układu (CLS),
- `loading="lazy"` dla logotypów poniżej pierwszego ekranu,
- logotypy dekoracyjne w ozdobnym pasku mogą mieć `alt=""`, jeśli nazwy marek podano w tekście obok.

## 5. Wyrównanie optyczne

Logotypy mają różne proporcje. Ustal wspólną wysokość (na przykład 28 do 32 px) i maksymalną szerokość, a nie
jednakowe pudełka. Logo kwadratowe wymaga mniejszej wysokości niż wordmark, bo wygląda na większe.

## 6. Dostępność

- Tekst alternatywny nazywa markę, a nie opisuje kształt.
- Kontrast logotypu mono względem tła powinien spełniać zalecenia WCAG dla elementów graficznych.
- Odnośniki z logotypem mają dostępną nazwę, na przykład `aria-label="Allegro, otwiera stronę partnera"`.

## 7. Czego nie robić

- Nie modyfikuj kształtu logo ani nie łącz go z własnym znakiem.
- Nie używaj logo w nazwie produktu klienta.
- Nie używaj logo z bazy [NIEKOMERCYJNE] w materiałach klienta; do prac komercyjnych `logo-marki <marka> --komercyjne`.
- Nie osadzaj logo w kolorze innym niż kolor marki bez sprawdzenia wytycznych.

## 8. Pliki z licencją

Obok każdego eksportu powstaje plik z licencją. Zostaw go w repozytorium projektu, ale poza katalogiem publicznym,
jeśli nie chcesz go serwować. Przy licencjach z atrybucją (CC BY) umieść podpis w stopce strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo-marki` · danaco-id-0580 · plik `references/logo-na-stronie.md`
