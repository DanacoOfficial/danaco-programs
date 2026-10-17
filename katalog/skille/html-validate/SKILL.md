---
name: html-validate
description: "Waliduje HTML offline regułami poprawności, dostępności (WCAG) i stylu znaczników programem html-validate 11: pliki, katalogi i standardowe wejście, raport tekstowy, codeframe, JSON i checkstyle do CI, poprawki --fix dla reguł mechanicznych, konfiguracja .htmlvalidate.json z presetami. Używaj zawsze, gdy zadanie brzmi: zwaliduj HTML, sprawdź stronę przed wdrożeniem, img bez alt, brak lang, kontrola znaczników w CI albo pre-commit, sprawdź HTML z generatora stron, także gdy użytkownik nie wymienia html-validate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1084
  program: html-validate
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "11.16.1"
---

# html-validate — walidacja HTML regułami

html-validate parsuje statyczny HTML i sprawdza go regułami z presetów (`recommended`, `standard`,
`a11y`, `document`, `prettier`) albo z pliku `.htmlvalidate.json`. Działa lokalnie, bez sieci i bez
przeglądarki, więc mieści się w pre-commit i w każdej kontroli w CI. Domyślny preset `recommended` łączy
poprawność składni, wymagane atrybuty, reguły WCAG i styl zapisu.

## Kiedy html-validate, a kiedy inny program

- **html-validate** — szybka kontrola wielu plików według reguł projektu (dostępność, styl, wymagane
  atrybuty), wynik maszynowy do CI, `--fix` dla reguł mechanicznych.
- **vnu** — zgodność ze specyfikacją WHATWG jak na validator.w3.org; uzupełnia, nie zastępuje.
- **lychee** — martwe odnośniki w wygenerowanej stronie.
- **pa11y**, **lighthouse** — dostępność i jakość strony wyrenderowanej w przeglądarce (treść
  dokładana przez JavaScript, kontrast).
- **stylelint** — arkusze CSS.

## Zasady pracy

1. **Reguły zmieniaj w pliku, nie samą flagą `--rule`.** `--rule` bez `-p` zastępuje cały preset:
   `html-validate --rule 'wcag/h37:off' zla.html` kończy się kodem 0, bo nie zostaje żadna inna
   reguła. Jednorazowo: `-p recommended --rule 'wcag/h37:off'`; na stałe `.htmlvalidate.json`
   z `extends`.
2. **Kod 0 bez wyjścia to sukces, kod 1 to zgłoszenia.** W kontroli wystarczy kod wyjścia;
   `--max-warnings 0` zamienia też ostrzeżenia w porażkę.
3. **`--fix` naprawia mało.** W 11.16.1 poprawia m.in. `doctype-style`; nie dodaje cudzysłowów
   (`attr-quotes`), nie usuwa wartości atrybutów logicznych, nie uzupełnia `alt` ani `lang`.
   Nadpisuje pliki, więc uruchamiaj go w repozytorium z czystym drzewem i przeglądaj diff.
4. **Katalog to tylko `.html`.** Inne rozszerzenia podaj `--ext html,htm`; szablony (Twig, JSX, Vue)
   wymagają wtyczek i `transform` w konfiguracji — prościej walidować wygenerowany wynik.
5. **HTML z potoku waliduj przez `--stdin --stdin-filename nazwa.html`**, żeby raport wskazywał
   rozpoznawalny plik.
6. **Kilka formatów naraz:** `-f text,checkstyle=wynik.xml` — człowiek widzi tekst, CI czyta plik.

## Przepisy

Strona z brakiem `lang` i `alt` — dwa błędy, kod 1; strona poprawna przechodzi cicho:

```bash przepis
html-validate "$SKILL_DIR/assets/dobra.html" && echo "dobra: kod 0"
html-validate "$SKILL_DIR/assets/zla.html" > wynik.txt || echo "zla: kod $?"
grep -oE '(element-required-attributes|wcag/h37)$' wynik.txt | sort
# oczekiwane: dobra: kod 0
# oczekiwane: zla: kod 1
# oczekiwane: element-required-attributes
# oczekiwane: wcag/h37
```

Preset a flaga `--rule`: sama flaga gubi preset, plik z `extends` wyłącza jedną regułę:

