---
name: lhci
description: "Kontrola jakości stron Lighthouse CI (lhci 0.15.1 z Lighthouse 12.6.1 w środku): kilka przebiegów Lighthouse na każdej stronie z wyborem przebiegu reprezentatywnego (mediana), progi kategorii i Core Web Vitals (assert), budżety zasobów (waga obrazów i skryptów, liczba zasobów stron trzecich), presety, serwer statyczny z katalogu budowy albo własne polecenie startu, raporty HTML i JSON zapisane lokalnie, kod 1 przy nieudanej asercji; skrypty paczki: kontrola z podsumowaniem i okazjami, porównanie raportów przed i po z wykrywaniem regresji, pomiar CLS w przeglądarce. Używaj zawsze, gdy pada: sprawdź stronę przed wdrożeniem, kontrola wydajności lub dostępności w CI, budżet wagi strony, porównaj wersje strony, dlaczego strona jest wolna na telefonie — także gdy użytkownik nie wymienia lhci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie lhci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1033
  program: lhci
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.15.1"
---

# lhci — Lighthouse CI jako kontrola publikacji

`lhci` uruchamia Lighthouse kilka razy na każdej stronie, wybiera przebieg reprezentatywny,
sprawdza progi (`assert`) i zapisuje raporty. Nieudana asercja na poziomie `error` daje kod 1 —
gotowa kontrola publikacji. Pojedynczy audyt bez progów robi `lighthouse`, cały serwis `unlighthouse-ci`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lhci` → nakładka (`CHROME_PATH` na Chrome for Testing) → `web/lighthouse-ci/program` |
| wersja | lhci 0.15.1, w środku Lighthouse **12.6.1** (samodzielny `lighthouse` to 13.4.1 — nie mieszaj wyników) |
| środowisko | zawsze `env -u DISPLAY lhci …` i `chromeFlags: "--headless=new --no-sandbox --disable-dev-shm-usage"` |
| czas | jeden przebieg jednej strony 20–25 s; trzy przebiegi ok. 40 s; jeden pomiar naraz |
| pliki | pośrednie w `.lighthouseci/` katalogu bieżącego; raporty z `upload.target: filesystem` w `upload.outputDir` |
| kody wyjścia | 0 progi spełnione; 1 nieudana asercja `error` albo błąd konfiguracji |

Raporty stron klientów zapisuj tylko lokalnie (`filesystem`) — `temporary-public-storage` wysyła je
do publicznego serwisu.

## Polecenia (z `lhci --help`)

| Polecenie | Działanie |
|---|---|
| `lhci autorun` | collect, assert i upload według `lighthouserc.json` |
| `lhci collect` | przebiegi Lighthouse: `--url` albo `--staticDistDir` (wbudowany serwer), `--numberOfRuns`, `--settings.*` |
| `lhci assert` | progi na zebranych wynikach: `--config`, `--preset=lighthouse:recommended\|lighthouse:no-pwa` |
| `lhci upload` | zapis raportów: `--target=filesystem --outputDir=…` |
| `--config=PLIK`, `--no-lighthouserc` | plik konfiguracji / bez szukania pliku w katalogu |

Asercje: `categories:performance` z `minScore`, metryki (`largest-contentful-paint`,
`total-blocking-time`, `cumulative-layout-shift`) z `maxNumericValue`, audyty (`image-alt`),
budżet `resource-summary:<typ>:size|count` (typy `image`, `script`, `total`, `third-party`).
Szczegóły: `references/konfiguracja-i-asercje.md`.

## Przepisy

`scripts/strony-przed-po.py KATALOG` zakłada stronę oferty `przed/` (ciężki obraz bez `alt`, skrypt
blokujący, brak `lang` i `viewport`, słaby kontrast) i poprawioną `po/`. `scripts/kontrola-lhci.sh`
uruchamia `lhci autorun` w czystym katalogu z progami `assets/lighthouserc-wzor.json` i streszcza wynik.

### Kontrola: strona z błędami

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-przed-po.py" s > /dev/null
bash "$SKILL_DIR/scripts/kontrola-lhci.sh" --dist s/przed --przebiegi 1 --wyniki przed > wynik.txt || echo "kod=$?"
grep -E 'okazja: Eliminate|\[error\] (image-alt|html-has-lang|viewport|color-contrast)|asercje:' wynik.txt
# oczekiwane: okazja: Eliminate render-blocking resources
# oczekiwane: [error] image-alt: >= 0.9 – jest 0
# oczekiwane: [error] html-has-lang: >= 0.9 – jest 0
# oczekiwane: [error] color-contrast: >= 0.9 – jest 0
# oczekiwane: kod=1
```

Podsumowanie podaje kategorie, LCP, CLS, TBT, FCP, wagę strony, największe okazje z szacunkiem
zysku i każdą nieudaną asercję — gotową listę poprawek.

### Kontrola: strona poprawiona i porównanie

