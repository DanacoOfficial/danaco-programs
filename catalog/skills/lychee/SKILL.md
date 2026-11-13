---
name: lychee
description: "Sprawdza odnośniki równolegle (lychee 0.24, Rust) w zbudowanej stronie, dokumentacji Markdown i pod adresami URL: martwe linki 404 i 403, brakujące pliki lokalne, kotwice #fragment, przekierowania, przekroczenia czasu, z raportem JSON, Markdown albo JUnit i kodem 2 do kontroli w CI. Używaj zawsze, gdy zadanie brzmi: sprawdź linki w stronie przed publikacją, martwe odnośniki w README albo dokumentacji, czy działają kotwice spisu treści, raport linków do CI, także gdy użytkownik nie wymienia lychee."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1091
  program: lychee
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.24.2"
---

# lychee — kontrola odnośników

lychee wyciąga odnośniki z podanych wejść (pliki, katalogi, globy, adresy URL, stdin) — z `<a href>`,
`<img src>`, `<link href>`, Markdownu i gołych adresów w tekście — i sprawdza je równolegle: adresy
sieciowe żądaniem HTTP, pliki lokalne istnieniem na dysku, kotwice obecnością `id` w dokumencie
docelowym. Raport podaje miejsce błędu (`at wiersz:kolumna`), kod wyjścia 0 oznacza brak błędów,
2 — błędne linki albo przekroczenia czasu.

## Kiedy lychee, a kiedy inny program

- **lychee** — linki w zbudowanym katalogu strony (`public/`, `dist/`), w plikach Markdown
  repozytorium, w wybranych adresach; kontrola przed wdrożeniem.
- **linkinator** — pełzanie po działającej witrynie od strony głównej (lychee sprawdza tylko linki
  z podanych wejść, nie podąża za nimi).
- **advertools** — audyt SEO całej witryny z mapą strony i nagłówkami.
- **vnu**, **html-validate** — poprawność HTML; lychee nie ocenia składni.

## Zasady pracy

1. **Strona zbudowana: `--root-dir dist --include-fragments`.** Bez `--root-dir` każdy link od
   korzenia (`/css/style.css`) jest błędem `Cannot resolve root-relative link`; bez
   `--include-fragments` zepsute kotwice przechodzą bez słowa.
2. **Glob w apostrofach** (`'dist/**/*.html'`). Rozwinięty przez powłokę `**` działa jak `*`
   i część plików znika; przy wyniku „za dobrym” sprawdź `--dump-inputs`.
3. **Iteracje i haki przed commitem: `--offline`**, pełny przebieg z siecią w CI. Sprawdzanie adresów
   to prawdziwy ruch do cudzych serwerów — do prób służy lokalny serwer `scripts/serwer-testowy.py`.
4. **Wyjątki w plikach projektu** (`lychee.toml`, `.lycheeignore`), nie w długich opcjach; kod 403
   akceptuj tylko dla konkretnych domen, nie globalnie.
5. **Komunikaty zawierają znaki graficzne** (podsumowanie z ikonami); w raportach dla ludzi używaj
   `--format markdown`, w automatyzacji `--format json`, a o wyniku decyduje kod wyjścia.

## Przepisy

Zbudowana strona offline: link od korzenia, brakujący plik, zła kotwica:

```bash przepis
mkdir -p dist/css dist/blog
printf '<html><head><link rel="stylesheet" href="/css/style.css"></head><body><a href="o-nas.html#zespol">Z</a> <a href="o-nas.html#nie-ma">B</a> <a href="cennik.html">C</a> <a href="/blog/">Blog</a></body></html>\n' > dist/index.html
printf '<html><body><h2 id="zespol">Z</h2></body></html>\n' > dist/o-nas.html
touch dist/css/style.css dist/blog/index.html
lychee --no-progress --offline dist/index.html > bez-root.txt || echo "bez root-dir: kod $?"
grep -c 'Cannot resolve root-relative link' bez-root.txt
lychee --no-progress --offline --root-dir dist --include-fragments dist/index.html > wynik.txt || echo "z root-dir: kod $?"
grep -o 'cennik.html\|o-nas.html#nie-ma (at [0-9:]*) | Cannot find fragment' wynik.txt
# oczekiwane: bez root-dir: kod 2
# oczekiwane: 2
# oczekiwane: cennik.html
# oczekiwane: o-nas.html#nie-ma (at 1:
# oczekiwane: Cannot find fragment
```

