---
skill: skill-creator
danaco-id: danaco-id-1195
program: skill-creator
plik: references/description-optimization.md
temat: "Optymalizacja opisu skilla: zestaw 20 zapytań, przegląd z użytkownikiem, pętla run_loop, mechanizm uruchamiania"
---

# Optymalizacja opisu skilla

## Kiedy czytać ten plik

Czytaj go po zbudowaniu lub poprawieniu skilla, gdy trzeba zwiększyć trafność jego uruchamiania: skill
uruchamia się za rzadko, uruchamia się przy niewłaściwych zapytaniach albo trzeba przygotować zestaw zapytań
testowych do opisu. Pole `description` we frontmatterze `SKILL.md` jest głównym mechanizmem, który decyduje,
czy Claude wywoła skill.

## Spis treści

1. Krok 1: zestaw zapytań
2. Krok 2: przegląd z użytkownikiem
3. Krok 3: pętla optymalizacji
4. Jak działa uruchamianie skilla
5. Krok 4: zastosowanie wyniku

## 1. Krok 1: zestaw zapytań

Przygotuj 20 zapytań, mieszankę takich, które powinny uruchomić skill, i takich, które nie powinny. Zapisz je
jako JSON (ćwiczone w przepisie 5 w `SKILL.md`):

```json
[
  {"query": "zapytanie użytkownika", "should_trigger": true},
  {"query": "inne zapytanie", "should_trigger": false}
]
```

Zapytania mają być realistyczne, takie, jakie naprawdę wpisałby użytkownik Danaco Code CLI lub Claude.ai. Nie
abstrakcyjne prośby, tylko konkretne i bogate w szczegóły: ścieżki plików, kontekst osobisty użytkownika i
jego pracy, nazwy kolumn i wartości, nazwy firm, adresy URL, trochę historii tła. Niektóre mogą być pisane
małymi literami, ze skrótami, literówkami albo mową potoczną. Mieszaj długości zapytań i skupiaj się na
przypadkach brzegowych, a nie oczywistych (użytkownik zatwierdzi zestaw).

Złe: „Sformatuj te dane”, „Wydobądź tekst z PDF”, „Zrób wykres”.

Dobre: zapytanie z kontekstem, na przykład: „szef przysłał mi plik xlsx (jest w pobranych, nazywa się chyba
‚Q4 sprzedaż final FINAL v2.xlsx’) i chce, żebym dodał kolumnę z marżą procentową; przychód jest w kolumnie C,
koszty w D, chyba”.

### Zapytania, które powinny uruchomić skill (8–10)

Pomyśl o pokryciu. Potrzebne są różne sformułowania tego samego zamiaru, część formalna, część potoczna.
Uwzględnij przypadki, w których użytkownik nie nazywa wprost skilla ani typu pliku, ale oczywiście go
potrzebuje. Dorzuć rzadkie zastosowania i przypadki, w których skill konkuruje z innym, a powinien wygrać.

### Zapytania, które nie powinny uruchomić skilla (8–10)

Najcenniejsze są bliskie pomyłki: zapytania o wspólnych słowach kluczowych lub pojęciach, ale wymagające
czegoś innego. Pomyśl o sąsiednich dziedzinach, dwuznacznych sformułowaniach, w których naiwne dopasowanie
słów wywołałoby skill niesłusznie, i o sytuacjach, gdzie zapytanie dotyka tego, co skill robi, ale w
kontekście lepiej obsłużonym innym narzędziem. Nie rób negatywów oczywiście niezwiązanych: „Napisz funkcję
Fibonacciego” jako negatyw dla skilla do PDF jest zbyt łatwy i niczego nie sprawdza.

## 2. Krok 2: przegląd z użytkownikiem

Zestaw przedstaw użytkownikowi w szablonie HTML:

1. Przeczytaj szablon `assets/eval_review.html` z katalogu programu.
2. Zastąp symbole zastępcze: `__EVAL_DATA_PLACEHOLDER__` tablicą JSON zapytań (bez cudzysłowów, bo to
   przypisanie zmiennej JavaScript), `__SKILL_NAME_PLACEHOLDER__` nazwą skilla i
   `__SKILL_DESCRIPTION_PLACEHOLDER__` bieżącym opisem skilla.