```bash przepis
cp "$SKILL_DIR/assets/zla.html" .
html-validate --rule 'wcag/h37:off' zla.html && echo "sama --rule: kod 0, preset zgubiony"
html-validate -p recommended --rule 'wcag/h37:off' zla.html > a.txt || grep -c ' error ' a.txt
printf '{\n  "extends": ["html-validate:recommended"],\n  "rules": { "wcag/h37": "off" }\n}\n' > .htmlvalidate.json
html-validate zla.html > b.txt || grep -o 'element-required-attributes' b.txt
# oczekiwane: sama --rule: kod 0, preset zgubiony
# oczekiwane: 1
# oczekiwane: element-required-attributes
```

Raport JSON i checkstyle jednym przebiegiem, standardowe wejście z nazwą pliku, zakres `--fix`:

```bash przepis
html-validate -f json,checkstyle=wynik.xml "$SKILL_DIR/assets/zla.html" > wynik.json || true
python3 -c "import json; print('reguły JSON:', len(json.load(open('wynik.json'))[0]['messages']))"
grep -c '<error ' wynik.xml
html-validate --stdin --stdin-filename strona.html < "$SKILL_DIR/assets/zla.html" > s.txt || head -2 s.txt | tail -1
printf '<!doctype html>\n<html lang="pl"><head><title>t</title></head><body><p class=a>x</p></body></html>\n' > f.html
html-validate --fix f.html > /dev/null || head -1 f.html
grep -c 'class=a' f.html
# oczekiwane: reguły JSON: 2
# oczekiwane: 2
# oczekiwane: strona.html
# oczekiwane: <!DOCTYPE html>
# oczekiwane: 1
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `-p, --preset nazwa[,nazwa]` | preset reguł: `recommended` (domyślny), `standard`, `a11y`, `document`, `prettier` |
| `-c, --config plik` | konfiguracja inna niż `.htmlvalidate.json` |
| `--rule reguła:waga` | reguła dodatkowa (`off`, `warn`, `error`); bez `-p` zastępuje preset |
| `-f, --formatter lista` | `text`, `codeframe`, `json`, `checkstyle`, `stylish`; `format=plik` zapisuje do pliku |
| `--max-warnings N` | kod 1 także przy ostrzeżeniach powyżej N |
| `--ext html,htm` | rozszerzenia brane z katalogu |
| `--stdin`, `--stdin-filename` | HTML ze standardowego wejścia |
| `--print-config plik` | złożona konfiguracja dla pliku |
| `--fix` | poprawki reguł mechanicznych (nadpisuje plik) |

`--init` jest interaktywne (pytania w terminalu) — w automatyzacji zapisz `.htmlvalidate.json`
samodzielnie.

## Pułapki

- Wynik różni się od validator.w3.org: inny zestaw reguł (WCAG, styl). Zgodność ze specyfikacją
  sprawdza `vnu`.
- Preset `recommended` nie zgłasza przeskoku nagłówków (`h1` → `h3`) ani podwójnego `h1` — włącz
  `heading-level` w konfiguracji.
- Treść dokładana przez JavaScript jest niewidoczna; stronę dynamiczną sprawdzaj po renderze
  (`pa11y`, `lighthouse`).
- `.htmlvalidate.json` jest szukany w górę drzewa katalogów; nieoczekiwane reguły sprawdź
  `--print-config`.

## Weryfikacja wyniku

Kod 0 dla całego katalogu wyjściowego generatora (`html-validate --ext html dist/`), konfiguracja
projektu w repozytorium, po `--fix` przejrzany diff, potem `vnu` dla zgodności ze specyfikacją
i `lychee` dla odnośników.

## Pliki paczki

- `assets/dobra.html`, `assets/zla.html`, `assets/styl.html` — strony próbne: poprawna, z brakiem
  `lang` i `alt`, z atrybutami bez cudzysłowów; użyj do sprawdzenia konfiguracji przed zmianą w projekcie.
- `references/konfiguracja-i-reguly.md` — czytaj, gdy dobierasz preset i reguły, piszesz
  `.htmlvalidate.json` albo wynik różni się od oczekiwanego.
- `references/formaty-fix-i-integracja-ci.md` — czytaj, gdy budujesz raport zbiorczy wielu stron,
  kontrolę w CI albo planujesz automatyczną naprawę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `html-validate` · danaco-id-1084 · plik `SKILL.md`
