---
skill: hurl
danaco-id: danaco-id-1023
program: hurl
plik: references/projektowanie-testow-api.md
temat: "Co testować w endpointcie, równoległość plików, przepływy, zadania asynchroniczne, środowiska, od OpenAPI do testów"
---

# Projektowanie testów API – co sprawdzać i jak organizować

Kiedy czytać ten plik: gdy projektujesz zestaw testów kontraktu API: listę asercji na endpoint, podział na pliki, przepływy z przechwytywaniem, odpytywanie zadań asynchronicznych, zmienne środowisk i sekrety, szkielet z OpenAPI.

## 1. Lista kontrolna kontraktu jednego endpointu

| Obszar | Asercje | Przykład w `assets/testy` |
|---|---|---|
| Status | dokładny kod (201 przy tworzeniu, 204 przy usuwaniu, 422 przy walidacji) | `02-klienci-crud.hurl` |
| Typ treści | `header "Content-Type" startsWith "application/json"`; błędy `application/problem+json` | wszystkie pliki |
| Kształt | `exists`/typy (`isString`, `isInteger`, `isIsoDate`) dla pól wymaganych | `03-kontrakt-listy.hurl` |
| Wartości | dokładne wartości dla danych, które test sam utworzył (normalizacja, przycięcie spacji) | `"nazwa" == "Hurtownia Zażółć sp. z o.o."` (wysłano ze spacjami) |
| Błędy | 401 bez tokenu, 401 przy złym haśle (bez tokenu w treści!), 404, 422 z listą pól | `01-logowanie.hurl` |
| Nagłówki | `Location` po 201, `ETag` + 304 dla `If-None-Match`, `Cache-Control`, `X-Content-Type-Options` | `02-klienci-crud.hurl` |
| Integralność | `sha256`/`bytes` przesłanego pliku | `04-zalacznik…` wykrył obcinanie `\n` (`BLAD_UPLOAD=1`) |
| Stronicowanie | `rozmiar` respektowany (`count <= rozmiar`), `razem` ≥ utworzonych | wykrył ignorowanie rozmiaru (`BLAD_ROZMIAR=1`) |
| Czas | `duration < 500` – próg luźny (współdzielony serwer), to alarm, nie benchmark | `03-kontrakt-listy.hurl` |

Reguła: każdy wpis odpowiada na pytanie „jaką obietnicę API składa klientowi?”. Wpis bez asercji poza
statusem to zwykle za mało (status 200 z pustą listą też jest 200).

## 2. Niezależność plików (Hurl `--test` uruchamia pliki RÓWNOLEGLE)

- Każdy plik loguje się sam i tworzy własne dane – nie zakładaj kolejności plików.
- Nie asertuj liczności globalnej (`razem == 3`), gdy inne pliki tworzą rekordy równolegle; asertuj
  relacje (`>= 3`, `count <= rozmiar`) i rekordy, które sam utworzyłeś (przechwycone `id`).
- Unikalne dane: `{{newUuid}}` w e-mailach/nazwach, sprzątanie przez `DELETE` na końcu pliku.
- Wpisy w JEDNYM pliku wykonują się po kolei – tam układaj przepływy (zaloguj → utwórz → zmień → usuń).

## 3. Przepływy i zadania asynchroniczne

```
POST {{baza}}/api/eksport
HTTP 202
[Captures]
zadanie: header "Location"

GET {{baza}}{{zadanie}}
[Options]
retry: 20
retry-interval: 500
HTTP 200
[Asserts]
jsonpath "$.stan" == "gotowy"
```
`retry` powtarza wpis aż WSZYSTKIE asercje przejdą (sprawdzone: gotowe po 3. odpytaniu, 3 żądania
w ~200 ms przy `retry-interval: 100`). To zastępuje pętle `sleep` w skryptach.

## 4. Środowiska i sekrety

```
srodowiska/lokalne.env      baza=http://127.0.0.1:19010   login=jan@example.pl
srodowiska/staging.env      baza=https://staging.klient.pl login=test@klient.pl
sekrety.env (poza repo!)    haslo=…
```
`hurl --test --variables-file srodowiska/staging.env --secrets-file sekrety.env testy/`.
Sekrety tylko przez `--secret`/`--secrets-file` (maskowane), tokeny przechwycone z `redact`.
Testy, które modyfikują dane, NIE na produkcji – tam tylko `03-kontrola-witryny` (odczyt).

## 5. Organizacja katalogu

```
api-testy/
  testy/01-logowanie.hurl  02-klienci-crud.hurl  03-kontrakt-listy.hurl  04-zalaczniki.hurl
  srodowiska/*.env
  dane/                     # pliki do [Multipart], --file-root dane
  openapi.yaml              # źródło szkieletu (scripts/szkielet-z-openapi.py)
```
Numeracja plików ułatwia czytanie raportu; podział wg zasobu pozwala uruchomić część
(`hurl --test testy/02-*.hurl`).

## 6. Od specyfikacji do testów

1. `spectral lint openapi.yaml` – sama specyfikacja poprawna.
2. `$SKILL_DIR/scripts/szkielet-z-openapi.py openapi.yaml --wyjscie testy/00-szkielet.hurl` – status, typ, pola wymagane.
3. Uzupełnij: logowanie i `[Captures]`, wartości biznesowe, przypadki błędów z komentarzy `# DO UZUPEŁNIENIA` w szkielecie.
4. Szeroko i automatycznie: `schemathesis` (fuzzing z OpenAPI) – Hurl dla
   ścieżek biznesowych, schemathesis dla przypadków brzegowych schematu.

## 7. Czego Hurl nie robi dobrze

Pętle po danych, warunki, generowanie setek wariantów – pytest + httpx albo vitest + fetch;
obciążenie – `k6` (Hurl `--repeat`/`--jobs` to nie test wydajności); UI – `playwright`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hurl` · danaco-id-1023 · plik `references/projektowanie-testow-api.md`
