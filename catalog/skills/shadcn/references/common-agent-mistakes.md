---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/common-agent-mistakes.md
temat: "Czego agent zwykle nie robi albo robi źle przy shadcn/ui: domyślny wygląd, wszystko w kartach, nadmiar wariantów, brak stanów, edycje w ui/*, dostępność; przykłady złe i dobre"
---

# Błędy typowe agenta przy shadcn/ui

Kiedy czytać ten plik: przed oddaniem ekranu i gdy wynik „jest poprawny, ale wygląda jak każdy”.
Wzór złego wyniku: `assets/wzorce/faktury-domyslne` (typowy ekran agenta bez tej metody) — pomiar daje
12 błędów w 3 szerokościach, `kontrola-kodu-ui.py` 2 błędy i 2 ostrzeżenia. Wzór dobrego: `assets/wzorce/faktury`
(0 błędów obu kontroli). Oba możesz zbudować i porównać w minutę (`variant-loop.md`).

## 1. Domyślny wygląd bez decyzji projektowej

Objaw: szare tło, czarny przycisk, Geist, `rounded-xl` wszędzie, niebieska ikona w kółku. Każdy projekt
z `shadcn init` wygląda tak samo, więc użytkownik nie odróżnia produktu od demonstracji.

| Słabo | Dobrze |
|---|---|
| `index.css` z `init` bez zmian | tokeny z karty koncepcji: tło o odcieniu z domeny, akcent związany z produktem, `--radius` dobrany |
| `font-sans: 'Geist Variable'` | dwa kroje z decyzji (`--font-heading`, `--font-sans`) z `latin-ext` |
| akcent `oklch(0.205 0 0)` (czerń) | akcent z rdzenia (granat tuszu pieczątki), użyty w ≤ 3 miejscach |
| `--sidebar-primary` niebieski w trybie ciemnym (domyślny arbitralny kolor) | `--sidebar-primary` = `--primary` motywu |

Test: zasłoń nazwę produktu; czy po samym wyglądzie da się zgadnąć branżę? Jeśli nie, to domyślny wygląd.

## 2. Wszystko w kartach

Objaw: `Card` wokół tytułu, wokół statystyk, wokół tabeli, wokół formularza, `Card` w `Card`. Ekran staje
się stosem pudełek o równej wadze, hierarchii brak, a każda ramka dodaje 2 × 16 px marginesu i 2 linie.

```tsx
// słabo
<Card><CardHeader><CardTitle>Lista faktur</CardTitle><CardDescription>Przeglądaj…</CardDescription></CardHeader>
  <CardContent><Table>…</Table></CardContent></Card>

// dobrze: tytuł strony, linia, tabela na tle strony
<h1 className="text-3xl font-semibold">Do akceptacji</h1>
<p className="text-muted-foreground">8 faktur na łączną kwotę <span className="font-medium text-foreground tabular-nums">38 264,26 zł</span></p>
<Table>…</Table>
```

Zasada: karta tylko dla obiektu, który użytkownik wybiera, przesuwa albo porównuje (kafelek planu, karta
zadania). Grupowanie robią **odstęp (32 px między sekcjami) i linia (`border-t`)**. Czterech kart
statystyk zastępuje jedna linia podsumowania nad tabelą.

## 3. Za dużo wariantów przycisków

```tsx
// słabo: sześć wariantów w jednym pasku
<Button>Dodaj</Button><Button variant="secondary">Eksportuj</Button><Button variant="outline">Filtruj</Button>
<Button variant="ghost">Odśwież</Button><Button variant="destructive">Usuń</Button><Button variant="link">Pomoc</Button>

// dobrze: jedna akcja główna, reszta w menu albo w wierszach
<Button size="lg"><Plus data-icon="inline-start" />Dodaj fakturę</Button>
```

Limit: jedna `default` na ekran, `outline` dla równoległej, `ghost` dla ikon wierszy, `destructive` tylko w
potwierdzeniu. Pozostałe czynności to menu `DropdownMenu`. Etykiety: czasownik + obiekt („Dodaj fakturę”),
nie „Dodaj”, „OK”.

## 4. Brak stanów

Agent buduje stan z danymi; puste, ładowanie, błąd, brak wyników i „wszystko zrobione” dopisują się przy
skardze. Wymóg: pięć stanów w pierwszym oddaniu, każdy ze zrzutem (`empty-loading-and-error-states.md`).
Wskaźnik: w polu `scenariusze` pliku `wzorzec.json` jest co najmniej 5 wierszy na ekran z danymi.

