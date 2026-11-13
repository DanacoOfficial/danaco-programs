---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/component-selection.md
temat: "Który komponent shadcn/ui do jakiego zadania: tabela decyzji, komponenty, których nie dodawać, warianty przycisków, pułapki konkretnych komponentów"
---

# Dobór komponentów

Kiedy czytać ten plik: przed `shadcn add` i za każdym razem, gdy wahasz się między dwoma komponentami
(Dialog czy Sheet, Select czy Combobox, Tabs czy ToggleGroup). Katalog `shadcn` ma ponad 50 pozycji,
a 80% ekranów aplikacji biznesowej składa się z 20. Każdy dodatkowy komponent to plik do utrzymania.

## Zestaw podstawowy ekranu aplikacji (20 komponentów)

`button input label textarea select checkbox switch table tabs badge skeleton separator dialog
alert-dialog sheet dropdown-menu tooltip sonner field empty` — plus `sidebar` dla powłoki, `input-group`
dla pola z dodatkiem (ikona, jednostka), `alert` dla błędu strony. Wzór `assets/wzorce/faktury` używa
dokładnie tego zestawu (pole `komponenty` pliku `wzorzec.json`) i niczego więcej.

## Tabela decyzji

| Zadanie | Komponent | Czego nie robić |
|---|---|---|
| decyzja, której nie wolno cofnąć (usuń, wyślij) | `AlertDialog` z nazwanym skutkiem na przycisku („Usuń 214 faktur”) | `Dialog` z „OK / Anuluj”; `confirm()` |
| formularz w oknie, jeden krok | `Dialog` (do 3–4 pól) | formularz z 10 polami w `Dialog` — użyj `Sheet` albo osobnej strony |
| szczegóły rekordu przy liście | `Sheet` z prawej, 28–32 rem | przejście na osobną stronę, gdy użytkownik porównuje wiersze |
| dodatkowe działania wiersza | `DropdownMenu` z trzema–pięcioma pozycjami | ikony działań w każdej komórce (hałas), menu z 12 pozycjami |
| krótka podpowiedź | `Tooltip` na ikonie lub skrócie | informacja niezbędna do działania (niedostępna na dotyku) |
| potwierdzenie sukcesu, niekrytyczny błąd | `sonner` (toast) z konkretnym tekstem | toast jako jedyny nośnik błędu walidacji |
| błąd całej strony | `Alert` z akcją „Spróbuj ponownie” | toast, który znika, zanim ktoś go przeczyta |
| wybór z 3–10 opcji | `Select` | `Select` z wyszukiwaniem (wtedy `Command` w `Popover`) |
| wybór z ponad 10 opcji, szukanie | `Command` + `Popover` (combobox) | `Select` z 300 pozycjami |
| przełączanie widoków tych samych danych | `Tabs` z liczbami w etykiecie | `Tabs` jako nawigacja między stronami |
| ustawienie włącz/wyłącz | `Switch` w `Field orientation="horizontal"` | `Checkbox` dla efektu natychmiastowego |
| lista wyborów niezależnych | `Checkbox` w grupie (`FieldSet`) | `Switch` w formularzu zatwierdzanym przyciskiem |
| jeden z kilku trybów | `RadioGroup` albo `ToggleGroup` (≤ 4 opcje, krótkie) | `Select` przy 2–3 opcjach |
| pole z jednostką, ikoną, przyciskiem | `InputGroup` + `InputGroupAddon` | `div` z ręcznie rysowaną ramką wokół `Input` |
| stan pusty | `Empty` z tytułem, zdaniem i jedną akcją | szara ikona i „Brak danych” |
| ładowanie listy | `Skeleton` o kształcie wiersza | `Spinner` na środku pustej strony |
| paginacja tabeli | przyciski „poprzednia / następna” + zakres „1–8 z 14” | `Pagination` z 10 numerami, gdy użytkownik nigdy nie skacze |
| tabela z sortowaniem, filtrami, wirtualizacją | `Table` + TanStack Table (`@tanstack/react-table`) | własny silnik sortowania |
| nawigacja aplikacji | `Sidebar` (powłoka) albo pasek górny | `NavigationMenu` w panelu (to komponent stron) |

## Komponenty, których zwykle nie dodawaj

