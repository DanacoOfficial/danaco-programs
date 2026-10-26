---
skill: mraptor
danaco-id: danaco-id-0074
program: mraptor
plik: references/przesiew-zalacznikow.md
temat: "Przesiew wielu załączników Office: bezpieczne postępowanie z plikami, kolejność narzędzi, kontrola w skrypcie, raport"
---

# Przesiew załączników Office

## Kiedy czytać ten plik

Czytaj go, gdy do sprawdzenia jest więcej niż jeden dokument (katalog załączników, skrzynka, paczka
od klienta), gdy trzeba zbudować kontrolę, która przepuszcza lub zatrzymuje pliki, albo gdy po kodzie 20
trzeba zdecydować, co dalej z plikiem. Opis kodów i flag jest w `references/kody-wyjscia-i-heurystyka.md`,
a przepisy jednego pliku w `SKILL.md`.

## Zasady bezpiecznej pracy z podejrzanym plikiem

1. **Nie otwieraj pliku w aplikacji biurowej.** `mraptor` i pozostałe narzędzia oletools czytają
   plik statycznie i niczego nie uruchamiają. Otwarcie w Wordzie czy Excelu mogłoby uruchomić makro.
2. **Pracuj w katalogu tymczasowym.** Podejrzane dokumenty analizuj w `$TMPDIR`, nie w katalogu
   domowym ani w katalogu projektu, a po analizie usuń je poleceniem `rm`.
3. **Nie zmieniaj plików.** Narzędzia nie modyfikują pliku, ale nie próbuj też „naprawiać” dokumentu.
4. **Nie ufaj rozszerzeniu.** Plik `.xls` może być tekstem, archiwum zip albo RTF. Ustal typ
   (`oleid` pokazuje `File format` i `Container format`) przed oceną wyniku.
5. **Zachowaj dowód.** Zapisz wynik analizy obok pliku, żeby decyzja była odtwarzalna.

## Kolejność narzędzi

| Krok | Narzędzie | Pytanie |
|---|---|---|
| 1 | `oleid` | jaki to format, czy są makra VBA lub XLM, czy plik jest zaszyfrowany |
| 2 | `mraptor` | czy makra mają cechy złośliwych (kod 20) |
| 3 | `msodde` | czy dokument ma łącza DDE uruchamiające polecenia bez makr |
| 4 | `olevba` | jaki jest pełny kod makr i wskaźniki `AutoExec`, `Suspicious`, `IOC` |

Przesiew wielu plików zaczyna się od kroku 2, bo daje jednoznaczny kod. Krok 4 wykonujesz tylko dla
plików, które tego wymagają, bo jest wolniejszy i wypisuje dużo tekstu.

## Pułapka pól Unknown w oleid

Pole `VBA Macros` w `oleid` bywa niewiarygodne dla plików o formacie `Unknown`: pusty plik albo plik
tekstowy z komunikatem błędu HTTP zgłasza `VBA Macros: Yes` z ryzykiem `Medium`, choć makr tam nie
ma. Zawsze czytaj `File format` i `Container format` przed `VBA Macros`. Podobnie `olevba` na takim pliku
potrafi wypisać sekcję `VBA MACRO` z treścią `(empty macro)`. Decyzję opieraj na typie pliku razem z
zawartością kodu, nie na samej etykiecie.

## Przesiew katalogu

Zbiór dokumentów w katalogu `zalaczniki` przesiej jednym wywołaniem z opcją rekurencyjną:

```bash
mraptor -m -r 'zalaczniki/*'
```

Wzorzec musi być w apostrofach. Gdy chcesz dostać wiersz werdyktu na plik i jeden kod wyjścia dla
całości, użyj skryptu z paczki:

```bash
sh "$SKILL_DIR/scripts/kontrola-makr.sh" zalaczniki/*
```

Skrypt drukuje wiersz `plik: WERDYKT` i kończy się kodem 20, gdy którykolwiek plik jest podejrzany,
kodem 10, gdy wystąpił błąd analizy bez plików podejrzanych, a w pozostałych przypadkach kodem 0.

## Macierz decyzji

| Wynik `mraptor` | Dodatkowy sygnał | Decyzja |
|---|---|---|
| kod 20 | dowolny | kwarantanna, analiza `olevba`, nie przekazywać dalej |
| kod 2 | nadawca nieznany lub treść wiadomości ponagla do włączenia makr | analiza `olevba` przed przekazaniem |
| kod 2 | nadawca znany, makra zgodne z przeznaczeniem dokumentu | przekazać z adnotacją, że makra są obecne |
| kod 0 | pole `msodde` bez łączy | przekazać |
| kod 0 | `msodde` wykrył DDE lub DDEAUTO | kwarantanna |
| kod 1 | typ nieznany | ustalić prawdziwy typ pliku, nie przekazywać na podstawie samego kodu |
| kod 10 | plik zaszyfrowany | poprosić nadawcę o hasło innym kanałem; analizować z `-z` lub `-p` |

Decyzja „przekazać” nie jest atestem bezpieczeństwa. Zapisz w raporcie, że analiza była statyczna.

## Raport z przesiewu

Raport ma jedną tabelę i krótki wniosek:

| Plik | Format | Wynik `mraptor` | `msodde` | Decyzja |
|---|---|---|---|---|
| nazwa pliku | z `oleid` | werdykt ze skryptu | liczba łączy DDE | przekazać, analiza, kwarantanna |

Dodaj trzy zdania: ile plików sprawdzono, ile zatrzymano i które wymagają analizy kodu. Nie dopisuj
ocen, których nie potwierdziło żadne z narzędzi.

## Dane wrażliwe

Załączniki klientów mogą zawierać dane osobowe i tajemnicę zawodową. Przesiew odbywa się lokalnie,
bez wysyłania plików do zewnętrznych usług. Nie kopiuj dokumentów poza katalog tymczasowy i nie
wklejaj ich treści do raportów; w raporcie wystarczy nazwa pliku i werdykt.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mraptor` · danaco-id-0074 · plik `references/przesiew-zalacznikow.md`
