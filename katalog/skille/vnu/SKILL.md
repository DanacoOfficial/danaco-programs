---
name: vnu
description: "Waliduje HTML, CSS i SVG silnikiem validator.w3.org (Nu Html Checker 26.9, własna Java w pakiecie): zgodność ze specyfikacją WHATWG, niedozwolone zagnieżdżenia, niezamknięte elementy, duplikaty id, brak alt, złe wartości atrybutów i ról ARIA, brak lang; pliki, całe katalogi jednym wywołaniem, standardowe wejście; raport gnu, json, xml, text. Używaj zawsze, gdy zadanie brzmi: sprawdź poprawność HTML, walidacja jak validator.w3.org, zmieniłem szablon strony, błędy HTML w dist/, kontrola wdrożenia strony, raport walidacji do CI, także gdy użytkownik nie wymienia vnu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1115
  program: vnu
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "26.9.16"
---

# vnu — walidacja HTML, CSS i SVG według specyfikacji

`vnu` to Nu Html Checker, ten sam silnik co validator.w3.org/nu: parser HTML5, model treści (co może
być w czym), wymagane atrybuty, poprawność wartości (`id`, `role`, `type`), unikalność `id`, a z
`--css` i `--svg` także CSS i SVG. Przeglądarka po cichu naprawia błędny HTML; `vnu` pokazuje, co
jest w źródle, z wierszem i kolumną. Działa offline na własnym obrazie Javy (OpenJDK 25,
`web/vnu/program`), niezależnie od JDK serwera.

## Kiedy vnu, a kiedy inny program

- **vnu** — zgodność ze specyfikacją; obowiązkowo po każdej zmianie szablonu (na wyrenderowanym
  wyniku) i przed wdrożeniem strony.
- **html-validate** — reguły projektu (`.htmlvalidate.json`), styl zapisu, szybki lint w pre-commit;
  pokazuje też błędy, które `vnu` ukrywa w kaskadzie.
- **achecker**, **pa11y** — dostępność WCAG wyrenderowanej strony (nawigacja do treści, nazwy
  dostępne); `vnu` nie oceni, czy strona jest dostępna.
- **lychee** — martwe odnośniki; **lighthouse** — wydajność i SEO; **stylelint** — reguły CSS projektu
  (`vnu --css` sprawdza tylko zgodność ze specyfikacją).

## Zasady pracy

1. **Waliduj wynik, nie szablon.** Na `.j2`, `.twig`, JSX `vnu` zgłasza składnię szablonu
   (`Bad value “p-{{ p.sku }}” for attribute “id”`). Renderuj na danych reprezentatywnych — duplikaty
   `id` biorą się zwykle z danych.
2. **Katalog jednym wywołaniem.** Start JVM kosztuje ok. 0,5 s na wywołanie, sprawdzenie strony —
   milisekundy: 200 stron to 0,6 s jednym wywołaniem i ok. 110 s w pętli.
3. **W katalogu dodaj `--skip-non-html`.** Bez niej `.css` i `.txt` są sprawdzane jako HTML
   (`Non-space characters found without seeing a doctype first`); CSS i SVG dołącz świadomie
   `--also-check-css`, `--also-check-svg`.
4. **Raport idzie na stderr.** Do pliku i potoku: `--format json --stdout`.
5. **Naprawiaj od pierwszego błędu.** Jeden niezamknięty element daje kaskadę „not allowed as child”
   i ukrywa dalsze błędy („Suppressing further errors from this subtree”); po poprawce sprawdź ponownie.
6. **Ostrzeżenia nie zmieniają kodu wyjścia.** Kontrola „zero zastrzeżeń” wymaga `--Werror`;
   `--exit-zero-always` tylko w raportach informacyjnych.
7. **Serwer lokalny przez standardowe wejście.** Adresy prywatne są blokowane
   (`non-document-error io: Forbidden host.`); użyj `curl -s URL | vnu -`.
8. **Nie ustawiaj `JAVA_TOOL_OPTIONS`.** Zmienione opcje JVM kończą się `StackOverflowError while
   evaluating HTML schema`; w razie potrzeby `env -u JAVA_TOOL_OPTIONS vnu …`.

## Przepisy

Strona poprawna przechodzi cicho, błędna daje 9 błędów i 2 ostrzeżenia z kodem 1:

```bash przepis
vnu "$SKILL_DIR/assets/poprawna.html" && echo "poprawna: kod 0"
vnu "$SKILL_DIR/assets/bledna.html" 2> raport.txt || echo "bledna: kod $?"
grep -c ': error: ' raport.txt
grep -o 'Duplicate ID “a”' raport.txt
grep -o 'Bad value “buton” for attribute “role”' raport.txt
# oczekiwane: poprawna: kod 0
# oczekiwane: bledna: kod 1
# oczekiwane: 9
# oczekiwane: Duplicate ID “a”
# oczekiwane: Bad value “buton” for attribute “role”
```

Katalog z arkuszem: bez `--skip-non-html` CSS czytany jako HTML, z `--also-check-css` sprawdzany
jako CSS; raport JSON na stdout:

