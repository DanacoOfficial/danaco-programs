---
name: backstop
description: "Wykrywa regresje wizualne stron (BackstopJS 6.3.25): zrzuty całych stron i wybranych sekcji w wielu szerokościach w Chrome bez okna, porównanie z zatwierdzonym wzorcem z progiem procentu różnych pikseli i kontrolą wymiarów, obrazy różnic, raport JUnit (xunit.xml), JSON i HTML, zatwierdzanie nowych wzorców, haki onBefore i onReady do stabilizacji (animacje, daty, logowanie). Używaj zawsze, gdy pada: czy po zmianie CSS coś się przesunęło, regresja wizualna przed wdrożeniem, porównaj wygląd strony na telefonie i komputerze ze wzorcem, test wyglądu szablonu klienta w CI, zatwierdź nowy wygląd — także gdy użytkownik nie wymienia BackstopJS."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie backstop; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1004
  program: backstop
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "6.3.25"
---

# backstop — regresja wizualna stron (BackstopJS)

BackstopJS robi zrzuty scenariuszy (adres, szerokości, opcjonalnie selektory sekcji) i porównuje
je z wzorcem zatwierdzonym wcześniej. Odpowiada na pytanie, którego nie zada test funkcjonalny:
czy strona nadal wygląda tak, jak zatwierdzono. Konfiguracja jest deklaratywna (`backstop.json`),
bez pisania testów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `backstop` → nakładka `/danaco-nexus/danaco-programs/bin/backstop` (node + `backstopjs`) |
| wersja | 6.3.25, silnik `puppeteer` |
| przeglądarka | nakładka ustawia `PUPPETEER_EXECUTABLE_PATH` na Chrome for Testing; w configu `engineOptions.args: ["--no-sandbox", "--disable-dev-shm-usage"]` |
| środowisko | uruchamiaj `env -u DISPLAY backstop …` (zmienna DISPLAY wskazuje wspólny ekran, który bywa zawieszony) |
| adresy | bezwzględne: `file:///…` (bez serwera) albo `http://127.0.0.1:PORT/…` |
| kody wyjścia | `test`: 0 zgodne, 1 różnice albo brak wzorców |
| czas | 4 zrzuty (2 scenariusze × 2 szerokości) 12–26 s na obciążonym serwerze |

## Polecenia i opcje (z `backstop --help`)

| Polecenie | Działanie |
|---|---|
| `reference` | tworzy wzorce; **usuwa wszystkie dotychczasowe** (z `-i` zostawia niepasujące do filtra) |
| `test` | nowe zrzuty i porównanie z wzorcami; raporty według pola `report` |
| `approve` | kopiuje zrzuty ostatniego testu do wzorców (zatwierdzenie zmiany) |
| `init` | szablon `backstop.json` i haków w katalogu bieżącym — nadpisuje istniejący config |
| `openReport` | otwiera raport HTML w przeglądarce — na serwerze bez sensu, czytaj `ci_report`/`json_report` |
| `--config=PLIK` | config inny niż `./backstop.json` |
| `--filter=REGEX` | tylko scenariusze o pasującej etykiecie (`test`, `reference`, `approve`) |

Najważniejsze pola configu: `viewports`, `scenarios[]` (`url`, `selectors`, `hideSelectors`,
`removeSelectors`, `delay`, `readySelector`, `misMatchThreshold`, `requireSameDimensions`,
`clickSelector`, `hoverSelector`), `onBeforeScript`, `onReadyScript`, `paths`, `report`
(`"CI"` → `xunit.xml`, `"json"` → `jsonReport.json`; na serwerze nie używaj `"browser"`),
`asyncCaptureLimit` (na wspólnym serwerze 2).

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada stronę ofertową (z datą, losowym licznikiem i animacją),
hak `onReady.js` i `backstop.json` z dwoma scenariuszami: cała strona (próg 0,1%) i sekcja `.karty`
(próg 0), szerokości 375 i 1280 px. `scripts/bramka-backstop.sh` uruchamia test i streszcza
`jsonReport.json`.

