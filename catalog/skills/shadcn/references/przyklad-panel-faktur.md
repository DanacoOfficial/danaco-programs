---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/przyklad-panel-faktur.md
temat: "Rozpracowany przykład: panel akceptacji faktur kosztowych z komponentów shadcn/ui, od zlecenia i koncepcji przez dobór komponentów po zrzuty, pomiar i ocenę"
---

# Przykład: panel akceptacji faktur kosztowych

Kiedy czytać ten plik: gdy robisz własny panel z tabelą, szczegółami w arkuszu, formularzem ustawień
i oknami potwierdzeń, i chcesz zobaczyć cały tok pracy z decyzjami. Kod: `assets/wzorce/faktury`
(zbudujesz go w 25 s: `szkielet-aplikacji.sh projekt`).

## Zlecenie

„Zrób panel do akceptowania faktur kosztowych w biurze rachunkowym: lista faktur, szczegóły, odrzucenie
z powodem, ustawienia biura.”

## Koncepcja (krótko, pełna metoda w `koncepcja-ekranu.md`)

- **Rdzeń:** księgowa akceptuje kilkadziesiąt faktur dziennie; liczy się numer, kwota i termin, a pomyłka
  kosztuje przelew.
- **Złoża:** faktura, pieczątka, tusz, papier, księga, segregator, termin, „do akceptacji”.
- **Kierunki:** Księga (papier i tusz, szeryfowe tytuły, akcent = decyzja), Pulpit (ciemny, wskaźniki),
  Skrzynka (rząd po rzędzie, skróty). Wybrano Księgę: kierunek Pulpit zamienia dokumenty w liczby i męczy
  po ośmiu godzinach; Skrzynka wymaga skrótów klawiszowych, których zlecenie nie przewiduje.
- **Karta:** patrz tabela w `koncepcja-ekranu.md`. Akcent (granat tuszu pieczątki) tylko na decyzji:
  przycisk „Dodaj fakturę”, pasek zaznaczenia, aktywna karta widoku.
- **Poziom odniesienia:** przegląd 101 wzorców galerii (strony i sekcje) dał trzy cechy wspólne
  najlepszych — jedna wyrazista decyzja typograficzna, ograniczona paleta z jednym akcentem uzasadnionym
  branżą, hierarchia z kroju i bieli zamiast z ramek — oraz trzy banały do ominięcia: fioletowo-niebieski
  gradient „SaaS”, karty statystyk z ikoną w kółku, domyślny szary shadcn z kartą wokół wszystkiego.

## Wykonanie krok po kroku

```bash
$SKILL_DIR/scripts/szkielet-aplikacji.sh $TMPDIR/k3-faktury      # init + add 22 komponenty + kroje + wzorzec + tsc + build
python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py $TMPDIR/k3-faktury/src/index.css
$SKILL_DIR/scripts/zrzuty-projektu.sh $TMPDIR/k3-faktury $TMPDIR/k3-faktury-wyniki
```

| Decyzja | Realizacja | Powód |
|---|---|---|
| powłoka | `SidebarProvider` + `Sidebar` + `SidebarInset`, nagłówek kroju szeryfowego, stopka z osobą | nawigacja stała, praca na jednej liście |
| nagłówek listy | `h1` + linia z liczbą i sumą (`tabular-nums`) + `Button size="lg"` | zamiast rzędu kart statystyk |
| widoki | `Tabs` z liczbą „Po terminie (2)” | filtr, który użytkownik stosuje setki razy |
| tabela | `Table` bez karty, kwota po prawej, drugi wiersz podmiotu w `muted-foreground`, status kropka + tekst | skanowanie w pionie, sumowanie okiem |
| zaznaczanie | `Checkbox` z `aria-label`, pasek zaznaczenia w kolorze `primary` | akcja zbiorcza pojawia się dopiero po zaznaczeniu |
| szczegóły | `Sheet` z prawej (28 rem), `dl` z wierszami, stopka z akcjami | lista zostaje widoczna |
| odrzucenie | `Dialog` z `Textarea` i walidacją | powód jest wymagany; błąd przy polu |
| usunięcie archiwum | `AlertDialog` z nazwanym skutkiem „Usuń 214 faktur” | operacja nieodwracalna |
| ustawienia | sekcje z linią, dwie kolumny od `@3xl`, `Field` + `InputGroup` + `Select` + `Switch` | brak kart, wszystko w jednym rytmie |
| stany | `Empty` (pierwszy raz, wszystko zrobione, brak wyników), `Skeleton`, `Alert` | pięć stanów ze zrzutem |
| kroje | Source Serif 4 (`h1–h3`) + Source Sans 3 (interfejs), cyfry tabelaryczne | rzetelność dokumentu i czytelne liczby |
| tryb ciemny | te same tokeny z `.dark`: tło oklch 0,19 (nie czarne), powierzchnie jaśniejsze | ten sam papier „nocą” |

