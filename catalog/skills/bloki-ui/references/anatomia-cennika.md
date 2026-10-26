---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/anatomia-cennika.md
temat: "Anatomia cennika: elementy, pięć archetypów z kolekcji, zasady ceny, planów i przełącznika okresu oraz usterki, które zniechęcają kupującego"
---

# Anatomia cennika

Kiedy czytać ten plik: przed wyborem i przeróbką cennika albo listy pakietów. Cennik jest sekcją, w której klient liczy:
zły układ nie szkodzi wyglądowi, tylko sprzedaży. Dobry cennik pozwala w dziesięć sekund odpowiedzieć na trzy pytania: ile to
kosztuje, co dostanę i który plan jest dla mnie. Przykłady pochodzą z `bloki-html-tailwind-4/pricing/*` (pomiar 0 błędów, zrzuty obejrzane).

## Elementy

| Element | Zasada | Próg |
|---|---|---|
| nazwa planu | rzeczownik opisujący użytkownika albo zakres (Start, Firma, Biuro), nie „Basic/Pro/Enterprise” bez treści | 20–28 px, serif lub waga 600 |
| opis planu | dla kogo, jedno zdanie | ≤ 2 wiersze, jednakowa wysokość w kolumnach (`min-h-12`) |
| cena | największy element karty | ≥ 48 px, ≥ 3 × nazwa planu, cyfry tabelaryczne (`tabular-nums`) |
| jednostka | okres i netto/brutto pod ceną | 14–16 px, ton drugi; nie obok ceny, jeśli się łamie |
| przycisk | czasownik z efektem | ≥ 48 px, w planie wyróżnionym najmocniejszy |
| lista funkcji | co dostaje | 3–5 pozycji, ptaszek `ok`, ≥ 16 px |
| wyróżnienie | jeden plan | odwrócona kolorystyka (ciemna karta), plakietka 12 px na krawędzi; nie dwa plany |

Cena w złotych: `199&nbsp;zł`, kwota netto albo brutto nazwana zawsze. Gwiazdki i dopiski drobnym drukiem, które zmieniają cenę,
zabijają zaufanie: jeśli jest warunek, jest w opisie planu.

## Pięć archetypów

| Blok | Kiedy | Konstrukcja | Uwagi z pomiaru |
|---|---|---|---|
| `pricing-trzy-plany` | produkt cyfrowy z planami | trzy karty, środkowa ciemna i wyższa o 32 px (`lg:-my-4`), przełącznik okresu w CSS | na telefonie karty układają się jedna pod drugą (ok. 2,2 tys. px wysokości), wyróżniona karta bez podniesienia |
| `pricing-tabela-porownawcza` | plany różnią się ≥ 5 funkcjami | tabela z wyróżnioną kolumną, `caption sr-only`, przewijana w `role="region"` | na telefonie pokazuje 2 kolumny, resztę przewija: to akceptowalne dla tabeli |
| `pricing-jedna-cena` | abonament o stałej opłacie | lewa kolumna z listą, prawa karta z ceną 96–104 px | jedyny blok z jednym działaniem; nie dodawaj planów |
| `pricing-progi` | cena zależy od wolumenu | wiersze: próg, pasek proporcjonalny, cena za sztukę, cena za próg | pasek ma rolę informacji, nie ozdoby; na telefonie pod ceną |
| `pricing-lista-pakietow` | usługi, kursy, rzemiosło | wiersze z nazwą, listą 2 × 2 i ceną po prawej, jeden wiersz na tle `paper-2` | najlepsza przy cenach stałych bez planów; przeróbka na markę: `przyklad-ceramika.md` |

## Przełącznik okresu bez JavaScriptu

W `pricing-trzy-plany` przełącznik to dwa pola radio w etykietach (`label` z polem `absolute inset-0 opacity-0`), a cena zmienia się klasą
`group-has-[#okres-r:checked]/okres:hidden`. Zalety: działa bez skryptu, z klawiatury (strzałki), pomiar nie zgłasza celu
dotyku 1×1 px. Wymaga, żeby oba stany obejrzeć na zrzucie: zaznacz drugie pole w pomiarze albo zbuduj drugi plik z `checked` na
radiu rocznym.

## Zasady, które sprzedają

1. **Plan wyróżniony jest jeden** i ma uzasadnienie w treści („najczęściej wybierany”). Dwa wyróżnione to zero wyróżnionych.
2. **Pierwszy plan nie jest darmowy bez powodu.** Jeśli jest, nazwij granicę („do 10 faktur”).
3. **Porównanie na dłuższą listę funkcji** przenieś do tabeli pod kartami, zamiast wydłużać karty ponad 5 pozycji.
4. **Przycisk mówi, co się stanie**: „Wypróbuj 30 dni”, „Porozmawiaj z nami” (plan indywidualny), nie „Wybierz”.
5. **Cena za sztukę obok progu** (w `pricing-progi`) to argument; sama cena progu nie tłumaczy, czemu większy jest tańszy.
6. **Polska rzeczywistość:** netto i VAT 23% w stopce cennika, faktura VAT automatycznie, kwoty w złotych, rozliczenie w dniach.

## Usterki typowe

| Usterka | Skutek | Naprawa |
|---|---|---|
| ceny w dolarach, „/mo” | obcość, brak zaufania | złote, „miesięcznie” |
| „Most popular” na planie środkowym i neon wokół | szablon | plakietka po polsku, odwrócony kolor karty |
| cena obok jednostki łamie się na telefonie | zniekształcenie | jednostka pod ceną |
| karty o różnej wysokości listy | postrzępiony dół | `flex-col` i stały odstęp, przycisk u góry (kolejność: cena, przycisk, lista) |
| 9 pozycji funkcji w każdej karcie | nikt nie czyta | 3–5 w karcie, reszta w tabeli |
| przełącznik okresu z ikoną bez etykiety | niedostępny | `fieldset` z `legend sr-only`, etykiety tekstowe |
| tabela przycięta na telefonie bez przewijania | brak danych | `overflow-x-auto`, `tabindex="0"`, `role="region"` z nazwą |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/anatomia-cennika.md`
