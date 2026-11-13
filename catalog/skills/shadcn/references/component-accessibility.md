---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/component-accessibility.md
temat: "Dostępność komponentów Radix w shadcn/ui: fokus, klawiatura, role i nazwy ARIA, okna, menu, listy, tabele, kontrola maszynowa dostepnosc-klawiatury.mjs"
---

# Dostępność komponentów

Kiedy czytać ten plik: gdy używasz `Dialog`, `AlertDialog`, `Sheet`, `DropdownMenu`, `Select`, `Tabs`,
`Checkbox`, `Switch` albo budujesz własne opakowanie. Radix (i Base UI) dostarcza zachowanie klawiatury,
role i zarządzanie fokusem — **ale tylko wtedy, gdy złożysz komponent poprawnie**. Typowy agent psuje
dostępność na styku: okno otwierane z kodu, ikona bez nazwy, pole bez etykiety. Kontrola ogólna dla stron
(audyt WCAG) to `achecker`, `pa11y`; ta paczka pilnuje tego, co specyficzne dla komponentów.

## Co daje Radix, a co musisz dodać

| Komponent | Radix robi | Ty dodajesz |
|---|---|---|
| `Dialog`, `Sheet` | rola `dialog`, `aria-modal`, uwięzienie fokusu, Escape, powrót fokusu do `DialogTrigger` | `DialogTitle` (nazwa), `DialogDescription` (opis); powrót fokusu, gdy otwierasz z kodu |
| `AlertDialog` | rola `alertdialog`, fokus startowy na `Cancel`, brak zamykania klikiem w tło | nazwany skutek w `Action`, `variant="destructive"` |
| `DropdownMenu` | rola `menu`, strzałki, typeahead, Escape, powrót do wyzwalacza | `aria-label` na wyzwalaczu z samą ikoną |
| `Select` | rola `combobox` + `listbox`, strzałki, typeahead | `id` na `SelectTrigger` i `Label htmlFor` |
| `Tabs` | `tablist`/`tab`/`tabpanel`, strzałki wędrują po kartach, Tab wchodzi do panelu | czytelny kontrast nieaktywnej karty |
| `Checkbox`, `Switch` | rola i `aria-checked`, spacja | nazwa: `Label htmlFor` albo `aria-label` |
| `Tooltip` | pokazuje się na fokus i hover | nigdy jedyny nośnik ważnej informacji |
| `sonner` | region na żywo | tekst z nazwą rzeczy, nie „Sukces” |

## Sześć reguł, które agent łamie

1. **Okno bez tytułu.** Brak `DialogTitle` daje w konsoli błąd Radix i okno bez nazwy dla czytnika.
   Jeśli projekt nie pokazuje tytułu, użyj `className="sr-only"`. Brak opisu: `DialogDescription`
   albo świadomie `aria-describedby={undefined}`. Pomiar `zrzuty-i-pomiar.mjs` zamienia ostrzeżenia
   Radix na błąd; `kontrola-kodu-ui.py` wykrywa brak tytułu w kodzie (`okno-bez-tytulu`).
2. **Okno sterowane z kodu gubi fokus.** `Dialog open={stan}` bez `DialogTrigger` nie ma elementu, do którego
   Radix mógłby wrócić: po zamknięciu fokus ląduje na `body` i użytkownik klawiatury zaczyna od początku
   strony. Naprawa (wzór: `wzorce/faktury/src/ekrany`):

   ```tsx
   <SheetContent onCloseAutoFocus={(e) => { e.preventDefault(); przywrocFokus() }}>
   ```

   gdzie `przywrocFokus` ustawia fokus na elemencie, który wywołał otwarcie (po `data-` atrybucie, nie przez
   zapamiętany węzeł, który mógł zostać przerenderowany). Wykryte na wzorcu: `dostepnosc-klawiatury.mjs`
   zgłosił „po zamknięciu fokus nie wraca do wyzwalacza”, dopóki tego nie dodano. W Base UI ten sam cel
   osiąga `finalFocus` na `Popup` (`radix-or-base.md`).
3. **Ikona bez nazwy.** `Button size="icon"` z samym `<MoreHorizontal />` ma pustą nazwę. `aria-label`
   z kontekstem: „Więcej działań dla FV/2026/10/0412”, nie „Menu” w każdym z ośmiu wierszy.
