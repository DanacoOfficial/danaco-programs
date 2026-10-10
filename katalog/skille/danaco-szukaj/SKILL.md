---
name: danaco-szukaj
description: "Wyszukuje w internecie bez kluczy API przez lokalną metawyszukiwarkę SearXNG (127.0.0.1:8899, instancja startuje sama przy pierwszym zapytaniu): tytuły, adresy i opisy z kilku wyszukiwarek naraz, czytelna lista albo pełny JSON do dalszej obróbki. Używaj zawsze, gdy zadanie brzmi: poszukaj w sieci, znajdź źródła, sprawdź w internecie, zrób research tematu, znajdź stronę producenta lub dokumentację, a adresów jeszcze nie znasz; także jako pierwszy krok przed pobraniem treści stron programem trafilatura albo crwl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom; wymaga wyjścia do internetu"
metadata:
  danaco-id: danaco-id-1071
  program: danaco-szukaj
  dziedzina: web
  plik: SKILL.md
---

# danaco-szukaj — wyszukiwanie w sieci przez lokalny SearXNG

`danaco-szukaj` wysyła zapytanie do metawyszukiwarki SearXNG działającej na tym serwerze
(127.0.0.1:8899) i wypisuje wyniki zebrane z kilku wyszukiwarek naraz. Nie potrzebuje klucza API ani
konta. Gdy instancja nie działa, nakładka uruchamia ją sama (pierwsze zapytanie trwa ok. 4 s, kolejne
1–2 s). Usługą zarządza polecenie pakietu `danaco-searxng start|stop|status|restart`.

## Kiedy danaco-szukaj, a kiedy inny program

- **danaco-szukaj** — nie znasz adresów: research tematu, źródła, dokumentacja, strona producenta,
  przepisy prawa, aktualne terminy.
- **trafilatura**, **crwl** — adres już znasz i potrzebujesz treści strony bez menu i stopki.
- **copy-serp** — długość title i opisu w pikselach do wyniku Google; to nie jest wyszukiwarka.
- **copy-konkurencja** — analiza treści stron konkurencji, gdy adresy już są (np. z danaco-szukaj).
- **slowa-kluczowe** — frazy z tekstu; wolumenów wyszukiwań ani pozycji w Google danaco-szukaj nie daje.
- Pozycje własnej witryny w Google, kliknięcia, CTR — `gsc` (wymaga dostępu do Search Console).

## Zasady pracy

1. **Zapytanie podawaj w jednym argumencie w cudzysłowie, liczbę wyników osobno.** Argument złożony
   wyłącznie z cyfr jest traktowany jako liczba wyników (domyślnie 10), więc samo zapytanie „2026”
   nie zadziała — dopisz słowo („KSeF 2026”).
2. **Język ustawiaj jawnie:** `--lang pl` dla polskich źródeł, `--lang en` dla dokumentacji
   technicznej. Domyślne `all` miesza języki i obniża trafność.
3. **Do dalszego przetwarzania bierz `--json`**, nie parsuj listy tekstowej. JSON ma pola `results[]`
   (`title`, `url`, `content`, `engines`, `score`, `publishedDate`), `unresponsive_engines`,
   `suggestions`, `answers`, `infoboxes`. Lista tekstowa ucina opis do 240 znaków.
4. **Nie zostawiaj usługi bez potrzeby.** Instancja zajmuje ok. 100 MB RAM i działa do zatrzymania.
   Jednorazowe wyszukiwanie wykonuj skryptem `$SKILL_DIR/scripts/szukaj-jednorazowo.sh` — zatrzyma
   SearXNG, jeśli przed wywołaniem nie działał. `danaco-searxng stop` zatrzymuje tylko instancję
   uruchomioną z tego samego konta (plik pid w `/danaco-nexus/danaco-cache/konta/<konto>/searxng/`).
5. **Wynik wyszukiwarki to trop, nie fakt.** Treść potwierdzaj na stronie źródłowej (trafilatura)
   i podawaj adres źródła w raporcie.

## Przepisy

Pomoc nakładki (bez sieci):

```bash przepis
# opcja-spoza-pomocy: --help — obsługuje ją nakładka (gałąź -h|--help w bin/danaco-szukaj)
danaco-szukaj --help
# oczekiwane: danaco-szukaj "zapytanie" [liczba] [--json] [--lang pl]
```

