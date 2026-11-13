---
skill: python-copy
danaco-id: danaco-id-0437
program: python-copy
plik: references/copylib-inflection-and-templates.md
temat: "Biblioteka copylib: odmien_fraze, z_liczebnikiem, dopasuj_forme, wspolne, fonetyka; reguły liczebników, zgodność orzeczenia, marki i wołacz"
---

# `copylib`: odmiana fraz i szablony tekstów

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własny skrypt generujący teksty z nazwami produktów, kategorii i firm w poprawnej
polszczyźnie, gdy szablon ma odmieniać frazy przez przypadki i liczebniki, gdy trzeba dopasować formę
synonimu do zdania albo gdy odmiana nazwy zwraca nieoczekiwany wynik.

## Wywołanie

`python-copy` to interpreter Python 3.12 środowiska warsztatu copywritera. Uruchamiasz go jak zwykłego Pythona:

```bash
python-copy skrypt.py
python-copy -c "from copylib.odmiana import odmien_fraze; print(odmien_fraze('nowa kolekcja', 'loc')[0])"
```

Środowisko zawiera: `morfeusz2` 1.99.15, `wordfreq` 3.1.1, `pronouncing`, `pyphen`, `textstat`,
`trafilatura`, `fonttools`, `scipy` i bibliotekę `copylib`.

## Funkcje odmiany (`copylib.odmiana`)

| Funkcja | Działanie |
|---|---|
| `odmien_fraze(fraza, przypadek, liczba=None)` | zwraca parę (tekst, uwagi); przypadki `nom gen dat acc inst loc voc` |
| `z_liczebnikiem(n, fraza)` | fraza z liczebnikiem w poprawnej formie, na przykład „5 nowych produktów” |
| `dopasuj_forme(lemat, forma_wzorcowa)` | odmienia lemat do formy wzorcowej |

Przykłady potwierdzone na serwerze:

| Wywołanie | Wynik |
|---|---|
| `odmien_fraze('ekspres do kawy', 'gen')[0]` | `ekspresu do kawy` |
| `odmien_fraze('nowa kolekcja jesienna', 'gen')[0]` | `nowej kolekcji jesiennej` |
| `odmien_fraze('świeżo palona kawa', 'acc')[0]` | `świeżo paloną kawę` |
| `z_liczebnikiem(5, 'nowy produkt')` | `5 nowych produktów` |
| `dopasuj_forme('błyskawiczny', 'szybkiego')` | `błyskawicznego` |

Program wybiera właściwy homonim („ekspresu” jako urządzenie, nie „ekspresa” jako pociąg) i zostawia
dopełnienie („do kawy”) bez zmian. Nazwisko po nazwie pospolitej zostaje: „Biuro Rachunkowe Nowak” w
narzędniku to „Biurem Rachunkowym Nowak”.

## Liczebniki

Reguła do szablonów:

| Liczba | Forma frazy |
|---|---|
| 1 | mianownik liczby pojedynczej (`1 nowy produkt`) |
| 2 do 4, poza 12 do 14 | mianownik liczby mnogiej (`2 nowe produkty`, `22 nowe produkty`) |
| pozostałe (0, 5 do 21, 25 i dalsze) | dopełniacz liczby mnogiej (`5 nowych produktów`) |
| ułamki | dopełniacz liczby pojedynczej (`2,5 litra`) |

Rzeczowniki męskoosobowe w liczbie mnogiej: dla 2 do 4 forma „2 zadowolonych klientów” (dopełniacz) lub
„dwóch klientów”; wynik `z_liczebnikiem` sprawdzaj dla konkretnej frazy.

## Zgodność orzeczenia

Orzeczenie także zależy od liczebnika: „Została 1 sztuka”, „Zostały 3 sztuki”, „Zostało 5 sztuk”. Reguła jest ta
sama co dla rzeczownika. Skrypt `scripts/opisy-z-odmiana.py` zawiera funkcję `forma_czasownika` wybierającą
formę orzeczenia według liczby. W dynamicznym tekście („Masz w koszyku 3 pozycje”) używaj funkcji zamiast zapisu
„pozycja(e/i)”.

## Nazwy obce i marki

Zasada redakcyjna: przed nazwą obcą postaw rzeczownik pospolity i odmieniaj go („z ekspresem Aroma 3000”, „w
aplikacji Fakturownia”, „na platformie Shopify”). Nazwa obca zostaje w mianowniku. Marki, które utarły się w
odmianie („w Lidlu”, „Samsunga”), odmieniaj zgodnie ze zwyczajem. Odmiana nazw firm: „spółka Kawa i Spółka”
w miejscowniku to „w spółce Kawa i Spółka”.

## Wołacz

Po tytule osoby (pan, pani, doktor, profesor, dyrektor, mecenas) odmieniane jest też imię: „Panie
Tomaszu”, „Pani Katarzyno”. W zwrotach grzecznościowych imię stoi w wołaczu („Szanowna Pani Anno”). Tytuł i
nazwisko męskie przy kobiecie są nieodmienne („Pani profesor Nowak”). Wołacz nazwiska („Panie Nowaku”) jest
poprawny, ale w korespondencji brzmi sztywno. Przygotuj kolumnę `imie_wolacz` skryptem, a nie wpisuj „Pani
Anna” w mianowniku w korespondencji formalnej.

## Inne moduły

| Moduł | Funkcje |
|---|---|
| `copylib.wspolne` | `zdania(t)`, `slowa(t)`, `lemat(forma)`, `zipf(slowo)`, `baza("kolokacje.sqlite")` |
| `copylib.fonetyka` | `liczba_sylab`, `akcent`, `klucz_rymu`, `podzial_na_sylaby` |

Fonetyki używają programy do rymów i rytmu (skill `copy-slogany-naglowki`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmiana zostawia słowo bez zmian | marka, nazwa obca lub nieznana | rzeczownik pospolity przed nazwą |
| zła odmiana homonimu (na przykład „zamek”) | wybrany homonim o częstszej formie | fraza z określeniem („zamek błyskawiczny”) |
| orzeczenie niezgodne z liczebnikiem | tylko rzeczownik odmieniony | `forma_czasownika` |
| `ModuleNotFoundError: copylib` | zwykły `python3` zamiast środowiska | `python-copy` |
| „Pani Anna” w mailu formalnym | mianownik zamiast wołacza | `odmien_fraze('Pani Anna', 'voc')` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-copy` · danaco-id-0437 · plik `references/copylib-inflection-and-templates.md`
