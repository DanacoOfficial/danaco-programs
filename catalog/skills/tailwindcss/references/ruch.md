---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/ruch.md
temat: "Ruch w interfejsie: cel, czasy, krzywe, wejścia z starting:, ograniczanie ruchu, kontrola animacji nieskończonych"
---

# Ruch

Kiedy czytać ten plik: przy każdej animacji, przejściu, spinnerze, szkielecie ładowania i
rozwijanej sekcji. Ruch ma trzy uzasadnienia: **informacja zwrotna** (przycisk reaguje), **orientacja**
(skąd coś się wzięło i dokąd poszło) i **uwaga** (wskazanie zmiany). Ruch dla ozdoby męczy i jest
barierą dla osób z zaburzeniami przedsionkowymi.

## Czasy

| Rodzaj | Czas | Przykład |
|---|---|---|
| informacja zwrotna na kontrolce | 100–150 ms | zmiana koloru tła przycisku (`duration-150`) |
| naciśnięcie | 100–140 ms | `active:scale-[0.97]` |
| przejście stanu | 200–300 ms | rozwinięcie sekcji, obrót strzałki (`duration-200`) |
| pojawienie się elementu | 300–500 ms | okno, menu, karta (`animate-wejscie`) |
| duża zmiana układu | 400–600 ms | przeniesienie panelu |
| maksimum | 800 ms | wszystko dłuższe jest czekaniem |

Mniejsze elementy szybciej, większe wolniej; powrót (zamknięcie) krócej niż wejście o 20–30%.

## Krzywe

| Sytuacja | Krzywa | Tailwind |
|---|---|---|
| element **wchodzi** | wyhamowanie na końcu (ease-out) | `ease-out` albo token `--ease-wyjscie: cubic-bezier(0.22, 1, 0.36, 1)` |
| element **wychodzi** | przyspieszenie (ease-in) | `ease-in` |
| zmiana w miejscu | ease-in-out | `ease-in-out` |
| liniowo | tylko spinner i pasek postępu | `linear` |
| sprężyna | oszczędnie (potwierdzenia) | `cubic-bezier(0.34, 1.56, 0.64, 1)` |

## Co animować

Animuj `transform` i `opacity` (kompozytor, bez przeliczania układu) i kolory. Nie animuj
`width`, `height`, `top`, `left`, `margin` — przeliczają układ i powodują zacięcia. Do zmiany
wysokości użyj `grid-template-rows: 0fr → 1fr` albo `details` z natywnym zachowaniem.

```html
<a class="transition-colors duration-150 hover:bg-akcent-najazd">…</a>
<svg class="transition-transform duration-200 motion-reduce:transition-none group-open:rotate-45" …/>
```

## Wejścia z `starting:`

Wariant `starting:` (`@starting-style`) pozwala animować element od pojawienia się w DOM, także okna
`dialog` i `popover`, bez JavaScriptu:

```html
<dialog class="opacity-100 transition-all duration-300 starting:opacity-0 starting:translate-y-2 backdrop:bg-tusz/55 backdrop:backdrop-blur-sm">
```

Dla wejścia strony: token `--animate-wejscie` z `@keyframes` w `@theme` (`assets/tokeny-startowe.css`)
i klasa `motion-safe:animate-wejscie` na sekcjach; opóźnienia kaskady przez `style="animation-delay:…"`
lub `delay-75`, `delay-150` (nie więcej niż 5 elementów w kaskadzie; całość ≤ 600 ms).

## Ograniczanie ruchu

Wymóg dostępności (WCAG 2.3.3, preferencja `prefers-reduced-motion: reduce`). Trzy poziomy ochrony:

1. **Globalnie** w `podstawy.css`: przy `reduce` animacje skracane do 0,01 ms i jednokrotne,
   płynne przewijanie wyłączone (jedyne uzasadnione `!important` w paczce).
2. **Na elemencie**: `motion-safe:` dla ruchu ozdobnego i `motion-reduce:` dla wyłączenia.
   Przejścia koloru mogą zostać.
3. **Zastąpienie ruchu informacją**: spinner pod `motion-safe:animate-spin`, a obok zawsze tekst
   „Wysyłanie…”; szkielet pod `motion-safe:animate-pulse`.

**Animacje nieskończone** (spinner, pulsowanie, „oddech” poświaty) muszą się zatrzymywać przy
`reduce`. Skrypt paczki włącza emulację `reduce` i zgłasza **błąd**, jeśli którakolwiek animacja
nieskończona nadal działa (przykład: e-kancelaria miała dwie takie animacje).

Parallax, auto-przewijane karuzele, migotanie > 3 razy na sekundę: nie stosuj; jeśli koncepcja ich
wymaga, zapewnij przycisk pauzy i wariant bez ruchu.

## Osobowość ruchu

Ruch ma charakter wynikający z koncepcji (`koncepcja.md`): narzędzie dyspozytora — krótkie,
suche przejścia 100–150 ms; spokojny gabinet — wolne, miękkie 250–300 ms; handlowy cennik — krótka
sprężyna na wyborze planu. Nie mieszaj osobowości w jednym produkcie.

## Wydajność

- `will-change` tylko krótko i tylko dla elementów animowanych w tej chwili.
- `backdrop-blur` kosztuje: nie więcej niż 1–2 na ekranie, nie na dużych powierzchniach przewijanych.
- Animacje na `transform`; unikaj `filter` na dużych elementach w pętli.
- Zmierz `lighthouse` (`integracje.md`): CLS < 0,1 (obrazy z wymiarami), TBT niskie.

## Najczęstsze błędy

| Błąd | Skutek | Naprawa |
|---|---|---|
| `transition-all` | animuje właściwości, których nie chciałeś, zacięcia | nazwane: `transition-colors`, `transition-transform` |
| 600 ms na przycisku | aplikacja wydaje się ociężała | 150 ms |
| ease-in przy wejściu | element „zawisa” na początku | ease-out |
| bez wariantu `motion-*` | animacje mimo preferencji | `motion-safe:` / `motion-reduce:` + reguła globalna |
| ruch bez funkcji (pływające karty) | rozproszenie | usuń albo uzasadnij w karcie koncepcji |
| animacja po każdym renderze | migotanie przy odświeżaniu danych | animuj tylko pierwsze pojawienie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/ruch.md`
