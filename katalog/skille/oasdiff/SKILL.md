---
name: oasdiff
description: "Porównuje dwie wersje specyfikacji OpenAPI 3.x (pliki, adresy URL albo wersje z gita) i wykrywa zmiany łamiące zgodność wsteczną, tworzy dziennik zmian API i waliduje pojedynczą specyfikację (oasdiff 1.33). Używaj zawsze, gdy pada „czy ta zmiana API coś zepsuje”, „breaking changes”, „kontrola zgodności API w CI”, „changelog API”, „porównaj openapi.yaml z main”, „zwaliduj specyfikację OpenAPI”, także gdy użytkownik nie wymienia oasdiff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/oasdiff); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0806
  program: oasdiff
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.33.0"
---

# oasdiff — zgodność wsteczna specyfikacji OpenAPI

Program w Go (pojedyncza binarka w `/danaco-nexus/danaco-programs/kod/oasdiff`), działa offline
i nie pisze niczego poza standardowym wyjściem. Odpowiada na jedno pytanie, którego nie rozstrzyga
lint stylu: **czy klient napisany pod starą specyfikację przestanie działać z nową**.

## Kiedy który podprogram

| Zadanie | Polecenie |
|---|---|
| kontrola w CI: zmiany łamiące, kod 1 przy błędzie | `oasdiff breaking stara nowa --fail-on ERR` |
| dziennik zmian dla ludzi (wszystkie zmiany z poziomem) | `oasdiff changelog stara nowa -f markdown` |
| pełna różnica strukturalna (do dalszej obróbki) | `oasdiff diff stara nowa -f yaml` |
| liczby zmian (ile ścieżek usunięto, zmieniono) | `oasdiff summary stara nowa` |
| poprawność jednego pliku względem OpenAPI 3.x | `oasdiff validate openapi.yaml` |
| lista reguł, które oasdiff sprawdza | `oasdiff checks` |

`stara` i `nowa` mogą być plikiem, adresem URL, wersją z gita (`main:openapi.yaml`, `HEAD:api/openapi.yaml`)
albo `-` (standardowe wejście). Zapis z gita jest najwygodniejszy w CI: nie trzeba wyciągać starej
wersji do pliku.

## Przepisy

Zmiany łamiące między dwiema wersjami: parametr stał się wymagany, ścieżka zniknęła bez
oznaczenia jako przestarzała. Bez `--fail-on ERR` kod wyjścia byłby 0, więc flaga jest obowiązkowa
w każdej kontroli.

```bash przepis
bash "$SKILL_DIR/scripts/specyfikacje-przykladowe.sh"
oasdiff breaking stara.yaml nowa.yaml --fail-on ERR -f singleline && kod=0 || kod=$?
echo "kod wyjścia: $kod"
# oczekiwane: request-parameter-became-required
# oczekiwane: api-path-removed-without-deprecation
# oczekiwane: kod wyjścia: 1
```

Porównanie z wersją zatwierdzoną w gicie (tak wygląda krok CI w repozytorium usługi) oraz
świadome przyjęcie jednej zmiany plikiem wyjątków `--err-ignore` (wiersz: metoda, ścieżka i tekst
komunikatu):

```bash przepis
bash "$SKILL_DIR/scripts/specyfikacje-przykladowe.sh"
git init -q repo && cp stara.yaml repo/openapi.yaml
git -C repo add openapi.yaml && git -C repo -c user.email=ci@danaco.pl -c user.name=ci commit -qm v1
cp nowa.yaml repo/openapi.yaml && cd repo
printf 'GET /faktury/{id} api path removed without deprecation\n' > ../wyjatki.txt
oasdiff breaking HEAD:openapi.yaml openapi.yaml --err-ignore ../wyjatki.txt -f singleline
# oczekiwane: 1 changes: 1 error
# oczekiwane: request-parameter-became-required
```

Dziennik zmian w Markdown (opis wydania, komentarz w PR) i walidacja pojedynczego pliku —
specyfikacja bez `info.version` jest odrzucana kodem 1:

