---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/integracje.md
temat: "Kontrola w potoku z ast-grep, generatorami kodu, lefthook, watchexec i CI; podział ról z pozostałymi narzędziami kontroli"
---

# Integracje

Kiedy czytać ten plik: gdy zmiana powstała narzędziem (codemod ast-grep, generator kodu), gdy wpinasz kontrolę w haki
gita lub CI i gdy musisz wybrać między kontrolą a innym narzędziem kontroli.

## Podział ról: narzędzie zmienia, kontrola dowodzi

| Etap | Narzędzie | Co daje | Czego nie daje |
|---|---|---|---|
| masowa zmiana składniowa | `ast-grep` | poprawna zmiana w setkach miejsc, liczba trafień przed i po | wiedzy, czy zmienione miejsca są przetestowane |
| kod z danych i schematów | `quicktype`, `sqlc`, `oapi-codegen`, `openapi-generator` | setki linii zgodnego kodu | testów logiki, która ten kod wywołuje |
| kompilator, lint, typy | `go build`, `tsc`, `ruff`, `cargo check` | że zmiana się składa i jest spójna typami | że zachowanie jest poprawne |
| testy dotknięte zmianą | `danaco-quality-check` | czy testy przechodzą, w sekundy | mocy testów |
| moc testów zmiany | `danaco-quality-check --jakosc` | pokrycie zmian, mutanty, wydmuszki | zgodności z wymaganiami |
| mutacje całego repozytorium | `mutmut`, `cargo-mutants`, `stryker` | długie zadanie, całościowa ocena | szybkiej pętli po każdej zmianie |
| E2E, wydajność, bezpieczeństwo | `playwright`, `k6`, `semgrep`, `trivy` | zachowanie w przeglądarce, obciążenie, podatności | oceny testów jednostkowych |

Reguła: po każdej masowej zmianie narzędziem uruchom kontrolę względem początku zadania. Narzędzie wie, że zmienił 478
miejsc; nie wie, że 3 z nich żaden test nie wykonuje.

## Po codemodzie ast-grep

Paczka `ast-grep` robi zmianę bezpiecznie (pętla do zera trafień, formater, kompilator, cofnięcie). Kontrola dopowiada
brakujące pytanie: czy miejsca zmienione regułą są wykonywane przez testy. Zmierzone na próbce z tej paczki:
reguła `$X == None` na `$X is None` zmieniła 3 miejsca w 3 funkcjach, `ruff` i testy były zielone, a kontrola pokazała:

```
BLAD  pokrycie zmian: 66.7% (2/3 linii) - niepokryte: sklep/walidacja.py:14
PRZEŻYŁ sklep/walidacja.py:14  zamiana is na is not - ŻADEN test nie wykonuje tej linii
```

Jedna ze zmienionych funkcji nie miała testu. Gdyby reguła była błędna (np. zamieniała `==` w miejscu, gdzie `None` nie
było sentinelem), nic by tego nie wykryło. Po dopisaniu testu: pokrycie 100%, mutanty 3/3.

Kolejność:

1. `BAZA=$(git rev-parse HEAD)`.
2. `ast-grep` z regułą (według paczki `ast-grep`: `scripts/raport-wzorca.sh`, potem zapis, potem 0 trafień).
3. Formater, kompilator, `danaco-quality-check` (testy dotknięte).
4. `danaco-quality-check --jakosc --od "$BAZA"`: każda niepokryta zmieniona linia to funkcja do przetestowania przed oddaniem.
5. Raport: liczba miejsc zmienionych narzędziem, liczba miejsc niepokrytych testami i co z nimi zrobiono.

Przebieg z liczbami: `przyklady-masowa-zmiana.md`.

Odwrotnie też: reguły `ast-grep` z paczki (`assets/przyklady/wydmuszki-testow.yml`) wykrywają testy-wydmuszki w TypeScript;
danaco-quality-check uruchamia ich własną wersję sama w trybie `--jakosc` dla JS/TS, więc nie musisz wywoływać ich osobno.

## Kod wygenerowany