```bash przepis
mkdir dist && cp "$SKILL_DIR"/assets/*.html dist/ && printf 'body { colr: red }\n' > dist/styl.css
vnu --errors-only dist/ 2> r1.txt || grep -c 'styl.css.*doctype' r1.txt
vnu --errors-only --skip-non-html --also-check-css dist/ 2> r2.txt || grep -o 'Property “colr” doesn.t exist' r2.txt
vnu --format json --stdout --skip-non-html dist/ > raport.json || true
python3 -c "import json; m=json.load(open('raport.json'))['messages']; print('json:', len(m), 'komunikatów,', sum(x['type']=='error' for x in m), 'błędów')"
# oczekiwane: 1
# oczekiwane: Property “colr” doesn't exist
# oczekiwane: json: 11 komunikatów, 9 błędów
```

Poziomy i kontrola: `--Werror` dla ostrzeżeń, filtr wyjątków, strona z serwera lokalnego przez stdin:

```bash przepis
printf '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>T</title></head><body><p>x</p></body></html>\n' > ostrzezenie.html
vnu ostrzezenie.html 2> /dev/null && echo "bez --Werror: kod 0"
vnu --Werror ostrzezenie.html 2> /dev/null || echo "z --Werror: kod $?"
vnu --errors-only --filterfile "$SKILL_DIR/assets/wyjatki-przyklad.txt" "$SKILL_DIR/assets/bledna.html" 2> f.txt || grep -c ': error: ' f.txt
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
cp "$SKILL_DIR/assets/bledna.html" .
python3 -m http.server "$P" --bind 127.0.0.1 > /dev/null 2>&1 & SRV=$!; trap 'kill $SRV 2>/dev/null || true' EXIT; sleep 1
vnu "http://127.0.0.1:$P/bledna.html" 2> u.txt || grep -o 'Forbidden host' u.txt
curl -s "http://127.0.0.1:$P/bledna.html" > pobrana.html
vnu --errors-only - < pobrana.html 2> s.txt || grep -c ': error: ' s.txt
# oczekiwane: bez --Werror: kod 0
# oczekiwane: z --Werror: kod 1
# oczekiwane: 7
# oczekiwane: Forbidden host
# oczekiwane: 9
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `vnu PLIKI \| KATALOG \| URL \| -` | katalogi rekurencyjnie, `-` = standardowe wejście |
| `--format gnu\|json\|xml\|text` | format raportu (domyślnie `gnu`: `"plik":w.k-w.k: typ: komunikat`) |
| `--stdout` | raport na stdout zamiast stderr |
| `--errors-only` | bez ostrzeżeń i informacji |
| `--Werror`, `--exit-zero-always` | kod 1 przy ostrzeżeniach / zawsze kod 0 |
| `--skip-non-html`, `--also-check-css`, `--also-check-svg` | dobór plików w katalogu |
| `--css`, `--svg` | wymuszony tryb CSS albo SVG |
| `--filterpattern REGEX`, `--filterfile plik` | pomijanie komunikatów (wzorce łącz `\|`, plik: wzorzec na wiersz, `#` komentarz) |
| `--no-langdetect` | bez wykrywania języka treści |
| `--user-agent`, `--additional-request-header "N: W"` | przy sprawdzaniu publicznych adresów |

Pola JSON: `type` (`error`, `info` z `subType: "warning"`), `url`, `firstLine`, `lastLine`,
`firstColumn`, `lastColumn`, `message`, `extract`.

## Pułapki

- Komunikaty ze standardowego wejścia mają pustą nazwę zasobu (`:6.14-6.16: error: …`) — przy
  wielu stronach waliduj pliki zapisane na dysku.
- `alt=""` jest poprawny (obraz dekoracyjny); czy obraz naprawdę jest dekoracyjny, ocenia człowiek
  albo `achecker`.
- Strona po polsku z `lang="en"` nie zawsze daje ostrzeżenie — `lang` sprawdzaj w szablonie.
- Treść SPA tworzona JavaScriptem: waliduj zrzut DOM po renderze (`chrome --headless=new
  --dump-dom URL > dom.html` albo `shot-scraper html`).

## Weryfikacja wyniku

`vnu --Werror --skip-non-html --also-check-css dist/` z kodem 0 na wyniku budowy, każdy wyjątek
w pliku `--filterfile` z komentarzem i terminem usunięcia, potem dostępność (`achecker`, `pa11y`),
odnośniki (`lychee`), wydajność (`lighthouse`).

## Pliki paczki

- `assets/poprawna.html`, `assets/bledna.html` — strony próbne (poprawna i z dziewięcioma błędami:
  kaskada `h1`, brak `alt`, duplikat `id`, zła rola, brak `lang`); użyj do sprawdzenia opcji.
- `assets/wyjatki-przyklad.txt` — wzór pliku wyjątków dla `--filterfile` z komentarzami.
- `references/integracja-i-wydajnosc.md` — czytaj, gdy budujesz kontrolę wdrożenia, hak pre-commit
  z renderem szablonów, raport JSON dla wielu stron, porównujesz wynik z `achecker` lub
  `html-validate` albo walidacja trwa za długo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vnu` · danaco-id-1115 · plik `SKILL.md`
