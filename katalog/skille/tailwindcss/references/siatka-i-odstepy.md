---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/siatka-i-odstepy.md
temat: "Siatka, skala odstępów, grupowanie przez odstęp, rytm sekcji, gęstość i zagnieżdżone promienie"
---

# Siatka i odstępy

Kiedy czytać ten plik: gdy układ wygląda „rozpływająco”, „ciasno” albo „równo, ale martwo”, przy
projektowaniu siatki strony i przy ustawianiu gęstości aplikacji. Odstępy są głównym narzędziem
grupowania: dobrze dobrane zastępują ramki, tła i linie.

## Skala odstępów

Tailwind 4 liczy każdy odstęp jako `n × --spacing` (domyślnie 0,25 rem = 4 px), więc `p-13` działa,
ale nie każda liczba jest dobrym wyborem. Używaj **skali o rosnących krokach**:

| Token | px | Do czego |
|---|---|---|
| `1`–`2` | 4–8 | odstęp ikony od tekstu, wiersz w gęstej liście |
| `3` | 12 | padding małych kontrolek, odstęp etykieta–pole |
| `4` | 16 | podstawowy odstęp w grupie, padding pola |
| `6` | 24 | odstęp między akapitem a działaniem, padding karty (mała) |
| `8` | 32 | padding karty, odstęp między grupami w sekcji |
| `12`–`16` | 48–64 | odstęp między blokami w sekcji |
| `24`–`32` | 96–128 | pionowy padding sekcji na komputerze |

Liczby nieparzyste większe niż 4 (`p-5`, `gap-7`, `mt-9`) są dopuszczalne, gdy wynikają z rytmu
treści (np. 28 px = interlinia); w innym razie są sygnałem „na oko”. Pomiar paczki wypisuje wartości
odstępów niebędące wielokrotnością 2 px (`odstępy poza siatką 2px`).

Odstęp własny projektu jako token: `--spacing-sekcja: clamp(4rem, 2.6rem + 6vw, 7.5rem);`
daje `py-sekcja`, `gap-sekcja` (sprawdzone). Wyliczenie płynnej wartości:
`python3 $SKILL_DIR/scripts/plynny-rozmiar.py 4 7.5`.

## Reguła bliskości: odstęp wewnątrz < odstęp między

Oko łączy elementy bliskie i rozdziela dalekie. Zasada liczbowa: **odstęp między grupami ≥ 2 ×
odstęp wewnątrz grupy**.

```html
<!-- Słabo: wszystko co 24 px, grupy się zlewają -->
<div class="space-y-6">…etykieta, nagłówek, akapit, przycisk, etykieta, nagłówek…</div>

<!-- Dobrze: wewnątrz 8–20 px, między grupami 64 px -->
<section class="mt-16"><p class="text-etykieta">Oferta</p>
  <h2 class="mt-4 …">Cztery rzeczy</h2><p class="mt-5 …">Opis</p></section>
```

Test: zrób zrzut, rozmyj go (przymruż oczy) — grupy mają być widoczne jako bloki. Jeśli widzisz
jednolitą masę, zwiększ odstępy między grupami, zanim dodasz ramki.

## Siatka strony

| Element | Wartość | Uwagi |
|---|---|---|
| kontener | `max-w-6xl` (72 rem) do `max-w-7xl` (80 rem) + `px-5 md:px-8` | boczne marginesy 20–32 px na telefonie, na komputerze większe |
| kolumny | 12 (`lg:grid-cols-12`), podział 5/7, 4/8, 3/9, 6/6 | układ asymetryczny daje hierarchię, równy 6/6 jej nie daje |
| rozstaw kolumn | `gap-8` do `gap-14` | odstęp pionowy mniejszy niż poziomy bywa lepszy w treściach |
| tekst | `max-w-[34rem]` (ok. 65 znaków) | węższy niż kolumna siatki, wyrównany do lewej krawędzi |
| obraz lub rysunek | cała szerokość kolumny, `aspect-*` | stałe proporcje zapobiegają skokom |