```bash przepis
bash "$SKILL_DIR/scripts/specyfikacje-przykladowe.sh"
oasdiff changelog stara.yaml nowa.yaml -f markdown
oasdiff validate stara.yaml
printf 'openapi: 3.1.0\ninfo: {title: X}\npaths: {}\n' > bez-wersji.yaml
oasdiff validate bez-wersji.yaml || echo "walidacja: kod $?"
# oczekiwane: # API Changelog 1.0.0 vs. 2.0.0
# oczekiwane: removed the optional property `items/kwota`
# oczekiwane: No findings detected
# oczekiwane: info-version-required
# oczekiwane: walidacja: kod 1
```

## Jak czytać wynik

- Poziomy: `error` (łamie klientów), `warning` (może złamać, np. usunięcie opcjonalnego pola
  odpowiedzi w `changelog`), `info`. `breaking` pokazuje `error` i `warning`, `changelog` wszystko.
- Formaty `-f`: `text` (domyślny), `singleline` (jeden wiersz na zmianę — do grep), `json`
  (pole `id` to identyfikator reguły, `baseSource`/`revisionSource` wskazują wiersz w pliku),
  `markdown`, `html`, `junit` (raport testów w CI), `githubactions` (adnotacje w PR).
- Kody wyjścia: `0` — brak zmian na poziomie `--fail-on` (albo flaga pominięta), `1` — są zmiany
  łamiące, `102` — nie udało się wczytać pliku (zła ścieżka, uszkodzony YAML). W skrypcie odróżniaj
  `102` od `1`, bo `102` to awaria kontroli, nie wynik.

## Jak poprawnie wycofać endpoint

Usunięcie ścieżki bez wcześniejszego `deprecated: true` to `api-path-removed-without-deprecation`.
Właściwa kolejność: wersja N oznacza operację `deprecated: true` i `x-sunset: 'RRRR-MM-DD'`
(data w przyszłości — data przeszła daje `api-sunset-date-too-small`), wersja N+1 po tej dacie
usuwa ścieżkę. Minimalny odstęp wymuszają `--deprecation-days-stable` i `--deprecation-days-beta`.

## Pułapki

- **Kod 0 bez `--fail-on`** — `oasdiff breaking` bez tej flagi zawsze kończy się sukcesem;
  kontrola „przechodzi” mimo błędów.
- **Kolejność argumentów**: najpierw baza (stara), potem rewizja (nowa). Odwrócenie zamienia
  „dodano wymagany parametr” w „usunięto parametr” i daje fałszywy wynik.
- **Zewnętrzne `$ref`** są domyślnie pobierane (`--allow-external-refs` = true). Przy specyfikacji
  z nieznanego źródła wyłącz je: `--allow-external-refs=false` (ochrona przed SSRF).
- **Porównanie 3.0 z 3.1** daje szum (różny zapis `nullable`/`type`); dodaj `--auto-upgrade`.
- **Wspólne parametry na poziomie ścieżki** i `allOf` porównuj z `--flatten-params` oraz
  `--flatten-allof`, jeśli zespół przenosi parametry między poziomami.
- **`--open` wysyła specyfikację do oasdiff.com** — nie używaj go z kodem klientów (poufność).
- Język komunikatów `-l` nie obejmuje polskiego (en, ru, pt-br, es); raport dla klienta pisz
  z wyjścia `json`.

## Powiązane programy

- `spectral` — styl i reguły jakości jednej specyfikacji (nazwy, opisy, kody błędów); oasdiff
  porównuje dwie wersje. W CI uruchamiaj oba.
- `openapi-generator`, `kiota` — klienci i serwery generowani ze specyfikacji; oasdiff mówi, czy
  wygenerowany klient starej wersji nadal zadziała.
- `schemathesis` — testy działającego API na podstawie specyfikacji.
- `buf breaking` — to samo zadanie dla kontraktów protobuf/gRPC.

## Pliki paczki

- `scripts/specyfikacje-przykladowe.sh` — tworzy w bieżącym katalogu `stara.yaml` i `nowa.yaml`
  (API faktur w dwóch wersjach ze zmianami łamiącymi); używaj do szybkiej próby i w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oasdiff` · danaco-id-0806 · plik `SKILL.md`
