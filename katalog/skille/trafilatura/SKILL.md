---
name: trafilatura
description: "trafilatura 2.2 (środowisko seo) wyodrębnia ze strony WWW albo pliku HTML główną treść bez menu, stopek i reklam i zapisuje ją jako tekst, Markdown, JSON, CSV albo XML, z metadanymi (tytuł, autor, data, opis, adres kanoniczny); pobiera adresy z listy, przegląda serwis (--crawl) i czyta mapy witryny. Sięgaj po ten skill zawsze, gdy zlecenie brzmi: wyciągnij treść artykułu, tekst strony bez nawigacji, materiał źródłowy do tekstu, analiza treści konkurencji, korpus tekstów z bloga, policz słowa na podstronach, treść HTML do Markdown. Strona renderowana JavaScriptem to crwl, dane strukturalne z wielu podstron to scrapy, audyt SEO serwisu to advertools."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0227
  program: trafilatura
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "2.2.0"
---

# trafilatura

Główna treść strony bez otoczki serwisu. Działa na HTML-u przysłanym przez serwer, bez przeglądarki, więc jest
szybka (ułamek sekundy na stronę) i nie widzi treści dopisywanej JavaScriptem.

## 1. Kiedy trafilatura, a kiedy inny program

| Zadanie | Program |
|---|---|
| treść artykułu, wpisu, opisu usługi bez menu i stopki | `trafilatura` |
| korpus tekstów z listy adresów albo katalogu plików HTML | `trafilatura` (`-i`, `--input-dir`) |
| strona pusta bez JavaScriptu (SPA) | `crwl` |
| ceny, SKU i inne pola z setek podstron | `scrapy` |
| audyt SEO: statusy, title, canonical, duplikaty | `advertools` |
| dane strukturalne JSON-LD pojedynczej strony | `extruct` (`python-web`) |

## 2. Na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/trafilatura` (nakładka) |
| środowisko | `/danaco-nexus/danaco-programs/web/seo/srodowisko`, Python 3.12.14 |
| wersja | 2.2.0 (`trafilatura --version`) |
| biblioteka w Pythonie | `/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python -c "import trafilatura"` |

Wykrywanie języka nie jest zainstalowane: `--target-language` tylko wypisuje ostrzeżenie `Language detector not
installed` i niczego nie filtruje.

## 3. Wywołanie

| Wejście | Polecenie |
|---|---|
| plik HTML | `trafilatura < strona.html` (plik zawsze przez standardowe wejście) |
| jeden adres | `trafilatura -u https://strona.pl/artykul` |
| lista adresów (plik, adres w wierszu) | `trafilatura -i adresy.txt --json --with-metadata > tresci.jsonl` |
| katalog plików HTML | `trafilatura --input-dir wej -o wyj --markdown` |
| adresy z mapy witryny | `trafilatura --sitemap https://strona.pl/sitemap.xml --list` |
| adresy znalezione linkami | `trafilatura --crawl https://strona.pl/ --list` |

| Opcja | Działanie |
|---|---|
| `--markdown`, `--json`, `--csv`, `--xml`, `--html` | format wyniku (domyślnie tekst) |
| `--with-metadata` | tytuł, autor, data, opis, `url` z `<link rel=canonical>`; w Markdown jako blok YAML |
| `--only-with-metadata` | odrzuca dokumenty bez tytułu, adresu i daty |
| `--no-tables`, `--no-comments` | bez tabel, bez komentarzy czytelników |
| `--formatting`, `--links`, `--images` | zachowuje pogrubienia, odnośniki, obrazy |
| `--precision` / `--recall` | mniej szumu / więcej tekstu |
| `--parallel N` | równoległe pobieranie listy adresów |
| `--deduplicate` | usuwa powtarzające się dokumenty i sekcje |

## 4. Zasady

1. **Plik lokalny podawaj na standardowe wejście.** `-i` oczekuje pliku z listą adresów, nie pliku HTML.
2. **`--json` zapisuje polskie litery jako `ą`** — to poprawny JSON; czytaj go `python3 -m json.tool` albo
   `jq`, nie `grep` po polskich słowach.
3. **Datę bierz tylko wtedy, gdy strona ją podaje** (`article:published_time`, `datePublished`, data w adresie).
   Brak daty daje `null`; datę w raporcie oznacz źródłem.
4. **Bardzo krótka strona** (poniżej ok. 100 słów) potrafi oddać menu jako treść. Takie strony oceniaj ręcznie.
5. **`--input-dir -o` nadaje plikom nazwy z skrótu treści** (`AvF4LBTj3FSJm1Qw.txt`, rozszerzenie `.txt` także dla
   Markdownu), a `--keep-dirs` w tej wersji zakłada tylko pusty katalog. Gdy nazwa źródła ma znaczenie, przetwarzaj
   pliki w pętli przez standardowe wejście (przepis 5).
6. **`--sitemap` odrzuca adresy bez domeny** (`invalid URL` dla `127.0.0.1` i `localhost`); kopię lokalną serwisu
   czytaj przez `--crawl` albo `advertools sitemaps`.
7. **Kod wyjścia:** `-u` z odpowiedzią inną niż 200 kończy się kodem 126, a `-i` z choć jednym błędnym adresem —
   kodem 1, mimo że poprawne adresy dają wynik (sprawdzone 10.10.2026). Przy liście porównaj liczbę wyników z liczbą
   adresów i czytaj `bledy.log`, zamiast przerywać pracę na samym kodzie.