| Komponent | Powód |
|---|---|
| `card` | w aplikacji zastępuj odstępem i linią; `Card` uzasadniona dla elementu, który użytkownik przesuwa, porównuje albo wybiera (kafelek planu, kanban); `kontrola-kodu-ui.py` ostrzega od 4 kart w pliku |
| `accordion` | ukrywa treść, którą użytkownik chce porównać; w ustawieniach lepsze sekcje z nagłówkami |
| `carousel`, `aspect-ratio`, `hover-card`, `menubar` | rzadko uzasadnione w panelu |
| `form` (React Hook Form) | `field` + stan lokalny wystarcza dla formularzy do ~8 pól; `form` dodaj, gdy jest biblioteka walidacji (zod) i wiele złożonych reguł |
| `chart` | tylko gdy dane są liczbowe i porównywalne; wykres bez pytania, na które odpowiada, to dekoracja |
| `drawer` (Vaul) | na mobile `Sheet` z dołu wystarcza |

## Warianty przycisku: reguła trzech

Domyślny zestaw ma `default`, `outline`, `secondary`, `ghost`, `destructive`, `link` oraz rozmiary
`xs`, `sm`, `default`, `lg` i `icon*`. Agent zwykle rozrzuca je po ekranie. Zasada (`kontrola-kodu-ui.py`
ostrzega od 5 wariantów w pliku):

- **jeden `default` na ekran** — akcja, którą użytkownik ma wykonać; na liście w nagłówku, w oknie w stopce;
- **`outline`** — akcja równoległa lub anulowanie;
- **`ghost`** — akcje w wierszach i paskach narzędzi (menu, ikony);
- **`destructive`** — wyłącznie w `AlertDialogAction` i strefie niebezpiecznej, nigdy obok `default` w nagłówku;
- `secondary` — zarezerwowany na stan na tle koloru akcentu (pasek zaznaczenia na tle `--primary`);
- `link` — tylko w tekście ciągłym.

Rozmiar: `lg` (36 px) dla głównej akcji nagłówka, domyślny (32 px) w tabelach i oknach; na ekranie
dotykowym wysokości podnosi blok `@media (pointer: coarse)` w `index.css` (`screen-composition.md`).

## Pułapki konkretnych komponentów (sprawdzone na wersji 4.21.1)

| Komponent | Pułapka | Naprawa |
|---|---|---|
| `Tabs` | nieaktywna karta ma `text-foreground/60`: 4,17:1 na tle papieru, poniżej progu 4,5:1 | `className="text-muted-foreground"` na `TabsTrigger` (cn scala klasy) |
| `Checkbox` | kwadrat 16 px; obszar kliknięcia powiększa `::after` (38 × 30 px) | `after:-inset-y-3.5 after:-inset-x-3.5` w tabeli dotykowej; pomiar liczy `::after` |
| `Skeleton` | `animate-pulse` działa mimo `prefers-reduced-motion` | w `index.css`: `@media (prefers-reduced-motion: reduce) { .animate-pulse { animation: none } }` |
| `SidebarInset` | to już element `<main>`; drugi `<main>` w środku łamie landmarki | wewnątrz użyj `div` |
| `SidebarInset` | `w-full` bez `min-w-0` rozpycha stronę szeroką tabelą | `className="min-w-0"` |
| `EmptyTitle` | to `div`, nie nagłówek | nie licz na nawigację po nagłówkach; tytuł pustego stanu nie jest `h2` |
| `Sheet` | szerokość `sm:max-w-sm` (24 rem) | `className="sm:max-w-md"` dla szczegółów z kwotami |
| `DropdownMenuTrigger asChild` | przekazuje własny `data-slot`, więc selektory po `data-slot="button"` go nie łapią | selektory po elemencie `button` i `data-size` |
| `Intl.NumberFormat("pl-PL")` | nie grupuje liczb czterocyfrowych: „2287,80 zł” | `useGrouping: "always"` (kwoty w tabelach muszą mieć spację tysięcy) |
| `AlertDialogAction` | bez `variant="destructive"` wygląda jak zwykły przycisk | `variant="destructive"` i etykieta z nazwanym skutkiem |
| `Select` (Radix) | `SelectTrigger` bez `id` nie łączy się z `Label htmlFor` | `id` na `SelectTrigger` |
| `Dialog` bez `DialogTitle` | Radix zgłasza błąd w konsoli, okno nie ma nazwy | zawsze tytuł (`sr-only`, jeśli projekt go nie pokazuje) |

## Radix czy Base UI

`shadcn init -b radix` (pakiet `radix-ui`) albo `-b base` (`@base-ui/react`). Dla agenta domyślnie
`radix`: ma więcej dokumentacji, `asChild` jest powszechnie znane. Różnice, które psują kod przenoszony
między bazami, w `radix-or-base.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/component-selection.md`
