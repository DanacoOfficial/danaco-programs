---
name: hurl
description: "Pakiet kompetencji: testy API HTTP jako czytelne pliki tekstowe .hurl (hurl 8.0.1 na serwerze Danaco Nexus) – kontrakt REST (status, typ, kształt i wartości JSON, problem+json, ETag/304, stronicowanie, przesyłanie plików z sumą SHA-256), przepływy z przechwytywaniem tokenów, odpytywanie zadań asynchronicznych (retry), sekrety maskowane (--secret, redact), środowiska w plikach .env, bramka CI z raportami JUnit/HTML/JSON i kodami wyjścia, szkielet testów generowany z OpenAPI, kontrola publicznej witryny (HTTPS, certyfikat, HSTS, prawdziwe 404). Użyj, gdy trzeba przetestować API klienta bez pisania kodu, udokumentować kontrakt wykonywalnym plikiem, sprawdzić wdrożenie lub stronę po publikacji, przenieść polecenia curl do testów albo zdiagnozować „Undefined variable”, „Filter error”, „Assert failure”. Obciążenie – k6; interfejs w przeglądarce – playwright."
---

# Hurl – testy API jako pliki tekstowe

Hurl (Rust na libcurl) wykonuje sekwencje żądań HTTP opisane w plikach `.hurl` i sprawdza odpowiedzi.
Plik jest jednocześnie dokumentacją kontraktu i testem: `POST url` + JSON + `HTTP 201` + `[Asserts]`.
Na Nexusie: `hurl` i `hurlfmt` 8.0.1 (`/danaco-nexus/danaco-programs/bin`), HTTP/2, TLS, sieć zewnętrzna przez pośrednika.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Kontrakt REST/JSON: statusy, pola, błędy, nagłówki, przepływy | **hurl** |
| Kontrola wdrożenia / strony publicznej (HTTPS, certyfikat, nagłówki, 404) | **hurl** (`examples/03`) |
| Dokumentacja API „do uruchomienia” dla klienta | **hurl** |
| Szeroki fuzzing ze schematu OpenAPI | `schemathesis` (`python-jakosc`) |
| Lint samej specyfikacji OpenAPI | `spectral` |
| Wydajność, progi p95 pod obciążeniem | `k6` |
| Logika testowa z pętlami/warunkami, setki wariantów | pytest + httpx, vitest + fetch |
| Przepływ w przeglądarce (JS, formularze) | `playwright` |
| Jedno zapytanie „zobaczyć, co zwraca” | `curl` albo `hurl plik.hurl` bez `--test` |

## 2. Model mentalny specjalisty

1. **Każdy wpis = obietnica API wobec klienta.** Status to za mało: 200 z pustą listą też jest 200.
   Sprawdzaj typ treści, kształt, wartości danych, które sam utworzyłeś, i nagłówki znaczące
   (`Location`, `ETag`, `Cache-Control`).
2. **Błędy są częścią kontraktu.** 401 bez tokenu, 401 przy złym haśle bez tokenu w treści, 404,
   422 z listą pól w `application/problem+json` – testuj je tak samo dokładnie jak ścieżkę szczęśliwą.
3. **Pliki równoległe, wpisy sekwencyjne.** `--test` puszcza pliki równolegle: każdy plik loguje się
   sam, tworzy własne dane, asertuje relacje (`count <= rozmiar`), nie globalne liczności.
   Przepływ (zaloguj → utwórz → zmień → usuń) układasz w jednym pliku.
4. **Integralność bajtów, nie tylko „201”.** `sha256`/`bytes` na przesłanym pliku złapały w przykładzie
   realny błąd obcinania końca pliku.
5. **Sekrety nigdy w pliku i logu.** `--secret`/`--secrets-file`, przechwycenia z `redact` – w raportach `***`.
6. **Asynchroniczność przez `retry`, nie `sleep`.** Wpis z `[Options] retry` odpytuje do spełnienia asercji.

## 3. Środowisko Nexusa (sprawdzone 01.10.2026)

- `hurl --version` → 8.0.1 (libcurl 8.18.0, OpenSSL 3.5.5, HTTP2); `hurlfmt` 8.0.1.
- Serwery testowe tylko na 127.0.0.1 i portach z przydziału; `scripts/bramka-api.sh` startuje
  i zatrzymuje serwer po PID (`trap`), czeka na `--zdrowie`.
