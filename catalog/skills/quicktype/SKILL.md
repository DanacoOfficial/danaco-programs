---
name: quicktype
description: "Uczy robić kod narzędziem zamiast z głowy: generuje setki wierszy poprawnego kodu z danych i schematów (quicktype 26): typy TypeScript, Zod, Go, Python, Rust i inne z odpowiedzi API, JSON Schema, typów TypeScript i GraphQL, schemat z próbek, konwertery z wyjątkiem z nazwą pola, wykrywanie zmian formatu dostawcy różnicą schematów. W paczce potok próbki–poprawki–kod, pomiar odrzuceń na świeżych danych (typy z 1 próbki odrzucają 399 z 400 odpowiedzi), wpięcie w kontrolę i ast-grep oraz wybór między sqlc, oapi-codegen, openapi-generator, kiota i buf. Używaj zawsze, gdy trzeba typów, modeli, schematu lub klienta z JSON, SQL, OpenAPI albo proto, przy „quicktype”, „typy z odpowiedzi API”, „model danych z przykładu”, „zsynchronizuj z formatem dostawcy”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/quicktype); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0843
  program: quicktype
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "26.0.0"
---

# quicktype: kod z danych i schematów zamiast z głowy

Model pisze typy, modele i klientów po obejrzeniu jednej odpowiedzi albo jednego pliku i ogłasza gotowość.
Pomija to, czego jedna próbka nie pokazuje: pola opcjonalne, `null`, rzadkie wartości, liczby raz całkowite
raz ułamkowe. Generator wnioskuje z całego zbioru, zapisuje wynik w repozytorium jako schemat i produkuje
setki wierszy zgodnego kodu w kilka sekund, a **miara na świeżych danych** mówi, czy wynik działa. Ta paczka
uczy tej pętli: wygeneruj warianty, zmierz, popraw w pliku poprawek, wybierz, wpisz w potok kontroli.

Zmierzone (10.10.2026, odpowiedzi faktur, `references/pomiary.md`):

| Pomiar | Wynik |
|---|---|
| z 12 próbek i 14 wierszy poprawek | 795 wierszy kodu w 5 językach w kilka sekund |
| typy z 1 próbki (to, co powstaje z oglądania jednej odpowiedzi) | **399 z 400** poprawnych odpowiedzi odrzuconych |
| typy z 3 próbek | 290 z 400 odrzuconych |
| 12 próbek, domyślne wnioskowanie wyliczeń | 54 z 400 odrzuconych (rzadkie wartości statusu) |
| 12 próbek, `--no-enums`, schemat dopracowany | **0 z 400** odrzuconych |
| kod wygenerowany w mierniku `danaco-quality-check` | pokrycie 66,3% i mutanty 40%; po `ignore` 100% i 100% |
| zmiana 240 rzutowań w 60 plikach (`ast-grep`) | 0,06 s, 0 trafień po, `tsc` czysto |

## Kiedy quicktype, a kiedy inny generator

Generator pasuje do artefaktu, który jest źródłem prawdy (`references/wybor-generatora.md`).

| Masz | Generuj | Program |
|---|---|---|
| zapisane odpowiedzi JSON, brak specyfikacji | typy, konwertery, schemat, Zod | **quicktype** |
| JSON Schema, typy TypeScript, zapytanie GraphQL | kod w ponad 20 językach | **quicktype** (`-s schema`, `-s typescript`, `-s graphql`) |
| schemat SQL i zapytania, cel Go | warstwa dostępu do bazy | `sqlc` |
| OpenAPI 3.0, cel Go | modele, klient, serwer | `oapi-codegen` |
| OpenAPI, dowolny język lub szkielet serwera | klient, serwer, dokumentacja | `openapi-generator` |
| OpenAPI, lekki klient spójny między językami | klient z łańcuchem wywołań | `kiota` |
| pliki `.proto` | lint, zgodność wsteczna, kod | `buf` |
| walidacja dokumentu względem schematu | wynik z ścieżką pola | `jsonschema` |

Reguły biznesowe nie wynikają z danych: pisze je człowiek wokół wygenerowanego kodu.

## Jak myśleć o zadaniu

