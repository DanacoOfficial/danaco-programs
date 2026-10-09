---
name: vnu
description: "Nu Html Checker (vnu 26.9.16, ten sam silnik co validator.w3.org, własna Java 25 w pakiecie) — walidacja HTML według specyfikacji WHATWG oraz CSS i SVG: błędne zagnieżdżenia, niezamknięte elementy, duplikaty id, brak alt przy img, złe wartości atrybutów i ról ARIA, brak lang; pliki, całe katalogi (jednym wywołaniem), stdin; formaty gnu, json, xml, text; --Werror, --errors-only, filtry wyjątków. Obowiązkowy dla materiałów web: uruchamiaj po KAŻDEJ zmianie szablonu HTML (na wyrenderowanym wyniku, nie na pliku .j2/.twig) i przed wdrożeniem. Użyj, gdy pada „sprawdź poprawność HTML”, „walidacja jak validator.w3.org”, „zmieniłem szablon strony”, „błędy HTML w katalogu dist/”, „raport walidacji do CI”. Dostępność WCAG (kontrast, landmarki, nazwy dostępne) → achecker (IBM) lub pa11y/axe; konfigurowalny lint HTML → html-validate."
---

# vnu (Nu Html Checker) — walidacja HTML, CSS i SVG

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`vnu` sprawdza dokumenty tym samym silnikiem, który działa na validator.w3.org/nu: parser HTML5 plus
reguły modelu treści (które elementy mogą być w których), wymagane atrybuty, poprawność wartości
(`id`, `href`, `role`, `type`…), unikalność `id`, a przy `--css`/`--also-check-css` także CSS i przy
`--svg` — SVG. Przeglądarka „naprawia” błędny HTML po cichu; `vnu` pokazuje, co naprawdę jest
w źródle, z numerem wiersza i kolumny.

**Zasada na tym serwerze** (rejestr: `"obowiazkowy_dla": ["web"]`): po każdej zmianie szablonu HTML
wyrenderuj stronę i uruchom `vnu` na wyniku, a przed wdrożeniem — na całym katalogu wynikowym jednym
wywołaniem (przepisy 3, 9, 10).

Przykładowe komunikaty (sprawdzone 29.09.2026):
- `error: An “img” element must have an “alt” attribute, except under certain conditions.`
- `info warning: Consider adding a “lang” attribute to the “html” start tag to declare the language of this document.`
- `error: Duplicate ID “a”.`, `error: Bad value “buton” for attribute “role” on element “a”.`
- `error: Element “p” not allowed as child of element “h1” in this context. (Suppressing further errors from this subtree.)`

### vnu a achecker i inne narzędzia jakości stron na serwerze

| Narzędzie | Co sprawdza | Na tym samym `bledny.html` (sprawdzone) | Kiedy |
|---|---|---|---|
| `vnu` | zgodność ze specyfikacją HTML/CSS/SVG | 9 błędów + 2 ostrzeżenia: `p`/`div`/`ul` w `h1`, brak `alt`, duplikat `id`, zła rola, niezamknięte `h1`, brak `lang` | każda zmiana szablonu, bramka wdrożenia |
| `achecker` 4.0.34 (IBM Equal Access, Chrome) | dostępność WCAG 2.2 | 4 naruszenia: `aria_role_allowed`, `html_lang_exists`, `img_alt_valid`, `skip_main_exists` + 2 potencjalne (tekst wyglądający na nagłówek) — **bez** duplikatu `id` i złych zagnieżdżeń | audyt dostępności, raport dla klienta |
| `html-validate` 11.16.1 | lint HTML z regułami do konfiguracji | 12 błędów z nazwami reguł (`no-dup-id`, `element-permitted-content`, `wcag/h37`…); pokazał też `div` w `ul`, ukryty u vnu kaskadą | reguły projektu, szybki lint w edytorze |
| `pa11y`, `axe`, `lighthouse`, `unlighthouse` | dostępność, wydajność, SEO w przeglądarce | — | pełny audyt strony |
| `lychee`, `linkinator` | martwe odnośniki | — | przed publikacją |

`vnu` i `achecker` się uzupełniają: `vnu` mówi, czy HTML jest poprawny, `achecker` — czy strona jest
dostępna (nawigacja do treści głównej, nazwy dostępne, kontrast w przeglądarce). Poprawny HTML nie
jest automatycznie dostępny, a narzędzie dostępności nie zgłosi duplikatu `id` ani złego zagnieżdżenia.

