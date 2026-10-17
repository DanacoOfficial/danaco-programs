---
name: hurl
description: "Testuje API HTTP i strony z czytelnych plików tekstowych .hurl (Hurl 8.0.1, libcurl): sekwencje żądań z asercjami statusu, nagłówków, JSONPath, XPath, sum SHA-256, certyfikatu i czasu odpowiedzi; przechwytywanie tokenów i identyfikatorów między wpisami, sekrety maskowane w logach i raportach, ponawianie dla zadań asynchronicznych, pliki uruchamiane równolegle, raporty JUnit, HTML i JSON, kody wyjścia dla CI, szkielet testów z OpenAPI w paczce. Używaj zawsze, gdy trzeba przetestować kontrakt REST bez pisania kodu, udokumentować API wykonywalnym plikiem, sprawdzić wdrożenie lub witrynę po publikacji, zamienić polecenia curl w testy albo zdiagnozować „Assert failure”, „Undefined variable”, „Filter error” — także gdy użytkownik nie wymienia Hurl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie hurl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1023
  program: hurl
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "8.0.1"
---

# hurl — testy API jako pliki tekstowe

Plik `.hurl` to sekwencja wpisów: żądanie (`POST {{baza}}/api/klienci` + nagłówki + ciało),
oczekiwany status (`HTTP 201`), `[Captures]` przenoszące wartości do kolejnych wpisów i `[Asserts]`.
Ten sam plik jest dokumentacją kontraktu i testem. Formatowanie i konwersję plików robi `hurlfmt`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hurl` → `/danaco-nexus/danaco-programs/bin/hurl` |
| wersja | 8.0.1 (libcurl 8.18.0, OpenSSL 3.5.5, HTTP/2) |
| kody wyjścia | 0 zielono, 1 zła opcja, 2 składnia pliku, 3 wykonanie (połączenie, `Undefined variable`, `Filter error`), 4 asercja |
| testy | tylko na serwerach lokalnych (127.0.0.1) albo stagingu; zmieniające dane nigdy na produkcji |

## Najważniejsze opcje (z `hurl --help`)

| Opcja | Znaczenie |
|---|---|
| `--test` | tryb testów: podsumowanie, pliki równolegle (`--jobs N`); bez niego wypisuje treść ostatniej odpowiedzi |
| `--variable N=W`, `--variables-file PLIK` | zmienne `{{N}}` |
| `--secret N=W`, `--secrets-file PLIK` | zmienne maskowane jako `***` w logach i raportach |
| `--file-root KATALOG` | katalog plików dla `file,…` w ciałach i `[Multipart]` |
| `--report-junit PLIK`, `--report-html KAT`, `--report-json KAT` | raporty CI |
| `--continue-on-error` | wykonaj wszystkie wpisy mimo porażek |
| `--error-format long` | pełna odpowiedź i polecenie curl przy porażce |
| `--from-entry N`, `--to-entry N`, `--very-verbose` | diagnoza jednego wpisu |
| `--retry N`, `--retry-interval ms` | ponawianie (też `[Options]` we wpisie) |
| `--jobs N` | równoległość plików w `--test` |

Składnia wpisu, zapytania i predykaty: `references/skladnia-i-asercje.md`.

## Przepisy

`assets/testy/` to zestaw kontraktu dla API klientów: logowanie, cykl CRUD z ETag/304 i walidacją
422, lista ze stronicowaniem, przesłanie pliku z sumą SHA-256 i przekierowanie. API uruchamia
`scripts/serwer-api.py PORT` (127.0.0.1), a `scripts/przygotuj-przyklad.sh` zapisuje zmienne,
sekret i plik do przesłania. `scripts/kontrola-api.sh` startuje serwer, czeka na gotowość, uruchamia
testy, streszcza porażki i zawsze zatrzymuje serwer.

### Kontrola: zielony zestaw kontraktu

```bash przepis
P=$(sh "$SKILL_DIR/scripts/przygotuj-przyklad.sh" d)
bash "$SKILL_DIR/scripts/kontrola-api.sh" "$SKILL_DIR/assets/testy" --env d/lokalne.env --sekrety d/sekrety.env --root d --serwer "python3 $SKILL_DIR/scripts/serwer-api.py $P" --zdrowie "http://127.0.0.1:$P/zdrowie" --wyniki w; echo "kod=$?"
ls w
# oczekiwane: KONTROLA API: pliki=4 zielone=4 czerwone=0 żądania=22 kod_hurl=0
# oczekiwane: kod=0
# oczekiwane: junit.xml
```

### Testy łapią usterki

```bash przepis
P=$(sh "$SKILL_DIR/scripts/przygotuj-przyklad.sh" d)
bash "$SKILL_DIR/scripts/kontrola-api.sh" "$SKILL_DIR/assets/testy" --env d/lokalne.env --sekrety d/sekrety.env --root d --serwer "env BLAD_ROZMIAR=1 BLAD_UPLOAD=1 python3 $SKILL_DIR/scripts/serwer-api.py $P" --zdrowie "http://127.0.0.1:$P/zdrowie" --wyniki w || echo "kod=$?"
# oczekiwane: zielone=2 czerwone=2
# oczekiwane: jsonpath "$.rozmiar" == 2
# oczekiwane: otrzymano integer <34> | oczekiwano integer <35>
# oczekiwane: kod=4
```

Zanim zaufasz zestawowi, uruchom go na wersji z celową usterką: tu serwer ignoruje rozmiar strony
i obcina koniec przesłanego pliku — asercje `count <= 2`, `bajty` i `sha256` to wykrywają.

### Sekret nie trafia do raportów

```bash przepis
P=$(sh "$SKILL_DIR/scripts/przygotuj-przyklad.sh" d)
bash "$SKILL_DIR/scripts/kontrola-api.sh" "$SKILL_DIR/assets/testy" --env d/lokalne.env --sekrety d/sekrety.env --root d --serwer "python3 $SKILL_DIR/scripts/serwer-api.py $P" --zdrowie "http://127.0.0.1:$P/zdrowie" --wyniki w > /dev/null
echo "trafienia=$(grep -rl 'Tajne-Haslo-1' w | wc -l)"
stat -c '%a' d/sekrety.env
# oczekiwane: trafienia=0
# oczekiwane: 600
```

Hasło przekazane `--secrets-file` i token przechwycony z `redact` są w logach i raportach `***`.

### Jeden plik wprost i raport JUnit

```bash przepis
P=$(sh "$SKILL_DIR/scripts/przygotuj-przyklad.sh" d)
python3 "$SKILL_DIR/scripts/serwer-api.py" "$P" > serwer.log 2>&1 & S=$!; trap 'kill $S' EXIT
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$P/zdrowie')" 2>/dev/null; do sleep 0.1; done
hurl --test --variables-file d/lokalne.env --secrets-file d/sekrety.env --report-junit junit.xml "$SKILL_DIR/assets/testy/01-logowanie.hurl" > wynik.txt 2>&1
grep -E 'Executed files|Failed files' wynik.txt
grep -o '<testsuite [^>]*>' junit.xml
# oczekiwane: Executed files:    1
# oczekiwane: Failed files:      0
# oczekiwane: <testsuite tests="1" errors="0" failures="0">
```

### Szkielet testów z OpenAPI

```bash przepis
python3 "$SKILL_DIR/scripts/szkielet-z-openapi.py" "$SKILL_DIR/assets/openapi-probne.yaml" --wyjscie szkielet.hurl
grep -c '^HTTP' szkielet.hurl
hurlfmt --check szkielet.hurl; echo "format=$?"
# oczekiwane: zapisano szkielet.hurl: 5 operacji
# oczekiwane: 5
# oczekiwane: format=0
```

Szkielet ma status, typ treści i pola wymagane z typami — reguły biznesowe, błędy 4xx i przepływy
dopisuje człowiek (`references/projektowanie-testow-api.md`).

### Kontrola publicznej witryny

```bash przepis-bez-uruchomienia
# powód: kieruje żądania do publicznej witryny klienta; próby paczki wykonuje się tylko na 127.0.0.1
hurl --test --continue-on-error --error-format long --variable domena=klient.pl "$SKILL_DIR/assets/witryna.hurl"
```

`assets/witryna.hurl` sprawdza obietnice wdrożenia: HTTP→HTTPS, certyfikat ważny ponad 14 dni, czas
poniżej 2 s, tytuł i `lang`, HSTS, `nosniff`, prawdziwe 404, `robots.txt`. Tylko żądania GET,
nie częściej niż co kilka minut.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| brak podsumowania, wypisana treść odpowiedzi | uruchomienie bez `--test` | `hurl --test` |
| `Undefined variable` (kod 3) | zmienna z `[Captures]` wcześniejszego wpisu przy `--from-entry` albo brak `--variable` | podaj zmienną ręcznie, sprawdź plik zmiennych |
| testy przechodzą pojedynczo, padają razem | pliki idą równolegle i dzielą dane | każdy plik loguje się sam, tworzy własne dane, asertuje relacje (`count <= 2`) |
| `count` na obiekcie daje błąd | `count` działa na kolekcji | `jsonpath "$.errors.*" count == 3` |
| hasło w raporcie | zwykła `--variable` | `--secret`/`--secrets-file`, przechwycenia z `redact` |
| test asynchroniczny z `sleep` jest kruchy | czekanie na czas | `[Options] retry` z asercją stanu końcowego |
| `Filter error` | filtr na złym typie | sprawdź typ wartości (`references/skladnia-i-asercje.md`) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/skladnia-i-asercje.md](references/skladnia-i-asercje.md) | gdy piszesz plik .hurl i potrzebujesz dokładnej składni, zapytań, filtrów, predykatów |
| [references/projektowanie-testow-api.md](references/projektowanie-testow-api.md) | gdy projektujesz zestaw testów kontraktu: co sprawdzać, podział plików, przepływy, środowiska |
| [references/ci-i-diagnoza.md](references/ci-i-diagnoza.md) | gdy wpinasz testy w CI, czytasz kody i raporty albo diagnozujesz czerwony test |
| [scripts/kontrola-api.sh](scripts/kontrola-api.sh) | gdy uruchamiasz zestaw z serwerem testowym i chcesz streszczenia porażek |
| [scripts/serwer-api.py](scripts/serwer-api.py) | gdy potrzebujesz lokalnego API do prób (z usterkami `BLAD_ROZMIAR`, `BLAD_UPLOAD`) |
| [scripts/przygotuj-przyklad.sh](scripts/przygotuj-przyklad.sh) | gdy przygotowujesz zmienne, sekret i plik do uruchomienia zestawu z `assets/testy` |
| [scripts/szkielet-z-openapi.py](scripts/szkielet-z-openapi.py) | gdy zaczynasz testy od specyfikacji OpenAPI |
| [assets/testy/01-logowanie.hurl](assets/testy/01-logowanie.hurl) | gdy piszesz testy logowania: token z `redact`, błędne hasło 401 problem+json, brak tokenu |
| [assets/testy/02-klienci-crud.hurl](assets/testy/02-klienci-crud.hurl) | gdy testujesz pełny cykl zasobu: 201 z `Location`, ETag i 304, walidacja 422, 204 i 404 |
| [assets/testy/03-kontrakt-listy.hurl](assets/testy/03-kontrakt-listy.hurl) | gdy testujesz listę ze stronicowaniem przy równoległych plikach (asercje relacji) |
| [assets/testy/04-zalacznik-i-przekierowanie.hurl](assets/testy/04-zalacznik-i-przekierowanie.hurl) | gdy testujesz przesyłanie pliku z sumą SHA-256 albo przekierowania |
| [assets/openapi-probne.yaml](assets/openapi-probne.yaml) | przykładowa specyfikacja do generatora szkieletu |
| [assets/witryna.hurl](assets/witryna.hurl) | wzór kontroli publicznej witryny po wdrożeniu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hurl` · danaco-id-1023 · plik `SKILL.md`
