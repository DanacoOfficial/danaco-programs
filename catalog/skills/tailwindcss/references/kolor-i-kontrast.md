---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/kolor-i-kontrast.md
temat: "Budowa palety w OKLCH, neutralne z odcieniem, akcent, kolory stanów, kontrast WCAG 2 i APCA z progami i poleceniami pomiaru"
---

# Kolor i kontrast

Kiedy czytać ten plik: przy tworzeniu palety, doborze koloru tekstu na kolorze marki, wyborze koloru
akcentu i zawsze, gdy skrypt zgłasza kontrast. Kolor to najczęstsze źródło dwóch błędów: stron
„pstrokatych” (za dużo odcieni) i „wyblakłych” (za mały kontrast, szarość bez hierarchii).

## Struktura palety

| Warstwa | Ile | Rola |
|---|---|---|
| neutralne | 9–11 stopni (50…950) z odcieniem marki | tła, tekst, obramowania — 60–90% powierzchni |
| marka (akcent) | 1 rodzina, 9–11 stopni | przyciski główne, linki, zaznaczenia — 5–10% |
| stany | błąd, ostrzeżenie, sukces, informacja (po 1 parze: tło + tekst) | komunikaty, statusy |
| dodatkowy (opcjonalnie) | 1 | wyróżnik drugorzędny (np. żółty „polecany” w cenniku) |

Podział 60–30–10: neutralne tło i powierzchnie, neutralne ciemniejsze (tekst, obramowania), akcent.
Akcent użyty wszędzie przestaje być akcentem.

### Neutralne z odcieniem

Czysta szarość (`#808080`, `neutral-*`) obok koloru marki wygląda martwo. Dodaj do neutralnych 0,004–0,02
chromy w odcieniu marki albo odcieniu ciepłym/chłodnym wynikającym z koncepcji:

```css
--color-neutralny-100: oklch(0.965 0.006 255);   /* chłodny, niebieskawy */
--color-papier:        #f5efe4;                  /* ciepły, kremowy (stolarnia) */
```

### Skala marki w OKLCH

Stała jasność kroków, chroma najwyższa w środku, odcień stały (`assets/tokeny-startowe.css`):

| Krok | L (jasność) | Użycie |
|---|---|---|
| 50–100 | 0,97–0,94 | tło zaznaczenia, plakietka |
| 200–300 | 0,88–0,80 | obrys aktywny, tło hover |
| 400–500 | 0,70–0,60 | ikony, wypełnienia (nie tekst) |
| 600–700 | 0,52–0,45 | przycisk główny, tekst linku na bieli |
| 800–950 | 0,38–0,22 | nagłówki marki, tło ciemnej sekcji |

Dlaczego OKLCH: równe kroki L wyglądają jak równe kroki jasności (HSL kłamie przy żółciach i
błękitach), a kontrast przewidujesz z L bez uruchamiania pomiaru. Mimo to **każdą parę tekst–tło
mierz**: przeliczenie L → kontrast zależy od odcienia.

## Kontrast: dwie miary, kiedy która

| Miara | Próg tekstu | Próg elementu UI | Użycie |
|---|---|---|---|
| WCAG 2 (współczynnik) | 4,5:1 (3:1 dla dużego) | 3:1 | wymóg prawny i umowy; skrypt: **błąd** |
| APCA (Lc) | wg rozmiaru i grubości, patrz niżej | Lc ≥ 30–45 | dobór koloru; skrypt: **ostrzeżenie** |

APCA jest dokładniejsza dla ciemnych motywów i cienkiego pisma, a WCAG 2 bywa zbyt łagodna dla jasnych
tekstów na ciemnym tle. Przestrzegaj obu: WCAG jako dolnej granicy, APCA jako celu.

| Rozmiar i grubość | Min. \|Lc\| | Zalecany \|Lc\| |
|---|---|---|
| treść 16–18 px, 400 | 75 | 90 |
| tekst pomocniczy 14 px, 400 | 75 | 80 |
| mały drobny tekst < 12 px | 90 | — |
| 16 px pogrubiony (≥ 700), przyciski | 60 | 75 |
| nagłówek ≥ 24 px, 400 | 60 | 75 |
| nagłówek ≥ 24 px, ≥ 700 | 45 | 60 |
| duży tekst ≥ 36 px | 45 | 60 |
| obramowanie pola, ikona informacyjna | 30 (WCAG: 3:1) | 45 |

### Polecenia