Kiedy NIE używać `vnu`:
- na surowych szablonach (`.j2`, `.twig`, `.hbs`, JSX) — zgłasza składnię szablonu jako błędy
  (`Bad value “p-{{ p.sku }}” for attribute “id”`); najpierw wyrenderuj (przepis 9);
- dla treści tworzonej wyłącznie przez JavaScript (SPA) — waliduj zrzut DOM po renderze
  (np. zapisany przez `playwright`);
- dla lokalnych serwerów przez URL — `vnu` odmawia adresów prywatnych (`non-document-error io:
  Forbidden host.` dla `127.0.0.1`), użyj `curl … | vnu -` (przepis 7).

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone) |
|---|---|
| Polecenie | `vnu` → `/danaco-nexus/danaco-programs/bin/vnu` (dowiązanie) → `/danaco-nexus/danaco-programs/web/vnu/program/bin/vnu` |
| Nakładka | skrypt: `$DIR/java $JLINK_VM_OPTIONS -m vnu/nu.validator.client.SimpleCommandLineValidator "$@"` |
| Java | własny obraz jlink: `/danaco-nexus/danaco-programs/web/vnu/program/bin/java` → `openjdk version "25.0.4" 2026-07-21 LTS` (niezależny od `jdk-21` serwera) |
| Wersja | `vnu --version` → `26.9.16 (29f085e)` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/web.json`, `"polecenie": "vnu"`, dział `web` |
| Wywołanie z rejestru | `vnu --errors-only --skip-non-html --format json --stdout dist/ > vnu.json` |
| achecker | `/danaco-nexus/danaco-programs/bin/achecker` (Node + Chrome for Testing, `PUPPETEER_EXECUTABLE_PATH` → `/danaco-nexus/danaco-programs/bin/chrome`), wpis w `rejestr/testy.json` |

## 3. Pliki tymczasowe i cache

`vnu` nie zapisuje niczego na dysku — raport idzie na stderr (albo stdout z `--stdout`). Wyniki,
wyrenderowane strony do sprawdzenia i raporty JSON zapisuj w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`
(np. `vnu … --stdout dist/ > "$TMPDIR/vnu.json"`), nie w repozytorium i nie w `~`. `achecker` zapisuje
raporty w `--outputFolder` — też kieruj go do `$TMPDIR`.

## 4. Przegląd opcji

`vnu [OPCJE] PLIKI | KATALOG | URL | -` (katalogi przeglądane rekurencyjnie, `-` = stdin).

| Opcja | Znaczenie |
|---|---|
| `--format gnu\|json\|xml\|text` | format raportu; domyślnie `gnu` (`"plik":wiersz.kol-wiersz.kol: typ: komunikat`) |
| `--stdout` | raport na stdout zamiast stderr |
| `--errors-only` | tylko błędy (bez ostrzeżeń i informacji) |
| `--skip-info-messages` | bez komunikatów czysto informacyjnych (ostrzeżenia zostają) |
| `--Werror` | kod 1 także przy samych ostrzeżeniach |
| `--exit-zero-always` | zawsze kod 0 (raport informacyjny) |
| `--filterpattern REGEX` | pomiń komunikaty pasujące do wyrażenia (opcję podaje się raz — łącz wzorce `\|`) |
| `--filterfile PLIK` | wyrażenia z pliku, wiersz na wyrażenie, `#` komentarz |
| `--skip-non-html` | w katalogu sprawdzaj tylko `.html .htm .xhtml .xht` |
| `--also-check-css`, `--also-check-svg` | dodatkowo pliki `.css`/`.svg` jako CSS/SVG |
| `--css`, `--svg`, `--skip-non-css`, `--skip-non-svg` | wymuś tryb CSS/SVG |
| `--html` / `--xml` | parser HTML dla `.xhtml` / parser XML dla `.html` |
| `--no-langdetect` | bez wykrywania języka i kontroli `lang` |
| `--no-stream` | tryb buforowany (część błędów parsowania niefatalna) |
| `--asciiquotes` | proste cudzysłowy w komunikatach |
| `--user-agent`, `--additional-request-header "H: W"` | dla sprawdzania adresów URL |
| `--verbose` | wypisuj nazwy sprawdzanych plików |
| `--schema`, `--entities` | zaawansowane: własny schemat, encje |