1. **Próbki to kształt, nie kontrakt.** Z 12+ różnorodnych, prawdziwych odpowiedzi powstaje schemat surowy;
   dopiero plik poprawek (nazwy, wyliczenia z dokumentacji, mapy, wzorce) robi z niego kontrakt.
2. **Nie ufaj domyślnym.** quicktype zamienia powtarzające się napisy w wyliczenia zamknięte, nazywa wspólne
   klasy końcówką (`Wca`), daje `Date` polu, które w JSON jest napisem, a w Pythonie zamienia napisy z cyframi w
   `int`. Skrypt `zbuduj-typy.sh` wyłącza te zgadywania i zatrzymuje się na ostrzeżeniach generatora.
3. **Mierz na świeżych danych.** Osobny zestaw co najmniej 200 odpowiedzi: 0 odrzuconych przez konwerter,
   0 niezgodnych ze schematem, 0 typów dowolnych. Bez zestawu piszesz w raporcie, że odrzuceń nie zmierzono.
4. **Wygenerowanego nie edytujesz.** Zmiana to próbki, poprawki albo opcje, potem regeneracja.
   `zbuduj-typy.sh --sprawdz` w haku i CI wykrywa każdą ręczną łatkę.
5. **Zmiana formatu dostawcy to decyzja, nie regeneracja.** Przed regeneracją `roznica-schematow.py` pokazuje
   zmiany po polsku; błąd dostawcy nie wchodzi do kontraktu.
6. **Kod wygenerowany poza miernikiem, kod konsumenta pod nim.** `ignore` w `.quality-check.toml`, testy kodu,
   który korzysta z modelu; `ast-grep` zamienia rzutowania na konwertery i blokuje nowe.
7. **Raport z liczbami z ostatniego przebiegu** i lista niesprawdzonego (`references/kryteria-jakosci.md`).

## Pętla pracy

1. Wybór generatora i źródła (`references/wybor-generatora.md`).
2. Próbki do `kontrakt/probki/`, zestaw sprawdzający osobno (`references/probki-i-schemat.md`).
3. `scripts/zbuduj-typy.sh` bez poprawek: przeczytaj ostrzeżenia i `schemat.surowy.json`.
4. Plik poprawek, ponowne generowanie, `scripts/kontrola-kontraktu.sh` do zera.
5. Wpięcie: `ignore`, hak `--sprawdz`, reguły ast-grep, kompilator (`references/potok-kontrola-ast-grep.md`).
6. Kod konsumenta na konwerterach; `danaco-quality-check --quality` na kodzie pisanym ręcznie.
7. Raport.

Szczegóły decyzji na każdym kroku: `references/przeplyw-pracy.md`.

## Przepływ w skrócie

| Etap | Plik |
|---|---|
| początek zadania, kolejność, decyzje | `references/przeplyw-pracy.md` |
| który generator, co robi każdy z sąsiadów | `references/wybor-generatora.md` |
| próbki, nazwy, wyliczenia, daty, poprawki | `references/probki-i-schemat.md` |
| język inny niż TypeScript, zależności, konwerter ścisły i tolerancyjny | `references/jezyki-i-zaleznosci.md` |
| schemat, typy TypeScript, GraphQL jako wejście | `references/inne-zrodla-wejscia.md` |
| danaco-quality-check, ast-grep, haki, CI | `references/potok-kontrola-ast-grep.md` |
| przed oddaniem | `references/kryteria-jakosci.md`, `references/bledy-typowe-agenta.md` |
| liczby i odtworzenie pomiarów | `references/pomiary.md` |
| coś nie działa | `references/diagnoza.md` |

## Przepisy

Dane próbne tworzy `scripts/generuj-probki.py` (deterministyczne odpowiedzi API faktur z rzadkimi
wartościami, polami opcjonalnymi i zerowalnymi). W pracy użyj prawdziwych zapisanych odpowiedzi.

### Co robi quicktype bez poprawek

```bash przepis
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …”
python3 -I "$SKILL_DIR/scripts/generuj-probki.py" probki -n 12 > /dev/null
quicktype probki/*.json -l ts --just-types --top-level Faktura 2>&1 | grep -E 'Wca;|Date;|export type Status'
# oczekiwane: Wca;
# oczekiwane: Date;
# oczekiwane: export type Status
```

