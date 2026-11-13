---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/screen-composition.md
temat: "Składanie komponentów w ekrany o profesjonalnym wyglądzie: powłoka z sidebarem, hierarchia, tabela, ustawienia, gęstość, container queries, rytm odstępów, typografia aplikacji"
---

# Kompozycja ekranów

Kiedy czytać ten plik: przy układaniu ekranu z gotowych komponentów. Typografię, skalę, kolor i pomiar
masz w paczce `tailwindcss` (`typografia-i-rytm`, `siatka-i-odstepy`, `hierarchia-i-kompozycja`,
`kolor-i-kontrast`); tu są decyzje specyficzne dla komponentów shadcn/ui i aplikacji. Wzór: `assets/wzorce/faktury`.

## Powłoka

- `SidebarProvider` + `Sidebar` + `SidebarInset`. Szerokość 16 rem, na telefonie arkusz (breakpoint `md`
  = 768 px liczony od okna). Dodaj `SidebarTrigger` w górnym pasku widocznym tylko poniżej `md`.
- Zawartość w `div.mx-auto.max-w-6xl` (nie `main`, bo `SidebarInset` jest `main`), pionowo `py-10` na
  desktopie, `py-6` na telefonie, boki `px-8` / `px-4`. Szeroka tabela dłuższa niż 72 rem męczy oko
  przy śledzeniu wiersza.
- Nagłówek sidebaru: nazwa produktu w kroju nagłówkowym i jedna linia kontekstu (organizacja). Stopka:
  osoba i rola. Nie wstawiaj logo-wypełniacza.
- Aktywna pozycja: `isActive` i `aria-current="page"`. Licznik tylko tam, gdzie liczba wymaga reakcji
  (faktury czekające), z `aria-label`.

## Punkty łamania liczy się od treści, nie od okna

Sidebar zabiera 16 rem. Okno 768 px ma więc 512 px treści, a `md:` w tabeli włącza układ szeroki
i ucina kolumny (zrzut: tabela 8 kolumn w 512 px = poziome przewijanie, brak kwoty i statusu).
Użyj container queries Tailwind 4:

```tsx
<div className="@container flex flex-col gap-4">      {/* kontener = obszar treści */}
  <TableHead className="hidden @2xl:table-cell">Termin</TableHead>
  <div className="@2xl:hidden">{/* wariant zwarty: numer, dostawca i status w jednej komórce */}</div>
</div>
```

`@2xl` = 42 rem treści. Wzór przełącza tabelę ze zwartej na pełną dokładnie wtedy, gdy mieści się
siedem kolumn. Ta sama technika dla ustawień (`@3xl:grid-cols-[16rem_1fr]`).

## Hierarchia ekranu listy

1. **Tytuł strony** (`h1`, `text-3xl`, krój nagłówkowy) i jedna linia podsumowania z liczbami
   (`tabular-nums`, kwota `font-medium text-foreground`). To zastępuje rząd czterech kart statystyk:
   użytkownik chce wiedzieć „ile i na ile”, nie oglądać kafelków.
2. **Akcja główna** po prawej tytułu (`Button size="lg"`). Jedna.
3. **Pasek narzędzi**: karty widoku z liczbami (`Tabs`) po lewej, wyszukiwanie (`InputGroup` z ikoną) po prawej.
4. **Pasek zaznaczenia** pojawia się nad tabelą dopiero po zaznaczeniu (kolor `--primary`, akcja `secondary`),
   `aria-live="polite"`.
5. **Tabela** na tle strony, bez ramki karty: linie `border-b` w kolorze `--border`, nagłówki
   `font-medium`, wiersz minimum `h-14` (56 px) przy dwuliniowej komórce.
6. **Stopka tabeli**: zakres „1–8 z 14” po lewej, dwa przyciski ikon po prawej.

Test hierarchii: zamknij oczy na pół sekundy i otwórz — co zobaczyłeś pierwsze? Ma to być tytuł,
potem akcja główna, potem pierwszy wiersz. Jeśli pierwszy jest kolorowy znacznik albo ikona w kółku,
akcent jest za głośny.

## Tabela danych

