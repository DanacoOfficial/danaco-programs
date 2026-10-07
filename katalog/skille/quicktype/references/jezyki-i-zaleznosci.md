# Zależności zewnętrzne per język docelowy (co doinstalować przed użyciem wyniku)

Zestawienie na podstawie komentarzy nagłówkowych wygenerowanych plików, potwierdzonych testem dla
ośmiu języków w tym skillu (TypeScript, Python, Go, Rust, Kotlin, C#, Swift, Java) plus Ruby i C++:

| Język | Zależność zewnętrzna | Uwaga |
|---|---|---|
| TypeScript | brak (biblioteka standardowa) | `cast`/`transform` w pełni własne, zero `npm install` |
| Python | brak (biblioteka standardowa) | `dataclasses`, `typing` — moduły wbudowane od Python 3.7+ |
| Go | brak (biblioteka standardowa) | `encoding/json` — pakiet wbudowany |
| Rust | `serde`, `serde_json` | trzeba dodać do `Cargo.toml` (`cargo add serde serde_json --features derive`) |
| Kotlin | `jackson-module-kotlin` | biblioteka Jackson do (de)serializacji JSON |
| C# | brak dodatkowego pakietu NuGet (System.Text.Json) | wbudowane od .NET Core 3.0+ |
| Swift | brak (Foundation + `Codable`) | mechanizm natywny języka od Swift 4 |
| Java | zależy od wygenerowanego `Converter.java` — zwykle Jackson albo Gson | sprawdź importy w wygenerowanym pliku `Converter.java` |
| Ruby | `dry-struct`, `dry-types` (gemy) | **potwierdzone testem** — bez tych gemów kod się nie uruchomi |
| C++ | nagłówek `nlohmann/json` (`json.hpp`) | **potwierdzone testem** — biblioteka header-only, łatwa do dołączenia |

**Zasada dla agenta:** zawsze przeczytaj pierwsze kilkanaście linii (komentarz nagłówkowy)
wygenerowanego pliku **przed** przekazaniem go do projektu klienta — ujawnia dokładnie, czego
brakuje w środowisku docelowym, bez potrzeby zgadywania na podstawie samych `import`/`using`.

## Wejście GraphQL (wzmianka, nie testowane w tym skillu)

`quicktype` wspiera też generowanie typów z zapytania GraphQL względem schematu introspekcji:

```
quicktype -s graphql --graphql-schema schema.json zapytanie.graphql --lang ts -o typy.ts
```

Nie przetestowane bezpośrednio w tym skillu (wymaga przygotowania pełnego schematu introspekcji
GraphQL, poza zakresem szybkiego testu) — dokumentowane na podstawie `quicktype --help` jako
dostępna, ale nieprzetestowana ścieżka; przed użyciem produkcyjnym zweryfikuj na małym,
rzeczywistym przykładzie schematu konkretnego API GraphQL klienta.

## Strategia zbierania próbek dla najlepszej jakości wywnioskowanych typów

1. Zbierz **kilka** rzeczywistych odpowiedzi/plików (nie jedną) — szczególnie ważne dla pól
   opcjonalnych/nullable, które w jednej próbce mogą wyglądać na zawsze-null (potwierdzone w
   przepisie 8 głównego pliku: druga próbka z realną wartością naprawiła zbyt ogólny typ).
2. Uwzględnij próbki z **różnymi wariantami** tablic (pusta tablica, tablica z jednym elementem,
   tablica z wieloma elementami różnych podtypów, jeśli pole jest polimorficzne).
3. Jeśli API zwraca **listę** obiektów (nie pojedynczy obiekt) jako odpowiedź najwyższego poziomu,
   podaj `quicktype` próbkę zawierającą już tę listę (np. `[{...}, {...}]`), nie pojedynczy
   element — inaczej wywnioskowany typ będzie dotyczył pojedynczego elementu, nie kolekcji.
4. Po wygenerowaniu kodu **zawsze skompiluj/zaimportuj** go od razu (patrz sekcja 6 głównego
   pliku) — błędy kompilacji/importu ujawniają się natychmiast, zanim wygenerowany kod trafi
   głębiej do projektu.

## Typowy błąd: mylenie `--lang js` (JavaScript/Flow) z `--lang ts` (TypeScript)

`quicktype` rozróżnia `--lang javascript` (zwykły JS z opcjonalnymi adnotacjami Flow) od `--lang
ts` (pełny TypeScript ze statycznymi typami interfejsów). Dla projektów TypeScript zawsze `--lang
ts`, nie `--lang javascript` — ten drugi nie wygeneruje interfejsów TypeScript, tylko komentarze
typu Flow, które kompilator TypeScript zignoruje.

## Integracja z resztą łańcucha narzędzi Danaco dla API klienta

Typowy przepływ pracy przy integracji z nowym, nieznanym wcześniej API zewnętrznym klienta:

1. `httpx`/`curl` — pobierz kilka rzeczywistych odpowiedzi z różnych endpointów/parametrów.
2. Zapisz każdą odpowiedź jako osobny plik `.json` w katalogu roboczym zadania.
3. `quicktype *.json --lang JĘZYK_PROJEKTU -o modele.EXT` — jedno polecenie na wszystkie zebrane
   próbki naraz (quicktype łączy wiele plików wejściowych w jeden, spójny zestaw typów, o ile
   reprezentują tę samą strukturę danych — dla **różnych** struktur z różnych endpointów uruchom
   `quicktype` osobno dla każdej grupy plików dotyczącej jednego endpointu).
4. Skompiluj/zaimportuj wygenerowany kod (sekcja 6 głównego pliku) jako bramkę jakości.
5. Dopiero na tak przygotowanym, typowanym fundamencie pisz właściwą logikę integracji z API —
   błędy niedopasowania struktury danych ujawnią się od razu przy parsowaniu, nie później, w
   nieoczywistym miejscu dalszej logiki biznesowej.

Ten wzorzec jest szczególnie wartościowy przy pracy z API, które nie mają formalnej dokumentacji
OpenAPI/Swagger (gdzie `openapi-generator` byłby lepszym wyborem) — częsty przypadek przy integracji
z mniejszymi, wewnętrznymi API klientów Danaco, znanymi tylko z przykładowych odpowiedzi.

## Weryfikacja szybka: czy dwa pliki JSON mają zgodną strukturę przed połączeniem

Przed podaniem wielu plików naraz do `quicktype` (krok 3 powyżej) warto szybko sprawdzić, czy
faktycznie opisują tę samą strukturę (a nie przypadkiem dwa różne kształty danych z dwóch różnych
endpointów o podobnych nazwach plików):

```
python3 -c "
import json, sys
a = set(json.load(open('probka1.json')).keys())
b = set(json.load(open('probka2.json')).keys())
print('Tylko w probce 1:', a - b)
print('Tylko w probce 2:', b - a)
"
```

Duża różnica w zbiorach kluczy najwyższego poziomu to sygnał, że pliki reprezentują różne struktury
i powinny trafić do `quicktype` jako osobne, niezależne wywołania, nie jedno połączone.
Ten prosty test kosztuje ułamek sekundy i oszczędza czas debugowania dziwnie połączonego,
niespójnego typu wygenerowanego z dwóch niezwiązanych ze sobą kształtów danych.
