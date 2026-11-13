---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/empty-loading-and-error-states.md
temat: "Stany ekranu z komponentów shadcn/ui: pusty (pierwszy raz, brak wyników, wszystko zrobione), ładowanie (Skeleton o kształcie wiersza), błąd, sukces, nieaktywne; teksty i kontrola"
---

# Stany: pusty, ładowanie, błąd, sukces

Kiedy czytać ten plik: przy każdym ekranie z danymi z zewnątrz (lista, tabela, szczegóły). Połowa wyglądu
aplikacji to stany, w których nie ma danych. Agent zwykle buduje tylko stan z danymi, a pozostałe są
dopisywane przy pierwszej skardze. Wzór: `assets/wzorce/faktury/src/komponenty/stany-listy.tsx`,
a przełączanie stanów po adresie (`?stan=pusty|ladowanie|blad`) pozwala zrobić zrzut każdego.

## Cztery pytania do każdego widoku

1. Co widzi użytkownik **przed** załadowaniem danych? (ładowanie)
2. Co widzi, gdy **nie ma** jeszcze żadnych danych? (pierwszy raz)
3. Co widzi, gdy filtr lub wyszukiwanie nic nie znalazły? (brak wyników)
4. Co widzi, gdy **coś poszło nie tak**, i co może z tym zrobić? (błąd)

Piąte, rzadziej pomijane, to „wszystko zrobione” (skrzynka po przetworzeniu ostatniej faktury): to nie jest
błąd ani pustka, tylko nagroda; ton spokojny i krótki.

## Wzorce stanów

| Stan | Komponent | Treść i zasady |
|---|---|---|
| ładowanie | `Skeleton` w tych samych wymiarach co wiersz, nagłówek tabeli prawdziwy | kształt = to, co się pojawi (numer, dwie linie podmiotu, pigułka statusu, kwota); `role="status"`, tekst `sr-only`; bez spinnera na środku pustej strony |
| pierwszy raz | `Empty` + `EmptyMedia variant="icon"` + tytuł + jedno zdanie + **jedna** akcja | mówi, co tu będzie i jak to zacząć: „Faktury z wiadomości biura i z wgranych plików pojawią się tutaj, gdy tylko wpłyną.” + „Wgraj pierwszą fakturę” |
| wszystko zrobione | `Empty` bez akcji | „Wszystkie faktury zostały zaakceptowane. Nowe zobaczysz tu od razu po wpłynięciu.” |
| brak wyników | `Empty` z cytatem frazy i akcją „Wyczyść wyszukiwanie” | „Nic nie pasuje do „zzz””; podpowiedź, po czym szukać |
| błąd wczytania | `Alert variant="destructive"` z `role="alert"`, przycisk „Spróbuj ponownie” | co się stało i co ocalało: „Brak połączenia z serwerem biura. Twoje decyzje z ostatniej godziny są zapisane.” |
| błąd pola | `FieldError`, `aria-invalid` | co poprawić, nie co jest źle |
| sukces akcji | toast z nazwą obiektu | „Zaakceptowano fakturę FV/2026/10/0412” |
| nieaktywny przycisk | `disabled` + `FieldDescription` z powodem | przycisk szary bez wyjaśnienia to ślepa uliczka |

## Reguły

- **Skeleton nie zmienia układu.** Po załadowaniu strona nie skacze (pomiar CLS w przeglądarce); wiersze
  szkieletu mają tę samą wysokość co wiersze danych (`h-14`).
- **Skeleton w motywie papieru musi być widoczny.** Jeśli `--muted` jest zbyt blisko `--background`
  (L 0,955 vs 0,982), szkielet znika; wartość 0,94 daje czytelną, spokojną plamę.
- **Animacja pulsu** wyłącz przy `prefers-reduced-motion` (reguła w `index.css`).
- **Pusty stan ma jedną akcję.** Dwa przyciski równorzędne to znak, że nie wiadomo, co ma zrobić.
- **Teksty piszesz po polsku z dziedziny.** „No data”, „Brak danych”, „Wystąpił błąd” są dla użytkownika
  tym samym: niczym. Nazwij rzecz („faktur”) i następny krok.
- **`EmptyTitle` nie jest nagłówkiem** (to `div`): nie polegaj na nim w strukturze nagłówków.
- **Błąd po ostatniej udanej akcji**: nie czyść danych, które użytkownik już widział; pokaż je i dodaj
  `Alert` nad nimi.

## Zrzuty stanów

Pole `scenariusze` pliku `wzorzec.json` ma osobny wpis dla każdego stanu. W nowym ekranie dopisz trzy: pusty,
ładowanie, błąd, plus brak wyników z `wpisz:` w polu wyszukiwania. `zrzuty-projektu.sh` zrobi 3 szerokości
każdego. Czego szukać oczami: czy pusty stan nie wygląda na uszkodzony (dużo pustej bieli bez
kierunku), czy szkielet jest widoczny i zgodny z kształtem danych, czy błąd da się przeczytać i ma
przycisk.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/empty-loading-and-error-states.md`