Kody wyjścia: **0** — brak błędów (ostrzeżenia nie przeszkadzają), **1** — błędy (albo ostrzeżenia
przy `--Werror`, albo błąd dostępu do URL).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/vnu-proba"; mkdir -p "$P/dist"; cd "$P"`.

```bash
cat > dist/poprawny.html <<'EOF'
<!DOCTYPE html>
<html lang="pl">
<head><meta charset="utf-8"><title>Oferta Danaco</title></head>
<body><h1>Zażółć gęślą jaźń</h1><p>Opis produktu.</p><img src="logo.png" alt="Logo Danaco"></body>
</html>
EOF
cat > dist/bledny.html <<'EOF'
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Sklep</title></head>
<body>
<h1>Nagłówek <p>akapit w nagłówku</p>
<img src="a.png">
<div id="a"></div><div id="a"></div>
<ul><div>zły element</div></ul>
<a href="#" role="buton">link</a>
</body>
</html>
EOF
```

### Przepis 1. Dokument poprawny i błędny

```bash
vnu dist/poprawny.html; echo $?      # (brak wyjścia) 0 — 0,51 s, 270 MB RAM
vnu dist/bledny.html; echo $?        # 11 komunikatów na stderr, kod 1
# "file:…/dist/bledny.html":5.14-5.16: error: Element “p” not allowed as child of element “h1” in this context. (Suppressing further errors from this subtree.)
# "file:…/dist/bledny.html":6.1-6.17: error: An “img” element must have an “alt” attribute, except under certain conditions. …
# "file:…/dist/bledny.html":7.19-7.30: error: Duplicate ID “a”.
# "file:…/dist/bledny.html":9.1-9.25: error: Bad value “buton” for attribute “role” on element “a”.
# "file:…/dist/bledny.html":5.1-5.4: error: Unclosed element “h1”.
# "file:…/dist/bledny.html":1.16-2.6: info warning: Consider adding a “lang” attribute to the “html” start tag …
```

Polskie znaki w dokumencie z `<meta charset="utf-8">` nie dają żadnych komunikatów.

### Przepis 2. Kaskada błędów — naprawiaj od pierwszego

Niezamknięte `<h1>` w wierszu 5 sprawia, że `div` (w. 7) i `ul` (w. 8) są zgłaszane jako „niedozwolone
w `h1`”, a błąd `div` w `ul` jest w ogóle ukryty („Suppressing further errors from this subtree”).
Po zamknięciu `h1` uruchom `vnu` ponownie — część komunikatów zniknie, a mogą pojawić się nowe
(`html-validate` na tym samym pliku pokazał od razu `<div> element is not permitted as content under <ul>`).

### Przepis 3. Cały katalog jednym wywołaniem (i dlaczego nie pętla)

```bash
vnu --errors-only dist/                 # BEZ --skip-non-html: .css, .svg, .txt sprawdzane jako HTML
# styl.css": error: Non-space characters found without seeing a doctype first. …   ← fałszywe
vnu --errors-only --skip-non-html dist/ # tylko pliki HTML
# 201 stron w katalogu: 0,62 s, 286 MB
for f in strona-*.html; do vnu "$f"; done   # 20 plików: 11,3 s (0,56 s na plik — start JVM)
```

200 stron: jedno wywołanie 0,6 s, pętla ok. 110 s. Zawsze podawaj katalog albo listę plików.

### Przepis 4. Poziomy komunikatów i kody wyjścia

```bash
printf '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>T</title></head><body><p>x</p></body></html>\n' > dist/ostrzezenie.html
vnu dist/ostrzezenie.html; echo $?                  # info warning: Consider adding a “lang” … / 0
vnu --Werror dist/ostrzezenie.html; echo $?         # 1
vnu --errors-only dist/bledny.html 2>&1 | wc -l     # 9 (bez 2 ostrzeżeń)
vnu --skip-info-messages dist/bledny.html 2>&1 | wc -l   # 11 — ostrzeżenia typu „info warning” zostają
vnu --exit-zero-always dist/bledny.html; echo $?    # 0
```

W bramce jakości stron Danaco (zero zastrzeżeń) używaj `--Werror`; `--exit-zero-always` tylko
w raportach informacyjnych.