Trzy wady w trzech wierszach: wspólna klasa nazwana `Wca`, daty jako `Date` (JSON ma napisy) i `Status`
jako typ zamknięty na zobaczone wartości. Nic z tego nie jest błędem kompilacji; błędy wychodzą na produkcji.

### Pomiar: ile poprawnych odpowiedzi odrzuca wynik

```bash przepis
S="$SKILL_DIR/scripts"
python3 -I $S/generuj-probki.py probki -n 12 > /dev/null
python3 -I $S/generuj-probki.py swieze -n 400 --ziarno 999 > /dev/null
quicktype probki/faktura-001.json -l ts --top-level Faktura --quiet -o jedna.gen.ts
quicktype probki/*.json -l ts --top-level Faktura --quiet -o domyslne.gen.ts
quicktype probki/*.json -l ts --top-level Faktura --quiet --no-enums -o bez-enum.gen.ts
for w in jedna domyslne bez-enum; do
  printf '%s ' $w; node $S/pomiar-odrzucen.mjs $w.gen.ts Faktura swieze | sed -E 's/.*"odrzucone":([0-9]+).*/odrzucone \1/' || true
done
# oczekiwane: jedna odrzucone 399
# oczekiwane: domyslne odrzucone 15
# oczekiwane: bez-enum odrzucone 0
```

Typy z jednej próbki odrzuciły 399 z 400, domyślne wyliczenia z dwunastu 15 (status spoza próbek), a
`--no-enums` zero. Cały pomiar z 5 ziarnami i schematem dopracowanym: `scripts/pomiar-zbioru.sh`.

### Potok: schemat, poprawki, trzy języki, wykrycie ręcznej łatki

```bash przepis
S="$SKILL_DIR/scripts"
python3 -I $S/generuj-probki.py kontrakt/probki -n 12 > /dev/null
cp "$SKILL_DIR/assets/poprawki-faktura.json" kontrakt/poprawki.json
bash $S/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -d kontrakt/poprawki.json -l ts,go,python
grep -E 'sprzedawca:|status:' src/wygenerowane/faktura.gen.ts
bash $S/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -d kontrakt/poprawki.json -l ts,go,python --sprawdz
echo '// reczna latka' >> src/wygenerowane/faktura.gen.ts
bash $S/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -d kontrakt/poprawki.json -l ts,go,python --sprawdz 2>&1 || echo "kod=$?"
# oczekiwane: zapisano w src/wygenerowane
# oczekiwane: Podmiot;
# oczekiwane: wygenerowane pliki zgodne
# oczekiwane: ROZJAZD
# oczekiwane: kod=1
```

Poprawki (14 wierszy) zamieniają `Wca` w `Podmiot` i dają statusowi pięć wartości z dokumentacji.
`--sprawdz` generuje do katalogu tymczasowego i porównuje: ręczna łatka kończy kodem 1.

### Ostrzeżenie generatora zatrzymuje potok

```bash przepis
mkdir p && echo '{"id": 1, "uwagi": null}' > p/a.json
bash "$SKILL_DIR/scripts/zbuduj-typy.sh" -p p -t Wpis -o w -l go 2>&1 || echo "kod=$?"
# oczekiwane: quicktype zgłosił ostrzeżenia
# oczekiwane: The only value for this in the input is null
# oczekiwane: kod=1
```

quicktype kończy z kodem 0 także po ostrzeżeniu i zostawia `interface{}`; skrypt czyta stderr, bo kod
wyjścia nic nie mówi.

### Dowód na świeżych danych i wykrycie zmiany dostawcy

