---
skill: odmiana
danaco-id: danaco-id-0424
program: odmiana
plik: references/liczebniki-wolacz-marki.md
temat: "Reguły polszczyzny w szablonach: liczebniki, orzeczenie, wołacz po tytułach, nazwy marek, homonimy i przypadki w okruszkach"
---

# Liczebniki, wołacz i marki w szablonach

## Kiedy czytać ten plik

Czytaj go, gdy budujesz szablon tekstu z odmianą nazw produktów, kategorii, firm i osób: koszyk („5 produktów”), komunikat
o dostępności („Zostały 3 sztuki”), korespondencja („Szanowna Pani Anno”), okruszki kategorii sklepu albo opis z nazwą marki.
Reguły sprawdzono programem `odmiana` (Morfeusz 2) 1 października 2026.

## Spis treści

1. Reguła liczebnika
2. Orzeczenie zależy od liczebnika
3. Ułamki i liczby dziesiętne
4. Wołacz i zwroty grzecznościowe
5. Tytuły osób
6. Nazwy marek i nazwy obce
7. Homonimy
8. Przypadki w szablonie

## 1. Reguła liczebnika

Do kodu szablonów:

| Liczba | Przypadek rzeczownika | Przykład |
|---|---|---|
| 1 | mianownik liczby pojedynczej | 1 nowy produkt |
| kończy się na 2, 3 lub 4 (poza 12, 13, 14) | mianownik liczby mnogiej | 2 nowe produkty, 22 nowe produkty |
| 0, 5 do 21, 25 i inne pozostałe | dopełniacz liczby mnogiej | 5 nowych produktów, 12 nowych produktów, 25 nowych produktów |

Przy rzeczownikach męskoosobowych („klient”) dopełniacz liczby mnogiej pojawia się już od dwóch: „2 zadowolonych klientów”,
choć poprawne są też „dwaj zadowoleni klienci” i „dwóch zadowolonych klientów”. Program `odmiana` z opcją `--liczby 1,2,5,22`
podaje właściwe formy dla fraz; dla zmiennej liczby w dynamicznym tekście użyj `python-copy` (funkcja `z_liczebnikiem`).

## 2. Orzeczenie zależy od liczebnika

Poprawny rzeczownik nie wystarcza: czasownik też zmienia formę. „Została 1 sztuka”, „Zostały 3 sztuki”, „Zostało 5 sztuk”.
Skrypt `scripts/forma-liczebnika.py` wybiera właściwą z trzech form tą samą regułą:

```bash
python3 scripts/forma-liczebnika.py 3 Została Zostały Zostało
```

Wynik to `Zostały`. Dla liczby 12 skrypt zwraca trzecią formę („Zostało 12 sztuk”), a dla 22 drugą („Zostały 22 sztuki”).
W szablonach z wieloma zmiennymi zawsze licz klasę liczebnika raz i używaj jej do rzeczownika, czasownika i przymiotnika.

## 3. Ułamki i liczby dziesiętne

Po liczbie ułamkowej rzeczownik stoi w dopełniaczu liczby pojedynczej: „2,5 litra”, „1,5 kg”. Program przyjmuje ułamek tylko z kropką:
`odmiana "litr" --liczba 2.5` zwraca `2.5 litra` (kropkę zamień na przecinek w tekście), a `--liczba 2,5`
czyta przecinek jako separator listy i wypisuje osobno „2 litry” i „5 litrów”. Skrypt `forma-liczebnika.py` wymaga dla ułamków opcji `--ulamek`, żeby nie zgadywać formy.

## 4. Wołacz i zwroty grzecznościowe

| Wejście | Wołacz |
|---|---|
| Anna | Anno |
| Pan Tomasz | Panie Tomaszu |
| Pani Katarzyna | Pani Katarzyno |
| klient indywidualny | kliencie indywidualny |

W zwrocie z „Pan” lub „Pani” imię stoi w wołaczu: „Szanowna Pani Anno”, „Drogi Panie Tomaszu”. Wołacz nazwiska („Panie Nowaku”)
jest poprawny, ale w korespondencji brzmi sztywno; lepiej „Panie Tomaszu” albo „Szanowny Panie”. W luźnym tonie („Cześć, Anna!”)
mianownik jest potoczny, ale coraz częstszy: decyzja zależy od karty tonu marki. W systemie mailingowym przygotuj kolumnę
`imie_wolacz` zamiast wpisywać mianownik w formalnej korespondencji.

## 5. Tytuły osób

Po tytule osoby (pan, pani, doktor, profesor, dyrektor, mecenas) program odmienia też imię i nazwisko: „Pan Tomasz” w
dopełniaczu to „Pana Tomasza”, a w celowniku „Panu Tomaszowi”. Tytuł i nazwisko męskie przy kobiecie są nieodmienne:
`odmiana "Pani profesor Nowak" -p dop` zwraca `Pani profesor Nowak`.

## 6. Nazwy marek i nazwy obce

`odmiana "ekspres Aroma 3000" -p narz` zwraca `ekspresem Aroma 3000`: marka zostaje nieodmieniona, odmienia się rzeczownik
pospolity przed nią. Zasada redakcyjna: przed nazwą obcą postaw rzeczownik pospolity i odmieniaj jego („z ekspresem Aroma
3000”, „w aplikacji Fakturownia”, „na platformie Shopify”). Nazwy, które utarły się w odmianie („w Lidlu”, „Samsunga”),
odmieniaj zgodnie ze zwyczajem; nazwy, których odmiana brzmiałaby niezręcznie albo zmieniałaby znak towarowy, zostaw w
mianowniku po rzeczowniku pospolitym. Nazwa firmy z rzeczownikiem pospolitym: „spółka Kawa i Spółka” w miejscowniku to
„w spółce Kawa i Spółka”. Nazwisko po nazwie pospolitej zostaje: „Biuro Rachunkowe Nowak” w narzędniku to „Biurem Rachunkowym Nowak”.

## 7. Homonimy

Program wybiera właściwy homonim w kontekście frazy: „ekspresu do kawy” (urządzenie), a nie „ekspresa” (pociąg lub posłaniec).
Zdarza się, że wybrany zostaje homonim o częstszej formie dopełniacza. Dla słów takich jak „zamek” podaj frazę z określeniem
(„zamek błyskawiczny” w dopełniaczu to „zamku błyskawicznego”) i sprawdź wynik.

## 8. Przypadki w szablonie

| Miejsce w tekście | Przypadek | Przykład |
|---|---|---|
| nagłówki „o…”, „w…”, „przy…” | miejscownik (`-p ms`) | o kurtce puchowej |
| „bez…”, „brak…”, „do…” | dopełniacz (`-p dop`) | darmowej dostawy |
| „dzięki…” | celownik (`-p cel`) | dzięki nowej kolekcji |
| „zamów…”, „wybierz…” | biernik (`-p bier`) | świeżo paloną kawę |
| „z…”, „za pomocą…” | narzędnik (`-p narz`) | z ekspresem do kawy |
| zwrot do osoby | wołacz (`-p wol`) | Pani Anno |

Dla list kategorii użyj `odmiana --plik kategorie.txt -p ms`: jedna fraza w wierszu, jedna forma na wyjściu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odmiana` · danaco-id-0424 · plik `references/liczebniki-wolacz-marki.md`