Generator (`quicktype`, `sqlc`, `oapi-codegen`, `openapi-generator`) pisze setki linii, których nie piszesz ręcznie.
Mutowanie ich i wymaganie pokrycia 100% to praca bez wartości: błąd w wygenerowanym kodzie to błąd generatora lub schematu, a
nie testów. Zrób trzy rzeczy:

1. **Wyłącz wygenerowane pliki z pomiaru** w `.quality-check.toml` (wzór: `assets/quality-check.toml`), wpisując wzorce
   nazw produkowanych przez twój generator:

   ```toml
   [kontrola]
   ignoruj = ["*_gen.py", "*.gen.go", "*_pb2.py", "*.generated.ts"]
   ```

   Zmierzone: plik wygenerowany `model_gen.py` bez testów dawał `pokrycie zmian: 33.3%` i `WYNIK: BLAD`; po dopisaniu
   wzorca w `ignoruj` wynik wrócił do 100% i 9/9 mutantów. Wzorce dopasuj do rzeczywistych nazw plików generatora i
   zapisz powód w osobnym commicie.
2. **Testuj kod, który z wygenerowanego korzysta**: parsowanie próbnego JSON przez wygenerowany typ i zapis z
   powrotem, zapytanie `sqlc` z bazą w pamięci, klient `oapi-codegen` z serwerem atrapą. To są testy twojej logiki i
   konfiguracji generatora, a kontrola mierzy je normalnie.
3. **Pilnuj zgodności wygenerowanego kodu ze schematem w CI**: wygeneruj ponownie i porównaj (`git diff --exit-code`). Rozjazd
   to błąd, a nie coś do wyciszenia.

Reguła obejścia: `ignoruj` dla plików generowanych jest uzasadnione; `ignoruj` dla plików, które napisałeś ręcznie i
których nie chce ci się testować, to obejście (`kontrola-oszustw.py` zgłosi oba i musisz je uzasadnić).

## Haki gita: lefthook

`assets/lefthook.yml`: szybka kontrola przy `pre-commit`, kontrola jakości przy `pre-push`.

```yaml
pre-commit:
  jobs:
    - name: kontrola-szybka
      run: danaco-quality-check
pre-push:
  jobs:
    - name: kontrola-jakosc
      run: danaco-quality-check --przed-scaleniem
```

Sprawdzone: commit z testem, który pada, został zatrzymany (wiersz `kontrola-szybka` oznaczony jako nieudany, `exit status 1`), w historii nie
przybył żaden wpis. Nie przekazuj `{staged_files}`: kontrola sama czyta zmiany z git i widzi także drzewo robocze.
Hak działa dopiero po `lefthook install` w danym klonie (`lefthook check-install`); `LEFTHOOK=0` pomija go i musi trafić
do raportu.

## Czuwanie: watchexec

`danaco-quality-check --czuwaj` uruchamia tryb szybki po każdym zapisie pliku. To pętla pracy w edytorze; `--jakosc` uruchamiaj ręcznie
przed commitem, bo mutacje przy każdym zapisie rozpraszają.

## CI

`assets/ci-github.yml`: `--przed-scaleniem` dla zgłoszeń scalenia, `--pelna` na gałęzi głównej, wynik `--json` jako artefakt.
Przebieg w GitHub Actions nie był uruchamiany, tylko polecenia lokalnie. Potrzebna jest historia do punktu rozejścia
(`fetch-depth: 0`). Kod wyjścia kontroli jest kodem kroku. Na gałęzi głównej zawsze `--pelna`: mapa importów nie widzi plików danych
i importów dynamicznych.

## Pozostałe narzędzia kontroli

- Mutacje całego repozytorium jako osobne, długie zadanie (noc, CI): `mutmut` (Python), `cargo-mutants` (Rust),
  `stryker` (JS/TS), `go-mutesting`. Kontrola mutuje tylko zmienione linie, dlatego jest szybka i wystarcza przy każdej zmianie.
- Bezpieczeństwo: `semgrep`, `trivy`, `bandit` odpowiadają na inne pytanie (czy kod jest podatny) niż kontrola (czy testy
  wykryją błąd). Uruchamiaj obie rodziny.
- Pliki zmienione: `git status --porcelain --ignored` na końcu; danaco-quality-check nie zostawia w projekcie niczego poza `.quality-check.toml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/integracje.md`