### Przepis 5. JSON do CI i raportów

```bash
vnu --format json --stdout dist/bledny.html | jq -c '{liczba: (.messages|length),
  typy: ([.messages[] | (.type + (if .subType then "/"+.subType else "" end))] | group_by(.) | map({(.[0]): length}) | add)}'
# {"liczba":11,"typy":{"error":9,"info/warning":2}}
vnu --format json --stdout dist/bledny.html | jq -c '.messages[1] | {type, lastLine, firstColumn, lastColumn}'
# {"type":"error","lastLine":6,"firstColumn":1,"lastColumn":17}
vnu --errors-only --skip-non-html --format json --stdout dist/ \
  | jq -r '.messages | group_by(.url) | map("\(length)\t\(.[0].url | sub(".*/";""))") | .[]' | sort -rn
```

Pola (sprawdzone): `type` (`error`, `info` z `subType: "warning"`), `url`, `firstLine`, `lastLine`,
`firstColumn`, `lastColumn`, `message`, `extract` (fragment źródła), `hiliteStart`, `hiliteLength`. Inne formaty: `--format text` (czytelny dla
człowieka: `Error: … From line 5, column 14; to line 5, column 16 in resource …`), `--format xml`
(`<messages xmlns="http://n.validator.nu/messages/">`).

### Przepis 6. CSS i SVG

```bash
printf 'body { colr: red; margin: 0 }\n.a { width: 10px 20px; }\n' > dist/styl.css
vnu --css dist/styl.css
# styl.css":1.14-1.16: error: CSS: “colr”: Property “colr” doesn't exist.
# styl.css":2.18-2.21: error: CSS: “width”: Too many values or values are not recognized.
vnu --errors-only --skip-non-html --also-check-css --also-check-svg dist/
# ikona.svg": error: The “foo” element is a completely-unknown element that is not allowed anywhere in any SVG …
```

### Przepis 7. Strona z lokalnego serwera deweloperskiego

```bash
vnu http://127.0.0.1:18765/bledny.html
# "http://127.0.0.1:18765/bledny.html": non-document-error io: Forbidden host.   (kod 1)
curl -s http://127.0.0.1:18765/bledny.html | vnu --errors-only -     # działa: 9 błędów
curl -s http://127.0.0.1:18765/poprawny.html | vnu -; echo $?        # 0
```

`vnu` blokuje adresy prywatne (ochrona przed SSRF). Strony z serwera deweloperskiego (Astro, Vite,
Hugo `serve`, `python -m http.server`) pobieraj `curl` i podawaj na stdin; komunikaty mają wtedy pustą
nazwę zasobu (`:5.14-5.16: error: …`). Adresy publiczne sprawdza bezpośrednio (`--user-agent`,
`--additional-request-header` dla stron za prostą autoryzacją).

### Przepis 8. Świadome wyjątki

```bash
vnu --errors-only --filterpattern '.*(Duplicate ID|role).*' dist/bledny.html 2>&1 | wc -l   # 7 zamiast 9
printf '# znane wyjątki — zadanie do naprawy, usunąć po poprawce\n.*Duplicate ID.*\n.*Bad value .buton.*\n' > vnu-wyjatki.txt
vnu --errors-only --filterfile vnu-wyjatki.txt dist/bledny.html 2>&1 | wc -l                # 7
```

Plik wyjątków trzymaj w repozytorium obok konfiguracji CI, z komentarzem „dlaczego” przy każdym
wzorcu. Wzorzec działa na treść komunikatu we wszystkich plikach naraz.

### Przepis 9. Po każdej zmianie szablonu: najpierw render, potem vnu

```bash
vnu --errors-only szablony/baza.html.j2
# error: Bad value “p-{{ p.sku }}” for attribute “id” on element “article” …   ← fałszywe: to składnia Jinja
/usr/bin/python3 render.py zbudowane/katalog.html      # jinja2 3.1.6 w systemowym Pythonie
vnu --errors-only zbudowane/katalog.html
# katalog.html":8.1-8.19: error: Duplicate ID “p-A1”.   ← prawdziwy błąd: dwa produkty z tym samym SKU w danych
```