3. Zapisz plik tymczasowy (na przykład `eval_review_<nazwa-skilla>.html`) i otwórz go. Na serwerze Danaco
   plik tymczasowy kieruj do `$TMPDIR`.
4. Użytkownik może edytować zapytania, przełączać `should_trigger`, dodawać i usuwać wpisy, a potem kliknąć
   „Export Eval Set”.
5. Plik pobiera się jako `eval_set.json` do `~/Downloads/`; sprawdź najnowszą wersję na wypadek kilku
   (na przykład `eval_set (1).json`).

Ten krok ma znaczenie: złe zapytania testowe prowadzą do złego opisu.

## 3. Krok 3: pętla optymalizacji

Zapisz zestaw w katalogu roboczym, a potem uruchom w tle:

```bash
python -m scripts.run_loop \
  --eval-set <ścieżka-do-zestawu.json> \
  --skill-path <ścieżka-skilla> \
  --model <identyfikator-modelu-sesji> \
  --max-iterations 5 \
  --verbose
```

Użyj identyfikatora modelu z promptu systemowego, czyli modelu napędzającego bieżącą sesję, żeby test
uruchamiania odpowiadał temu, co zobaczy użytkownik. W trakcie pracy pętli co jakiś czas pokazuj
ostatnie wiersze wyniku, żeby informować, w której jest iteracji i jakie są wyniki.

Pętla działa automatycznie. Dzieli zestaw na 60% treningowe i 40% wstrzymane do testu. Ocenia bieżący opis,
uruchamiając każde zapytanie trzy razy, żeby uzyskać wiarygodny odsetek uruchomień. Następnie prosi Claude'a o
propozycje ulepszeń na podstawie niepowodzeń, ocenia każdy nowy opis na zbiorze treningowym i testowym i
iteruje do 5 razy. Na końcu otwiera raport HTML z wynikami każdej iteracji i zwraca JSON z polem
`best_description`, wybranym według wyniku testowego, a nie treningowego, żeby uniknąć przeuczenia.

Pętla używa polecenia `claude -p` przez podproces, więc wymaga dostępnego polecenia `claude` i wielu
wywołań modelu. Dlatego w przepisach paczki jest oznaczona jako uruchamiana bez sprawdzenia.

## 4. Jak działa uruchamianie skilla

Zrozumienie mechanizmu pomaga projektować zapytania testowe. Skille pojawiają się na liście
`available_skills` u Claude'a z nazwą i opisem, a Claude decyduje, czy sięgnąć po skill, na podstawie opisu.
Ważne: Claude sięga po skille tylko przy zadaniach, z którymi nie poradzi sobie łatwo sam. Proste,
jednokrokowe zapytania, jak „przeczytaj ten PDF”, mogą nie uruchomić skilla, nawet gdy opis pasuje idealnie,
bo Claude załatwi je podstawowymi narzędziami. Złożone, wieloetapowe lub specjalistyczne zapytania
uruchamiają skille niezawodnie, gdy opis pasuje.

Wniosek: zapytania testowe powinny być na tyle treściwe, żeby Claude naprawdę skorzystał z konsultacji
skilla. Proste zapytania w rodzaju „przeczytaj plik X” są słabymi przypadkami testowymi: nie uruchomią
skilla bez względu na jakość opisu.

## 5. Krok 4: zastosowanie wyniku

Weź `best_description` z wyniku w JSON i zaktualizuj frontmatter `SKILL.md`. Pokaż użytkownikowi opis przed i
po oraz podaj wyniki. W standardzie Danaco opis po zmianie musi nadal mieścić się w 300–1024 znakach, stać w
jednym wierszu w cudzysłowie i nie zawierać znaków `<` i `>`; sprawdza to przepis 6 w `SKILL.md`, a potem
`danaco-skill-test`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `references/description-optimization.md`
