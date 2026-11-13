---
skill: staticcheck
danaco-id: danaco-id-0890
program: staticcheck
plik: references/rules-and-ci.md
temat: "Reguły staticcheck warte zapamiętania, wycofywanie API, scalanie przebiegów, hak i wdrażanie w projekcie"
---

# Reguły, CI i wdrażanie staticcheck

## Kiedy czytać ten plik

Gdy interpretujesz zgłoszenie, którego kodu nie znasz, wycofujesz własne API, łączysz wyniki kilku
konfiguracji w CI albo wprowadzasz staticcheck w istniejącym projekcie.

## Klasyczne błędy Go, które kompilują się bez ostrzeżeń

| Kod | Przykład |
|---|---|
| SA4005 | `func (l Licznik) Zwieksz() { l.n++ }` — odbiorca przez wartość, zmiana ginie |
| SA5000 | `var m map[string]int; m["a"] = 1` — zapis do mapy nil (panika w czasie działania) |
| SA5001 | `f, err := os.Open(n); defer f.Close(); if err != nil {…}` — defer przed sprawdzeniem błędu |
| SA4006 | `x = append(x, 1)` w funkcji, która nie zwraca `x` — wartość nigdy nieużyta |
| SA2000 | `go func() { wg.Add(1); … }()` — `Add` wewnątrz gorutyny, wyścig z `Wait` |
| SA2002 | `t.Fatal` wywołane w gorutynie testu |
| SA5007 | nieskończone wywołanie rekurencyjne |
| SA5009 | format `Printf` niezgodny z liczbą argumentów |

## Inne reguły warte zapamiętania

| Kod | Co wykrywa |
|---|---|
| SA1000 | niepoprawne wyrażenie regularne |
| SA1015 | `time.Tick` z wyciekiem |
| SA1029 | niewłaściwy typ klucza w `context.WithValue` |
| SA2001 | pusta sekcja krytyczna — zapomniane `defer` przy `Unlock` |
| SA4000 | identyczne wyrażenia po obu stronach operatora |
| SA4010 | wynik `append` nigdzie nie jest obserwowany |
| SA5008 | niepoprawny tag struktury (`json:"…"`) |
| SA6000 | `regexp.Match` w pętli zamiast jednorazowego `regexp.Compile` |
| SA9003 | pusta gałąź `if` lub `else` |
| ST1016 | różne nazwy odbiorcy metod jednego typu |

Pełna lista: `staticcheck -list-checks` (149 reguł), opis: `staticcheck -explain KOD`.

## Wycofywanie własnego API

```go
// StaryNumer zwraca numer w starym formacie.
//
// Deprecated: użyj NowyNumer; stary format nie spełnia wymagań KSeF.
func StaryNumer() string { return "F/1" }
```

Wywołanie z innego pakietu daje SA1019 z treścią akapitu `Deprecated:`; wywołania w tym samym pakiecie nie
są zgłaszane. Akapit musi być osobnym akapitem komentarza dokumentującego.

## Scalanie przebiegów z różnych konfiguracji

```bash
staticcheck -f binary ./... > "$TMPDIR/sc-linux.bin"
GOOS=windows staticcheck -f binary -tags prod ./... > "$TMPDIR/sc-win.bin"
staticcheck -merge "$TMPDIR/sc-linux.bin" "$TMPDIR/sc-win.bin"
```

Format `binary` nie jest wymieniony w pomocy, ale działa; służy tylko do `-merge`.

## Hak przed commitem (lefthook)

```yaml
pre-commit:
  commands:
    staticcheck:
      glob: "*.go"
      run: staticcheck -fail 'SA*' ./...
```

Jeśli projekt ma `.golangci.yml`, nie dubluj — włącz tam linter `staticcheck`.

## Wdrażanie w istniejącym projekcie

1. `staticcheck -f json ./... > "$TMPDIR/sc-start.json"` i zliczenie po kodach — obraz bez naprawiania.
2. SA: poprawki albo wyciszenia z uzasadnieniem; w haku `-fail 'SA*'`.
3. S1: zwykle mechaniczne, osobny commit.
4. ST: zestaw ustalony z zespołem w `staticcheck.conf` (`checks`, `initialisms`, `dot_import_whitelist`).
5. Po każdej zmianie testy — poprawka stylu nie może zmienić działania.

Przegląd wyciszeń raz na jakiś czas: `rg -n 'lint:(file-)?ignore' --type go` i `staticcheck -show-ignored ./...`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `staticcheck` · danaco-id-0890 · plik `references/rules-and-ci.md`
