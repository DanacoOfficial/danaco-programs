---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/koncepcja-ekranu.md
temat: "Koncepcja przed komponentami: rdzeń produktu, złoża, trzy kierunki różniące się ideą, test, karta; rozpracowanie wzoru faktur kosztowych"
---

# Koncepcja przed komponentami

Kiedy czytać ten plik: zanim wykonasz `shadcn add` w nowym projekcie albo zanim ostylujesz ekran
w istniejącym. Typowy błąd agenta przy shadcn: zlecenie „zrób panel” kończy się domyślnym wyglądem
biblioteki z podmienionym tekstem. Biblioteka daje poprawne klocki, a o tym, co ekran mówi i czym się
różni od tysiąca podobnych, decyduje koncepcja. Ogólną metodę (złoża, 30 pomysłów, test 9/12) daje
skill `myslenie-koncepcyjne`; paczka `tailwindcss` rozpisuje ją dla stron. Tu jest wersja dla
aplikacji, gdzie człowiek pracuje na ekranie godzinami.

## Czym aplikacja różni się od strony

Stronę ogląda się minutę, aplikację osiem godzin. Koncepcja aplikacji dotyczy więc nie efektu pierwszego
wrażenia, lecz **kosztu zmęczenia i błędu**: ile pracy ma kolejny wiersz, co się dzieje przy pomyłce,
gdzie oko odpoczywa. Efektowność jest tu wadą, jeśli męczy.

## Metoda w pięciu krokach

1. **Rdzeń.** Jedno zdanie o tym, co w pracy użytkownika jest prawdziwe i powtarzalne.
   Słabo: „nowoczesny system do faktur”. Dobrze: „księgowa akceptuje kilkadziesiąt faktur dziennie;
   liczy się numer, kwota i termin, a pomyłka kosztuje przelew”.
2. **Złoża znaczeń** (6–10, po jednej linii): dokument (faktura, pieczątka, księga), narzędzie
   (pióro, stempel, spinacz), materiał (papier, tusz), miejsce (biurko, segregator), rytm (koniec miesiąca,
   termin), język („do akceptacji”, „po terminie”, „zaksięgowano”), lęk (pomyłka, przekroczony termin).
3. **Trzy kierunki różniące się ideą, nie stylem** (jedno zdanie każdy):
   - **Księga** — papier, tusz, szeryfowe tytuły, tabele jak karty księgi: znaczy rzetelność, bo praca
     dotyczy zapisów, które muszą się zgadzać.
   - **Pulpit** — ciemne tło, kolorowe wskaźniki, duże liczby: znaczy kontrolę nad strumieniem, ale
     męczy przy ośmiu godzinach i zamienia dokumenty w liczby.
   - **Skrzynka** — rząd po rzędzie jak poczta, jeden skrót klawiszowy na decyzję: znaczy tempo.
   Dwa kierunki, które różnią się tylko paletą (granat i zieleń), to jeden kierunek.
4. **Test koncepcji** (6 kryteriów po 0–2, próg 9/12): opowiadalność w jednym zdaniu, forma niesie przekaz,
   związek z produktem, odróżnia od konkurencji, ładna sama w sobie, wytrzymuje skalę (mobile, ciemny,
   jeden kolor). Zamiana nazwy: czy po podstawieniu innej aplikacji nadal pasuje? Jeśli tak, brak idei.
5. **Karta w pięciu wierszach** — przed pierwszym `add`:

| Wiersz | Treść (wzór „Faktury kosztowe”) |
|---|---|
| rdzeń | księgowa akceptuje kilkadziesiąt faktur dziennie; liczy się numer, kwota, termin |
| idea | „Księga”: papier i tusz pieczątki; akcent oznacza wyłącznie decyzję |
| token | `--background` ciepły papier oklch(0.982 0.006 85); `--primary` granat tuszu oklch(0.40 0.15 265); statusy: bursztyn (czeka), czerwień (po terminie), zieleń (zapłacona) |
| forma | tytuły Source Serif 4, interfejs Source Sans 3 (cyfry tabelaryczne), `--radius` 0,375 rem (dokument ma kąty proste), tabela bez kart |
| dyscyplina | jeden przycisk główny na ekran; akcent w ≤ 3 miejscach; status zawsze kropka + tekst; ciemny tryb to ten sam papier „nocą”, nie inna marka |

## Od koncepcji do tokenów

| Decyzja koncepcji | Token albo klasa | Dlaczego |
|---|---|---|
| ciepły papier | `--background` o odcieniu 85 i chromie 0,006 | białe tło `oklch(1 0 0)` męczy w długiej pracy i wygląda jak domyślne |
| akcent = tusz pieczątki | `--primary` granat; reszta neutralna z ciepłym odcieniem | akcent ma znaczenie decyzji, a nie dekoracji |
| rzetelność | krój szeryfowy w `h1–h3` (`--font-heading`), cyfry `tabular-nums` w kwotach | szeryf nadaje powagę dokumentu; cyfry równo pod sobą pozwalają sumować okiem |
| dokument ma kąty proste | `--radius: 0.375rem` (domyślnie 0,625) | duże zaokrąglenia czytają się jako „aplikacja konsumencka” |
| status bez koloru jako jedyny nośnik | kropka + tekst w `ZnacznikStatusu` | daltonizm, wydruk, zrzut w skali szarości |

## Typowe błędy tego etapu

- Pominięcie koncepcji, bo „shadcn ma styl”. Styl `nova` jest decyzją biblioteki, nie Twoją.
- Kierunki różniące się paletą, nie ideą (granat vs zieleń tego samego układu).
- Idea opisana w karcie, ale niewidoczna w formie (karta mówi „papier i tusz”, ekran ma biały panel
  w szarej ramce).
- Dodanie wszystkich komponentów „na zapas”: `add --all` wprowadza 50 plików, z których użyjesz 15.
  Każdy zbędny plik to powierzchnia do dostosowania i przeglądu.

## Poziom odniesienia

Przed ekranem obejrzyj 3–5 aplikacji światowej klasy z tej samej dziedziny pracy (narzędzia księgowe,
poczta, panele operacyjne) i napisz, **co robią na tym poziomie**: zwykle gęstą, ale spokojną tabelę,
jeden akcent, ścisłą skalę pisma, szczegóły w panelu bocznym zamiast osobnej strony. Formy nie kopiujesz.
Galeria serwera (`wzorce-przegladaj`) ma strony i sekcje; interfejsów aplikacji brakuje, więc poziom
aplikacji wynika z tej listy i z wzoru w `assets/wzorce/faktury`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/koncepcja-ekranu.md`
