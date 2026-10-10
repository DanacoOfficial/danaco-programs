---
name: comby
description: "Wyszukuje i zamienia kod strukturalnie w dowolnym języku (comby 1.8.1): szablony z dziurami :[nazwa] rozumieją nawiasy, cudzysłowy i komentarze, więc zmieniają wywołania z zagnieżdżonymi argumentami tam, gdzie regex zawodzi; podgląd -diff, zapis -in-place, warunki -rule, wynik -json-lines, praca na stdin. Używaj zawsze, gdy trzeba zamienić kolejność argumentów, przepisać stare wywołanie API na nowe w wielu plikach albo zmienić konstrukcję w języku lub formacie bez gramatyki tree-sitter (szablony, konfiguracje, mniej popularne języki) — także gdy użytkownik mówi tylko „zamień to wywołanie wszędzie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie przez nakładkę /danaco-nexus/danaco-programs/bin/comby (ustawia LD_LIBRARY_PATH dla libpcre.so.3), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0673
  program: comby
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.8.1"
---

# comby — strukturalna zamiana szablonami z nawiasami

Składnia: `comby 'SZABLON_DOPASOWANIA' 'SZABLON_ZAMIANY' [ROZSZERZENIA_LUB_PLIKI] [-d KATALOG]`.
Dziura `:[nazwa]` dopasowuje dowolny tekst, ale z zachowaniem równowagi nawiasów `() [] {}` i bez
wchodzenia w napisy i komentarze danego języka. Język (matcher) wybiera po rozszerzeniu pliku.
Bez `-in-place` niczego nie zapisuje.

## Kiedy sięgać, a kiedy po inny program

- Języki i formaty bez gramatyki tree-sitter, szablony, pliki konfiguracji; szybkie jednorazowe
  przepisanie „tekstu z nawiasami” — `comby`.
- Języki z gramatyką, reguły z testami, warunki na węzły drzewa, mapa wariantów — `ast-grep`
  (dokładniejszy, rozumie drzewo, a nie tylko nawiasy).
- Zwykły tekst bez struktury — `sd` (zamiana), `rg` (szukanie).
- Zmiana nazwy z typami i zakresami — `serena` albo `gopls rename`.
- Reguły analizy statycznej i bezpieczeństwa — `semgrep`.

## Sposób użycia

```bash przepis
mkdir src && printf '# oblicz(x, y) w komentarzu\nw = oblicz(g(b, c), a)\ns = "oblicz(1, 2)"\n' > src/a.py
comby 'oblicz(:[a], :[b])' 'oblicz(:[b], :[a])' .py -d src -diff
comby 'oblicz(:[a], :[b])' '' .py -d src -match-only -count 2>/dev/null
comby 'oblicz(:[a], :[b])' 'oblicz(:[b], :[a])' .py -d src -in-place && sed -n 2p src/a.py
# oczekiwane: +w = oblicz(a, g(b, c))
# oczekiwane: src/a.py:1 match
# oczekiwane: w = oblicz(a, g(b, c))
```

Zagnieżdżone `g(b, c)` trafiło w całości do `:[a]`, a komentarz i napis zostały nietknięte —
tego nie zrobi prosty regex. `-count` działa tylko z `-match-only` (inaczej ostrzeżenie na stderr).
Zawsze najpierw `-diff`, potem `-in-place` w czystym drzewie git — zapis nie robi kopii.

### Standardowe wejście, matcher, warunki

```bash przepis
printf 'f(1, 2)\n' | comby 'f(:[a], :[b])' 'f(:[b], :[a])' -stdin -stdout -matcher .generic
printf 'f(0, 1)\nf(2, 3)\n' | comby 'f(:[a], :[b])' 'g(:[b])' -stdin -stdout -matcher .generic -rule 'where :[a] != "0"'
printf 'x = foo_bar + foo\n' | comby ':[[n]]' '' -stdin -matcher .py -match-only
# oczekiwane: f(2, 1)
# oczekiwane: g(3)
# oczekiwane: 1:foo_bar
```

