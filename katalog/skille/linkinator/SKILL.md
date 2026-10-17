---
name: linkinator
description: "linkinator 8.1 wykrywa zepsute odnośniki (404, 5xx, błędy połączenia), brakujące obrazy, nieistniejące kotwice, zepsute adresy w CSS i pętle przekierowań w zbudowanej stronie na dysku, pod adresem URL albo w mapie witryny, rekurencyjnie, z wyjściem CSV lub JSON i kodem 1 przy zepsutych linkach. Sięgaj po ten skill przed publikacją strony, po migracji i zmianie adresów, po przebudowie serwisu, przy raporcie zepsutych linków dla klienta i w CI, także gdy użytkownik mówi tylko, że linki mają działać. Szybkie sprawdzanie plików HTML i Markdown w repozytorium z trybem offline to lychee, poprawność kodu HTML to vnu, dostępność to pa11y."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1090
  program: linkinator
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "8.1.0"
---

# linkinator

Linkinator obchodzi stronę jak robot: otwiera adres startowy, wyciąga linki, obrazy, skrypty i style, sprawdza każdy i z `--recurse` schodzi do podstron tej samej domeny. Dla katalogu na dysku uruchamia własny serwer statyczny, więc działa na zbudowanym `dist/` bez wdrożenia. Wynik to lista adresów ze statusem i stroną nadrzędną (`parent`), a kod 1 oznacza co najmniej jeden zepsuty link.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `linkinator` → `/danaco-nexus/danaco-programs/bin/linkinator`, wersja 8.1.0 |
| tempo | strona z 14 linkami lokalnymi i do serwera statusów: ok. 50 ms |
| współbieżność | domyślnie 100 połączeń; na cudzych serwisach obniż `--concurrency` |
| konfiguracja | plik `linkinator.config.json` w bieżącym katalogu albo `--config plik` |

Kiedy co innego: szybkie równoległe sprawdzanie plików HTML i Markdown w repozytorium, tryb offline, kotwice — `lychee`; poprawność HTML — `vnu`; dostępność — `pa11y`; wydajność i SEO — `lighthouse`.

## Przepływ pracy

1. Zbuduj stronę i wskaż katalog wynikowy (`dist/`, `public/`) albo uruchomiony adres. Dla katalogu, w którym linki wskazują bezwzględne ścieżki od korzenia (`/o-nas`), dodaj `--clean-urls`, gdy serwis w produkcji ukrywa rozszerzenia `.html`.
2. Uruchom `scripts/raport-linkow.sh LOKALIZACJA` (rekurencja, JSON, zwięzły raport po stronach nadrzędnych) albo `linkinator LOKALIZACJA --recurse` dla pełnego drzewa.
3. Rozdziel błędy na trzy grupy: własne zepsute linki (do naprawy), zewnętrzne odpowiedzi 403 i 429 od serwisów blokujących boty (do oceny ręcznej lub `--status-code 403:warn`), przekierowania do uporządkowania (`--redirects error`).
4. Do pełnej kontroli dodaj `--check-fragments` (kotwice `#sekcja`) i `--check-css` (adresy w `url()` i `@import`).
5. W CI czytaj kod wyjścia bezpośrednio po poleceniu, nie przez potok (`| head` zwraca kod `head`).

## Przepisy

Strony próbne i serwer odpowiedzi (200, 301, 403, 404) powstają ze skryptu paczki.

### Zepsute linki w zbudowanej stronie

```bash przepis
bash "$SKILL_DIR/scripts/strona-probna.sh" 20894
timeout 90 python3 serwer-statusow.py 20894 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
bash "$SKILL_DIR/scripts/raport-linkow.sh" site || echo "kod=$?"
# oczekiwane: sprawdzono: 14, zepsute: 8, zaliczone: false
# oczekiwane: [404] site/zepsuty.html
# oczekiwane: [403] http://127.0.0.1:20894/zabroniona
# oczekiwane: kod=1
```

Zepsute linki są wymienione osobno dla każdej strony nadrzędnej, dlatego `zepsuty.html` występuje dwa razy: raz z adresu startowego `site`, raz z `site/index.html`. Obraz `logo.png` bez pliku to też zepsuty zasób.

### Kotwice i adresy w CSS

```bash przepis
bash "$SKILL_DIR/scripts/strona-probna.sh" 20895
timeout 90 python3 serwer-statusow.py 20895 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
bash "$SKILL_DIR/scripts/raport-linkow.sh" site --skip 20895 --check-fragments --check-css || echo "kod=$?"
# oczekiwane: sprawdzono: 11, zepsute: 7, zaliczone: false
# oczekiwane: [200] site/o-nas.html#brak-kotwicy
# oczekiwane: [404] site/tlo.png
```

Nieistniejąca kotwica jest oznaczona jako zepsuta mimo statusu 200 strony: stan `BROKEN` w JSON jest ważniejszy niż kod HTTP. `--skip` przyjmuje wyrażenie regularne i pomija serwer statusów.