- Sieć zewnętrzna działa (https://example.com, github.com – 46–270 ms); testy modyfikujące dane
  tylko na lokalnych/stagingowych instancjach.
- Kody wyjścia: 0 ok, 1 opcja, 2 składnia, 3 wykonanie (połączenie, `Undefined variable`,
  `Filter error`), 4 asercja; `hurlfmt --check`: 3 = „would reformat”.

## 4. Przepisy

### A. Testy kontraktu dla istniejącego API
1. Zbierz źródła prawdy: OpenAPI, dokumentacja, zgłoszenie. Jeśli jest OpenAPI –
   `scripts/szkielet-z-openapi.py openapi.yaml --wyjscie testy/00-szkielet.hurl` (start, nie wynik).
2. Plik na obszar: `01-logowanie`, `02-<zasób>-crud`, `03-kontrakt-listy`, `04-pliki`… Każdy zaczyna się
   logowaniem (`[Captures] token: jsonpath "$.token" redact`).
3. Dla każdego endpointu lista z `references/projektowanie-testow-api.md` §1: status, typ, kształt,
   wartości, błędy, nagłówki, integralność, stronicowanie, luźny `duration`.
4. Zmienne środowiska w `srodowiska/*.env`, hasła w osobnym pliku sekretów (poza repozytorium, `chmod 600`).
5. `hurlfmt --check testy/*.hurl`, potem `scripts/bramka-api.sh testy --env … --sekrety … [--serwer … --zdrowie …]`.
6. **Sprawdź zęby:** uruchom na wersji z celową usterką (przykład 01: flagi `BLAD_ROZMIAR`,
   `BLAD_UPLOAD` → 4 czerwone asercje, kod 4). Bez tego nie wiesz, czy asercje coś łapią.

### B. Przepływ wieloetapowy / zadanie asynchroniczne
W jednym pliku: `[Captures]` przenosi `token`, `id`, `Location`, `ETag` do kolejnych wpisów;
na zadanie długie: wpis z `[Options] retry: 20` i `retry-interval: 500` asertujący stan końcowy
(`references/projektowanie-testow-api.md` §3).

### C. Kontrola witryny po wdrożeniu / cyklicznie
`hurl --test --continue-on-error --variable domena=klient.pl examples/03-kontrola-witryny/witryna.hurl`
– HTTP→HTTPS, certyfikat > 14 dni, czas, tytuł i `lang`, HSTS, `nosniff`, prawdziwe 404, `robots.txt`.
Dostosuj obietnice do klienta (np. przekierowania jak na gov.pl) i podłącz do harmonogramu CI.

### D. Z przeglądarki/curl do testu
„Copy as cURL” z narzędzi przeglądarki → `hurlfmt --in curl polecenia.txt > nowy.hurl` → dopisz
`HTTP …` i `[Asserts]`, zamień tokeny na zmienne/sekrety.

### E. Diagnoza czerwonego testu
`--error-format long` (pełna odpowiedź + curl), `--from-entry N --to-entry N --very-verbose`
(zmienne z wcześniejszych `[Captures]` podaj ręcznie), tabela przyczyn: `references/ci-i-diagnoza.md` §3.

## 5. Kryteria jakości efektu

- Każdy endpoint objęty testem ma: ścieżkę szczęśliwą z asercjami kształtu i wartości + co najmniej
  jeden przypadek błędu (401/404/422) z asercją formatu błędu.
- Testy przechodzą przy `--jobs 4` wielokrotnie (niezależne dane); `hurlfmt --check` czysty.
- Celowa usterka w API wykryta (opis, który plik:linia ją złapał).
- Zero sekretów w plikach, logach i raportach (`grep -r` hasła w `wyniki/` = 0).
- Progi `duration` luźne (alarm), wydajność mierzona osobno w `k6`.
- Raport JUnit/HTML zachowany jako artefakt; wynik w raporcie: pliki, żądania, czas, kod.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Wynik `bramka-api.sh`/`hurl --test` z tego przebiegu (pliki, żądania, czas, kod wyjścia).
- [ ] Przypadki błędów i nagłówki sprawdzone, nie tylko statusy 2xx.
- [ ] Test usterki: co zepsuto, które asercje się zaczerwieniły.
- [ ] `--secret`/`redact` dla haseł i tokenów; pliki sekretów poza repozytorium.
- [ ] `hurlfmt --check` = 0.
- [ ] Serwery testowe zatrzymane (porty wolne: `ss -ltn | grep PORT`), pliki prób usunięte `rm -r`.

## 7. Łańcuchy z innymi programami katalogu

- **Specyfikacja → testy:** `spectral` (lint OpenAPI) → `scripts/szkielet-z-openapi.py` → **hurl** →
  `schemathesis` (fuzzing schematu).
- **Bramka backendu:** testy jednostkowe (`vitest`/pytest) → **hurl** (kontrakt) → `k6` (obciążenie
  z progami) → `zap` (skan bezpieczeństwa DAST).
- **Frontend:** `playwright` może przygotować dane przez API (`request`), ale kontrakt API trzymaj w hurl.
- **Po wdrożeniu:** **hurl** `witryna.hurl` + `lhci`/`lighthouse` (wydajność) + `pa11y` (WCAG) +
  `testssl-sh` (pełny audyt TLS).
- **Dane testowe:** `faker` (realistyczne dane PL), `jq` (obróbka `report.json`).

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Sekcje wpisu, ciała, zmienne i sekrety, zapytania, filtry, predykaty, konwersje curl | `references/skladnia-i-asercje.md` |
| Co testować w endpointcie, równoległość plików, przepływy, async, środowiska, od OpenAPI do testów | `references/projektowanie-testow-api.md` |
| Kody wyjścia, polecenie CI, raporty, diagnoza porażek, monitoring | `references/ci-i-diagnoza.md` |
| Bramka z serwerem i podsumowaniem porażek | `scripts/bramka-api.sh KATALOG [--env E] [--sekrety S] [--serwer CMD --zdrowie URL] [--root D] [--jobs N] [--wyniki W]` |
| Szkielet testów z OpenAPI | `python3 scripts/szkielet-z-openapi.py openapi.yaml [--wyjscie plik.hurl] [--token-zmienna token]` |
| Wzorcowy zestaw kontraktu + API z usterkami do sprawdzenia testów | `examples/01-api-klienci/` |
| OpenAPI → szkielet → uzupełnienie | `examples/02-szkielet-z-openapi/` |
| Kontrola publicznej witryny | `examples/03-kontrola-witryny/` |

Licencja: Apache 2.0 (hurl, hurlfmt) – bez ograniczeń komercyjnych; pliki `.hurl` są własnością projektu.
