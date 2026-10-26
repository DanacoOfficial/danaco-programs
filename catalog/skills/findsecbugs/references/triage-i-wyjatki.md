---
skill: findsecbugs
danaco-id: danaco-id-0060
program: findsecbugs
plik: references/triage-i-wyjatki.md
temat: "Odczyt zgłoszeń findsecbugs, kolejność przeglądu podatności, wyjątki, filtry i wdrożenie w istniejącym projekcie"
---

# Triage zgłoszeń bezpieczeństwa i wyjątki

## Kiedy czytać ten plik

Czytaj go, gdy `findsecbugs` zwrócił listę zgłoszeń i trzeba ustalić kolejność ich przeglądu, gdy zgłoszenie
jest fałszywym alarmem (na przykład kryptografia w kodzie testowym), gdy wdrażasz analizę w istniejącym
projekcie albo gdy zgłoszenie trzeba zapisać do raportu.

## Budowa wiersza zgłoszenia

```text
M S SECSQLIJDBC: Faktury.nazwa(String) ... At Faktury.java:[line 18]
| | |
| | +-- typ zgłoszenia; typy bezpieczeństwa mają przedrostek SEC
| +---- kategoria: S to bezpieczeństwo
+------ pewność: H wysoka, M średnia, L niska
```

Pewność nie jest wagą biznesową: mówi, jak bardzo analizator jest pewny wzorca. Zgłoszenie `M S SECSQLIJDBC`
(wstrzyknięcie SQL, pewność średnia) jest w praktyce poważne, mimo że nie ma pewności `H`.

### Progi

| Opcja | Zakres |
|---|---|
| `-low` | wszystkie zgłoszenia, w tym drobne |
| domyślnie | pewność średnia i wysoka |
| `-high` | tylko pewne |

Zbiory są zagnieżdżone: `-high` zawiera się w progu domyślnym, a ten w `-low`. Dla audytu bezpieczeństwa
używaj `-low`: zgłoszenia podatności o pewności średniej i niskiej też wymagają przeglądu.

## Kolejność przeglądu

1. Kategoria `S` z typami `SEC...`, najpierw pewność `H`, potem `M`, na końcu `L`.
2. Wstrzyknięcia: `SECSQLIJDBC` (SQL), a także LDAP i XPath.
3. Dostęp do plików: `SECPTI` (ścieżka z parametru).
4. Kryptografia i losowość: `SECPR` (przewidywalny `java.util.Random` w kontekście bezpieczeństwa).
5. Zgłoszenia ogólne `spotbugs` (zasoby, `null`, porównania) po zgłoszeniach bezpieczeństwa.

Dla każdej podatności ustal: skąd pochodzi dana (parametr, plik, żądanie), dokąd trafia (zapytanie,
ścieżka, generator) i czy po drodze jest walidacja lub zapytanie parametryzowane.

## Przykłady naprawy

| Zgłoszenie | Zwykła naprawa |
|---|---|
| `SECSQLIJDBC` | zapytanie parametryzowane (`PreparedStatement`) zamiast sklejania łańcucha |
| `SECPTI` | normalizacja ścieżki i sprawdzenie, że mieści się w dozwolonym katalogu |
| `SECPR` | `java.security.SecureRandom` zamiast `java.util.Random` tam, gdzie liczba ma znaczenie bezpieczeństwa |
| `ODR`, `OS`, `OBL` | `try-with-resources` |
| `ES` | `equals` zamiast `==` na `String` |

## Fałszywe alarmy

Najczęstsze źródło fałszywych alarmów to kryptografia testowa: kod, który celowo używa słabego algorytmu
albo przewidywalnych liczb. Zasady:

1. Nie wyłączaj typu zgłoszenia w całym projekcie. Zawęź wyjątek do klasy lub pakietu.
2. Zapisz w komentarzu XML, dlaczego wyjątek jest uzasadniony i kto go zatwierdził.
3. Oznaczaj wyjątki w pliku filtrów (`-exclude plik.xml`), nie w kodzie produkcyjnym.
4. Po dodaniu wyjątku uruchom analizę ponownie i sprawdź, że zniknęło tylko zamierzone zgłoszenie.

Przykładowy filtr wyłączający jeden typ zgłoszenia dla klasy testowej:

```xml
<FindBugsFilter>
  <Match>
    <Class name="~.*Test.*"/>
    <Bug pattern="PREDICTABLE_RANDOM"/>
  </Match>
</FindBugsFilter>
```

Składnia pochodzi z dokumentacji filtrów SpotBugs. Nazwę wzorca (`PREDICTABLE_RANDOM`) sprawdź w raporcie,
zanim użyjesz filtra w kontroli CI; ta konkretna nazwa nie była tu osobno sprawdzana.

## Wdrażanie w istniejącym projekcie

1. Zbuduj projekt i uruchom `findsecbugs -low -quiet katalog-klas`, zapisz wynik jako bazę wyjściową.
2. Zacznij od zgłoszeń o pewności `H` kategorii `S`.
3. Dodaj kolejne progi, gdy zgłoszenia `H` są zamknięte.
4. Blokuj w CI tylko zgłoszenia nowe względem bazy.

## Projekty Maven i Gradle

1. Zbuduj: `mvn -q compile`.
2. Analizuj `target/classes` (Maven) lub `build/classes/java/main` (Gradle).
3. Podaj zależności przez `-auxclasspath`, inaczej pojawia się komunikat „classes needed for analysis were
   missing” i część wzorców nie działa.

## Zapis do raportu

Dla każdej podatności zapisz: typ zgłoszenia, klasę, metodę, numer wiersza, pewność, opis zagrożenia,
rekomendowaną naprawę i status (otwarte, naprawione, wyjątek uzasadniony).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `findsecbugs` · danaco-id-0060 · plik `references/triage-i-wyjatki.md`
