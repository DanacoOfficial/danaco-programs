---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/stany-komponentow.md
temat: "Macierz stanów komponentów w Tailwind: hover, focus-visible, active, disabled, ładowanie, pusty, błąd, sukces, z kodem i progami"
---

# Stany komponentów

Kiedy czytać ten plik: przy każdym przycisku, polu, linku, wierszu listy, karcie i widoku z danymi.
Model zwykle stylizuje stan domyślny i `hover`, a pomija fokus klawiatury, stan nieaktywny, ładowanie,
pusty widok i błąd — dlatego strona wygląda dobrze na zrzucie i zawodzi w użyciu. Stany są
połową wyglądu: to one pokazują, że ktoś o nich pomyślał.

## Macierz do wypełnienia

| Komponent | domyślny | hover | `focus-visible` | active | disabled | ładowanie | błąd | sukces | pusty |
|---|---|---|---|---|---|---|---|---|---|
| przycisk | ● | ● | ● | ● | ● | ● | — | ● | — |
| link | ● | ● | ● | — | — | — | — | — | — |
| pole tekstowe | ● | ● | ● | — | ● | — | ● | ● | — |
| radio, pole wyboru, karta wyboru | ● | ● | ● | — | ● | — | ● | — | — |
| wiersz tabeli, lista | ● | ● | ● (jeśli klikalny) | — | — | szkielet | — | — | ● |
| karta danych | ● | ● (jeśli klikalna) | ● | — | — | szkielet | ● | — | ● |
| widok z danymi | — | — | — | — | — | szkielet | komunikat z ponowieniem | — | stan pusty |

Wypełnij macierz **na etapie projektu**, nie po zrzucie. Pomiar paczki sprawdza fokus (`Tab` po
elementach: czy każdy dostaje obrys lub cień) i animacje przy `prefers-reduced-motion`.

## Przycisk

```html
<button type="button" class="inline-flex h-11 items-center justify-center gap-2 rounded-pole bg-akcent px-5
  font-semibold text-na-akcencie transition-colors duration-150
  hover:bg-akcent-najazd active:translate-y-px
  focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pierscien
  disabled:cursor-not-allowed disabled:bg-obrys disabled:text-przygaszony">Zapisz</button>
```

| Stan | Reguła | Dlaczego |
|---|---|---|
| hover | zmiana koloru tła o 5–8% jasności, 150 ms; nie zmieniaj rozmiaru | stabilny układ |
| `focus-visible` | obrys 2 px, odsunięty 2 px, kolor `pierscien` (kontrast ≥ 3:1 z tłem i z przyciskiem) | nawigacja klawiaturą; dla myszy brak obrysu |
| active | `translate-y-px` lub `scale-[0.97]` (140 ms) | odczucie naciśnięcia |
| disabled | inne tło i tekst, **nie** `opacity-50` na tekście; `cursor-not-allowed` | kontrast zmierzony, WCAG zwalnia nieaktywne, ale użytkownik musi je rozpoznać |
| ładowanie | atrybut `aria-busy="true"`, tekst „Wysyłanie…”, koło tylko pod `motion-safe:animate-spin`, nie `disabled` przez opacity | kontrast tekstu 4,5:1 (pomiar paczki wykrył 2,85:1 przy `bg-akcent/60`) |
| sukces | krótka zmiana etykiety („Zapisano”) z ikoną i `aria-live="polite"` w osobnym elemencie | czytnik ekranu |

Preflight Tailwinda 4 **nie** ustawia `cursor: pointer` na przyciskach; `assets/podstawy.css` robi to dla
`button:not(:disabled)`, `summary`, `label` z polami. `hover:` w v4 działa wyłącznie przy urządzeniach
z hoverem (`@media (hover: hover)`), więc na telefonie nie ma „lepkiego” najazdu — ale też nie wolno
ukrywać akcji, które pojawiają się tylko po najechaniu.

## Fokus: nigdy `outline-none` bez zastępstwa

`outline-none` w Tailwind 4 to `outline-style: none` — fokus znika także w trybie wysokiego
kontrastu. Użyj `outline-hidden` (zostawia obrys przy wymuszonych kolorach) i dostarcz własny:

```html
<input class="… focus-visible:border-akcent focus-visible:shadow-pierscien-pola focus-visible:outline-hidden">
```

Zasady: obrys ≥ 2 px, kontrast ≥ 3:1, widoczny na każdym tle (na ciemnej sekcji inny kolor:
`:focus-visible { outline-color: … }` w kontenerze), nie ucięty przez `overflow-hidden` rodzica
(odsuń `outline-offset` do wnętrza albo użyj cienia). Skrypt paczki zgłasza **błąd** dla elementu,
który po `Tab` nie ma ani obrysu, ani cienia.

## Pole formularza

```html
<label for="telefon" class="block text-etykieta">Telefon</label>
<input id="telefon" type="tel" autocomplete="tel" inputmode="tel" aria-invalid="true" aria-describedby="telefon-blad"
  class="mt-1.5 h-12 w-full rounded-pole border-2 border-blad bg-powierzchnia px-3.5
         focus-visible:shadow-pierscien-bledu focus-visible:outline-hidden">
<p id="telefon-blad" class="mt-1.5 flex gap-1.5 text-pomoc text-blad"><svg …/>Podaj numer telefonu, np. 600 123 456.</p>
```