Zasada wyrównań: lewe krawędzie nagłówków, akapitów, przycisków i kart leżą na tych samych kilku
liniach. Element wysunięty o 8 px wygląda jak błąd, wysunięty o 48 px — jak decyzja. Wzorzec:
sekcje `assets/wzorce/stolarnia` mają wspólną lewą krawędź kontenera, a prawa kolumna zaczyna się na
`lg:col-span-4`/`col-span-8` w każdej sekcji.

## Rytm sekcji

| Typ strony | Pionowy padding sekcji | Uwagi |
|---|---|---|
| marketingowa | 80–128 px komputer, 56–80 px telefon (`py-sekcja`) | przestrzeń jest sygnałem wartości |
| treściowa (blog, dokumentacja) | 48–72 px | gęstsza, bo czytanie |
| aplikacja | 24–32 px między blokami strony | gęstość jest wartością |

Zmienność: naprzemiennie sekcja luźna (duży nagłówek, mało treści) i gęsta (lista, tabela); trzy
sekcje o identycznej strukturze pod rząd wyglądają jak szablon. Zmieniaj tło co 1–3 sekcje
(`bg-papier-glebszy`, ciemna sekcja procesu), nie co każdą.

## Gęstość według typu produktu

| Produkt | Wysokość wiersza listy | Wysokość pola i przycisku | Padding karty | Treść |
|---|---|---|---|---|
| panel, tabela | 40–48 px | 36 px komputer, 44 px telefon | 16–20 px | 14 px |
| formularz | — | 48 px (`h-12`) | 24–32 px | 16 px |
| strona marketingowa | — | 48–56 px | 28–40 px | 17–18 px |

Cele dotyku: **≥ 44 px** wysokości dla głównych kontrolek na telefonie (WCAG 2.2 wymaga minimum 24 px;
pomiar paczki ostrzega poniżej 40 px na ≤ 640 px). Wariant responsywny: `h-11 sm:h-9`.

## Promienie i odstępy w zagnieżdżeniu

Element wewnątrz karty o promieniu `R` i paddingu `P` powinien mieć promień `R − P` (minimum 2–4 px).
Przykład: karta `rounded-2xl` (16 px) z paddingiem 12 px → obraz w środku `rounded-sm` (4 px).
Obraz z promieniem 16 px w karcie 16 px z paddingiem 12 px wygląda na krzywy, bo krzywizny nie są
współśrodkowe.

## Wyrównanie optyczne

- Ikona obok tekstu: ikona 16–20 px, odstęp 8–12 px (`gap-2`/`gap-3`), wyśrodkowana względem **wysokości
  x** tekstu; `items-center` zwykle wystarcza, a przy wielu wierszach `items-start` z `mt-0.5`.
- Duży nagłówek ma optycznie większy lewy margines (litery o obłym kształcie): przesunięcie
  `-ml-[0.04em]` poprawia wyrównanie do akapitu pod spodem.
- Przycisk: padding poziomy ≈ 1,5–2 × pionowego (`h-12 px-6`), tekst pogrubiony 500–600.

## Najczęstsze usterki odstępów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sekcje „zlewają się” | ten sam `py` i brak zmiany tła | token `py-sekcja` + naprzemienne tło |
| nagłówek bliżej poprzedniej sekcji niż własnej treści | równy `my-*` | `mt-14` nad, `mt-4` pod |
| karty o różnej wysokości w rzędzie | treść różnej długości | `grid` z `items-stretch`, stopka karty `mt-auto` |
| ciasny telefon | boczny padding < 16 px | `px-5` (20 px) |
| za luźny telefon | `py-24` bez wariantu | `py-sekcja` (płynny) |
| tabela dotyka krawędzi | brak paddingu kontenera | `px-4 sm:px-6` na `main` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/siatka-i-odstepy.md`
