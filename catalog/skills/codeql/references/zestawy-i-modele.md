---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/zestawy-i-modele.md
temat: "Zestawy zapytań (code-scanning, security-extended, security-and-quality) i modele zagrożeń"
---

# Zestawy zapytań i modele zagrożeń

Kiedy czytać ten plik: przy wyborze, co uruchomić na bazie, i gdy wynik jest pusty lub zaszumiony.

## Trzy zestawy na język

Wskazanie: `codeql/JĘZYK-queries:codeql-suites/JĘZYK-ZESTAW.qls`.

| Zestaw | Co zawiera | Kiedy |
|---|---|---|
| `code-scanning` | zapytania o wysokiej precyzji, domyślne dla GitHub code scanning | kontrola w CI, gdzie fałszywy alarm blokuje zespół |
| `security-extended` | to samo plus zapytania bezpieczeństwa o niższej precyzji lub ważności | audyt przed wydaniem (domyślny wybór w tej paczce) |
| `security-and-quality` | `security-extended` plus jakość kodu (wycieki zasobów, martwy kod, złożoność) | przegląd jakości; nie jako kontrola bezpieczeństwa |

Pomiar na próbce `assets/probka` (liczba wyników; czas analizy 13–30 s na język przy obciążeniu serwera):

| Język | code-scanning | security-extended | security-and-quality |
|---|---|---|---|
| Python | 6 | 6 | 6 |
| JavaScript | 8 | 8 | 8 |
| Go | 3 | 3 | 3 |
| Java | 3 | 3 | 7 (cztery `database-resource-leak`) |

Wnioski: na małej próbce różnice są niewielkie; `security-and-quality` dodaje szum jakościowy, który nie jest podatnością.
W JavaScript nawet `code-scanning` zgłasza `js/missing-rate-limiting` (cztery razy) — to ostrzeżenie o braku limitu
żądań, nie błąd przepływu danych. Wyłączysz je zestawem własnym (`assets/zestaw-bez-szumu.qls`): `import` z pakietu i `exclude` po `id`.

```yaml
- import: codeql-suites/javascript-security-extended.qls
  from: codeql/javascript-queries
- exclude:
    id:
      - js/missing-rate-limiting
```

Pojedyncze zapytanie: `codeql/python-queries:Security/CWE-089/SqlInjection.ql` (katalog `CWE-NNN` mówi, jaką klasę zapytanie bada).
Lista zapytań zestawu bez uruchamiania: `codeql resolve queries ZESTAW`.

## Klasy z próbki i identyfikatory reguł

| Klasa | Python | JavaScript | Go | Java |
|---|---|---|---|---|
| SQL injection (CWE-089) | `py/sql-injection` | `js/sql-injection` | `go/sql-injection` | `java/sql-injection` |
| path traversal (CWE-022) | `py/path-injection` | `js/path-injection` | `go/path-injection` | `java/path-injection` |
| XSS (CWE-079) | `py/reflective-xss` | `js/reflected-xss` | `go/reflected-xss` | `java/xss` |
| deserializacja (CWE-502) | `py/unsafe-deserialization` | `js/code-injection` (dla `node-serialize`) | brak zapytania w zestawie | `java/unsafe-deserialization` |

Brak zapytania w zestawie oznacza ślepy punkt: dla deserializacji w Go uzupełnij semgrepem albo własnym zapytaniem.

## Model zagrożeń: skąd biorą się źródła

Domyślnie źródłem jest tylko dane ze zdalnego wejścia: parametry żądania HTTP, treść, nagłówki.
Narzędzie wiersza poleceń, demon czytający plik albo zmienną środowiska wymaga rozszerzenia modelu:

```bash
codeql database analyze BAZA ZESTAW --threat-model=all --rerun --format=sarif-latest --output=w.sarif
```

`all` dodaje źródła lokalne (`sys.argv`, środowisko, pliki, standardowe wejście). Zasada doboru:

| Aplikacja | Model |
|---|---|
| usługa HTTP, API | domyślny |
| narzędzie CLI, skrypt, zadanie wsadowe | `all` |
| usługa czytająca pliki od użytkownika (import, upload) | `all` i oceń szum: źródłem staje się każdy odczyt pliku |

Po zmianie modelu na tej samej bazie zawsze `--rerun`, inaczej CodeQL zwróci zapamiętany wynik poprzedniego przebiegu
(sprawdzone: bez `--rerun` liczba wyników się nie zmienia). Źródła własnego frameworka dodajesz modelem:
`references/modele-ramy-wlasne.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/zestawy-i-modele.md`