```bash przepis
S="$SKILL_DIR/scripts"
python3 -I $S/generuj-probki.py probki -n 12 > /dev/null
python3 -I $S/generuj-probki.py swieze -n 200 --ziarno 999 > /dev/null
python3 -I $S/generuj-probki.py nowy-format -n 200 --ziarno 5 --dryf > /dev/null
bash $S/zbuduj-typy.sh -p probki -t Faktura -o w -d "$SKILL_DIR/assets/poprawki-faktura.json" -l ts > /dev/null
bash $S/kontrola-kontraktu.sh -s w/schemat.json -p swieze -g w/faktura.gen.ts -t Faktura w/faktura.gen.ts
bash $S/kontrola-kontraktu.sh -s w/schemat.json -p nowy-format -g w/faktura.gen.ts -t Faktura 2>&1 | cut -c1-110 || echo "kod=$?"
# oczekiwane: OK    schemat: 0 z 200 odpowiedzi niezgodnych
# oczekiwane: OK    konwerter TypeScript: 0 odrzuconych
# oczekiwane: WYNIK: OK
# oczekiwane: BLAD  schemat: 200 z 200 odpowiedzi niezgodnych
# oczekiwane: additionalProperties: Additional properties are not allowed ('waluta' was unexpected)
# oczekiwane: WYNIK: BLAD
```

Pierwsze wywołanie to oddawalny dowód (kod 0). Drugie pokazuje, jak wygląda zmiana formatu u dostawcy:
nowe pole i napis zamiast liczby, ze ścieżkami pól.

### Różnica schematów: co dokładnie zmienił dostawca

```bash przepis
S="$SKILL_DIR/scripts"
python3 -I $S/generuj-probki.py stare -n 40 > /dev/null
python3 -I $S/generuj-probki.py nowe -n 12 --ziarno 21 --dryf > /dev/null
flagi="--top-level Faktura --no-enums --no-integer-strings --no-boolean-strings --no-uuids --quiet"
quicktype -l schema $flagi stare/*.json -o stary.json
quicktype -l schema $flagi stare/*.json nowe/*.json -o nowy.json
python3 -I $S/roznica-schematow.py stary.json nowy.json || echo "kod=$?"
# oczekiwane: ZMIANA TYPU Faktura.kwota_brutto: number -> number | string
# oczekiwane: ZMIANA TYPU Faktura.rabat_procent: number -> null | number
# oczekiwane: DODANO Faktura.waluta: string (opcjonalne)
# oczekiwane: kod=1
```

Kod 1 w CI zatrzymuje zatwierdzenie nowych próbek do czasu decyzji (błąd dostawcy czy nowy format).

### ast-grep zamienia rzutowania, tsc dowodzi

```bash przepis
S="$SKILL_DIR/scripts"
python3 -I $S/generuj-probki.py probki -n 12 > /dev/null
bash $S/zbuduj-typy.sh -p probki -t Faktura -o src -d "$SKILL_DIR/assets/poprawki-faktura.json" -l ts > /dev/null
bash $S/drzewo-rzutowan.sh . 3 4
cp -r "$SKILL_DIR/assets/ast-grep" .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml --skip-snapshot-tests | tail -1
echo "trafień przed: $(ast-grep scan -c .ast-grep/sgconfig.yml --json=stream src 2>/dev/null | wc -l)"
ast-grep scan -c .ast-grep/sgconfig.yml -U src > /dev/null 2>&1 || true
echo "trafień po: $(ast-grep scan -c .ast-grep/sgconfig.yml --json=stream src 2>/dev/null | wc -l)"
tsc -p . --pretty false; echo "tsc=$?"
# oczekiwane: test result: ok. 3 passed
# oczekiwane: trafień przed: 12
# oczekiwane: trafień po: 0
# oczekiwane: tsc=0
```

Rzutowanie `JSON.parse(...) as Faktura` niczego nie sprawdza; konwerter rzuca wyjątek z nazwą pola.
Skan z liczbą przed i po jest dowodem kompletności, kompilator dowodem poprawności zmiany. Ten sam
skrypt z argumentami `. 60 4` buduje drzewo z pomiaru (240 miejsc w 60 plikach).