```bash przepis
# limit: 400
python3 "$SKILL_DIR/scripts/strony-przed-po.py" s > /dev/null
bash "$SKILL_DIR/scripts/kontrola-lhci.sh" --dist s/przed --przebiegi 1 --wyniki przed > /dev/null || true
bash "$SKILL_DIR/scripts/kontrola-lhci.sh" --dist s/po --przebiegi 1 --wyniki po > po.txt; echo "po=$?"
grep -E 'asercje:' po.txt
python3 "$SKILL_DIR/scripts/porownaj-raporty.py" przed po > porownanie.txt; echo "porownanie=$?"
grep -E 'accessibility|bez regresji' porownanie.txt
python3 "$SKILL_DIR/scripts/porownaj-raporty.py" po przed > odwrotnie.txt || echo "odwrotnie=$?"
# oczekiwane: po=0
# oczekiwane: asercje: błędy=0 ostrzeżenia=0
# oczekiwane: accessibility
# oczekiwane: bez regresji
# oczekiwane: porownanie=0
# oczekiwane: odwrotnie=1
```

`porownaj-raporty.py` zgłasza regresję (kod 1), gdy kategoria spadła o co najmniej 5 punktów albo
LCP lub TBT wzrosły o co najmniej 10% i 100 ms — porównanie gałęzi z `main` w PR.

### Budżet zasobów: collect, assert i upload osobno

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-przed-po.py" s > /dev/null
cp "$SKILL_DIR/assets/lighthouserc-budzet.json" lighthouserc.json
env -u DISPLAY nice -n 10 lhci collect --config=lighthouserc.json > collect.txt 2>&1; echo "collect=$?"
env -u DISPLAY lhci assert --config=lighthouserc.json > assert.txt 2>&1 || echo "assert=$?"
sed 's/\x1b\[[0-9;]*m//g' assert.txt | grep -E 'resource-summary|expected'
lhci upload --config=lighthouserc.json > /dev/null 2>&1; ls raporty | grep -c report.html
# oczekiwane: collect=0
# oczekiwane: assert=1
# oczekiwane: resource-summary.image.size failure for maxNumericValue assertion
# oczekiwane: expected: <=40960
# oczekiwane: 1
```

Konfiguracja ze ścieżkami względnymi (`s/po`, `raporty`) działa w katalogu bieżącym. Strona
poprawiona przechodzi kategorie, ale obraz 100 KB łamie budżet 40 KB — budżet łapie regresję
wagi, zanim spadnie wynik wydajności. `lhci assert` na istniejącym `.lighthouseci/` pozwala stroić
progi bez ponownych pomiarów.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| zawieszenie albo timeout Chrome | zmienna DISPLAY wskazuje wspólny ekran | `env -u DISPLAY` |
| `Timed out waiting for the server to start listening` | serwer buforuje wyjście albo zły wzorzec gotowości | `python3 -u -m http.server`, zgodny `startServerReadyPattern` |
| `Cannot use both budgets AND assertions` | `budgetsFile` razem z asercjami | budżet przez `resource-summary:<typ>:size\|count` |
| `assert` przechodzi, choć nie powinien | wczytany stary `lighthouserc.json` z katalogu | czysty katalog roboczy (`kontrola-lhci.sh`) albo `--no-lighthouserc` |
| wyniki skaczą o 5–10 punktów | wspólny procesor, jeden przebieg | 3–5 przebiegów, mediana, progi z zapasem |
| CLS 0 w profilu telefonu, a strona skacze | przesunięcie po oknie śladu | profil desktop i `scripts/cls-terenowy.mjs` |
| kod 0 przez potok | `lhci … \| tail` zwraca kod `tail` | zapis do pliku albo `${PIPESTATUS[0]}` |
| asercja na audycie „nie działa” | inny identyfikator w Lighthouse 12.6.1 | sprawdź klucze `audits` w raporcie JSON |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/kontrola-lhci.sh](scripts/kontrola-lhci.sh) | gdy uruchamiasz kontrolę na katalogu budowy albo adresach i chcesz podsumowania z okazjami |
| [scripts/porownaj-raporty.py](scripts/porownaj-raporty.py) | gdy porównujesz dwa przebiegi (przed i po, gałąź i `main`) z wykrywaniem regresji; `--markdown` do raportu |
| [scripts/cls-terenowy.mjs](scripts/cls-terenowy.mjs) | gdy podejrzewasz przesunięcia układu, których laboratorium nie pokazało |
| [scripts/strony-przed-po.py](scripts/strony-przed-po.py) | gdy potrzebujesz strony z typowymi błędami i jej poprawionej wersji do prób |
| [assets/lighthouserc-budzet.json](assets/lighthouserc-budzet.json) | gdy dodajesz budżet zasobów (waga obrazów, zasoby stron trzecich) i rozdzielasz collect, assert i upload |
| [assets/lighthouserc-wzor.json](assets/lighthouserc-wzor.json) | gdy zakładasz konfigurację projektu — wzorcowe progi kategorii, Core Web Vitals i audytów |
| [references/konfiguracja-i-asercje.md](references/konfiguracja-i-asercje.md) | gdy piszesz `lighthouserc.json`: serwer, logowanie, presety, budżety, różne progi dla podstron |
| [references/metryki-i-naprawy.md](references/metryki-i-naprawy.md) | gdy z raportu przechodzisz do poprawek i chcesz zrozumieć metryki, wagi i profile |
| [references/srodowisko-i-bledy.md](references/srodowisko-i-bledy.md) | gdy lhci zawodzi albo wyniki zachowują się niezrozumiale |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lhci` · danaco-id-1033 · plik `SKILL.md`