- Kolumny: identyfikator (`font-medium`, odnośnik), podmiot z drugą linią w `text-muted-foreground`,
  data, status, kwota po prawej (`text-right tabular-nums whitespace-nowrap`), działania.
- Kwota i data nigdy nie łamią się (`whitespace-nowrap`); długie nazwy przycinane `truncate`
  w komórce z `max-w-72` (z wymuszeniem `w-full max-w-0` na wąskim ekranie).
- Cała komórka identyfikatora to prawdziwy `button` (klawiatura i czytnik); `onClick` na wierszu
  jest tylko wygodą myszy i wymaga `stopPropagation` w komórkach z kontrolkami.
- Pole zaznaczenia: `aria-label` z identyfikatorem wiersza („Zaznacz fakturę FV/2026/10/0412”),
  nagłówkowe z `indeterminate`.
- Kolumny pomocnicze chowane na wąskim kontenerze, ale **informacja nie znika**: status i numer
  przenoszą się do komórki podmiotu.

## Formularze i ustawienia

- Strona ustawień jako **sekcje z linią nad każdą** i dwiema kolumnami (opis po lewej 16 rem,
  pola po prawej do 36 rem), nie jako stos kart. Na wąskim kontenerze kolumny składają się w jedną.
- Każde pole: `Field` → `FieldLabel htmlFor` → `Input id` → opcjonalnie `FieldDescription`; błąd w `FieldError`
  z `aria-describedby` na polu i `aria-invalid`. Etykieta nad polem, nie placeholder.
- Przełączniki `Switch` w `Field orientation="horizontal"`: etykieta i opis po lewej, przełącznik
  po prawej, wszystko klikalne.
- Przycisk „Zapisz” pod ostatnim polem sekcji, a nie jeden na dole długiej strony; po zapisie toast
  z nazwą rzeczy („Zapisano dane biura”).
- Strefa niebezpieczna na końcu strony, w osobnej sekcji, z `AlertDialog`.

## Rytm odstępów

Skala odstępów aplikacji: 4 / 8 / 12 / 16 / 24 / 32 / 48. Między sekcjami strony `gap-8`
(32 px), w obrębie sekcji `gap-4`, w polach `gap-5`. Pomiar zgłasza odstępy poza siatką 2 px;
wartości 3 px (`gap-0.75`) wymuś na 4.

## Gęstość i dotyk

Domyślne kontrolki mają 32 px. Na ekranie dotykowym blok w `index.css` podnosi je do 44 px bez
dotykania `ui/*` (`wzorce/faktury/src/index.css`):

```css
@media (pointer: coarse) {
  button:not([role="checkbox"], [role="switch"], [role="radio"]),
  input:not([type="checkbox"], [type="radio"]),
  [data-slot="input-group"], [data-slot="tabs-list"] { min-height: 2.75rem; }
  button[data-size^="icon"] { min-width: 2.75rem; }
}
```

## Typografia aplikacji w trzech decyzjach

1. Dwa kroje: nagłówkowy (`--font-heading`, tu szeryfowy) dla `h1–h3`, interfejsowy dla reszty. Domyślny
   Geist w każdym projekcie z generatora to brak decyzji. Kroje instaluj z `@fontsource-variable/*`
   (zawierają `latin-ext`, więc polskie znaki są w kroju, nie w zastępczym).
2. Skala: 12 (podpisy, znaczniki), 14 (treść interfejsu), 16 (opis strony), 18 (tytuł sekcji), 30 (tytuł
   strony). Pomiar `rozmiary tekstu` ma pokazać ≤ 6 wartości.
3. Cyfry: `tabular-nums` w kwotach, datach i licznikach; nie w prozie.

## Czego nie robić

- Czterech kart statystyk nad tabelą z ikoną w kółku i „+12% od zeszłego miesiąca” bez danych.
- Tabeli w `Card` w `Card`; `CardHeader` z sześcioma przyciskami w sześciu wariantach.
- Gradientu w nagłówku strony aplikacji, cienia pod każdym elementem, `rounded-2xl` wszędzie.
- Dwóch akcentów (granat i fiolet) i czerwieni używanej do „ważne”, nie do „błąd albo po terminie”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/screen-composition.md`
