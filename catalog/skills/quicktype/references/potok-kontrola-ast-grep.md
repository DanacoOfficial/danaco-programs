---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/potok-kontrola-ast-grep.md
temat: "Wpięcie kodu wygenerowanego w potok kontroli: danaco-quality-check, ast-grep, haki gita i CI"
---

# Potok: generator, kontrola i ast-grep

Kiedy czytać ten plik: gdy wygenerowany kod trafia do repozytorium z kontrolą jakości; gdy `danaco-quality-check`
zgłasza niskie pokrycie albo błędy lintu w plikach `.gen.*`; gdy po zmianie nazwy typu trzeba poprawić
konsumentów; gdy ustawiasz hak i krok CI pilnujące zgodności z generatorem.

## Podział ról

| Narzędzie | Co robi w tym potoku | Czego nie robi |
|---|---|---|
| `quicktype` (i siostry) | tworzy kod z danych i schematów | nie zna reguł biznesowych |
| `scripts/zbuduj-typy.sh --sprawdz` | wykrywa rozjazd wygenerowanego z źródłem | nie ocenia, czy źródło jest dobre |
| `jsonschema` (`kontrola-kontraktu.sh`) | pilnuje reguł wartości (wzorce, zakresy) | nie wykrywa błędów logiki |
| `ast-grep` | zamienia i zakazuje wzorców w kodzie konsumentów | nie zna typów; kompilator i testy są dowodem |
| `tsc`, `go vet`, `cargo check` | dowód kompilacji | nie dowodzą zgodności z wymaganiami |
| `danaco-quality-check` | testy i lint dotknięte zmianą, pokrycie i mutanty kodu pisanego ręcznie | nie mierzy kodu wygenerowanego (celowo) |
| `lefthook`, CI | uruchamiają powyższe automatycznie | nie zastępują ich |

## kontrola: kod wygenerowany poza miernikiem

Bez konfiguracji kontrola mierzy wygenerowany model jak własny kod. Zmierzone na projekcie próbnym
(`scripts/projekt-z-wygenerowanym.sh`; model Pythona 246 wierszy, rozliczenia 13 wierszy, 4 testy):

```
bez ignoruj:   pokrycie zmian 66,3% (130/196)  mutacje 40,0% (18/45)  ruff: BLAD  WYNIK: BLAD
z ignoruj:     pokrycie zmian 100,0% (9/9)     mutacje 85,7% (12/14)  ruff: OK    WYNIK: OK
po dodaniu testu zaokrąglenia:                 mutacje 100,0% (14/14)
```

Konfiguracja (`assets/quality-check.toml`, plik `.quality-check.toml` w korzeniu projektu):

```toml
[kontrola]
ignoruj = ["*.gen.ts", "*_gen.py", "*_gen.go", "*_gen.rs"]
```

Zasady:

1. Wzorce odpowiadają nazwom z `zbuduj-typy.sh`. Plik wygenerowany o innej nazwie nie zostanie pominięty
   i obniży pokrycie, więc nazwij go zgodnie ze wzorcem, a nie rozszerzaj `ignoruj` na ślepo.
2. `ignoruj` dla plików generowanych jest uzasadnione; `ignoruj` dla ręcznych plików, których nie chce
   się testować, to obejście (`scripts/kontrola-oszustw.py` w paczce kontroli zgłosi oba i wymaga
   uzasadnienia). Zmianę wpisu zatwierdzaj osobnym commitem z powodem.
3. Własny kod wokół wygenerowanego ma testy zabijające mutanty. W projekcie próbnym przeżyły dwa:
   zmiana liczby miejsc zaokrąglenia w `suma_netto`. Test z przypadkiem `ilosc=3`, `cena_netto=1,2345`
   (oczekiwane `3,7`) zabił je obydwa.
4. Na czystym drzewie kontrola nic nie uruchamia (`uruchomione 0`): po commicie generowania użyj
   `--od "$BAZA"` z rewizją początku zadania.
5. Dla TypeScript tryb jakości kontroli ma ograniczenia (pokrycie i mutacje przez `stryker`); wydmuszki
   i tryb szybki działają. Szczegóły w opisie programu `danaco-quality-check`.

### Czego testować nie trzeba, a co trzeba

| Warto testować | Nie warto |
|---|---|
| funkcja, która liczy na polach modelu (suma, rabat) | wygenerowane `from_dict`, `Convert`, `Unmarshal` |
| obsługa odrzuconej odpowiedzi (komunikat dla użytkownika) | czy quicktype umie zamienić napis na liczbę |
| mapowanie modelu wygenerowanego na model domeny | pola, które tylko przekazujesz dalej |
| zgodność z kontraktem (pomiar odrzuceń, `jsonschema`, `--sprawdz`) | pokrycie linii pliku wygenerowanego |

