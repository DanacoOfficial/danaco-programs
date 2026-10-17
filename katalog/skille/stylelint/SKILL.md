---
name: stylelint
description: "Wykrywa błędy w arkuszach CSS, SCSS i Less linterem Stylelint 17: nieznane właściwości, wartości i jednostki, zduplikowane właściwości i selektory, puste bloki, z poprawkami --fix, raportem JSON i kontrolą w CI (--max-warnings, --suppress). Używaj zawsze, gdy zadanie brzmi: sprawdź CSS, zrób lint arkusza, znajdź literówki w stylach, dlaczego styl się nie stosuje, wepnij kontrolę CSS w pre-commit albo CI, napraw .stylelintrc, także gdy użytkownik nie wymienia Stylelint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1110
  program: stylelint
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "17.16.0"
---

# stylelint — kontrola poprawności arkuszy stylów

Stylelint czyta arkusz parserem PostCSS i sprawdza go regułami. Od wersji 16 zostały w nim wyłącznie
reguły poprawności (nieznane właściwości, wartości, jednostki, duplikaty, puste bloki); reguły
formatowania (`indentation`, `string-quotes`, `color-hex-case`) usunięto, bo robi to formater.
Na serwerze działa instalacja globalna `kod/node/lib/node_modules/stylelint` (17.16.0) bez żadnego
zestawu reguł i bez parserów SCSS i Less — to decyduje o sposobie konfiguracji.

## Kiedy stylelint, a kiedy inny program

- **stylelint** — błędy w CSS, SCSS, Less: literówka w wartości (`display: flexx`), nieznana
  jednostka, zduplikowana właściwość, selektor rozbity na kilka miejsc pliku.
- **prettier** albo **biome** — formatowanie arkusza (wcięcia, cudzysłowy, wielkość liter hex).
- **html-validate**, **vnu** — poprawność HTML, w tym atrybutów `style` i elementów `<style>` nie bada.
- **lighthouse** — wpływ CSS na wydajność strony (nieużywany CSS, blokowanie renderowania).

## Zasady pracy

1. **Zawsze podaj reguły.** Bez konfiguracji Stylelint kończy się `No configuration provided`, a
   `extends: "stylelint-config-standard"` bez tego pakietu w `node_modules` projektu daje
   `ConfigurationError` z kodem 78. Na serwerze zacznij od jawnych reguł poprawności (przepis 1);
   zestaw standardowy instaluj w projekcie (`npm i -D stylelint-config-standard`), gdy klient go chce.
2. **Rozróżniaj kody wyjścia.** `0` — czysto, `2` — są ustalenia, `78` — zepsuta konfiguracja (lint
   się nie wykonał), `1` — glob nic nie dopasował albo brak modułu składni. Kontrola w CI, która traktuje 78 jak zwykłe
   „nie przeszło”, ukrywa, że kontroli w ogóle nie było.
3. **Raport JSON zapisuj opcją `-o`.** Formatter `json` pisze na standardowe wyjście błędów, więc
   `stylelint … -f json | jq` dostaje pusty strumień; użyj `-f json -o raport.json` (kopia nadal
   trafia na stderr).
4. **`--fix` przeglądaj w diffie.** Usunięcie zduplikowanej właściwości zmienia zachowanie, gdy
   duplikat był celową wartością zapasową (`display:-webkit-box;display:flex`); takie pary dopuszcza
   opcja `ignore: ["consecutive-duplicates-with-different-values"]` tej reguły.
5. **SCSS i Less sprawdzaj parserem z projektu** (`npm i -D postcss-scss`, potem
   `--custom-syntax postcss-scss`). Domyślny parser CSS przepuszcza proste zagnieżdżenia, ale
   `$zmienne`, `@include` i komentarze `//` czyta jak zwykły tekst, więc część błędów znika; bez
   pakietu opcja kończy się `Cannot resolve custom syntax module "postcss-scss"` z kodem 1.
6. **Stary kod klienta wprowadzaj przez `--suppress`.** Zapisuje istniejące ustalenia do
   `stylelint-suppressions.json` jako liczbę ustaleń na regułę i plik; dalej zgłaszane są nowe
   reguły, a gdy liczba ustaleń danej reguły w pliku wzrośnie — wszystkie jej ustalenia w tym pliku.
   Funkcja jest eksperymentalna (ostrzeżenie `ExperimentalWarning` na stderr).

## Przepisy

Jawne reguły poprawności na arkuszu z celowymi błędami — 7 ustaleń, kod 2 (`#ffff` jest poprawnym
zapisem czterocyfrowym, `10PX` też — wielkość liter jednostki to formatowanie):

```bash przepis
cp "$SKILL_DIR/assets/stylelintrc-poprawnosc.yml" .stylelintrc.yml
printf '.a{color:#ff0;color:red}\n.a{width:10PX}\n.b{}\n.c{colr:red;margin:10pxx}\n.d{display:flexx;color:#ffff}\n' > s.css
stylelint s.css > wynik.txt 2>&1 || echo "kod $?"
grep -cE '^ +[0-9]+:[0-9]+ ' wynik.txt
grep -o 'Unknown value "flexx" for property "display"' wynik.txt
# oczekiwane: kod 2
# oczekiwane: 7
# oczekiwane: Unknown value "flexx" for property "display"
```

