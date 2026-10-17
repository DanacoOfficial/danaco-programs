---
name: achecker
description: "Audytuje dostępność stron, plików i katalogów HTML regułami IBM Equal Access według WCAG 2.2, 2.1 i 2.0 w Chrome for Testing (IBM Equal Access Accessibility Checker 4.0.34): naruszenia z XPath, obliczony kontrast tekstu, brak alt, lang, etykiet formularzy, landmarków; raport JSON, HTML, CSV, XLSX, kontrola z --failLevels, baseline. Używaj jako drugiego, niezależnego od axe audytu WCAG, do raportu dostępności dla klienta (HTML, XLSX), do kontroli kontrastu i etykiet formularzy oraz w kontroli przed publikacją strony. Szybki audyt w CI regułami axe to axe, wiele podstron z mapy strony pa11y-ci, ocena całego serwisu z wydajnością unlighthouse-ci i lighthouse."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie achecker (reguły pobierane z able.ibm.com, wymaga sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0999
  program: achecker
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.0.34"
---

# achecker — audyt dostępności regułami IBM Equal Access

achecker renderuje stronę w przeglądarce bez okna i sprawdza ją zestawem reguł IBM (inny silnik niż
axe-core i HTML_CodeSniffer z pa11y). Różne silniki łapią różne problemy — dwa audyty razem dają
pełniejszy obraz niż jeden.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `achecker` → nakładka (Node, `PUPPETEER_EXECUTABLE_PATH` = Chrome z `bin/chrome`) → `web/kontrola-stron/program` |
| wersja | 4.0.34, archiwum reguł `latest` (13 lipca 2026) |
| sieć | reguły pobierane z `able.ibm.com` przy każdym uruchomieniu — bez sieci audyt się nie uda |
| czas | jedna strona 4 s |
| kody wyjścia | 0 — nic na poziomach `failLevels`; 1 — są naruszenia (także przy domyślnych poziomach); brak pliku `summary_*.json` oznacza błąd uruchomienia |

Kiedy co innego: audyt w CI regułami axe z tagami WCAG — `axe`; pojedyncza strona dwoma silnikami
(axe i htmlcs) — `pa11y`; wiele podstron z mapy strony — `pa11y-ci`; cały serwis z wydajnością i SEO —
`unlighthouse-ci`, `lighthouse`; poprawność samego HTML — `vnu`, `html-validate`.

## Opcje

Flagi wiersza poleceń działają (sprawdzone 10.10.2026); te same pola można zapisać w `.achecker.yml`
w katalogu roboczym.

| Opcja | Działanie |
|---|---|
| `--policies WCAG_2_2` | zestaw reguł: `WCAG_2_2`, `WCAG_2_1`, `WCAG_2_0`, `IBM_Accessibility`; lista: `achecker archives` |
| `--ruleArchive ID` | konkretne archiwum reguł (np. `13July2026`) — powtarzalne wyniki w czasie |
| `--failLevels violation,potentialviolation` | poziomy, które dają kod 1 |
| `--reportLevels …` | poziomy w raporcie (`violation`, `potentialviolation`, `recommendation`, `potentialrecommendation`, `manual`, `pass`) |
| `--outputFormat json,html,csv,xlsx` | formaty raportu |
| `--outputFolder KATALOG` | katalog raportów (domyślnie `results/` w bieżącym) |
| `--baselineFolder KATALOG` | znane naruszenia pomijane w kolejnych skanach |
| wejście | plik HTML, katalog, adres URL albo plik z listą adresów |

## Przepisy

### Audyt pliku i lista naruszeń

```bash przepis
cat > strona.html <<'EOF'
<!DOCTYPE html>
<html><head><title>Sklep</title></head>
<body><main><h1>Oferta</h1>
<img src="logo.png">
<p style="color:#aaaaaa;background:#ffffff">Promocja tygodnia</p>
<form><input type="text" name="email"><button type="submit">Wyślij</button></form>
</main></body></html>
EOF
achecker --policies WCAG_2_2 --outputFormat json --outputFolder wyniki strona.html > wyjscie.txt 2>&1 || echo "kod=$?"
F=$(find wyniki -name 'strona.html.json')
jq -r '.results[] | select(.level=="violation") | .ruleId' "$F" | sort
# oczekiwane: kod=1
# oczekiwane: html_lang_exists
# oczekiwane: img_alt_valid
# oczekiwane: input_label_exists
# oczekiwane: text_contrast_sufficient
# limit: 300
```

Raport strony leży pod ścieżką odtwarzającą bezwzględną ścieżkę wejścia
(`wyniki/<pełna/ścieżka>/strona.html.json`), obok jest `summary_<czas>.json` z liczbami.

### Obliczony kontrast i miejsce w DOM

```bash przepis
printf '<!DOCTYPE html><html lang="pl"><head><title>T</title></head><body><main><p style="color:#aaaaaa;background:#ffffff">Promocja</p></main></body></html>\n' > k.html
achecker --policies WCAG_2_2 --outputFormat json --outputFolder w k.html >/dev/null 2>&1 || true
jq -r '.results[] | select(.ruleId=="text_contrast_sufficient" and .level=="violation") | "\(.path.dom) \(.message)"' "$(find w -name 'k.html.json')"
# oczekiwane: Text contrast of 2.32 with its background is less than the WCAG AA minimum
# limit: 300
```

achecker liczy rzeczywisty współczynnik kontrastu z kolorów (tu 2,32 przy wymaganych 4,5 dla tekstu
16 px o grubości 400) i podaje XPath elementu — gotowe do raportu dla klienta.

### Kontrola: strona poprawiona przechodzi

```bash przepis
cat > dobra.html <<'EOF'
<!DOCTYPE html>
<html lang="pl"><head><title>Sklep</title></head>
<body><main><h1>Oferta</h1>
<img src="logo.png" alt="Logo sklepu">
<p style="color:#333333;background:#ffffff">Promocja tygodnia</p>
<form><label for="e">E-mail</label><input id="e" type="email" name="email" autocomplete="email"><button type="submit">Wyślij</button></form>
</main></body></html>
EOF
achecker --policies WCAG_2_2 --failLevels violation --outputFormat json --outputFolder w dobra.html | tail -1
jq '.counts.violation' w/summary_*.json
# oczekiwane: 1 of 1 passed.
# oczekiwane: 0
# limit: 300
```

### Konfiguracja w pliku i raport CSV

```bash przepis
printf '<!DOCTYPE html><html><head><title>T</title></head><body><main><img src="a.png"></main></body></html>\n' > s.html
printf 'policies:\n  - WCAG_2_2\nfailLevels:\n  - violation\noutputFormat:\n  - csv\noutputFolder: raport\n' > .achecker.yml
achecker s.html >/dev/null 2>&1 || true
head -1 raport/results_*.csv
grep -o '"img_alt_valid"' raport/results_*.csv
# oczekiwane: Label,Level,RuleId,Message,Xpath,Help
# oczekiwane: "img_alt_valid"
# limit: 300
```

CSV i XLSX (`--outputFormat xlsx`) to wygodne formaty dla klienta; HTML daje interaktywny raport
z opisem reguł.

## Interpretacja

- `violation` — naruszenie do naprawy; `potentialviolation` — wymaga oceny człowieka; `manual` —
  test, którego automat nie rozstrzyga (np. sens tekstu alternatywnego).
- Automat nie ocenia sensu treści, kolejności fokusu ani obsługi klawiaturą — zielony wynik nie
  zastępuje sprawdzenia klawiaturą i czytnikiem ekranu.
- Do porównań w czasie przypnij archiwum reguł (`--ruleArchive`), bo `latest` się zmienia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| audyt się nie uruchamia, brak `summary_*.json` | brak dostępu do `able.ibm.com` | sprawdź sieć; użyj `axe` lub `pa11y` offline |
| kod 1 przy samych `potentialviolation` | domyślne `failLevels` obejmują więcej poziomów | `--failLevels violation` |
| raport w `results/` w nieoczekiwanym miejscu | brak `--outputFolder` | podawaj katalog jawnie |
| raport w głębokim drzewie katalogów | ścieżka wejścia odtwarzana w wyniku | `find KATALOG -name '*.json'` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `achecker` · danaco-id-0999 · plik `SKILL.md`