Przy `-stdin` podaj `-matcher` (`.py`, `.go`, `.generic`…; lista: `comby -list`) — bez niego comby
użyje matchera ogólnego z ostrzeżeniem i może źle rozpoznać komentarze. `-rule 'where …'` filtruje
dopasowania (`==`, `!=`, wzorce na dziurach). Odmiany dziur: `:[x]` dowolny zrównoważony tekst,
`:[[x]]` identyfikator (litery, cyfry, `_`), `:[x.]` ciąg bez spacji (np. `foo.bar`),
`...` dziura bez nazwy. Szablonu nie zaczynaj od `:[x]` — złapie wszystko od początku pliku (comby ostrzega); na początku używaj `:[[x]]`.

### Wynik do skryptu i zamiennik wielowierszowy

```bash przepis
mkdir src && printf 'api_get("/a", t)\n' > src/k.py
comby 'api_get(:[url], :[t])' '' .py -d src -match-only -json-lines | python3 -c 'import json, sys
for w in map(json.loads, sys.stdin):
    for m in w["matches"]:
        print(w["uri"], m["range"]["start"]["line"], sorted((e["variable"], e["value"]) for e in m["environment"]))'
printf 'a = 1\n' | comby 'a = :[v]' $'a = (\n    :[v]\n)' -stdin -stdout -matcher .py | sed -n 2p
# oczekiwane: src/k.py 1 [('t', 't'), ('url', '"/a"')]
# oczekiwane:     1
```

`-json-lines` daje obiekt na plik: `uri`, `matches` z `range` (wiersze od 1) i `environment`
(wartości dziur). W szablonie `\n` jest dosłowny — nowy wiersz wstaw przez `$'…'` w bashu albo
szablon z pliku (`-templates`).

## Najczęstsze opcje

| Opcja | Działanie |
|---|---|
| `.py`, `.go,.h` (argument) albo `-e .py` | które pliki i który matcher |
| `-d KATALOG`, `-depth N` | katalog bazowy i głębokość |
| `-diff`, `-in-place`, `-stdout` | podgląd / zapis / treść po zmianie |
| `-match-only`, `-count`, `-json-lines` | tylko dopasowania, liczba, JSON |
| `-matcher .ROZSZ` | wymuszenie języka (np. `.generic`) |
| `-rule 'where …'` | warunki na dziurach |
| `-exclude PREFIKSY`, `-exclude-dir PREFIKSY` | wykluczenia (domyślnie pomija katalogi zaczynające się od `.`) |
| `-ripgrep 'FLAGI'` | wstępny wybór plików przez `rg` (np. `-g '*.go'`) |
| `-jobs N`, `-timeout S` | procesy (domyślnie 4) / limit czasu dopasowania na plik (3 s) |
| `-review` | przegląd każdej zmiany w edytorze — tylko dla człowieka w terminalu |

## Pułapki

- Dziura `:[x]` łapie też przecinki: `licz(:[x])` dopasuje `licz(a)` i `licz(a, b)`. Liczbę
  argumentów ustalaj szablonem `licz(:[a], :[b])` albo `-rule`.
- Spacje w szablonie są elastyczne (dowolny odstęp), ale nowe wiersze na najwyższym poziomie nie —
  w razie potrzeby `-match-newline-at-toplevel`.
- Uruchamiaj przez nakładkę `comby` z `bin/` — binarka wywołana bezpośrednio kończy się błędem
  brakującej `libpcre.so.3` (biblioteki nie ma w Ubuntu 26.04, leży w katalogu programu).
- `-verbose` pisze dziennik do `/tmp/comby.out`, a `-review` uruchamia edytor — w automatyzacji ich
  nie używaj.
- Po zapisie uruchom formater i testy języka — comby nie zna typów ani importów.
- Domyślny katalog to bieżący; bez `-d` i rozszerzenia comby przejdzie całe drzewo, w którym stoisz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comby` · danaco-id-0673 · plik `SKILL.md`
