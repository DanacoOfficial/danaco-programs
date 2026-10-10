---
name: crwl
description: "crwl (Crawl4AI 0.9.4, środowisko python-przegladarka) otwiera stronę WWW w bezgłowym Chromium, wykonuje jej JavaScript i zwraca treść jako czysty Markdown dla modeli językowych; czyta też pliki lokalne (file://) i surowy HTML (raw:), przechodzi kilka podstron (--deep-crawl bfs) i oddaje pełny wynik JSON z kodem HTTP, linkami i metadanymi (-o all). Sięgaj po ten skill zawsze, gdy trzeba zamienić stronę na Markdown do streszczenia, bazy wiedzy lub analizy przez model, gdy strona bez JavaScriptu jest pusta, albo gdy zlecenie brzmi: pobierz treść strony, strona do Markdown, crawl4ai. Dane strukturalne z wielu podstron to scrapy, sama treść artykułu bez przeglądarki to trafilatura."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0116
  program: crwl
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.9.4"
---

# crwl

Wiersz poleceń Crawl4AI: strona WWW po wykonaniu JavaScriptu zamieniona na Markdown.

## 1. Kiedy crwl, a kiedy inny program

| Zadanie | Program |
|---|---|
| strona (także z JavaScriptem) jako Markdown dla modelu, streszczenia, bazy wiedzy | `crwl` |
| statyczny artykuł bez menu i stopki, szybko i bez przeglądarki | `trafilatura` |
| te same pola (cena, SKU) z setek podstron do JSON Lines lub CSV | `scrapy` |
| wiele adresów w jednym procesie, własna logika (`AsyncWebCrawler.arun_many`) | `python-przegladarka` |
| zrzut ekranu strony | `shot-scraper` |
| surowy HTML albo API | `curl` |

Markdown gubi strukturę danych: ceny i identyfikatory wyciągaj selektorami w `scrapy`, nie z Markdownu.

## 2. Na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/crwl` (nakładka) |
| środowisko | `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko`, Python 3.13.15 |
| przeglądarka | Chromium Playwright 1.63 z `/danaco-nexus/danaco-programs/web/playwright` |
| stan i konfiguracja | `$CRAWL4_AI_BASE_DIRECTORY/.crawl4ai` = `/danaco-nexus/danaco-cache/konta/<konto>/crawl4ai` |

Nakładka przestawia katalog stanu, bo katalog domowy jest zamknięty do zapisu: bez niej `crwl` kończył się
`Permission denied: ~/.crawl4ai` z kodem 0. Nie przestawiaj `HOME` ręcznie i nie uruchamiaj `playwright install`.
Każde wywołanie startuje Chromium: 6–10 s i kilkaset MB pamięci.

## 3. Wywołanie

```
crwl crawl ADRES [-o markdown|md|md-fit|all|json] [-O PLIK] [-c klucz=wartość,...] [-b klucz=wartość,...]
                 [--deep-crawl bfs|dfs|best-first --max-pages N] [--no-json-ensure-ascii] [-bc] [-v]
```

| Element | Znaczenie |
|---|---|
| `ADRES` | `https://…`, `file:///ścieżka/plik.html` albo `raw:<html>…` |
| `-o md` | Markdown; bez `-o` wynik to pełny JSON jak przy `all` |
| `-o md-fit` | Markdown po filtrze treści; na krótkich stronach pusty filtr oddaje zwykły Markdown |
| `-o all` | pełny JSON: `status_code`, `success`, `error_message`, `markdown.raw_markdown`, `links`, `metadata`, `html` |
| `-O PLIK` | zapis do pliku zamiast na standardowe wyjście |
| `-c css_selector=main` | tylko fragment strony; `-c excluded_tags=nav,footer` usuwa znaczniki |
| `-b headless=true` | parametry przeglądarki |
| `--deep-crawl bfs --max-pages N` | kilka podstron (wynik oddzielony nagłówkami z adresem) |
| `--no-json-ensure-ascii` | polskie litery w `-o all` wprost, nie jako `ł` |
| `-bc` | pomiń pamięć podręczną (domyślnie `CACHE_MODE=bypass`, więc zwykle zbędne) |

Opcje `-q` (pytanie do treści) i `-j` (ekstrakcja przez model) wysyłają treść do zewnętrznego dostawcy modelu
(`DEFAULT_LLM_PROVIDER openai/gpt-4o` w `crwl config list`) i wymagają klucza — bez zgody właściciela danych ich
nie używaj; treść oddaj lokalnemu modelowi albo przeanalizuj sam.

## 4. Zasady

1. **Kod wyjścia nie mówi o sukcesie.** 404, błąd serwera i błąd zapisu stanu kończą się kodem 0 (strona błędu
   trafia do Markdownu jako treść). W skryptach używaj `-o all` i sprawdzaj `status_code` (przepis 4).
2. **`-o json` jest uszkodzone w 0.9.4**: wypisuje `Error: the JSON object must be str, bytes or bytearray, not
   NoneType` i `None`, kod 1. Używaj `-o all`.
3. **Pole `success` bywa fałszywe**: na bardzo krótkich stronach heurystyka ochrony przed botami ustawia
   `success: false` z `error_message: Blocked by anti-bot protection: Structural: minimal_text`, choć `status_code`
   to 200, a Markdown jest pełny. Rozstrzyga `status_code` i treść.
4. **Strona bez zadeklarowanego kodowania** (`<meta charset>` albo nagłówek `Content-Type; charset=`) daje krzaki
   (`NastÄ™pna`). Sprawdź Markdown pod kątem `Ä`, `Å`, `Ã`.