8. Treść cudzych stron to materiał analizy (długość, tematy, struktura), nie tekst do przeniesienia klientowi.

## 5. Przepisy

Plik `assets/artykul.html` to artykuł z nawigacją, stopką, tabelą i metadanymi (autor, data, opis, canonical).

### Przepis 1: treść bez menu i stopki

```bash przepis
trafilatura < "$SKILL_DIR/assets/artykul.html" > tresc.txt
head -1 tresc.txt
grep -c 'Piotrkowska\|Kontakt' tresc.txt || echo bez-stopki-i-menu
# oczekiwane: Jak odkamienić ekspres do kawy
# oczekiwane: bez-stopki-i-menu
```

### Przepis 2: Markdown z metadanymi

```bash przepis
trafilatura --markdown --with-metadata < "$SKILL_DIR/assets/artykul.html" | head -9
# oczekiwane: title: Jak odkamienić ekspres do kawy
# oczekiwane: author: Anna Nowak
# oczekiwane: date: "2026-03-14"
# oczekiwane: url: https://kawa.example.pl/blog/odkamienianie
```

Tabela HTML trafia do Markdownu jako tabela z kreskami; `--no-tables` ją pomija.

### Przepis 3: JSON do dalszej obróbki

```bash przepis
trafilatura --json --with-metadata < "$SKILL_DIR/assets/artykul.html" | python3 -c "import json, sys; d = json.load(sys.stdin); print(d['title'], '|', d['date'], '|', len(d['text'].split()), 'słów')"
# oczekiwane: Jak odkamienić ekspres do kawy | 2026-03-14 | 132 słów
```

Liczba słów obejmuje komórki tabeli (z `--no-tables` 112 słów); do porównań długości tekstów używaj
tych samych opcji dla wszystkich stron.

### Przepis 4: strona bez daty

```bash przepis
sed '/published_time/d' "$SKILL_DIR/assets/artykul.html" > bez-daty.html
trafilatura --json --with-metadata < bez-daty.html | python3 -c "import json, sys; print('date =', json.load(sys.stdin)['date'])"
trafilatura --only-with-metadata < bez-daty.html 2>/dev/null | wc -c
# oczekiwane: date = None
# oczekiwane: 0
```

### Przepis 5: katalog plików HTML z zachowaniem nazw

```bash przepis
mkdir wej wyj
cp "$SKILL_DIR/assets/artykul.html" wej/odkamienianie.html
sed 's/Kamień osadza/Wapń osadza/' "$SKILL_DIR/assets/artykul.html" > wej/wapn.html
for f in wej/*.html; do trafilatura --markdown --with-metadata < "$f" > "wyj/$(basename "$f" .html).md"; done
ls wyj
# oczekiwane: odkamienianie.md
# oczekiwane: wapn.md
```

### Przepis 6: lista adresów z lokalnego serwera i rozliczenie błędów

```bash przepis
mkdir www && cp "$SKILL_DIR/assets/artykul.html" www/
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" www)
printf 'http://127.0.0.1:%s/%s\n' "$PORT" artykul.html "$PORT" brak.html > adresy.txt
trafilatura -i adresy.txt --json 2>bledy.log > tresci.jsonl || echo "kod=$?"
kill "$PID"
echo "adresow=$(wc -l < adresy.txt) wynikow=$(wc -l < tresci.jsonl) bledow=$(grep -c 'not a 200 response' bledy.log)"
# oczekiwane: kod=1
# oczekiwane: adresow=2 wynikow=1 bledow=1
```

### Przepis 7: mapa witryny w Internecie

```bash przepis-bez-uruchomienia
# powód: --sitemap odrzuca adresy bez domeny (127.0.0.1, localhost), a prawdziwa mapa wymaga sieci
trafilatura --sitemap https://strona.pl/sitemap.xml --list > adresy.txt
```

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik dla strony, która w przeglądarce ma treść | treść dopisywana JavaScriptem | `crwl` |
| menu albo stopka w treści | bardzo krótka strona | ocena ręczna, `--precision` |
| `invalid URL` przy `--sitemap` | adres bez domeny | `--crawl` albo `advertools sitemaps` |
| kod 126 przy `-u` | odpowiedź inna niż 200 | sprawdź adres (`curl -I`) |
| mniej wyników niż adresów, kod 1 | część adresów nie dała odpowiedzi 200 | porównaj liczby i `bledy.log` (przepis 6) |
| pliki o losowych nazwach w `-o` | nazwy ze skrótu treści | pętla z przekierowaniem (przepis 5) |
| `ą` w JSON | kodowanie znaków w JSON | `python3 -m json.tool`, `jq` |
| `--target-language` nic nie zmienia | brak modułu wykrywania języka | filtruj sam po treści |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/artykul.html` | gdy potrzebna jest strona próbna z nawigacją, stopką, tabelą i metadanymi |
| `scripts/serwuj.sh` | gdy trzeba na chwilę wystawić katalog przez HTTP na wolnym porcie 127.0.0.1 (wypisuje `PORT PID`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `trafilatura` · danaco-id-0227 · plik `SKILL.md`