## 5. Edycje w `components/ui/*`

Objaw: poprawka koloru, rozmiaru, tekstu w `button.tsx` albo `tabs.tsx`. `shadcn add … --overwrite` ją kasuje,
a `add` bez `--overwrite` zawiesza się na pytaniu. Poprawiaj **tokenami** (`index.css`), **opakowaniem**
(`ZnacznikStatusu` zamiast zmiany `Badge`), **`className` na użyciu** (`cn` scala konflikty: `text-muted-foreground`
zastępuje `text-foreground/60`) i **selektorami globalnymi** w `index.css` (`@media (pointer: coarse)`).
Wyjątek: błąd samego komponentu, którego nie da się obejść; wtedy komentarz „dlaczego” i wpis w dokumentacji
projektu. Kontrola dryfu: `shadcn add NAZWA --dry-run --diff` pokazuje, co zmieniono lokalnie (szum
po formaterze — zamiana `"` na `'` w selektorach — jest niegroźny).

## 6. Dostępność składana z pamięci

| Błąd | Dobrze |
|---|---|
| `<Button size="icon"><MoreHorizontal/></Button>` | `aria-label="Więcej działań dla FV/2026/10/0412"` |
| `<Input placeholder="Nazwa" />` bez etykiety | `Field` + `FieldLabel htmlFor` + `Input id` |
| `DialogContent` bez `DialogTitle` | tytuł (`sr-only` jeśli ukryty), opis |
| `Dialog open={stan}` bez powrotu fokusu | `onCloseAutoFocus` + przywrócenie fokusu |
| `<tr onClick>` jako jedyny sposób otwarcia | `button` w pierwszej komórce |
| status czerwony/zielony samym kolorem | kropka + tekst |
| `<main>` wewnątrz `SidebarInset` | `div` (`SidebarInset` to `main`) |
| `lang="en"` w `index.html` z `init` | `lang="pl"`, tytuł produktu zamiast `vite-app` |

## 7. Kontrast „na oko”

Szary tekst pomocniczy `text-muted-foreground` na wyciszonym tle, nieaktywne karty `text-foreground/60`,
tekst `destructive` na `muted`, ramka pola `oklch(0.922 …)` (1,26:1) i obrys fokusu (2,59:1) w domyślnym
motywie wyglądają w porządku na monitorze projektanta. Pomiar i `kontrast-tokenow.py` wskazują je
liczbami; poprawka to zmiana luminancji tokenu, nie koloru czcionki w dwudziestu miejscach.

## 8. Teksty z generatora

„Dashboard”, „Zarządzaj fakturami w swojej firmie”, „+12% od zeszłego miesiąca”, „Wystąpił błąd”,
„Brak danych”, „Submit”, „John Doe”. Zastąp tekstem z dziedziny i sprawdzaj dane o skrajnej
długości (nazwa dostawcy z 40 znaków, kwota 15 793,20 zł, numer z ukośnikami). `kontrola-kodu-ui.py` wyłapuje
zmyślone wskaźniki zmian, tekst zastępczy i emoji.

## 9. Kwoty, daty, liczby

`Intl.NumberFormat("pl-PL")` nie grupuje liczb czterocyfrowych („2287,80 zł”). W tabelach kwot użyj
`useGrouping: "always"` i `tabular-nums`, wyrównanie do prawej, jednostkę w każdej komórce. Daty: `Intl.DateTimeFormat("pl-PL",
{ day: "numeric", month: "short", year: "numeric" })` → „8 paź 2026”, nie `2026-10-08` w interfejsie.

## 10. Rozmiary i dotyk

Domyślne `h-8` (32 px) przycisków i pól jest za małe na telefonie, a checkbox ma 16 px. Rozwiązanie
globalne w `index.css` (`@media (pointer: coarse)`), rozszerzone pole kliknięcia checkboxa (`after:-inset-*`),
`NumerFaktury` z `min-h-10`.

## 11. Układ liczony od okna zamiast od treści

`md:` w tabeli z sidebarem 16 rem uwalnia siedem kolumn w 512 px treści: poziome przewijanie albo ucięta kwota.
Używaj `@container` i `@2xl:` (`screen-composition.md`).

## 12. Raport bez dowodu

„Zrobione, responsywne, dostępne” bez zrzutów i liczb. Raport zawiera: karta koncepcji, wynik `Razem błędów`
z trzech narzędzi, ścieżki zrzutów, które **obejrzałeś**, ostrzeżenia, które świadomie zostawiłeś, i ich powód.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/common-agent-mistakes.md`