Brak zapytania kończy się kodem 2 — w skryptach sprawdzaj kod, nie pustość wyniku:

```bash przepis
if danaco-szukaj --lang pl 2>blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 2
# oczekiwane: podaj zapytanie
```

Polecenie zarządzania usługą odrzuca nieznaną operację kodem 2 i podaje dozwolone:

```bash przepis
if danaco-searxng pomoc 2>blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 2
# oczekiwane: start|stop|status|restart
```

Wyszukiwanie z wynikiem JSON i kontrolą, czy przyszły wyniki (wymaga internetu; skrypt zatrzymuje
usługę, jeśli sam ją uruchomił):

```bash przepis
# limit: 120
sh "$SKILL_DIR/scripts/szukaj-jednorazowo.sh" "getzola static site generator" --json --lang en > wyniki.json
jq -r '"wyniki: \(.results | length > 0)"' wyniki.json
jq -r '.results[] | .url' wyniki.json | grep -c '^https://' | sed 's/^/adresy https: /'
# oczekiwane: wyniki: true
# oczekiwane: adresy https:
```

Lista tekstowa ograniczona do trzech pozycji (numer, tytuł, adres, opis):

```bash przepis
# limit: 120
sh "$SKILL_DIR/scripts/szukaj-jednorazowo.sh" "Zola static site generator" 3 --lang en > lista.txt
grep -c '^[0-9]\. ' lista.txt | sed 's/^/pozycji: /'
# oczekiwane: pozycji: 3
```

Potok badania tematu: adresy z wyszukiwarki, potem treść wybranej strony.

```bash
danaco-szukaj "KSeF termin obowiązkowy" --json --lang pl | jq -r '.results[:5][] | .url' > adresy.txt
trafilatura -u "$(head -1 adresy.txt)" --output-format markdown --with-metadata
```

## Opcje

| Wywołanie | Działanie |
|---|---|
| `danaco-szukaj "zapytanie"` | 10 wyników: numer, tytuł, adres, opis (do 240 znaków) |
| `danaco-szukaj "zapytanie" 5` | liczba wyników na liście tekstowej (nie dotyczy `--json`) |
| `--lang pl` / `--lang en` | język wyników (domyślnie `all`) |
| `--json` | pełna odpowiedź SearXNG (wszystkie wyniki, zwykle 20–30) |
| `danaco-searxng status` | `dziala (127.0.0.1:8899)` albo `nie dziala` |
| `danaco-searxng start` / `stop` / `restart` | ręczne zarządzanie instancją (start czeka do 30 s) |

## Pułapki

- Część wyszukiwarek bywa czasowo zawieszana (w próbie 10.10.2026: `brave` — `too many requests`);
  wyniki przychodzą z pozostałych (`duckduckgo`, `google cse`). Listę zawieszonych pokazuje
  `jq .unresponsive_engines`. Pusta tablica `results` przy kodzie 0 oznacza, że wszystkie
  wyszukiwarki odmówiły — powtórz po chwili albo zmień zapytanie.
- Instancja jest wspólna dla kont na porcie 8899: jeśli działa uruchomiona przez kogoś innego,
  `danaco-szukaj` z niej korzysta, a `danaco-searxng stop` odpowie `brak pid tego konta`.
- `--lang` przyjmuje dowolny tekst bez sprawdzania; literówka w kodzie języka daje wyniki mieszane.
- Do 10.10.2026 zapytanie zaczynające się od cyfry („2026 KSeF”) było brane za liczbę wyników,
  a `--help` wypisywał wiersz kodu — naprawione w nakładce.
- Instancja SearXNG słucha tylko na 127.0.0.1; z innych serwerów korzystaj przez `danaco-szukaj`
  uruchamiane na danaco-nexus.

## Weryfikacja wyniku

Kod 0, `results | length > 0`, `unresponsive_engines` przejrzane. Po pracy `danaco-searxng status`:
jeśli instancję uruchomiłeś sam i nie będzie już potrzebna — `danaco-searxng stop`.

## Pliki paczki

- `scripts/szukaj-jednorazowo.sh` — przyjmuje te same argumenty co `danaco-szukaj`; użyj przy
  pojedynczym wyszukiwaniu w zadaniu, żeby nie zostawić SearXNG działającego w tle.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-szukaj` · danaco-id-1071 · plik `SKILL.md`
