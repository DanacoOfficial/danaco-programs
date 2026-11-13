---
name: designlang
description: "designlang odczytuje system projektowy z żywej strony w Chromium: kolory z rampami, typografię, odstępy, promienie, cienie, ruch, kontrast WCAG, i zapisuje 35 plików (tokeny DTCG, Tailwind 3 i 4, motyw shadcn, zmienne Figmy, motyw WordPressa, DESIGN.md dla agentów). Ocenia (stats, score, lint), porównuje strony (diff, brands, battle) i przekolorowuje (theme-swap, remix). Używaj zawsze, gdy zadanie brzmi: wyciągnij tokeny ze strony klienta, audyt spójności wizualnej, porównaj markę z konkurencją, przenieś wygląd istniejącej strony do nowego projektu, także gdy nikt nie wymienia designlang. Same kolory marki w formacie shadcn to dembrandt, katalog komponentów to storybook."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1075
  program: designlang
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "13.3.2"
---

# designlang

`designlang URL` otwiera stronę w Chromium Playwrighta, zbiera style obliczone elementów i zapisuje komplet plików: tokeny w wielu formatach, opis dla agentów (`DESIGN.md`, `AGENT.md`), ruch, stany formularzy, analizę SEO i stosu. Podpolecenia oceniają system (`stats`, `score`, `grade`, `lint`), porównują strony (`diff`, `brands`, `battle`, `pair`), przekształcają wynik (`theme-swap`, `remix`, `clone`, `pack`) i udostępniają go przez MCP. Wynik opisuje to, co strona robi, a nie to, co powinna robić: ocena i decyzja należą do Ciebie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/designlang`, wersja 13.3.2 |
| przeglądarka | wbudowany Chromium Playwrighta; flaga `--system-chrome` nie jest potrzebna |
| ekran | poprzedzaj polecenie `env -u DISPLAY`, bo Chromium pracuje bez ekranu |
| czas | `stats` i `score` ok. 2 s na stronie lokalnej, pełna ekstrakcja ok. 3 s i 35 plików |
| strony lokalne | `http://127.0.0.1:PORT` działają; do prób służy `python3 -m http.server PORT --bind 127.0.0.1` z portem powyżej 20000 |
| historia | nakładka kieruje ją do pamięci konta; przy błędzie zapisu użyj `--no-history` |

## Przepływ pracy

1. **Zmierz**: `designlang stats URL` (jedno ekranowe podsumowanie) albo `scripts/tabela-liczb.py URL1 URL2 …` dla porównania wielu stron w jednej tabeli.
2. **Wyciągnij**: `env -u DISPLAY designlang URL -o katalog -n prefiks --quiet`. Podawaj osobny katalog i prefiks (`-n`) na każdą stronę, bo domyślny prefiks to host i dla `127.0.0.1` wszystkie strony zlewają się w `127-0-0-1-*`.
3. **Zweryfikuj ze źródłem**: jeśli strona używa zmiennych CSS, `scripts/zmienne-css.sh URL` pokazuje prawdziwe wartości; ekstrakcja pomija stany (`:hover`, `:focus`) i część odstępów.
4. **Oceń kontrast samodzielnie**: `scripts/kontrast.py` dla par użytych w interfejsie; `lint` sprawdza też pary z wygenerowanych ramp, których strona nie używa.
5. **Przekaż dalej**: wybierz plik wynikowy do projektu docelowego (tabela w `references/output-files.md`) i zapisz rozbieżności ze źródłem w raporcie.

Gdy zadanie to nie audyt, lecz nowy projekt oparty na cudzej stronie, przeczytaj najpierw `references/from-audit-to-direction.md`: ekstrakcja daje materiał, a nie pomysł.

## Przepisy

### Szybki obraz dwóch stron

```bash przepis
cp "$SKILL_DIR"/assets/strona-*.html .
python3 -m http.server 20871 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
for s in uporzadkowana chaotyczna; do env -u DISPLAY designlang stats http://127.0.0.1:20871/strona-$s.html | grep -E "Grade|Colours|Type scale|WCAG"; done
# oczekiwane: Grade        A · 94/100
# oczekiwane: Type scale   8 sizes
# oczekiwane: WCAG         0%
```

Najwiarygodniejsze są liczby (rozmiary pisma, liczba kolorów, pewność koloru głównego). Ocena literowa jest łagodna: strona chaotyczna dostaje 100 za dyscyplinę kolorów mimo 11 kolorów.

### Tabela liczb do raportu

```bash przepis
cp "$SKILL_DIR"/assets/strona-*.html .
python3 -m http.server 20872 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
python3 "$SKILL_DIR/scripts/tabela-liczb.py" http://127.0.0.1:20872/strona-uporzadkowana.html http://127.0.0.1:20872/strona-chaotyczna.html
# oczekiwane: | rozmiarów pisma | 4 | 8 |
# oczekiwane: | promieni | 1 | 3 |
# oczekiwane: #ff7a00 (pewność 50%)
```

### Pełna ekstrakcja i tokeny

