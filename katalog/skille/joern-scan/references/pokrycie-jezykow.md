---
skill: joern-scan
danaco-id: danaco-id-0068
program: joern-scan
plik: references/pokrycie-jezykow.md
temat: "Nierówne pokrycie reguł joern-scan między językami: przykład Javy, wybór narzędzia, zakres zaufania do wyniku"
---

# Pokrycie reguł joern-scan w różnych językach

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `joern-scan` dla języka innego niż C/C++ nic nie zgłasza i musisz ocenić,
czy to dobry znak, gdy wybierasz narzędzie do audytu kodu w Javie, Pythonie, JavaScripcie albo
Go, albo gdy opisujesz w raporcie granice skanu.

## Spis treści

1. Obsługa języka a pokrycie regułami
2. Przykład: Java i wstrzyknięcie SQL
3. Jak ocenić pokrycie przed skanem
4. Wybór narzędzia według języka
5. Co napisać w raporcie

## 1. Obsługa języka a pokrycie regułami

`joern-scan` potrafi zbudować graf dla wielu języków (C/C++, Java, JS, Python, Go, PHP, C#, a
lista frontendów to 18 wpisów). To jednak nie znaczy, że dla każdego z nich ma porównywalną
liczbę i jakość reguł bezpieczeństwa. Z 58 reguł większość to wzorce C/C++, kilka dotyczy Androida,
jedna Springa. Obsługa języka (budowa grafu) i pokrycie regułami to dwie różne rzeczy.

## 2. Przykład: Java i wstrzyknięcie SQL

Plik `assets/PodatnaBaza.java` zawiera klasyczne wstrzyknięcie SQL: zapytanie `executeQuery`
sklejane z niekontrolowanego argumentu `nazwisko`. Skan:

```
joern-scan --language java kod_java
```

W pomiarze na serwerze analogiczny plik z konkatenacją wejścia w `Statement.executeQuery` dał
zero zgłoszeń; w logu pojawiło się `0 + 0 changes committed from 1 parts`. Narzędzia stworzone
dla Javy (`spotbugs` z `findsecbugs`) wykrywają ten wzorzec bez trudu. Wniosek: brak
zgłoszeń z `joern-scan` w Javie nie oznacza, że kod jest bezpieczny. Lista 58 reguł nie zawiera
ogólnej reguły SQL injection przez JDBC; jedyna reguła Java i Spring to
`Spring-Expression-Language-Injection`, dotycząca innego mechanizmu.

## 3. Jak ocenić pokrycie przed skanem

1. `joern-scan --list-query-names` i przejrzenie listy pod kątem wzorców, które cię interesują.
2. Jeśli lista nie ma reguły dla twojego wzorca i języka, skan nie wykryje go niezależnie od
   wyniku.
3. Skan próbny na pliku z celowym błędem (jak `PodatnaBaza.java`) pokazuje, czy `joern-scan`
   wykrywa wzorzec w danym języku. Brak zgłoszeń na pliku z błędem oznacza brak pokrycia.
4. Dla brakującego pokrycia własne zapytanie przepływu danych (skill `joern`) bywa jedyną drogą.

## 4. Wybór narzędzia według języka

| Język | Pierwszy wybór | Uzupełnienie |
|---|---|---|
| C/C++ | `joern-scan` jako szybka kontrola | `semgrep`, `codeql`, własne zapytania `joern` |
| Java, Kotlin | `spotbugs` z `findsecbugs`, `pmd` | `joern` z własnym zapytaniem |
| Python, JavaScript, Go, PHP, C# | `semgrep`, `codeql` | `joern-scan` jako uzupełnienie |
| Android | `joern-scan` ma kilka reguł specyficznych | narzędzia dedykowane Androidowi |

Zasada: `joern-scan` traktuj jako uzupełnienie szerokich skanerów SAST, nie jako ich zamiennik.
Ma mniej reguł niż `semgrep` i `codeql`.

## 5. Co napisać w raporcie

1. Język i frontend użyte do budowy grafu.
2. Reguły uruchomione (zestaw domyślny i wskazane przez `--names`).
3. Informacja o pokryciu: czy lista reguł obejmuje wzorce istotne dla zlecenia.
4. Zastrzeżenie, że brak zgłoszeń nie dowodzi braku błędu.
5. Narzędzia uzupełniające, którymi sprawdzono wynik, albo rekomendacja ich użycia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-scan` · danaco-id-0068 · plik `references/pokrycie-jezykow.md`