## ast-grep: konsumenci wygenerowanego kodu

Zestaw w `assets/ast-grep/` (trzy reguły z testami; kopiuj jako `.ast-grep/`):

| Reguła | Działanie |
|---|---|
| `ts-json-parse-rzutowanie` | `JSON.parse(x) as Typ` zamienia na `Convert.toTyp(x)` |
| `ts-json-parse-przez-unknown` | `JSON.parse(x) as unknown as Typ` zamienia na `Convert.toTyp(x)` |
| `ts-rzutowanie-przez-unknown` | zgłasza `wartosc as unknown as Typ` (omija typy kontraktu), bez poprawki |

```bash
cp -r $SKILL_DIR/assets/ast-grep .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml --skip-snapshot-tests
ast-grep scan -c .ast-grep/sgconfig.yml src            # kod 1, gdy są trafienia
ast-grep scan -c .ast-grep/sgconfig.yml -U src         # zamiana
tsc --noEmit -p .                                      # dowód i zbędne importy
```

Reguły nakładające się na ten sam fragment (ogólna `przez-unknown` i ta z poprawką) zgłaszałyby go
dwa razy, a w trybie `-U` przebieg kończyłby się błędem od reguły bez poprawki, choć kod został już
naprawiony (zmierzone). Dlatego ogólna ma warunek `not` wykluczający przypadek z `JSON.parse`.
Reguła z `fix` dla wzorca `as unknown as` musi mieć własny wzorzec: wzorzec `JSON.parse($T) as $TYP` nie
trafia w `JSON.parse($T) as unknown as $TYP`, bo środkiem jest wyrażenie `as`, a nie wywołanie.

Zmierzone na drzewie 60 plików, 240 miejsc: skan 240 trafień, zamiana 0,06 s, skan po 0, `tsc` bez
błędów. Zmiana nie dodaje importu `Convert`: kompilator zgłasza brak, a `import type` bez użycia
(`TS6196` przy `noUnusedLocals`) wskazuje do usunięcia. Dopisz import w osobnym kroku.

### Zmiana nazwy typu po zmianie poprawek

Po `nazwy: {"Wca": "Podmiot"}` kod konsumentów nadal używa starej nazwy. Reguła
`assets/ast-grep/przyklady/zmiana-nazwy-typu.yml` zamienia identyfikatory i nazwy typów, zostawiając
komentarze i napisy:

```bash
ast-grep scan -r $SKILL_DIR/assets/ast-grep/przyklady/zmiana-nazwy-typu.yml -U src/
```

Zmierzone na pliku próbnym: 3 zmiany (import, parametr, zmienna), komentarz i napis bez zmian. Zwykłe
`sed` zmieniłoby także komentarz i napis.

## Haki i CI

`assets/lefthook.yml` (hak przed commitem) uruchamia dwa zadania:

```yaml
pre-commit:
  jobs:
    - name: wygenerowane-zgodne-z-kontraktem
      glob: ["kontrakt/**", "src/wygenerowane/**"]
      run: bash narzedzia/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -d kontrakt/poprawki.json -l ts --sprawdz
    - name: reguly-ast-grep
      glob: "*.ts"
      run: ast-grep scan -c .ast-grep/sgconfig.yml --error {staged_files}
```

Zmierzone: commit, w którym ktoś dopisał ręcznie wiersz do `faktura.gen.ts`, został zatrzymany
(`wygenerowane-zgodne-z-kontraktem` nieudane, kod 1, w historii bez nowego wpisu). Hak działa po
`lefthook install` w danym klonie; `LEFTHOOK=0` pomija go i musi trafić do raportu.

`assets/ci-github.yml` w CI robi to samo i dokłada różnicę schematu względem gałęzi głównej
(`roznica-schematow.py`), ast-grep na całym `src`, `tsc` i `danaco-quality-check --przed-scaleniem`. Polecenia sprawdzono
lokalnie; przebieg w GitHub Actions nie był uruchamiany.

## Kolejność kontroli przed oddaniem

1. `zbuduj-typy.sh --sprawdz` (kod 0).
2. `kontrola-kontraktu.sh` (zero odrzuceń i niezgodności, zero typów dowolnych).
3. `ast-grep scan` (0 trafień) i `tsc --noEmit` (0 błędów).
4. `danaco-quality-check --jakosc` na kodzie konsumenta, z `--od` początku zadania.
5. Raport z liczbami z tego przebiegu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/potok-kontrola-ast-grep.md`