## Wynik (zrzuty obejrzane)

| Scenariusz | Szerokości | Wynik pomiaru |
|---|---|---|
| lista (dane) | 375, 768, 1280, jasny i ciemny | 0 błędów |
| szczegóły (arkusz) | 375, 768, 1280 | 0 błędów |
| odrzucenie (okno z błędem pola) | 375, 768, 1280 | 0 błędów |
| menu działań, brak wyników | 375, 768, 1280 | 0 błędów |
| ustawienia, usunięcie archiwum | 375, 768, 1280 | 0 błędów, 2 ostrzeżenia (przełącznik 32 px) |
| pusty, ładowanie, błąd | 375, 768, 1280 | 0 błędów |

Czego nauczyły zrzuty (nie pomiar): układ 768 px z sidebarem wymaga wersji zwartej tabeli (zrzut pokazywał
ucięte kolumny z kwotą); tytuł szeryfowy 30 px w sidebarze i w nagłówku daje spójną tożsamość bez
logo; „2287,80 zł” bez spacji tysięcy wyglądało na błąd, dopóki nie dodano `useGrouping: "always"`;
menu działań łamało „Przenieś do archiwum” na dwie linie, dopóki nie dodano `min-w-48`; skeleton w motywie
papieru był prawie niewidoczny, dopóki `--muted` nie zszedł do L 0,94.

## Ocena względem kryteriów

| Kryterium | Wynik |
|---|---|
| kod: błędy i ostrzeżenia | 0 / 0 (`kontrola-kodu-ui.py`) |
| tokeny: pary poniżej progu | 0 z 48 (jasny i ciemny) |
| pomiar w przeglądarce | 0 błędów w 10 scenariuszach × 3 szerokości |
| klawiatura | 22 sprawdzenia, wszystkie przechodzą |
| warianty przycisków w pliku listy | 4 (`default`, `outline`, `secondary` na pasku zaznaczenia, `ghost`) |
| karty | 0 |
| akcent | 3 miejsca |

## Kontrprzykład: ten sam ekran „po agentowemu”

`assets/wzorce/faktury-domyslne` to ekran, jaki powstaje bez tej metody: tytuł „Panel faktur”, cztery
karty statystyk z ikonami w niebieskich kółkach i „+12% od zeszłego miesiąca”, tabela w `Card`, pasek
z sześcioma wariantami przycisków, domyślny Geist i szary motyw. Pomiar: 12 błędów (kontrast 3,97:1
przycisku „Usuń” i znacznika „Po terminie”, pole wyszukiwania bez nazwy), kontrast tokenów: 6 par poniżej
progu, kontrola kodu: kolor spoza tokenów, pole bez etykiety, zmyślony wskaźnik, 6 wariantów przycisku.
Poprawny składniowo, kompilowalny, bez charakteru i z wadami dostępności.

```bash
$SKILL_DIR/scripts/porownaj-warianty.sh wyniki proby/faktury proby/slaby   # tabela: 0/0/0 kontra 2/6/12
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/przyklad-panel-faktur.md`