Błędy takie jak duplikat `id` zależą od **danych**, więc renderuj szablon na danych reprezentatywnych
(także brzegowych: puste listy, powtórzenia, długie teksty). Dla generatorów stron (Astro, Hugo,
Eleventy, Next w trybie statycznym) waliduj katalog wynikowy budowy (`dist/`, `public/`, `out/`).
`alt=""` (obraz dekoracyjny) nie jest dla `vnu` błędem — czy obraz naprawdę jest dekoracyjny,
oceni `achecker`.

### Przepis 10. Hak `lefthook`: render i walidacja przed commitem

```yaml
# lefthook.yml
pre-commit:
  piped: true
  jobs:
    - name: render-szablonow
      glob: "szablony/*.j2"
      run: /usr/bin/python3 render.py zbudowane/katalog.html
    - name: vnu
      glob: "{szablony/*.j2,*.html}"
      run: vnu --errors-only --skip-non-html zbudowane/
```

Sprawdzone `lefthook run pre-commit`: `✔️ render-szablonow`, potem `vnu` zatrzymał commit błędem
`Duplicate ID “p-A1”`. `piped: true` gwarantuje, że walidacja działa na świeżo wyrenderowanych plikach.

### Przepis 11. Bramka wdrożenia strony

```bash
npm run build                                           # albo inny generator → dist/
vnu --Werror --skip-non-html --also-check-css dist/ || { echo "HTML/CSS niepoprawny — wdrożenie wstrzymane" >&2; exit 1; }
achecker --policies WCAG_2_2 --outputFormat json --outputFolder "$TMPDIR/achecker" dist/index.html   # dostępność
lychee --offline --no-progress dist/                     # odnośniki wewnętrzne (lychee 0.24.2: File not found …)
```

Kolejność: poprawność (`vnu`) → dostępność (`achecker`/`pa11y`) → odnośniki (`lychee`) → wydajność
(`lighthouse`). Każdy krok kończy się kodem 1 przy problemach.

### Przepis 12. achecker obok vnu — dostępność tej samej strony (uruchomione)

```bash
achecker --policies WCAG_2_2 --outputFormat json --outputFolder "$TMPDIR/achecker" dist/bledny.html; echo $?   # 1, ok. 1 s
F=$(find "$TMPDIR/achecker" -name 'bledny.html.json')
jq '.summary.counts | {violation, potentialviolation, recommendation, pass}' "$F"
# {"violation":4,"potentialviolation":2,"recommendation":2,"pass":53}
jq -r '[.results[] | select(.level=="violation") | .ruleId] | unique | .[]' "$F"
# aria_role_allowed  html_lang_exists  img_alt_valid  skip_main_exists
```

Wspólne z `vnu`: brak `alt`, zła rola, brak `lang`. Tylko `achecker`: brak nawigacji do treści głównej
(`skip_main_exists` — brak `<main>` lub linku „przejdź do treści”), podejrzenia tekstów wyglądających
jak nagłówki. Tylko `vnu`: duplikat `id`, niedozwolone zagnieżdżenia, niezamknięte elementy.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `achecker`, `pa11y`, `axe` | dostępność po walidacji (przepis 12) |
| `html-validate` | reguły projektu (`.htmlvalidate.json`), szybki lint; uzupełnia kaskady `vnu` |
| `lychee`, `linkinator` | odnośniki w zwalidowanym katalogu |
| `lighthouse`, `unlighthouse` | wydajność i SEO po poprawności |
| `stylelint` | styl i reguły CSS projektu (`vnu --css` sprawdza tylko zgodność ze specyfikacją) |
| `playwright` | zrzut DOM aplikacji SPA do pliku przed `vnu` |
| `jq` | raporty z `--format json` (przepis 5) |
| `lefthook` | hak z renderem i walidacją (przepis 10) |
| `curl` | strony z serwera deweloperskiego przez stdin (przepis 7) |
| `bramka` | nie uruchamia `vnu` (Python/JS/Go/Rust) — walidację HTML dodaj jako krok haka lub CI |

## 7. Wydajność

| Pomiar | Wynik |
|---|---|
| jeden mały plik (`hyperfine`, 5 przebiegów) | 551 ms ± 20 (prawie w całości start JVM) |
| katalog 201 stron | 0,62 s, 286 MB RAM |
| pętla po 20 plikach | 11,3 s |

