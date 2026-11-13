---
skill: spotbugs
danaco-id: danaco-id-0886
program: spotbugs
plik: references/report-codes-and-filters.md
temat: "Budowa wiersza zgłoszenia SpotBugs, słownik kodów kategorii i typów, składnia filtrów XML"
---

# Kody zgłoszeń SpotBugs i filtry XML

## Kiedy czytać ten plik

Czytaj go, gdy trzeba odczytać wiersz zgłoszenia `spotbugs` (co znaczą litery na początku i skrót
typu), gdy zgłoszenie ma zostać uznane za fałszywe i wyłączone filtrem albo adnotacją, oraz gdy wdrażasz
analizę w istniejącym projekcie i potrzebujesz zawęzić wynik do jednej reguły.

## Budowa wiersza zgłoszenia

```text
H C NP: Null pointer dereference of ? in Przyklad.main(String[])  Dereferenced at Przyklad.java:[line 6]
| | |
| | +-- skrót typu zgłoszenia
| +---- kategoria (jedna litera)
+------ pewność (jedna litera)
```

Układ wiersza to `<pewność> <kategoria> <typ>: <opis> <miejsce>`. Pewność nie jest wagą biznesową:
mówi, jak bardzo analizator jest pewny, że wzorzec występuje.

### Pewność

| Litera | Znaczenie | Próg wywołania |
|---|---|---|
| `H` | wysoka | widoczna już przy `-high` |
| `M` | średnia | dochodzi przy domyślnym progu `-medium` |
| `L` | niska | dochodzi tylko przy `-low` |

Zbiory są zagnieżdżone: `-high` zawiera się w `-medium`, a `-medium` w `-low` (sprawdzone 28.09.2026).

### Kategoria

| Litera | Nazwa | Co obejmuje |
|---|---|---|
| `B` | błąd poprawności | realny błąd logiczny lub błąd użycia API |
| `S` | bezpieczeństwo | podatności, na przykład wstrzyknięcie SQL |
| `X` | zasoby i reguły eksperymentalne | niezamknięte zasoby (`OBL`) |
| `C` | styl i podejrzane konstrukcje | |
| `D` | podejrzany kod | niekoniecznie błędny |
| `P` | wydajność | |
| `M` | wielowątkowość | |
| `I` | internacjonalizacja | |

Wiersz z pliku `Przyklad.java` pokazuje kategorię `C` przy typie `NP`, a w innych klasach ta sama litera
może oznaczać inną kategorię, dlatego pełny opis zawsze sprawdzaj w raporcie HTML:
`spotbugs -textui -low -html -output raport.html klasy`.

## Typy zgłoszeń potwierdzone na serwerze

| Skrót | Znaczenie | Pojawia się w |
|---|---|---|
| `NP` | dereferencja wartości, która może być `null` | `Przyklad.java` |
| `OBL` | zasób otwarty, niezamknięty na każdej ścieżce | `Faktury.java` |
| `ODR` | otwarty strumień bazy danych niezamknięty | `Faktury.java` |
| `OS` | otwarty strumień niezamknięty | `Faktury.java` |
| `SQL` | niestały łańcuch przekazany do `execute*` | `Przyklad.java`, `Faktury.java` |
| `DMI` | `new Random()` tworzony i używany tylko raz | `Faktury.java` |
| `ES` | porównanie `String` operatorem `==` | `Faktury.java` |
| `UwF` | pole nigdy nieprzypisane | `Faktury.java` |
| `RV` | zignorowana wartość zwracana metody | `Przyklad.java` |
| `THROWS` | zbyt ogólna deklaracja `throws Exception` | `Przyklad.java` |
| `UuF` | nieużywane pole | próbka Kotlina |
| `SnVI` | brak `serialVersionUID` | próbka Kotlina |

Pozostałe typy napotkasz w pracy z własnym kodem. Zgłoszenie z nieznanym skrótem czytaj z raportu HTML,
który podaje opis wzorca i sposób naprawy.

## Triage zgłoszeń

Kolejność przeglądu:

1. Kategoria `S` (bezpieczeństwo) i kategoria `B` z pewnością `H`.
2. Zasoby: `OBL`, `ODR`, `OS`.
3. Reszta (`C`, `D`): przeglądaj, ale nie egzekwuj w CI na początku wdrożenia.

## Filtry XML

Filtr jest plikiem `FindBugsFilter` przekazywanym przez `-exclude plik.xml` (ukryj dopasowane zgłoszenia) albo
`-include plik.xml` (pokaż wyłącznie dopasowane).

Najprostszy filtr, sprawdzony: jeden typ zgłoszenia w całym projekcie (plik `assets/wylaczenia.xml`):

```xml
<FindBugsFilter>
  <Match>
    <Bug pattern="SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE"/>
  </Match>
</FindBugsFilter>
```

Rozszerzone elementy dopasowania pochodzą z dokumentacji filtrów SpotBugs i nie były osobno sprawdzone
na tym serwerze. Przed użyciem w kontroli CI przetestuj filtr na docelowym projekcie:

```xml
<FindBugsFilter>
  <Match>
    <Class name="Przyklad"/>
    <Bug pattern="SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE"/>
  </Match>
  <Match>
    <Package name="~com\.danaco\.stare.*"/>
    <Priority value="3"/>
  </Match>
  <Match>
    <Class name="Przyklad"/>
    <Method name="zapytanie"/>
  </Match>
</FindBugsFilter>
```

Elementy dopasowania:

| Element | Znaczenie |
|---|---|
| `Bug pattern="..."` | pełna nazwa wzorca, na przykład `SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE` |
| `Class name="..."` | klasa; z prefiksem `~` wyrażenie regularne |
| `Package name="..."` | pakiet; z prefiksem `~` wyrażenie regularne |
| `Method name="..."` | metoda |
| `Priority value="n"` | pewność: 1 wysoka, 2 średnia, 3 niska |

Zasady filtrów:

- zawężaj wyjątek do klasy lub pakietu, nie wyłączaj wzorca w całym projekcie bez powodu,
- przy każdym wyjątku zapisz w komentarzu XML, dlaczego jest uzasadniony,
- `-exclude` filtruje wynik, a nie analizę: narzędzie wykonuje pełną analizę i tylko nie wyświetla
  dopasowanych zgłoszeń, więc czas analizy się nie skraca.

## Wyjątki w kodzie źródłowym

Adnotacja `@SuppressFBWarnings(value = "...", justification = "...")` wyłącza zgłoszenie dla
oznaczonego elementu. Pole `justification` jest obowiązkowe w praktyce zespołu: bez uzasadnienia wyjątek
jest nieczytelny po czasie.

## Wdrażanie w istniejącym projekcie

1. Pierwszy przebieg: `-include` z jedną najważniejszą regułą bezpieczeństwa, żeby zespół oswoił się z
   jednym typem zgłoszeń.
2. Drugi etap: dodaj kolejne reguły i przejdź na `-exclude` z udokumentowanymi wyjątkami.
3. Stary projekt: zapisz obecne zgłoszenia jako bazę (SARIF lub XML) i blokuj tylko nowe. W wtyczkach
   Maven i Gradle służy do tego `-baseline`; w CLI porównuj listy typów i lokalizacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spotbugs` · danaco-id-0886 · plik `references/report-codes-and-filters.md`