Adresy sieciowe na lokalnym serwerze: 404, 403 dla botów, przekierowanie odrzucone przez `-m 0`:

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-testowy.py" port.txt & SERWER=$!
trap 'kill $SERWER' EXIT
sleep 1; P=$(cat port.txt)
printf "[ok](http://127.0.0.1:$P/ok) [brak](http://127.0.0.1:$P/brak) [p](http://127.0.0.1:$P/przekierowanie) [bot](http://127.0.0.1:$P/bot)\n" > linki.md
lychee --no-progress linki.md > a.txt 2>&1 || echo "domyślnie: kod $?"
grep -o '^\[[0-9]*\]' a.txt | sort | tr '\n' ' '; echo
lychee --no-progress -m 0 -u 'Mozilla/5.0 (Danaco QA)' linki.md > b.txt 2>&1 || true
grep -o '^\[[0-9]*\]' b.txt | sort | tr '\n' ' '; echo
# oczekiwane: domyślnie: kod 2
# oczekiwane: [403] [404]
# oczekiwane: [301] [404]
```

Raport JSON, wyjątek w `.lycheeignore`, przekroczenie czasu akceptowane opcją:

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-testowy.py" port.txt & SERWER=$!
trap 'kill $SERWER' EXIT
sleep 1; P=$(cat port.txt)
printf "[ok](http://127.0.0.1:$P/ok) [brak](http://127.0.0.1:$P/brak) [wolno](http://127.0.0.1:$P/wolno)\n" > linki.md
lychee --no-progress -t 2 --max-retries 0 --format json -o raport.json linki.md || echo "kod $?"
python3 -c 'import json; d=json.load(open("raport.json")); print("bledy", d["errors"], "czas", d["timeouts"])'
printf 'http://127.0.0.1:%s/brak\n' "$P" > .lycheeignore
lychee --no-progress -t 2 --max-retries 0 --accept-timeouts linki.md > /dev/null 2>&1 && echo "z wyjątkiem i --accept-timeouts: kod 0"
# limit: 60
# oczekiwane: kod 2
# oczekiwane: bledy 1 czas 1
# oczekiwane: z wyjątkiem i --accept-timeouts: kod 0
```

Glob w apostrofach a rozwinięty przez powłokę (tylko lista wejść, bez sprawdzania):

```bash przepis
mkdir -p docs/a/b && touch docs/x.md docs/a/y.md docs/a/b/z.md
lychee --dump-inputs 'docs/**/*.md' | wc -l
# oczekiwane: 3
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `--offline` | tylko linki lokalne |
| `--root-dir KATALOG` | rozwiązywanie linków od korzenia w plikach lokalnych |
| `--include-fragments` | sprawdzanie kotwic `#id` |
| `--index-files index.html` | link do katalogu wymaga pliku indeksu |
| `-a '200..=299,403'` | akceptowane kody |
| `-m N`, `-t S`, `--max-retries N`, `--accept-timeouts` | przekierowania, czas, ponowienia |
| `-u AGENT`, `-H 'K: W'`, `--github-token` | nagłówki i uwierzytelnienie |
| `--exclude REGEX`, `--exclude-loopback`, `-E` | wykluczenia |
| `--host-concurrency N`, `--host-request-interval CZAS` | tempo wobec jednej domeny |
| `-f compact\|detailed\|json\|markdown\|junit`, `-o PLIK` | raport |
| `--dump`, `--dump-inputs` | lista linków albo wejść bez sprawdzania |
| `-c lychee.toml`, `--cache` | konfiguracja projektu, pamięć wyników |

Pełna lista, plik `lychee.toml`, raporty dla CI i podmiana adresów: `references/options-and-ci.md`.

## Pułapki

- `--cache` zapisuje `.lycheecache` w bieżącym katalogu — w repozytorium zostanie plik; uruchamiaj
  z `$TMPDIR` albo dopisz go do `.gitignore`.
- Przekierowanie 301 → 200 liczy się domyślnie jako poprawne (tylko podpowiedź); stare adresy
  wyłapie `-m 0`.
- `mailto:` jest domyślnie wykluczony; `--include-mail` łączy się z serwerami pocztowymi i trwa
  sekundy na adres.
- Ze stdin lychee nie zna katalogu bazowego, więc linków względnych nie sprawdza.
- Polski cudzysłów zamykający tuż za adresem w tekście zostaje doklejony do URL (`%E2%80%9D`);
  zostaw spację albo zapisz odnośnik w składni Markdown z nawiasami.

## Weryfikacja wyniku

Kod 0 po naprawach, raport JSON z `errors: 0`, przy stronie statycznej przebieg z `--root-dir`
i `--include-fragments`; liczba wejść z `--dump-inputs` zgodna z liczbą plików strony.

## Pliki paczki

- `scripts/serwer-testowy.py` — serwer na 127.0.0.1 (200, 301, 403 dla botów, 404, wolna odpowiedź);
  użyj do prób opcji sieciowych bez ruchu do cudzych domen.
- `references/options-and-ci.md` — czytaj, gdy piszesz `lychee.toml`, wpinasz lychee w CI albo haki,
  ograniczasz tempo wobec domen, podmieniasz adresy (`--remap`) albo potrzebujesz pełnej listy opcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lychee` · danaco-id-1091 · plik `SKILL.md`