- Koszt stały to start Javy (ok. 0,5 s i ok. 270 MB) — samo sprawdzanie stron jest bardzo szybkie.
  Zawsze jedno wywołanie na katalog lub listę plików (`fd -e html -X vnu --errors-only`).
- Nie ustawiaj `JAVA_TOOL_OPTIONS` dla `vnu`: z `-XX:TieredStopAtLevel=1` (nawet z `-Xss4m`) walidacja
  kończy się `StackOverflowError while evaluating HTML schema. The checker requires a java thread stack size
  of at least 512k.` i kodem 1, a komunikat `Picked up JAVA_TOOL_OPTIONS` zanieczyszcza raport.
- `achecker` uruchamia Chrome — na pojedynczej stronie ok. 1 s w tej próbie; całe witryny sprawdzaj
  na próbce stron reprezentatywnych dla każdego szablonu.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Bad value “{{ … }}” for attribute …` | walidowany surowy szablon | render, potem `vnu` na wyniku (przepis 9) |
| `Non-space characters found without seeing a doctype first` dla `.css`/`.txt` | katalog bez `--skip-non-html` | `--skip-non-html` (+ `--also-check-css` dla CSS) |
| `non-document-error io: Forbidden host.` | URL z adresem prywatnym/lokalnym | `curl -s URL \| vnu -` |
| kilka błędów „not allowed as child of element h1” | jeden niezamknięty element (kaskada) | napraw pierwszy błąd w kolejności wierszy i sprawdź ponownie |
| CI przechodzi mimo `Consider adding a “lang” attribute` | ostrzeżenia nie zmieniają kodu wyjścia | `--Werror` |
| brak raportu w pliku przy `> plik` | raport idzie na stderr | `--stdout` lub `2> plik` |
| `StackOverflowError while evaluating HTML schema` | zmienione opcje JVM (np. `JAVA_TOOL_OPTIONS`) | `env -u JAVA_TOOL_OPTIONS vnu …` |
| walidacja 200 stron trwa minuty | pętla — start JVM na każdy plik | jedno wywołanie z katalogiem |
| strona po polsku z `lang="en"` nie dała ostrzeżenia | wykrywanie języka nie zgłosiło tej rozbieżności (sprawdzone na ok. 700 znakach tekstu) | ręczna kontrola `lang` w szablonie; `html-validate`/`achecker` dla obecności `lang` |
| `alt=""` przechodzi bez uwag | pusty `alt` jest poprawny dla obrazów dekoracyjnych | ocena treści: `achecker`, przegląd człowieka |

## 9. Checklista

- [ ] Szablon zmieniony → wyrenderowany na danych reprezentatywnych → `vnu` na wyniku.
- [ ] Katalog wynikowy jednym wywołaniem: `vnu --skip-non-html [--also-check-css] dist/`.
- [ ] Bramka: `--Werror`; raport do CI: `--format json --stdout`.
- [ ] Wyjątki tylko przez plik `--filterfile` z komentarzami i terminem usunięcia.
- [ ] Strony z serwera lokalnego przez `curl … | vnu -`.
- [ ] Po `vnu`: dostępność (`achecker`), odnośniki (`lychee`), wydajność (`lighthouse`).
- [ ] Raporty w `$TMPDIR`, nie w repozytorium.

## 10. Ścieżka nauki

1. **Podstawy (15 min).** Przepisy 1–2: czytanie komunikatów (wiersz.kolumna), kaskady błędów.
2. **Skala.** Przepis 3: katalogi, `--skip-non-html`, koszt startu JVM.
3. **Automatyzacja.** Przepisy 4–5, 8: poziomy, kody wyjścia, JSON, wyjątki.
4. **Szablony i generatory.** Przepisy 9–10: render na danych, hak `lefthook`.
5. **Pełna kontrola strony.** Przepisy 6–7, 11–12: CSS/SVG, serwer lokalny, bramka wdrożenia,
   porównanie z `achecker`; następnie reguły `html-validate` projektu i raporty `achecker` (HTML, XLSX)
   dla klienta.

## 11. Licencja

Nu Html Checker — licencja MIT (kod projektu) z komponentami na licencjach Apache 2.0/BSD; obraz Javy
(OpenJDK 25) — GPLv2 z wyjątkiem Classpath. Wywołanie jako osobny program nie ogranicza sprawdzanych
stron.
