---
skill: faker
danaco-id: danaco-id-0133
program: faker
plik: references/generatory-i-lokalizacja.md
temat: "Polecenie faker: lokalizacja pl_PL w piaskownicy, flagi, tabela generatorów z przykładami, zachowanie separatora, kody wyjścia"
---

# Generatory, flagi i lokalizacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz nazwy generatora dla konkretnego pola (NIP, PESEL, adres, firma), gdy polecenie `faker` zwraca angielskie dane zamiast polskich, gdy wynik ma trafić do CSV albo gdy trzeba rozpoznać błąd po kodzie wyjścia. Fakty pochodzą z opisu programu w rejestrze i z prób wykonanych na danaco-nexus (28.09–02.10.2026, Faker 40.39).

## Lokalizacja: zawsze `-l pl_PL`

- Domyślna lokalizacja zależy od zmiennej `$LANG`.
- Na koncie admina (`LANG=pl_PL.UTF-8` z sesji logowania) `faker name` bez `-l` zwraca polskie dane.
- W piaskownicy `run_program` proces roboczy Nexusa startuje z `LANG=C.UTF-8`, więc domyślna lokalizacja to `en_US`; polecenie `faker name` daje wtedy angielskie dane, na przykład „Peter Johnson”.
- Dlatego `-l pl_PL` podawaj zawsze jawnie.

Polska lokalizacja to nie tylko tłumaczenie etykiet, ale polskie wzorce:

- imiona i nazwiska z odmianą;
- ulice z prefiksami `ul.`, `al.`, `pl.`;
- kody pocztowe w formacie `NN-NNN`;
- miasta z prawdziwej listy polskich miast;
- telefony w formacie `NNN NNN NNN` albo `+48 NN NNN NN NN`.

Biblioteka ma 110 lokalizacji; poprawność kodu sprawdza polecenie. Błędny kod (`-l xx_XX`) kończy się komunikatem `invalid choice` z listą poprawnych kodów i kodem wyjścia 2.

## Flagi

| Flaga | Znaczenie |
|---|---|
| generator (argument pozycyjny) | nazwa generatora, np. `name`, `address`, `company`, `email`, `profile`; bez niego program prosi o wybór interaktywnie |
| `-l`, `--lang LOCALE` | lokalizacja, np. `pl_PL`, `de_DE`, `en_US` |
| `-r`, `--repeat N` | wygeneruj N wartości |
| `-s`, `--sep TEKST` | separator dopisywany po każdej wartości; `-s ''` usuwa pusty wiersz po rekordzie |
| `--seed LICZBA` | powtarzalność: to samo ziarno daje te same dane |
| `-o PLIK` | zapis wyniku do pliku zamiast na standardowe wyjście |
| `-v`, `--verbose` | log INFO |
| `-i`, `--include MODUŁ` | własny provider; wymaga pisania kodu |

### Separator `-s`

- Separator jest dopisywany po każdej wartości, także po ostatniej, a nie między wartościami.
- Bez `-s ''` po każdym rekordzie pojawia się pusty wiersz, więc w potokach i plikach zawsze podawaj `-s ''`.
- Przykład: `faker -l pl_PL -r 3 -s ';' name` daje trzy wartości, każda zakończona średnikiem.
- Do prawdziwego CSV użyj skryptu z modułem `csv` (`scripts/generuj-zamowienia.py`).

### Tytuły w `name`

Generator `name` czasem dokłada tytuł (`pan`, `pani`) przed imieniem. W próbie 1229 z 5000 wartości miało tytuł. Dla czystego imienia i nazwiska użyj `first_name` i `last_name` osobno.

Tabela generatorów z przykładami, zasady dla adresu i `profile` oraz kody wyjścia leżą w `SKILL.md`, w rozdziale 4.

## Wydajność

- Tysiąc powtórzeń prostego pola (`faker -l pl_PL -r 1000 name`) trwało około 0,32 s, czyli około 3000 wartości na sekundę razem z uruchomieniem procesu.
- Skrypt w Pythonie wygenerował 40 tys. wartości w około 0,3 s.
- Dla ponad tysiąca rekordów wybieraj skrypt: uruchomienie interpretera następuje raz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faker` · danaco-id-0133 · plik `references/generatory-i-lokalizacja.md`