Błędy konfiguracji: brak zestawu z `extends`, usunięta reguła formatowania, pusty glob:

```bash przepis
printf 'a{color:red}\n' > s.css
echo '{"extends":"stylelint-config-standard"}' > brak.json
stylelint s.css -c brak.json > e1.txt 2>&1 || echo "extends: kod $?"
echo '{"rules":{"indentation":2}}' > stara.json
stylelint s.css -c stara.json > e2.txt 2>&1 || grep -o 'Unknown rule indentation' e2.txt
stylelint 'brak/**/*.css' > /dev/null 2>&1 || echo "pusty glob: kod $?"
stylelint 'brak/**/*.css' --allow-empty-input -c stara.json; echo "z --allow-empty-input: kod $?"
# oczekiwane: extends: kod 78
# oczekiwane: Unknown rule indentation
# oczekiwane: pusty glob: kod 1
# oczekiwane: z --allow-empty-input: kod 0
```

Poprawka `--fix`, raport JSON do pliku i linia bazowa `--suppress` (stare puste bloki wyciszone,
nowa literówka zgłoszona):

```bash przepis
cp "$SKILL_DIR/assets/stylelintrc-poprawnosc.yml" .stylelintrc.yml
printf '.a{color:#ff0;color:red}\n.b{}\n' > f.css
stylelint f.css --fix > /dev/null 2>&1 || head -1 f.css
stylelint f.css -f json -o raport.json 2> /dev/null || echo "kod $?"
python3 -c "import json; print('reguły:', [w['rule'] for w in json.load(open('raport.json'))[0]['warnings']])"
stylelint f.css --suppress 2> /dev/null && echo "po --suppress: kod $?"
printf 'a{colr:red}\n' >> f.css
stylelint f.css > po.txt 2>&1 || grep -o 'Unknown property "colr"' po.txt
grep -q 'Empty block' po.txt || echo 'pusty blok wyciszony'
# oczekiwane: .a{color:red}
# oczekiwane: kod 2
# oczekiwane: reguły: ['block-no-empty']
# oczekiwane: po --suppress: kod 0
# oczekiwane: Unknown property "colr"
# oczekiwane: pusty blok wyciszony
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `-c, --config plik` | konfiguracja (domyślnie `.stylelintrc*` szukany w górę drzewa) |
| `--print-config plik.css` | konfiguracja złożona dla pliku (po `extends` i `overrides`) |
| `--fix` | poprawia ustalenia, które mają automatyczną poprawkę |
| `--custom-syntax postcss-scss` | parser SCSS (Less: `postcss-less`), pakiet w projekcie |
| `-f json`, `-o plik` | format raportu (`string`, `json`, `compact`, `github`, `verbose`) i plik wyniku |
| `-q, --quiet` | tylko ustalenia o wadze `error` |
| `--max-warnings 0` | kod 2 także przy samych ostrzeżeniach |
| `--allow-empty-input` | brak plików nie jest błędem |
| `--cache --cache-location plik` | pomija pliki niezmienione od ostatniego przebiegu |
| `--stdin --stdin-filename x.css` | arkusz ze standardowego wejścia |
| `--suppress`, `--suppress-location` | linia bazowa istniejących ustaleń |
| `-i, --ignore-path` | plik wzorców pomijanych ścieżek |

## Pułapki

- `-f json` pisze na stderr; potok do `jq` bez `2>&1` albo `-o` jest pusty.
- Konfiguracje sprzed 2024 mają reguły formatowania — każda kończy się `Unknown rule` i kodem 2.
- Stylelint szuka `.stylelintrc*` w górę drzewa katalogów; nieoczekiwane ustalenia sprawdź
  `--print-config`.
- Pakiety `stylelint-config-*`, `postcss-scss`, `stylelint-scss` muszą być w `node_modules`
  projektu — globalnie ich nie ma.
- Komentarz `/* stylelint-disable */` bez nazwy reguły wyłącza wszystko do końca pliku; w kontroli
  dodaj `--report-needless-disables`.

## Weryfikacja wyniku

Po zmianie arkuszy: `stylelint 'src/**/*.{css,scss}' --max-warnings 0` z kodem 0, raport
`-f json -o` bez wpisów w `parseErrors`, przy `--fix` przejrzany `git diff`, na koniec podgląd
strony (`shot-scraper`) dla arkuszy, w których usunięto duplikaty.

## Pliki paczki

- `assets/stylelintrc-poprawnosc.yml` — zestaw reguł poprawności bez zależności od pakietów npm;
  kopiuj jako `.stylelintrc.yml` do projektu bez własnej konfiguracji.
- `references/reguly-i-konfiguracja.md` — czytaj, gdy dobierasz reguły ponad zestaw podstawowy,
  konfigurujesz SCSS i Less przez `overrides`, wymuszasz zmienne CSS zamiast stałych kolorów,
  wpinasz Stylelint w pre-commit albo CI lub migrujesz konfigurację ze starszej wersji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stylelint` · danaco-id-1110 · plik `SKILL.md`