```bash
apca-kontrast '#4d4132' '#f5efe4'       # tekst przygaszony na papierze:  Lc 83.8
apca-kontrast '#ffffff' '#8a4719'        # biały na drewnie:               Lc -88.8
apca-kontrast '#b9ac96' '#1e1913'        # ciemna sekcja, za słaby:        Lc -56.8
```

Kolory zawsze w apostrofach, **najpierw tekst, potem tło**; `|Lc|` porównuj z progami. Skrypt paczki
liczy te same wartości z DOM (jego implementacja APCA daje wyniki identyczne z `apca-kontrast`) i
robi to dla każdego tekstu na wyrenderowanej stronie.

## Naprawianie kontrastu: co zmieniać

1. **Tekst na kolorze marki zawodzi** (biały na `#e0662a` = Lc 66,7; czarny 42,8): przyciemnij tło
   przycisku (L − 0,05…0,10 w OKLCH) zamiast zmieniać tekst; marka zwykle da się zachować w 600–700.
2. **Kolor marki jako tekst na jasnym tle** (link, etykieta): użyj ciemniejszego stopnia niż kolor
   wypełnień. Dane z wzorca stolarni: `#8a4719` na papierze Lc 74,7 (poniżej 75) → `#7f4015` Lc 77,9;
   na ciemniejszym tle sekcji (`#ebe2d0`) nawet to daje Lc 70,4 → wariant `drewno-ciemne #6b3510`.
3. **Tekst przygaszony**: `#5a4d3e` na `#ebe2d0` = Lc 71,7 → `#4d4132` = Lc 76,4. Różnica ledwo widoczna
   okiem, a przekroczenie progu — liczone.
4. **Tło ciemne**: tekst pomocniczy ma być jaśniejszy, niż podpowiada intuicja (patrz `tryb-ciemny.md`).
5. **Tekst półprzezroczysty** (`text-white/70`): pomiar miesza go z tłem; na zdjęciach i gradientach
   tło jest złożone, więc mierz najgorsze miejsce.

## Kolory stanów

- Błąd, ostrzeżenie, sukces, informacja: pary tło + tekst o kontraście ≥ 4,5:1 (np. tło `#fde4e1`,
  tekst `#8a160b`), a nie sam kolor tekstu na białym.
- **Nigdy sam kolor**: dodaj ikonę o różnym kształcie i słowo („Problem z adresem”, „Dostarczone”).
  8% mężczyzn ma zaburzenie widzenia czerwieni i zieleni; komunikat błędu tylko na czerwono przepada.
- Błąd w polu: obramowanie 2 px w kolorze błędu + tekst pod polem z ikoną + `aria-invalid`.

## Tekst na obrazie

1. Nakładka (`bg-black/55`) albo gradient liniowy w jednym odcieniu od strony tekstu.
2. Pomiar najgorszego miejsca: próbki kolorów pod tekstem
   (`magick obraz.png -crop 80x40+X+Y -resize 1x1 -format '%[pixel:p{0,0}]' info:`), potem `apca-kontrast`.
3. Skrypt paczki oznacza takie teksty jako „tło złożone” i prosi o sprawdzenie wzrokiem.

## Palety z gotowców

- Z istniejącej strony: `dembrandt URL --tailwind --no-sandbox` i `designlang URL -o katalog`
  (`gotowce.md`); wyniki to szkic, kontrast przelicz własnym pomiarem.
- Z jednego koloru marki do motywu shadcn: `motyw-shadcn` (42 presety); sam kolor główny nie zmienia
  koloru tekstu na przycisku, więc kontrast sprawdź.
- Skala OKLCH: `python-kolor` i `pastel` (konwersje, przyciemnianie, gradienty percepcyjne).

## Czego nie robić

| Błąd | Skutek |
|---|---|
| paleta domyślna Tailwinda (`indigo-600`, `gray-500`) bez decyzji | strona jak tysiące innych |
| 6 odcieni szarości do tekstu | brak hierarchii (Lc 70, 72, 75, 78…) |
| akcent na nagłówkach, linkach, ikonach, ramkach jednocześnie | brak punktu skupienia |
| biały `#fff` tło i czarny `#000` tekst | zbyt ostre; ciemny granat/brąz Lc ≈ 90–100 daje spokój |
| kolor wpisany `text-[#7a3c12]` w HTML | rozjazd palety; token w `@theme` |
| tekst `opacity-60` zamiast koloru | kontrast zależy od tła, nie do przewidzenia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/kolor-i-kontrast.md`
