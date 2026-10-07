# Dodatkowe wzorce reguł opengrep dla Danaco

## metavariable-pattern — dopasowanie warunkowe na wartości zmiennej metadanej

```yaml
rules:
  - id: sql-injection-format-string
    languages: [python]
    severity: ERROR
    message: "Mozliwa iniekcja SQL przez f-string/format w zapytaniu"
    pattern: $CURSOR.execute($QUERY)
    metavariable-pattern:
      metavariable: $QUERY
      patterns:
        - pattern-either:
            - pattern: f"...{$X}..."
            - pattern: "...".format(...)
```

Wzorzec ograniczający dopasowanie `$CURSOR.execute(...)` tylko do przypadków, gdzie argument
zapytania **jest zbudowany** przez f-string albo `.format()` (typowy wzorzec podatny na SQL
injection), pomijając bezpieczne wywołania z parametryzowanym zapytaniem
(`cursor.execute("SELECT ... WHERE id = %s", (id,))`). Nie testowane bezpośrednio w tym skillu
(złożona reguła wymagająca więcej czasu na przygotowanie realistycznego przykładu) — udokumentowana
na podstawie oficjalnej składni Semgrep/opengrep jako wzorzec do wykorzystania przy pisaniu
własnych, bardziej precyzyjnych reguł Danaco; przed użyciem produkcyjnym zweryfikuj na
rzeczywistym, reprezentatywnym fragmencie kodu projektu (analogicznie do potwierdzonej w przepisie
6 zasady „zawsze testuj regułę na obu wariantach”).

## Reguła wielojęzyczna (jedna reguła, kilka języków)

```yaml
rules:
  - id: todo-security-danaco
    languages: [python, javascript, go, java]
    severity: INFO
    message: "Komentarz TODO/FIXME dotyczacy bezpieczenstwa - wymaga przegladu przed wydaniem"
    pattern-regex: '(?i)(TODO|FIXME).*(security|bezpiecze|haslo|password|secret)'
```

`pattern-regex` (zamiast `pattern` strukturalnego) pozwala dopasować **dowolny tekst** (w tym
komentarze, które nie są częścią AST w wielu językach) niezależnie od języka pliku — przydatne do
wyłapania zapomnianych notatek deweloperskich o niedokończonych zabezpieczeniach przed wydaniem,
w całym, wielojęzykowym repozytorium jedną regułą.

## Struktura repozytorium reguł Danaco (wzorzec organizacyjny)

```
reguly-danaco/
  python/
    hardcoded-password-danaco.yml
    sql-injection-format-string.yml
  javascript/
    xss-innerhtml-danaco.yml
  wspolne/
    todo-security-danaco.yml
```

```
opengrep scan --config auto --config reguly-danaco/ .
```

`--config` przyjmuje też **katalog** z wieloma plikami `.yml`/`.yaml` reguł naraz (nie tylko
pojedynczy plik) — `opengrep` scala wszystkie znalezione reguły z takiego katalogu, wygodne do
organizowania rosnącego zestawu własnych reguł Danaco w logiczną strukturę per język/kategoria
zamiast jednego, coraz dłuższego pliku.

## Ignorowanie linii przez komentarz (analogicznie do `# nosec`/`gitleaks:allow`)

```python
eval(zaufana_stala_wartosc)  # nosemgrep: eval-detected
```

Komentarz `# nosemgrep: ID_REGULY` (na końcu linii albo linii powyżej) wycisza konkretną regułę dla
tej konkretnej linii — ten sam wzorzec „świadomego wyjątku udokumentowanego wprost w kodzie” co
`# nosec` w `bandit` i `gitleaks:allow` w `gitleaks` (patrz odpowiednie skille tej partii). Używaj
wyłącznie dla **świadomie przeanalizowanych** i zaakceptowanych przypadków, nigdy jako sposobu na
szybkie „uciszenie” narzędzia bez faktycznego rozwiązania problemu.