### Wzorzec i test bez zmian

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1; echo "reference=$?"
ls wzorce | sort
bash "$SKILL_DIR/scripts/bramka-backstop.sh" backstop.json
# oczekiwane: reference=0
# oczekiwane: oferta_oferta_karty_0_karty_1_desktop.png
# oczekiwane: BRAMKA BACKSTOP: zrzuty=4 zgodne=4 różne=0 (kod backstop 0)
```

Nazwa wzorca koduje identyfikator, etykietę scenariusza, selektor (`document` = cała strona)
i szerokość. Data i licznik nie psują testu dzięki `hideSelectors`, animacja — dzięki `onReady.js`.

### Regresja promienia przycisku

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1
sed -i 's/border-radius:6px/border-radius:10px/' strona/styl.css
bash "$SKILL_DIR/scripts/bramka-backstop.sh" backstop.json > bramka.txt || echo "kod=$?"
cat bramka.txt; ls wyniki/ci_report
# oczekiwane: zgodne=2 różne=2 (kod backstop 1)
# oczekiwane: oferta_karty [desktop] .karty
# oczekiwane: failed_diff_oferta_oferta_karty_0_karty_1_desktop.png
# oczekiwane: xunit.xml
# oczekiwane: kod=1
```

Zmiana promienia przekroczyła próg 0 w zrzucie sekcji, a w zrzucie całej strony zmieściła się
w progu 0,1% — komponenty, które mają być pilnowane czule, zrzucaj selektorem. Obejrzyj obraz
`failed_diff_*.png` przed decyzją.

### Zatwierdzenie zmiany i filtr scenariusza

```bash przepis
# limit: 500
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1
sed -i 's/border-radius:6px/border-radius:10px/' strona/styl.css
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t1.txt 2>&1 || echo "przed=$?"
env -u DISPLAY backstop approve --config=backstop.json --filter=karty > zatw.txt 2>&1; echo "approve=$?"
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t2.txt 2>&1; echo "po=$?"
sed 's/\x1b\[[0-9;]*m//g' t2.txt | grep -E 'Passed|Failed'
# oczekiwane: przed=1
# oczekiwane: approve=0
# oczekiwane: po=0
# oczekiwane: 2 Passed
# oczekiwane: 0 Failed
```

`approve` po przeglądzie różnic czyni nowy wygląd wzorcem; kolejny test bez zmian jest zielony.

### Raport JUnit dla CI

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json --filter=karty > ref.txt 2>&1
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t.txt 2>&1; echo "kod=$?"
python3 -c 'import xml.etree.ElementTree as E; r=E.parse("wyniki/ci_report/xunit.xml").getroot(); s=r if r.tag=="testsuite" else r[0]; print("testy", s.get("tests"), "bledy", s.get("failures"))'
# oczekiwane: kod=0
# oczekiwane: testy 2 bledy 0
```

Kod wyjścia czytaj bezpośrednio, nie przez potok (`backstop test | tail` zwraca kod `tail`).

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| test czerwony bez zmian w kodzie | data, licznik, animacja, fonty | `hideSelectors`, `onReady.js`, 3 zielone przebiegi przed uznaniem konfiguracji (`references/stabilizacja-i-progi.md`) |
| różnice w całym tekście | wzorzec z innego komputera lub obrazu CI | twórz wzorce tam, gdzie działa test |
| `reference` skasował wzorce innych scenariuszy | `reference` czyści katalog wzorców | `--filter` z `-i` albo `approve` po teście |
| `init` zamazał config | `init` nadpisuje pliki w katalogu bieżącym | uruchamiaj w pustym katalogu |
| zawieszenie albo próba otwarcia przeglądarki | `report: ["browser"]` z `init`, zmienna DISPLAY | `report: ["CI", "json"]`, `env -u DISPLAY` |
| zmiana komponentu niewykryta | zrzut całej strony z progiem > 0 | scenariusz z `selectors` i progiem 0 |
| test kończy się błędem braku plików | brak wzorców | najpierw `reference` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy zaczynasz konfigurację dla nowej strony (wzorzec configu i haka) albo chcesz sprawdzić działanie programu |
| [scripts/bramka-backstop.sh](scripts/bramka-backstop.sh) | gdy uruchamiasz test w CI i potrzebujesz prawdziwego kodu wyjścia oraz podsumowania różnic z ścieżkami obrazów; `--zatwierdz` po przeglądzie |
| [references/stabilizacja-i-progi.md](references/stabilizacja-i-progi.md) | gdy test bywa niestabilny, dobierasz progi, potrzebujesz haków (logowanie, blokada reklam) albo ustalasz zasady zatwierdzania wzorców |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `SKILL.md`