4. **Placeholder zamiast etykiety.** Znika po wpisaniu, ma niski kontrast, nie jest nazwą. Zawsze
   `FieldLabel htmlFor` + `Input id`; wyszukiwarka bez widocznej etykiety: `aria-label`.
5. **Kolor jako jedyny nośnik.** Status = kropka + tekst; błąd pola = komunikat + `aria-invalid`, nie
   tylko czerwona ramka; wybrana karta = `aria-selected`/`data-state`, nie tylko tło.
6. **Klik na wierszu bez klawiatury.** `onClick` na `<tr>` działa tylko myszą. Pierwsza komórka musi
   zawierać prawdziwy `button` (albo odnośnik) otwierający szczegóły; komórki z kontrolkami
   zatrzymują propagację zdarzenia.

## Fokus: wygląd

Shadcn rysuje fokus jako `focus-visible:border-ring` (pełna krawędź) i `ring-3 ring-ring/50` (halo 50%).
Pełna krawędź daje kontrast, halo tylko pomaga, więc nie usuwaj `border-ring` i nie nadpisuj
`outline-none` bez zastępnika. Własne elementy interaktywne (`button` w komórce tabeli) kopiują
wzorzec: `outline-none focus-visible:ring-3 focus-visible:ring-ring/50`. Token `--ring` ≥ 3:1 na tle
(`kontrast-tokenow.py`). Pomiar sprawdza, że po 40 naciśnięciach Tab każdy element ma obrys albo cień.

## Rozmiary celu

| Próg | Źródło | W pomiarze |
|---|---|---|
| 24 × 24 px | WCAG 2.2 (2.5.8) | błąd (pomiar uwzględnia powiększenie przez `::after`) |
| 40 px na telefonie | praktyka urządzeń dotykowych | ostrzeżenie |
| 44 px | zalecenie dla głównych akcji | cel w `@media (pointer: coarse)` |

## Ruch

`Skeleton` (`animate-pulse`) działa nieskończenie nawet przy `prefers-reduced-motion: reduce`.
Pomiar zgłasza „N animacji nieskończonych mimo reduced-motion” jako błąd. Naprawa jedną regułą
w `index.css`. Animacje wejścia okien (`tw-animate-css`) są jednorazowe i zostają.

## Kontrola maszynowa klawiatury

`scripts/dostepnosc-klawiatury.mjs ADRES wzorzec.json` dla każdego wyzwalacza: ustawia fokus,
naciska Enter, sprawdza rolę i nazwę, fokus w środku, uwięzienie (14 naciśnięć Tab/Shift+Tab),
strzałki w menu i liście, Escape, powrót fokusu. Plik: tablica scenariuszy albo obiekt z polem
`dostepnosc` (`wzorzec.json`). Format scenariusza:

```json
[
  {"nazwa": "arkusz szczegółów", "adres": "/", "otworz": "button:has-text(\"FV/2026/10/0412\")", "rola": "dialog", "modalne": true},
  {"nazwa": "menu działań", "adres": "/", "otworz": "button[aria-label^=\"Więcej działań\"]", "rola": "menu", "strzalki": "menuitem"},
  {"nazwa": "lista wyboru", "adres": "/?ekran=ustawienia", "otworz": "#przypomnienie", "rola": "listbox", "strzalki": "option"}
]
```

`otworz` to selektor Playwright; pierwszy widoczny element. Wzór: `assets/wzorce/faktury/wzorzec.json` (pole `dostepnosc`)
(4 scenariusze, 22 sprawdzenia, wszystkie przechodzą).

## Czego skrypty nie sprawdzą

Sensowności etykiet („Kliknij tutaj”), kolejności fokusu w układzie zmienionym CSS, czytnika ekranu
(zapowiedź listy, tabeli), powiększenia 200% i 400%. Dla stron i ekranów o dużej odpowiedzialności
dodaj `achecker` albo `pa11y` na podglądzie i przejdź ekran samą klawiaturą: Tab, Shift+Tab, Enter,
spacja, strzałki, Escape.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/component-accessibility.md`
