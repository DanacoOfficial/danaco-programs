---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przyklady-formularz.md
temat: "Rozpracowany przykład: formularz rezerwacji wizyty ze stanami błędu, wyboru i podsumowaniem"
---

# Przykład: formularz (rezerwacja wizyty)

Kiedy czytać ten plik: przy formularzach (rezerwacja, zamówienie, rejestracja, wniosek), zwłaszcza gdy
użytkownik jest zestresowany albo spieszy się. Pliki: `assets/wzorce/formularz/index.html` i
`wejscie.css`. Odtworzenie: `buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/formularz wyniki --nazwa formularz`.

## Karta koncepcji

```
Rdzeń:      Pacjent ma ból i nie chce wypełniać formularza; formularz ma być spokojnym rozmówcą,
            który pyta o to, co potrzebne, i mówi, co się stanie dalej.
Złoża:      gabinet (szałwia, zioła, ciepło), karta wizyty z recepcji, rozmowa (pytanie i odpowiedź),
            kalendarz terminów, ciało i ruch (spokój, oddech).
Idea:       Karta wizyty w spokojnym gabinecie — duże, obramowane pola, szałwiowa zieleń, szeryf
            „ludzki” w tytule, a podsumowanie obok jak karta wręczana na recepcji.
Paleta:     tło #f3f6f4 (chłodna biel z zielenią), powierzchnie #fff, tekst #17211c, akcent
            szałwiowy #1f6b4f (wypełnienia, zaznaczenia), błąd #941e13 (jedyny kolor ostrzegawczy).
Typografia: IBM Plex Serif w tytułach (ludzki, dojrzały) + IBM Plex Sans w polach i treści;
            pola 16 px, etykiety 15 px/500, tytuł 44 px.
Rytm:       jedna kolumna 34 rem, odstępy między sekcjami 40 px, pola 48 px, karty wyboru 64–96 px.
Czego nie:  placeholder jako etykieta, czerwone krzyczące bloki, licznik kroków „1/5” bez potrzeby,
            ozdobne ilustracje, wykrzykniki.
```

## Decyzje

| Element | Decyzja | Dlaczego |
|---|---|---|
| rodzaj wizyty | trzy karty wyboru (`label` z ukrytym radio, `has-[:checked]`) z czasem i ceną | ceny i czas wyboru widoczne przed kliknięciem |
| termin | pięć godzin jako przyciski radio; zajęta godzina przekreślona i z tekstem „zajęty” dla czytnika | stan nieaktywny odróżnialny bez koloru |
| pola | etykieta nad polem, 48 px, obrys `#6f7f77` (≥ 3:1), `autocomplete`, `inputmode` | dostępność i szybkość |
| błąd | blok `role="alert"` z linkami do pól + obrys 2 px + ikona + tekst pod polem + `aria-invalid` | wiele kanałów informacji |
| zgoda | `label` obejmuje cały wiersz, `size-5` | cel dotyku jako `label` |
| przycisk | 48 px, `bg-akcent`, tekst „Zarezerwuj wizytę” | czasownik i obiekt |
| podsumowanie | karta obok formularza (`lg:sticky`), pozycje `dl`, cena po prawej | rezerwacja „jak karta z recepcji” |

Stan ładowania przycisku (po wysłaniu): `aria-busy="true"`, tekst „Wysyłanie…”, koło pod
`motion-safe:animate-spin`, pełny kolor tła `bg-akcent-najazd` (nie przezroczystość).

## Pomiar i poprawki

| Znalezisko | Wartość | Poprawka |
|---|---|---|
| przycisk „Wysyłanie…” z `bg-akcent/60` | kontrast WCAG 2,85:1 — **błąd** | pełne tło `bg-akcent-najazd` |
| ukryte pola radio (`sr-only`) liczone jako cele | 1 × 1 px — błąd pomiaru | pomiar liczy cel jako cały `label` (poprawka skryptu) |
| pole wyboru 20 × 20 px | cel < 24 px | liczone jako `label`; w kodzie wiersz zgody ma wysokość > 44 px |
| tekst błędu `#a4281c` na `#fdeceb` | Lc 74,7 (poniżej 75) | `#941e13` |
| link w zgodzie | cel 232 × 20 px | link w tekście zdania — wyjątek (wewnątrz `label`) |
| nagłówek z telefonem w 375 px | zawijanie logotypu | `whitespace-nowrap`, „Wolisz zadzwonić?” ukryte na telefonie |
| karty wyboru w 375 px | wysokość 96 px × 3 | `min-h-16 sm:min-h-24` |
| notatka dewelopera w interfejsie | „Dwa przyciski pokazują stan zwykły i stan wysyłania…” | usunięta (w interfejsie nie ma komentarzy do kodu) |

Wynik końcowy: **0 błędów, 0 ostrzeżeń** w 375, 768 i 1280 px. Najsłabszy kontrast 5,89:1 (Lc 75,7,
etykieta nad nagłówkiem). Wysokość strony 2652 px (375), 1988 px (768), 1550 px (1280).

## Co obejrzano

1280 px: kolumna formularza obok karty podsumowania, blok błędów, trzy karty wyboru (zaznaczona z
obrysem i tłem), godziny (zaznaczona wypełniona, zajęta przekreślona), pola z błędem w obrysie 2 px i
komunikatem z ikoną, przycisk. 375 px: jedna kolumna, karty wyboru jedna pod drugą, godziny w siatce 3 kolumn.

## Ocena

Hierarchia 2, rytm 2, koncepcja 2 (spokój, ludzki szeryf), detal 2 (stany: błąd, wybór, zajęte, fokus),
czytelność 375 px 2, odrębność 1. Suma 11/12.

## Wnioski dla formularzy

1. Etykieta zawsze nad polem, placeholder tylko jako przykład.
2. Błąd to obrys + ikona + tekst + atrybuty; sam kolor nie wystarcza.
3. Obrys pola ≥ 3:1; wysokość 48 px; font ≥ 16 px.
4. Stan ładowania zachowuje kontrast (pełny kolor i słowo).
5. Wybory jako karty: cały `label` jest celem, fokus jako obrys całej karty (`has-[:focus-visible]`).
6. Podsumowanie przy formularzu zmniejsza niepewność: co, kiedy, gdzie, ile.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przyklady-formularz.md`
