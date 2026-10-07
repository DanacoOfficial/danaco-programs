---
skill: msodde
danaco-id: danaco-id-0075
program: msodde
plik: references/postepowanie-z-dokumentami.md
temat: "Postępowanie z dokumentami budzącymi podejrzenia DDE: bezpieczna praca, kolejność narzędzi, macierz decyzji, raport"
---

# Postępowanie z dokumentami podejrzanymi o DDE

## Kiedy czytać ten plik

Czytaj go, gdy `msodde` znalazł łącza, gdy trzeba zdecydować, co zrobić z dokumentem bez makr, który i tak
budzi podejrzenia, albo gdy przygotowujesz raport dla zamawiającego. Opis formatów i opcji jest w
`references/lacza-dde-i-formaty.md`, a przepisy w `SKILL.md`.

## Zasady bezpiecznej pracy

1. **Nie otwieraj dokumentu w aplikacji biurowej.** Otwarcie z zatwierdzeniem ostrzeżeń może uruchomić
   polecenie z łącza DDE. `msodde` czyta plik statycznie i niczego nie uruchamia.
2. **Pracuj na kopii w `$TMPDIR`.** Nie analizuj podejrzanych dokumentów w katalogu domowym ani w katalogu
   projektu i usuń kopię po zakończeniu.
3. **Nie przeklejaj treści łącza do powłoki.** Znalezione polecenie to dowód, nie polecenie do sprawdzenia.
4. **Ustal typ pliku.** Rozszerzenie nie wystarcza; użyj `oleid` do odczytu formatu.
5. **Chroń dane.** Załączniki klientów mogą zawierać dane osobowe; w raporcie podawaj nazwę pliku i
   werdykt, nie treść dokumentu.

## Kolejność narzędzi

| Krok | Narzędzie | Pytanie |
|---|---|---|
| 1 | `oleid` | jaki to format, czy plik jest zaszyfrowany |
| 2 | `msodde` | czy są łącza DDE lub DDEAUTO |
| 3 | `mraptor` | czy makra VBA wyglądają na złośliwe |
| 4 | `olevba` | jaki jest pełny kod makr |
| 5 | `oleobj` albo `rtfobj` | czy w dokumencie są osadzone obiekty |

`msodde` jest krokiem drugim, bo odpowiada na pytanie, które pomijają narzędzia do makr. Dla dokumentu bez
makr to często jedyny sygnał.

## Macierz decyzji

| Wynik `msodde` | Dodatkowy sygnał | Decyzja |
|---|---|---|
| łącza DDE lub DDEAUTO | dowolny | kwarantanna, nie przekazywać dalej, raport |
| brak łączy | `mraptor` kod 20 | kwarantanna i analiza `olevba` |
| brak łączy | `mraptor` kod 0 lub 2, nadawca znany | przekazać z adnotacją o analizie statycznej |
| brak łączy | nadawca nieznany, ponaglenie do otwarcia | analiza pozostałych narzędzi przed decyzją |
| plik zaszyfrowany, brak hasła | dowolny | wynik bez wartości; poprosić o hasło innym kanałem |
| plik CSV | formuły w komórkach | traktować jako dane wejściowe wymagające czyszczenia przed otwarciem w arkuszu |

Decyzja „przekazać” nie jest atestem bezpieczeństwa. Zapisz w raporcie, że analiza była statyczna.

## CSV i formuły w komórkach

Plik CSV nie ma makr, ale arkusz może potraktować wartość zaczynającą się od znaku formuły jako polecenie.
Dla obrońcy z tego wynika reguła: eksportując dane od użytkowników do CSV, poprzedzaj wartości zaczynające
się od `=`, `+`, `-` lub `@` znakiem ucieczki albo cudzysłowem tekstowym, a pliki CSV z nieznanego źródła
sprawdzaj `msodde`, zanim ktokolwiek otworzy je w arkuszu.

## Przesiew wielu plików

Do przeglądu katalogu użyj skryptu z paczki. Zwraca on wiersz `plik: WERDYKT` na plik i kod 20, jeśli
którykolwiek plik ma łącza:

```bash
sh "$SKILL_DIR/scripts/przesiew-dde.sh" zalaczniki/*
```

Pliki z werdyktem `LACZA-DDE` przenieś do kwarantanny, a ich łącza zapisz w raporcie. Dla pozostałych
wykonaj `mraptor`, żeby wykluczyć makra.

## Raport

| Plik | Format | `msodde` | `mraptor` | Decyzja |
|---|---|---|---|---|
| nazwa pliku | z `oleid` | werdykt i liczba łączy | kod | przekazać, analiza, kwarantanna |

Do tabeli dodaj trzy zdania: ile plików sprawdzono, ile zatrzymano i dlaczego. Wymień w raporcie wyłącznie
to, co potwierdziły narzędzia, oraz zaznacz zakres: analiza statyczna, bez uruchamiania dokumentów.

## Co dalej po znalezieniu łącza

1. Plik pozostaje w kwarantannie i nie jest otwierany.
2. Zamawiający dostaje raport z nazwą pliku, zapisem łącza i zaleceniem.
3. Jeśli plik przyszedł pocztą, zamawiający powinien powiadomić osobę odpowiedzialną za pocztę, aby
   sprawdziła, czy podobne wiadomości trafiły do innych skrzynek.
4. Wskaźniki z łącza (adresy, nazwy plików) przekazuje się osobom odpowiedzialnym za reakcję, a nie
   publikuje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msodde` · danaco-id-0075 · plik `references/postepowanie-z-dokumentami.md`