### Statusy 403 i przekierowania

```bash przepis
bash "$SKILL_DIR/scripts/strona-probna.sh" 20896
timeout 90 python3 serwer-statusow.py 20896 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
linkinator site --recurse --status-code "403:warn" 2>&1 | grep "ERROR:" || true
linkinator site --recurse --redirects error 2>&1 | grep -E "\[301\]|ERROR:" | sort -u || true
# oczekiwane: ERROR: Detected 6 broken links
# oczekiwane: [301] http://127.0.0.1:20896/przeniesiona
# oczekiwane: ERROR: Detected 10 broken links
```

`--status-code "403:warn"` zdejmuje blokady antybotowe z listy zepsutych (8 spada do 6), a `--redirects error` traktuje przekierowanie 301 jako błąd: użyj przy porządkowaniu adresów po migracji. Dostępne akcje: `ok`, `warn`, `skip`, `error`; wzorce `4xx`, `5xx` też działają.

### Adresy bez rozszerzeń

```bash przepis
bash "$SKILL_DIR/scripts/strona-probna.sh" 20897
linkinator czyste --recurse 2>&1 | grep "ERROR:" || true
linkinator czyste --recurse --clean-urls 2>&1 | grep "ERROR:" || true
# oczekiwane: ERROR: Detected 2 broken links
# oczekiwane: ERROR: Detected 1 broken links
```

Strona linkuje `/o-nas` i `/podstrona/`. Bez `--clean-urls` serwer lokalny nie dopasuje `/o-nas` do `o-nas.html` i zgłosi fałszywy błąd; z opcją zostaje tylko prawdziwy zepsuty link `/brak`.

### Konfiguracja w pliku i kontrola w CI

```bash przepis
bash "$SKILL_DIR/scripts/strona-probna.sh" 20898
printf '{"recurse": true, "skip": ["20898"], "format": "json"}\n' > linkinator.config.json
linkinator site --config linkinator.config.json 2>/dev/null | jq -c '[.passed, (.links|length)]' || true
linkinator site/o-nas.html > /dev/null 2>&1; echo "pojedyncza strona: kod=$?"
# oczekiwane: [false,8]
# oczekiwane: pojedyncza strona: kod=0
```

Plik `linkinator.config.json` trzyma stałe ustawienia potoku (`recurse`, `skip`, `format`). Bez `--recurse` kontrolowana jest tylko jedna strona i jej bezpośrednie linki.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sprawdzono mało linków | brak `--recurse` albo start od podstrony zamiast korzenia | `--recurse` i adres katalogu lub korzenia z końcowym `/` |
| zewnętrzne 403 i 429 w raporcie | serwisy blokują boty | `--status-code "403:warn"`, `--skip domena`, `--retry` dla 429 z nagłówkiem retry-after |
| `[0]` zamiast statusu | błąd DNS lub połączenia, nie odpowiedź HTTP | sprawdź domenę i sieć; to inny błąd niż 404 |
| fałszywe 404 dla `/o-nas` | adresy bez rozszerzeń na dysku | `--clean-urls` |
| link do `/katalog/` zgłoszony jako zepsuty | katalog bez `index.html` | `--directory-listing` albo dodaj plik indeksu |
| nieistniejąca kotwica nie jest wykryta | brak `--check-fragments` | dodaj opcję; sprawdza tylko HTML z serwera, nie kotwice dodawane przez JavaScript |
| adresy z `url()` w CSS nie są sprawdzane | domyślnie wyłączone | `--check-css` |
| kod wyjścia zawsze 0 w potoku | potok zwraca kod ostatniego polecenia | czytaj kod bezpośrednio albo `set -o pipefail` |
| zbyt wolna kontrola cudzego serwisu | 100 połączeń naraz obciąża serwer | `--concurrency 5`, `--timeout 10000` |

## Pliki paczki

- `references/opcje.md` — opcje linkinatora z `--help`, pola JSON i CSV; sięgnij, gdy potrzebujesz opcji spoza przepisów albo parsujesz wynik.
- `references/scenariusze-kontroli.md` — kontrola przed publikacją, po migracji, przez mapę witryny, za logowaniem, dla Markdown i obcych serwisów; sięgnij, gdy zadanie wychodzi poza zwykłą kontrolę katalogu.
- `references/raport-i-ci.md` — raport dla klienta, kontrola w CI, interpretacja błędów, łańcuch kontroli przed publikacją; sięgnij, gdy wynik ma trafić do człowieka albo potoku.
- `scripts/strona-probna.sh` — strony próbne `site/` i `czyste/` oraz serwer statusów HTTP.
- `scripts/raport-linkow.sh` — rekurencyjna kontrola z JSON i raportem po stronach nadrzędnych, kod 0, 1 albo 2.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkinator` · danaco-id-1090 · plik `SKILL.md`
