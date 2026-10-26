---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/przepisy-migracje.md
temat: "Rozpracowane migracje na prawdziwym kodzie: Go (cobra 1.0.0), Python (httpx), TypeScript (ky) z liczbami, kontrolą i błędami po drodze"
---

# Migracje na prawdziwym kodzie: zlecenie, rozumowanie, polecenia, wynik

Kiedy czytać ten plik: gdy planujesz masową zmianę w istniejącym repozytorium i chcesz zobaczyć
cały tok pracy z liczbami, albo gdy musisz uzasadnić użycie narzędzia zamiast ręcznej edycji.

Wszystkie trzy przypadki zmierzono 10.10.2026 na płytkich klonach publicznych projektów w `$TMPDIR`
(katalog `k3-ast-grep`). Przepisy do własnego uruchomienia na małych projektach próbnych są w
`SKILL.md` (`scripts/przygotuj-probki.sh`).

## Przypadek 1. Go, `cobra` v1.0.0: przestarzałe API i błędy bez łańcucha

**Zlecenie:** „Unowocześnij obsługę błędów i plików, nic nie psując.”

**Mapa:** `raport-wzorca.sh -l go -p 'interface{}' -t 'interface\{\}' .` dało 15 trafień składniowych
(rg: 15), `ioutil.` występuje 10 razy (TempDir, TempFile, ReadFile), `fmt.Errorf("...: %v", err)` 20 razy.

**Rozumowanie:** `ioutil.*` na `os.*` i `%v` na `%w` zachowują działanie, więc mają `fix`. `interface{}` na
`any` zachowuje działanie tylko od `go 1.18`, więc jego kontrola jest osobnym krokiem.

```
ast-grep scan -c .ast-grep/sgconfig.yml --filter '^(go-ioutil|go-errorf-v|go-errors-new)' -U .
goimports -w $(git diff --name-only)
go build ./... && go vet ./... && go test ./...
```

**Wynik:** 15 zmian w 7 plikach w 0,02 s; `goimports` usunął 4 nieużywane importy `io/ioutil`; `go build`
i `go vet` czyste; testy dały ten sam wynik co przed zmianą (2 testy złotych plików padały już wcześniej
z przyczyn niezwiązanych ze zmianą, więc porównanie wyniku „przed i po” jest jedyną uczciwą kontrolą).

**Błąd po drodze (celowo zachowany):** pierwsza próba objęła `go-interface-pusty`. ast-grep zapisał 30
zmian w 11 plikach, a `go build` zgłosił `predeclared any requires go1.18 or later (-lang was set to
go1.12; check go.mod)` w 4 pakietach. Składniowo wszystko było poprawne; zawiodła wiedza o wersji
języka, której ast-grep nie ma. `refaktor-bezpieczny.sh -s 'go build ./...'` cofnąłby te pliki
automatycznie (kod 4). Decyzja należy do człowieka: podnieść `go` w `go.mod` albo pominąć regułę.

**Czego uczy:** korzyść z narzędzia jest w tym, że porażkę widać w 2 sekundy i jest odwracalna jednym
poleceniem; przy ręcznej edycji 30 miejsc ten sam błąd wyszedłby po godzinie pracy.

## Przypadek 2. Python, `httpx`: adnotacje typów w dwóch przebiegach

**Zlecenie:** „Przejdź z `typing.List/Dict/Optional` na wbudowane typy (projekt wymaga Pythona 3.9+).”

**Mapa:** `Optional[` występuje 15 razy tekstem, a reguły `py-typing-*` znajdują 40 miejsc, bo adnotacje
`typing.Dict` i `Tuple[...]` są osobnymi zapisami. Wymaganie 3.9 pozwala na `list[int]`, ale `X | None`
wymaga 3.10: w prawdziwym zleceniu `py-typing-optional` pomija się, a w tym pomiarze zastosowano obie
reguły na kopii, żeby zmierzyć mechanikę.

```
for i in 1 2 3 4; do n=$(ast-grep scan -c .ast-grep/sgconfig.yml --filter '^py-typing' --json=stream httpx tests | wc -l)
  [ "$n" -eq 0 ] && break; ast-grep scan -c .ast-grep/sgconfig.yml --filter '^py-typing' -U httpx tests; done
ruff check --isolated --select F401 --fix httpx tests
python -m compileall -q httpx tests && python -m pytest tests
```