### kontrola: kod wygenerowany w mierniku i poza nim

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-z-wygenerowanym.sh" projekt slaby
cd projekt
danaco-quality-check --quality 2>&1 | grep -E 'pokrycie zmian|mutacje zmian|WYNIK' | cut -c1-80 || true
cp "$SKILL_DIR/assets/quality-check.toml" .quality-check.toml
danaco-quality-check --quality 2>&1 | grep -E 'pokrycie zmian|mutacje zmian|WYNIK' | cut -c1-80
# oczekiwane: pokrycie zmian: 66.3% (130/196
# oczekiwane: mutacje zmian: 40.0% zabitych (18/45
# oczekiwane: WYNIK: BLAD
# oczekiwane: pokrycie zmian: 100.0% (9/9
# oczekiwane: mutacje zmian: 85.7% zabitych (12/14
# oczekiwane: WYNIK: OK
```

246 wierszy wygenerowanych zrujnowało pokrycie i mutanty, a po `ignore` kontrola mierzy tylko 13 wierszy
ręcznych i wskazuje realną lukę (zaokrąglenie do groszy). Wariant `dobry` dopisuje test, który ją zamyka
(14 z 14).

### Hak gita zatrzymuje ręczną łatkę wygenerowanego pliku

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-kontraktem.sh" .
lefthook validate
git add -A && NO_COLOR=1 git commit -qm "kontrakt" > /dev/null 2>&1
echo '// reczna latka' >> src/wygenerowane/faktura.gen.ts
git add -A && NO_COLOR=1 git commit -qm "latka" 2>&1 | grep -E 'wygenerowane-zgodne|exit status' || true
echo "wpisów w historii: $(git log --oneline | wc -l)"
# oczekiwane: All good
# oczekiwane: wygenerowane-zgodne-z-kontraktem
# oczekiwane: exit status 1
# oczekiwane: wpisów w historii: 1
```

Skrypt `projekt-z-kontraktem.sh` pokazuje także układ projektu: `kontrakt/probki`, `kontrakt/poprawki.json`,
`narzedzia/` z kopiami skryptów, `src/wygenerowane`, `lefthook.yml`, `.ast-grep`.

### Wejście z typów TypeScript i z GraphQL

```bash przepis
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …”
cat > modele.ts <<'E'
export interface Adres { ulica: string; kod: string; kraj?: string }
export interface Podmiot { nazwa: string; nip: string | null; adres: Adres }
export type Status = "nowa" | "oplacona" | "anulowana";
export interface Faktura { id: number; status: Status; sprzedawca: Podmiot; tagi: string[] }
E
quicktype -s typescript modele.ts -l go --package model --top-level Faktura | grep -E 'func UnmarshalFaktura|Nip +\*string'
quicktype -s typescript modele.ts -l schema --top-level Faktura | python3 -I -c "import json,sys; print(json.load(sys.stdin)['definitions']['Adres']['required'])"
quicktype -s graphql --graphql-schema "$SKILL_DIR/assets/graphql/schemat-introspekcji.json" "$SKILL_DIR/assets/graphql/faktura.graphql" -l ts --just-types --top-level PobierzFaktureOdpowiedz | grep -E 'export type Status|uwagi'
# oczekiwane: func UnmarshalFaktura
# oczekiwane: ['kod', 'ulica']
# oczekiwane: export type Status = "NOWA" | "OPLACONA";
# oczekiwane: uwagi:
# oczekiwane: null | string;
```

Typy TypeScript jako kontrakt dają kod w innych językach i schemat z `required`; zapytanie GraphQL daje typ
wyniku z prawdziwymi wyliczeniami ze schematu.

### Siostrzane generatory z jednego kontraktu

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/mnoznik-generatorow.sh" mnoznik | grep -E '^(sqlc|oapi-codegen|kiota \(python\)|quicktype)'
# oczekiwane: sqlc (SQLite, Go)
# oczekiwane: go vet bez błędów
# oczekiwane: oapi-codegen (Go, strict)
# oczekiwane: kiota (python)
# oczekiwane: quicktype (TS, Go, Python)
```

Tabela: ile wierszy kodu powstaje z ilu wierszy wejścia dla `sqlc`, `oapi-codegen`, `openapi-generator`,
`kiota`, `buf` i `quicktype` (`references/pomiary.md`, rozdział „Siostrzane generatory: mnożnik wejścia na wyjście”).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-l JĘZYK` / `-o PLIK` | język docelowy albo rozszerzenie pliku wyjściowego |
| `-s json\|schema\|graphql\|typescript` | rodzaj wejścia (domyślnie `json`) |
| `--top-level NAZWA` | nazwa typu głównego; inaczej wynika z pliku |
| `--no-enums` | bez wyliczeń zgadniętych z próbek (zawsze przy próbkach) |
| `--no-integer-strings --no-boolean-strings --no-uuids` | napisy zostają napisami (Python) |
| `--just-types` | same typy bez konwerterów; tylko dla wnętrza systemu |
| `--nice-property-names` | camelCase w TypeScript przy nazwach z podkreślnikami w JSON |
| `--runtime-typecheck-ignore-unknown-properties` | konwerter TypeScript tolerancyjny na nowe pola |
| `--quiet` | bez ostrzeżeń: nie stosuj w potoku |
| `--src KATALOG` | katalog próbek: plik to typ, podkatalog z wieloma plikami to jeden typ |

