---
skill: deadcode
danaco-id: danaco-id-0681
program: deadcode
plik: references/removal-and-rta.md
temat: "Jak Rapid Type Analysis ocenia wzorce Go i jak bezpiecznie usuwać zgłoszony kod"
---

# RTA w praktyce i bezpieczne usuwanie

## Kiedy czytać ten plik

Przed usunięciem kodu zgłoszonego przez deadcode albo gdy wynik jest zaskakujący (funkcja „na pewno
nieużywana” nie jest zgłoszona, albo odwrotnie).

## Jak RTA ocenia typowe wzorce

- **Typ przekazany jako interfejs ożywia swoje metody.** `Kwota` z `MarshalJSON` i `String` przekazana do
  `json.Marshal` (parametr `any`) ma żywe obie metody, choć nikt ich nie woła wprost.
- **Samo utworzenie wartości nie wystarcza.** `Stawka(1)` powstaje, ale nigdy nie trafia do interfejsu —
  `Stawka.String` jest martwa.
- **Wartości funkcyjne w mapach i rejestracje są żywe**: wpis w `map[string]func()`, `http.HandleFunc(…, zdrowie)`.
  Funkcja o „poprawnej” sygnaturze, ale nieobecna w mapie, jest martwa.
- **`init` jest punktem startu** — funkcje wołane z `init` żyją (ścieżka `-whylive` zaczyna się od `pakiet.init#1`).
- **Metody znacznikowe są pomijane** — pusta metoda interfejsu ograniczającego implementacje (`zdarzenie()`)
  nie jest zgłaszana; przypisanie `var _ Interfejs = Typ{}` nie ożywia pozostałych metod typu.
- **`Example…` bez komentarza `// Output:`** nie jest uruchamiany przez `go test`, więc z `-test` sam jest
  martwy i nie ożywia funkcji, które woła.
- **Refleksja** (`MethodByName`) ożywia wszystkie eksportowane metody przekazanego typu.
- **`//go:linkname`** nie jest rozumiany — funkcja osiągalna tylko przez linkname bywa fałszywie zgłoszona.

## Procedura usuwania

1. `deadcode -test ./...` na czystym drzewie git.
2. Dla każdej funkcji `-whylive` musi zwrócić „is dead code”.
3. Wyszukanie tekstowe refleksji, szablonów i linkname: `rg -n 'MethodByName|linkname|"NazwaFunkcji"'`.
4. Każda wspierana konfiguracja (`GOOS=windows deadcode ./...`, `-tags`); część wspólna przez `comm -12`.
5. Usuwanie od liści: po usunięciu `StaryNumer` kolejny przebieg nadal pokaże `formatujStary`.
6. Usunięcie metody może złamać implementację interfejsu — kompilator to zgłosi.
7. `go build ./... && go vet ./... && go test -count=1 ./...`, przegląd `git diff`.

Zgłoszona funkcja nie zawsze jest bezpieczna do usunięcia — ostrzega o tym sama pomoc `deadcode -h`.

## Wydajność

Moduł próbny: 0,3 s. Czas rośnie z liczbą wszystkich ładowanych pakietów (z zależnościami), nie tylko
własnego kodu. Gdy analiza trwa długo: `deadcode -cpuprofile "$TMPDIR/dc.prof" ./...` i
`go tool pprof -top "$TMPDIR/dc.prof"` — zwykle dominuje ładowanie i sprawdzanie typów, nie sama RTA.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deadcode` · danaco-id-0681 · plik `references/removal-and-rta.md`