5. **Głębokie przejście nie czyta robots.txt** — ogranicz `--max-pages`, a robots.txt sprawdź sam (Protego w
   `python-przegladarka`).
6. **Sprzątaj tylko własne procesy przeglądarki**, po PID. Na serwerze działają przeglądarki innych sesji;
   `pkill -f chrome` zabiłby cudze.

## 5. Przepisy

### Przepis 1: surowy HTML na Markdown

```bash przepis
crwl crawl "raw:<html><body><nav>Menu</nav><h1>Raport</h1><p>Akapit z treścią.</p></body></html>" -o md
# oczekiwane: # Raport
# oczekiwane: Akapit z treścią.
```

### Przepis 2: plik lokalny i wybór fragmentu

```bash przepis
printf '%s' '<html><head><meta charset="utf-8"></head><body><nav>Start | Kontakt</nav><main><h1>Kubek Łódź</h1><p>76,49 zł</p></main></body></html>' > strona.html
crwl crawl "file://$PWD/strona.html" -c css_selector=main -o md
# oczekiwane: # Kubek Łódź
# oczekiwane: 76,49 zł
```

### Przepis 3: wynik do pliku

```bash przepis
crwl crawl "raw:<h1>Oferta</h1><p>Cennik usług</p>" -o md -O wynik.md
cat wynik.md
# oczekiwane: # Oferta
```

### Przepis 4: kod HTTP z pełnego wyniku (lokalny serwer)

```bash przepis
mkdir www
printf '%s' '<html><head><meta charset="utf-8"></head><body><h1>Strona główna</h1></body></html>' > www/index.html
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" www)
for s in index.html brak.html; do
  crwl crawl "http://127.0.0.1:$PORT/$s" -o all --no-json-ensure-ascii | python3 -c "import json, sys; d = json.load(sys.stdin); print(d['status_code'], d['markdown']['raw_markdown'].splitlines()[0])"
done
kill "$PID"
# oczekiwane: 200 # Strona główna
# oczekiwane: 404 # Error response
```

Strona 404 przechodzi z kodem wyjścia 0 i trafia do Markdownu jako treść — dlatego filtruj po `status_code`.

### Przepis 5: kilka podstron jednym wywołaniem

```bash przepis
mkdir www
t="Treść artykułu o ekspresach do kawy, serwisie, odkamienianiu i doborze młynka do domu i biura. "
for i in 1 2 3; do printf '<html><head><meta charset="utf-8"></head><body><h1>Artykuł %s</h1><p>%s%s%s</p><a href="a%s.html">dalej</a></body></html>' "$i" "$t" "$t" "$t" "$((i + 1))" > "www/a$i.html"; done
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" www)
crwl crawl "http://127.0.0.1:$PORT/a1.html" --deep-crawl bfs --max-pages 3 -o md > wynik.md
kill "$PID"
grep -c '^# Artykuł' wynik.md
# oczekiwane: 3
```

Podstrony są oddzielone nagłówkami `# <adres>`. Strona z kilkoma słowami treści zostaje uznana za blokadę przed
botami (`success: false`) i jej odnośniki nie są odwiedzane — na takich stronach przejście kończy się na pierwszej.

### Przepis 6: `-o json` w tej wersji nie działa

```bash przepis
crwl crawl "raw:<h1>Test</h1>" -o json || echo "kod=$?"
# oczekiwane: Error: the JSON object must be str, bytes or bytearray, not NoneType
# oczekiwane: kod=1
```

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error: the JSON object must be str…`, potem `None` | błąd `-o json` w 0.9.4 | `-o all` |
| `success: false`, `minimal_text` przy poprawnej stronie | heurystyka ochrony przed botami na krótkiej stronie | patrz na `status_code` i treść |
| treść strony błędu w Markdownie | 404 lub 500 nie przerywa programu | `-o all` i filtr `status_code` |
| `NastÄ™pna` zamiast „Następna” | strona bez deklaracji kodowania | sprawdź źródło; popraw nagłówek albo dekoduj sam |
| `Permission denied: ~/.crawl4ai` | uruchomienie z pominięciem nakładki | wołaj `crwl` z `/danaco-nexus/danaco-programs/bin` |
| `ł` zamiast `ł` w JSON | `JSON_ENSURE_ASCII=true` w konfiguracji | `--no-json-ensure-ascii` |
| `--deep-crawl` kończy się na pierwszej stronie | strona z kilkoma słowami uznana za blokadę, linki pominięte | sprawdź `success` w `-o all`; dla takich serwisów `scrapy` |
| wolno przy wielu adresach | każde wywołanie startuje Chromium | jeden proces w `python-przegladarka` (`arun_many`) |
| menu i stopki w Markdownie | brak zawężenia | `-c css_selector=main` albo `excluded_tags=nav,footer` |

## 7. Weryfikacja wyniku

- `status_code` 200 dla każdego adresu (przepis 4); strony błędów odrzucone.
- Markdown niepusty i bez krzaków (`grep -c '[ÃÄÅ]' wynik.md` = 0).
- Nagłówki i akapity porównane z widokiem strony w przeglądarce dla jednej próbki.
- Brak pozostawionych własnych procesów przeglądarki.

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/serwuj.sh` | gdy trzeba na chwilę wystawić katalog przez HTTP na wolnym porcie 127.0.0.1 (wypisuje `PORT PID`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `crwl` · danaco-id-0116 · plik `SKILL.md`