```bash przepis
cp "$SKILL_DIR"/assets/strona-uporzadkowana.html .
python3 -m http.server 20873 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
env -u DISPLAY designlang http://127.0.0.1:20873/strona-uporzadkowana.html -o wynik -n lipa --quiet --no-history > /dev/null
ls wynik | wc -l
jq -r '.. | objects | select(has("$value")) | ."$value"' wynik/lipa-design-tokens.json | grep -c "#0b5fff"
ls wynik | grep -E "lipa-(DESIGN.md|tailwind-v4.css|figma-variables.json|shadcn-theme.css)$"
# oczekiwane: 35
# oczekiwane: lipa-DESIGN.md
# oczekiwane: lipa-tailwind-v4.css
```

### Zmienne CSS jako źródło prawdy

```bash przepis
cp "$SKILL_DIR"/assets/strona-uporzadkowana.html .
python3 -m http.server 20874 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
bash "$SKILL_DIR/scripts/zmienne-css.sh" http://127.0.0.1:20874/strona-uporzadkowana.html | jq -r '.["--kolor-glowny-ciemny"], .["--odstep-1"], .["--rozmiar-3"]'
# oczekiwane: #0846bd
# oczekiwane: 31.25px
```

Stan `:hover` (`#0846bd`) i odstęp 4 px są w zmiennych strony, a w tokenach ekstrakcji ich brakuje. Dopisz je do tokenów ręcznie.

### Kontrast par użytych w interfejsie

```bash przepis
python3 "$SKILL_DIR/scripts/kontrast.py" '#59636e/#ffffff' '#ffffff/#0b5fff'
python3 "$SKILL_DIR/scripts/kontrast.py" '#aaaaaa/#ffffff' || echo "kod=$?"
# oczekiwane: #59636e na #ffffff: 6.11:1 tak
# oczekiwane: #aaaaaa na #ffffff: 2.32:1 NIE
# oczekiwane: kod=1
```

### Porównanie, przekolorowanie i restyle

```bash przepis
cp "$SKILL_DIR"/assets/strona-*.html .
python3 -m http.server 20875 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
U=http://127.0.0.1:20875
env -u DISPLAY designlang diff $U/strona-uporzadkowana.html $U/strona-chaotyczna.html -o diff | grep -E "Colors|Accessibility"
env -u DISPLAY designlang theme-swap $U/strona-uporzadkowana.html --primary '#0f766e' -o ts -n lipa --format tokens | grep "Hue shift"
env -u DISPLAY designlang remix $U/strona-uporzadkowana.html --as swiss -o rx -n lipa > /dev/null
ls diff ts rx
# oczekiwane: Colors — primary: #0b5fff → #ff7a00
# oczekiwane: Hue shift
# oczekiwane: diff.md
# oczekiwane: lipa.remix.swiss.html
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wszystkie pliki mają prefiks `127-0-0-1` | prefiks pochodzi z hosta | `-n prefiks` i osobny `-o` na stronę |
| kolor czatu albo banera jako główny | widżety firm trzecich | `--ignore-widgets`, `--ignore 'selektor'` |
| za mało odstępów i kolorów | ekstrakcja z elementów widocznych, bez stanów | `scripts/zmienne-css.sh`, dopisz stany ręcznie |
| `lint` zgłasza kontrast, którego strona nie ma | pary z wygenerowanych ramp | oceniaj pary użyte (`scripts/kontrast.py`) |
| `error: unknown option '--no-history'` | opcja istnieje tylko w poleceniu głównym | w `theme-swap`, `remix`, `diff` pomiń |
| `lint` kończy się kodem 1 na poprawnej stronie | błąd `contrast-wcag-aa` liczy też pary z ramp | w CI użyj `lint --json` i filtruj ustalenia |
| `doctor` zakłada `design-extract-output/` | domyślne wyjście | uruchamiaj w katalogu roboczym zadania |
| strony za logowaniem nie wychodzą | brak sesji | `--cookie-file` z plikiem sesji, prawa 600 |

## Pliki paczki

- `references/system-evaluation.md` — kryteria dobrego systemu projektowego z progami, rozjazdy ocen `score` z rzeczywistością; sięgnij przy audycie i raporcie dla klienta.
- `references/output-files.md` — wykaz 35 plików wyniku, podpolecenia i opcje, strony za logowaniem; sięgnij, gdy wybierasz plik do projektu docelowego albo opcję ekstrakcji.
- `references/from-audit-to-direction.md` — jak z ekstrakcji zrobić nowy kierunek wizualny zamiast kopii; sięgnij przy projekcie opartym na istniejącej stronie.
- `scripts/tabela-liczb.py` — tabela porównawcza liczb z kilku stron.
- `scripts/kontrast.py` — kontrast WCAG par kolorów z kodem wyjścia dla CI.
- `scripts/zmienne-css.sh` — zmienne CSS ze źródła strony.
- `assets/strona-uporzadkowana.html` i `assets/strona-chaotyczna.html` — strony próbne z wiadomymi wynikami, do sprawdzenia działania i kalibracji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `designlang` · danaco-id-1075 · plik `SKILL.md`