**Wynik:** przebieg 1: 27 zmian, przebieg 2: 13 zmian (zagnieżdżone `Optional[Tuple[Optional[float], …]]`
wychodzą dopiero po zewnętrznych), przebieg 3: 0 trafień. 5 plików, `ruff` usunął nieużywane importy
(`Dict`, `List`, `Optional`, `Tuple`), kompilacja czysta, 1397 testów przechodzi, 9 pada tak samo jak
przed zmianą (brak środowiska sieciowego).

**Czego uczy:** (1) jedno wywołanie `-U` nie wystarcza przy zagnieżdżeniu, pętla do zera jest częścią
procedury; (2) `ruff --select UP` zna `requires-python` i robi to samo bez własnej reguły. Po zmianie
`ruff check --select UP006,UP007,UP045` zgłosił jeszcze 14 miejsc (wszystkie to `Union[...]` na `|`),
których zestaw celowo nie obejmuje. W projekcie Pythona zacznij od `ruff --fix`, a regułę ast-grep
napisz tylko wtedy, gdy zasada jest własna dla projektu.

## Przypadek 3. TypeScript, `ky`: zmiana sygnatury pomocnika w 478 miejscach

**Zlecenie:** „Pomocnik `createHttpTestServer(t, opcje?)` ma przyjmować jeden obiekt `{t, ...opcje}`.”

**Mapa:** `createHttpTestServer($T)` 441 razy, `createHttpTestServer($T, {$$$O})` 37 razy, plus 3 miejsca
inne (bez argumentów i z obiektem opcji). Regex `createHttpTestServer\(t\b` wskazałby 478 miejsc, ale
nie odróżni `t` jako zmiennej od innych argumentów.

**Rozumowanie:** nowa sygnatura wymaga obiektu z polem `t`, więc kompilator sam policzy miejsca do
poprawy. Najpierw ręczna zmiana pomocnika (jedno miejsce), potem reguła, potem `tsc` jako licznik.

```yaml
# assets/przyklady/zmiana-sygnatury-ts.yml (postać z projektu ky)
rule: { pattern: 'createHttpTestServer($T, {$$$O})' }
constraints: { T: { regex: '^t$' } }
fix: 'createHttpTestServer({$T, $$$O})'
---
rule: { pattern: 'createHttpTestServer($T)' }
constraints: { T: { regex: '^t$' } }
fix: 'createHttpTestServer({$T})'
```

**Wynik:** po zmianie pomocnika `tsc` zgłosił 987 błędów (505 istniejących przed pracą plus 482 wywołań).
Reguła: 478 zmian w 26 plikach w 0,10 s. Po niej `tsc`: 509 błędów, czyli 4 wywołania do ręki
(dwa bez argumentów, jedno z `{bodyParser: false}`, jedno ze zmienną `options`). Drugi przebieg reguły: 0
trafień. `ava test/http-metadata.ts`: 14 testów przechodzi.

**Błąd po drodze (celowo zachowany):** pierwsza wersja reguł nie miała `constraints`. Reguła ogólna
`createHttpTestServer($T)` zadziałała po szczegółowej i opakowała już zmienione wywołania
(`createHttpTestServer({t: {t: t, bodyParser: false}})`) w 37 miejscach, bo `$T` pasuje do obiektu. `tsc` pokazał
je jako `TS2353`. Wniosek: poprawka musi być idempotentna, a ograniczenie argumentu jest częścią reguły.
Na tym polega `scripts/kontrola-zestawu.py`: stosuje `fix` do przypadków `invalid` i skanuje wynik.

**Ile pracy zastąpiono:** 478 ręcznych edycji w 26 plikach, a przy ręcznej pracy ryzyko pominięcia
miejsca bez śladu; tutaj kompilator potwierdził, że zostały dokładnie 4.

## Wspólny wzorzec postępowania

1. Zmierz (mapa, tekst a składnia). 2. Zmień definicję ręką, jeśli to sygnatura. 3. Reguła z `constraints`
i testem. 4. Podgląd pierwszych trafień. 5. Zapis w pętli do zera trafień. 6. Formater i narzędzie
importów. 7. Kompilator i testy porównane z wynikiem sprzed zmiany. 8. Lista miejsc do ręki z powodem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/przepisy-migracje.md`