Pełne opcje języków: `references/jezyki-i-zaleznosci.md`.

## Pułapki

- Ostrzeżenie `Issue in line N` idzie na stderr i nie zmienia kodu wyjścia.
- Jedna próbka: pola opcjonalne wyglądają na wymagane, `null` bez pary daje typ najogólniejszy.
- Domyślny konwerter TypeScript odrzuca odpowiedź z nowym polem; produkcji służy tryb tolerancyjny.
- Wzorce, zakresy i formaty trafiają do schematu i są ignorowane przez kod; egzekwuje je `jsonschema`.
- Go nie odrzuca odpowiedzi bez pola wymaganego; Python sprawdza typy przez `assert` (znika przy `-O`).
- Nazwy typów bez `--top-level` biorą się z nazw plików (`faktura-001` daje `Faktura001`).
- `-o plik.java` tworzy klasę na plik i `Converter.java` w katalogu pliku.
- Zależności kodu zależą od języka (serde, Jackson, zod, nlohmann/json): nagłówek pliku je wymienia.

## Pliki paczki

### references/

- `references/przeplyw-pracy.md`: sięgnij na początku zadania; kolejność kroków i decyzje.
- `references/wybor-generatora.md`: sięgnij, gdy nie wiesz, czy quicktype, sqlc, oapi-codegen, openapi-generator, kiota czy buf.
- `references/probki-i-schemat.md`: sięgnij przy próbkach, nazwach, wyliczeniach, datach i pliku poprawek.
- `references/jezyki-i-zaleznosci.md`: sięgnij przy języku innym niż TypeScript i przy wyborze konwertera.
- `references/inne-zrodla-wejscia.md`: sięgnij, gdy wejściem jest JSON Schema, typy TypeScript lub GraphQL.
- `references/potok-kontrola-ast-grep.md`: sięgnij przy wpinaniu wygenerowanego kodu w kontrolę, ast-grep, haki i CI.
- `references/kryteria-jakosci.md`: sięgnij przed oddaniem; progi i lista kontrolna.
- `references/bledy-typowe-agenta.md`: sięgnij przed oddaniem; czternaście błędów z poprawkami.
- `references/pomiary.md`: sięgnij po liczby do raportu i sposób odtworzenia pomiarów.
- `references/przyklady-odpowiedz-api.md`: sięgnij jako wzór pełnego przebiegu dla odpowiedzi API bez specyfikacji.
- `references/przyklady-dryf-kontraktu.md`: sięgnij, gdy dostawca zmienił format.
- `references/przyklady-wygenerowany-kod-w-potoku.md`: sięgnij przy kontroli, mutantach i masowej zmianie ast-grep.
- `references/diagnoza.md`: sięgnij, gdy coś nie działa; objaw, przyczyna, naprawa.

### scripts/