| Cecha | Próg |
|---|---|
| wysokość | 48 px (formularz), 44 px minimum na telefonie |
| obrys | ≥ 3:1 względem tła (WCAG 1.4.11); `border-obrys-mocny`, nie dekoracyjny `border-obrys` |
| rozmiar tekstu na telefonie | ≥ 16 px (iOS przybliża stronę przy 14 px) |
| etykieta | zawsze widoczna `<label>` (placeholder nie jest etykietą; znika przy wpisywaniu) |
| placeholder | przykład, nie instrukcja; kolor Lc ≥ 60 (`placeholder:text-przygaszony`) |
| błąd | obrys 2 px w kolorze błędu + ikona + tekst pod polem + `aria-invalid` + `aria-describedby`; sam kolor nie wystarcza |
| podsumowanie błędów | blok `role="alert"` nad formularzem z linkami do pól (przy wielu błędach) |
| komunikat błędu | co się stało i co zrobić: „W adresie brakuje znaku @. Przykład: jan@poczta.pl.” |
| autouzupełnianie | `autocomplete`, `inputmode`, `type` zgodne z danymi |

Karta wyboru (radio jako karta): `<label class="… has-[:checked]:border-akcent has-[:checked]:bg-akcent-tlo
has-[:focus-visible]:outline-2">` z ukrytym `<input class="sr-only">`. Pamiętaj: ukryta kontrolka jest
celem dotyku jako cały `label` — pomiar paczki liczy to poprawnie. Pozycja `sr-only` jest
`absolute`: w kontenerze `overflow-x-auto` dodaj `relative`, inaczej strona zyska poziome przewijanie
(wykryto w wzorcu cennika: +75 px).

## Szkielet ładowania

```html
<div role="status" aria-busy="true"><p class="sr-only">Trwa ładowanie danych.</p>
  <div class="space-y-3 motion-safe:animate-pulse" aria-hidden="true">
    <div class="h-8 w-28 rounded-md bg-obrys"></div><div class="h-3 w-full rounded bg-obrys"></div>
  </div>
</div>
```

Szkielet ma kształt przyszłej treści (nagłówek, wiersze, wykres), kolor `bg-obrys`, pulsowanie
tylko pod `motion-safe:`. Po 3–5 s bez odpowiedzi pokaż komunikat i ponowienie. Spinner na krótkie
działania (< 1 s) jest zbędny; szkielet na listy i panele.

## Stan pusty

Budowa: **ikona lub ilustracja dekoracyjna** (`aria-hidden`), **nagłówek** (co tu będzie lub dlaczego
pusto), **jedno zdanie** (jak to zapełnić) i **jedna akcja**. Wzorzec z księgi marki Nexus: „Tu
zamieszkają wspomnienia. Dodaj stare zdjęcia — odnowię je i ułożę w album.” zamiast „Brak danych”.

| Przypadek | Nagłówek | Akcja |
|---|---|---|
| nowy użytkownik | co tu będzie | utwórz pierwszy element |
| wyszukiwanie bez wyników | „Nic nie pasuje do »{zapytanie}«” | zmień frazę, wyczyść filtry |
| wszystko załatwione | „Żadna pozycja nie jest na wyczerpaniu” | zmień progi (opcjonalnie) |
| brak uprawnień | co można zrobić | poproś o dostęp |

## Błąd widoku

```html
<div role="alert" class="flex gap-3 rounded-pole border border-blad-tekst/30 bg-blad-tlo p-3.5 text-blad-tekst">
  <svg …/><div><p class="font-semibold">Nie udało się pobrać statusów od DPD</p>
  <p class="mt-1">Ostatnia udana synchronizacja: dziś o 08:42. Statusy przesyłek mogą być nieaktualne.</p></div>
</div>
<button …>Spróbuj ponownie</button>
```

Struktura (księga Nexus): **co się stało → dlaczego → co dalej**; kod techniczny tylko w rozwijanych
szczegółach; żadnego żartu w błędzie. Zachowaj dane użytkownika (formularz po błędzie ma wartości).

## Status w tabeli i na liście

Plakietka statusu = **ikona o odrębnym kształcie + słowo + kolor** (`Do wysłania` zegar, `W drodze`
ciężarówka, `Problem z adresem` ostrzeżenie, `Dostarczone` ptaszek). Same kolory są niedostępne
dla osób z zaburzeniami widzenia barw. Para tło + tekst o kontraście ≥ 4,5:1 w obu motywach.

## Nawigacja i wiersze klikalne

- Aktualna pozycja: `aria-current="page"` + inny wygląd (tło, grubość), nie sam kolor.
- Wiersz klikalny: `hover:bg-wglebiona`; wybrany: `bg-akcent-tlo/60` + `aria-selected="true"`.
- Rozwijane (`details`/`summary`): ikona obracana `group-open:rotate-45`, `motion-reduce:transition-none`,
  `min-h-11` na `summary`.
- Zakładki: `role="tablist"`, `aria-selected`; wybrana ma tło lub linię, nie sam kolor tekstu.

## Najczęstsze braki

| Brak | Skutek | Naprawa |
|---|---|---|
| tylko `hover:` | klawiatura bez śladu | `focus-visible:` obok każdego `hover:` |
| `disabled:opacity-50` na przycisku z tekstem | kontrast 2–3:1 | inne tło i tekst |
| `outline-none` | fokus znika | `outline-hidden` + własny fokus |
| spinner z `animate-spin` bez wariantu | animacja mimo „reduce motion” | `motion-safe:animate-spin` |
| pusta tabela bez komunikatu | użytkownik nie wie, czy trwa ładowanie | szkielet, stan pusty, błąd |
| błąd tylko czerwonym obrysem | niedostępny, niezrozumiały | ikona, tekst, `aria-invalid` |
| przycisk ładowania ma `disabled` i opacity | brak ciągłości kontrastu | `aria-busy` i pełny kolor |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/stany-komponentow.md`