- `scripts/zbuduj-typy.sh`: uruchamiaj do każdego generowania; próbki, schemat, poprawki, języki, `--sprawdz`.
- `scripts/dopracuj-schemat.py`: wywołuje go `zbuduj-typy.sh`; nakłada plik poprawek na schemat surowy.
- `scripts/kontrola-kontraktu.sh`: uruchom przed oddaniem; schemat, konwerter i typy dowolne na świeżych odpowiedziach.
- `scripts/pomiar-odrzucen.mjs`: uruchom, gdy liczysz odrzucone odpowiedzi konwertera TypeScript.
- `scripts/roznica-schematow.py`: uruchom przed regeneracją po zmianie próbek; zmiany kontraktu po polsku.
- `scripts/generuj-probki.py`: uruchom do prób i pomiarów; deterministyczne odpowiedzi API faktur.
- `scripts/pomiar-zbioru.sh`: uruchom, gdy dobierasz liczbę próbek i opcje; odrzucenia dla 5 ziaren.
- `scripts/pomiar-jezykow.sh`: uruchom, gdy porównujesz języki; wiersze, czas, kompilacja, przyjęte odpowiedzi.
- `scripts/mnoznik-generatorow.sh`: uruchom, gdy porównujesz generatory; wiersze wejścia i wyjścia.
- `scripts/projekt-z-wygenerowanym.sh`: uruchom, gdy sprawdzasz kontrolę na kodzie wygenerowanym.
- `scripts/drzewo-rzutowan.sh`: uruchom, gdy potrzebujesz drzewa TypeScript z rzutowaniami do próby reguł ast-grep.
- `scripts/projekt-z-kontraktem.sh`: uruchom, gdy zakładasz układ projektu z kontraktem, hakiem i regułami (wzór lub próba).

### assets/

- `assets/poprawki-faktura.json`: wzór pliku poprawek (nazwy, wyliczenia, mapa, daty, wzorce).
- `assets/quality-check.toml`: `ignore` dla plików wygenerowanych; kopiuj jako `.quality-check.toml`.
- `assets/lefthook.yml`: hak przed commitem z `--sprawdz` i ast-grep.
- `assets/ci-github.yml`: krok CI z `--sprawdz`, różnicą schematów, ast-grep, `tsc` i kontrolą.
- `assets/ast-grep/sgconfig.yml`: konfiguracja zestawu; kopiuj katalog jako `.ast-grep`.
- `assets/ast-grep/rules/ts-json-parse-rzutowanie.yml`: zamienia `JSON.parse(x) as Typ` na `Convert.toTyp(x)`.
- `assets/ast-grep/rules/ts-json-parse-przez-unknown.yml`: to samo dla `as unknown as Typ`.
- `assets/ast-grep/rules/ts-rzutowanie-przez-unknown.yml`: zgłasza rzutowanie przez `unknown` bez poprawki.
- `assets/ast-grep/rule-tests/ts-json-parse-rzutowanie-test.yml`: sięgnij przy zmianie reguły zamiany rzutowania; przypadki dobre i złe.
- `assets/ast-grep/rule-tests/ts-json-parse-przez-unknown-test.yml`: sięgnij przy zmianie reguły dla `as unknown as`; testy.
- `assets/ast-grep/rule-tests/ts-rzutowanie-przez-unknown-test.yml`: sięgnij przy zmianie reguły zgłaszającej; testy.
- `assets/ast-grep/przyklady/zmiana-nazwy-typu.yml`: sięgnij po zmianie nazwy typu w poprawkach; wzór zmiany w kodzie konsumentów.
- `assets/kontrakt-faktur/openapi.yaml`: sięgnij, gdy próbujesz `oapi-codegen`, `openapi-generator` albo `kiota` na kontrakcie faktur.
- `assets/kontrakt-faktur/schema.sql`: sięgnij, gdy próbujesz `sqlc`; schemat trzech tabel faktur.
- `assets/kontrakt-faktur/queries.sql`: sięgnij, gdy próbujesz `sqlc`; osiem nazwanych zapytań.
- `assets/kontrakt-faktur/sqlc.yaml`: sięgnij, gdy próbujesz `sqlc`; konfiguracja SQLite i Go.
- `assets/kontrakt-faktur/faktury.proto`: sięgnij, gdy próbujesz `buf`; wiadomości i usługa faktur.
- `assets/kontrakt-faktur/buf.yaml`: sięgnij, gdy próbujesz `buf lint` i `buf breaking`.
- `assets/kontrakt-faktur/buf.gen.yaml`: sięgnij, gdy próbujesz `buf generate` z generatorem wbudowanym.
- `assets/graphql/schemat-introspekcji.json`: sięgnij, gdy próbujesz wejście GraphQL; schemat z typem `Faktura`.
- `assets/graphql/faktura.graphql`: sięgnij, gdy próbujesz wejście GraphQL; zapytanie `PobierzFakture`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `SKILL.md`
