# Bliskie duplikaty, wielojęzyczność i wzorzec .jscpd.json — pogłębienie

## Bliskie duplikaty (Type-3 clones) przez `--similarity`

Domyślnie jscpd wykrywa tylko **dokładne** duplikaty (po tokenizacji — więc różnice w białych znakach/
wcięciach nie mają znaczenia, ale zmiana choćby jednej nazwy zmiennej już tak). Dla JS/TS jscpd 5.x
dodaje wykrywanie **bliskich** duplikatów przez porównanie struktury AST funkcji:

```bash
jscpd src --similarity 0.85
```

To wykrywa parę funkcji o **podobnej** (nie identycznej) strukturze — np. dwie funkcje robiące to
samo, ale z drobną różnicą logiki (dodatkowy warunek, inna kolejność operacji). Wartość `0.85`
oznacza próg 85% podobieństwa strukturalnego. Wyższa wartość (bliżej `1`) = tylko bardzo podobne
funkcje; niższa (np. `0.6`) = szerszy odłów, więcej fałszywych trafień między funkcjami, które są
tylko przypadkowo podobne co do kształtu (np. dwie krótkie funkcje walidujące różne, niepowiązane
pola formularza mogą mieć podobny szkielet `if...throw`, bez realnego związku semantycznego).

Zacznij od wysokiego progu (0.9+) i obniżaj stopniowo, oceniając jakość trafień — zbyt niski próg od
razu generuje szum, który zniechęca do korzystania z narzędzia.

## Wykrywanie w wielu językach jednocześnie

jscpd rozpoznaje format po rozszerzeniu pliku i stosuje odpowiedni tokenizer — jeden skan może
obejmować cały projekt Danaco niezależnie od mieszanki języków:

```bash
jscpd . -i '**/node_modules/**,**/dist/**,**/.venv/**' \
  -f 'javascript,typescript,css,python,go,html'
```

Przydatne przy projektach z backendem (Python/Go) i frontendem (JS/TS/CSS) w jednym repozytorium —
jeden raport pokazuje duplikację w całym stosie, nie tylko w warstwie frontendowej. Duplikacja w CSS
(powtórzone bloki reguł zamiast wspólnej klasy/zmiennej) jest równie realnym problemem utrzymania jak
duplikacja w JS, a łatwo ją przeoczyć bez narzędzia skanującego to systematycznie.

## Wzorzec `.jscpd.json` dla spójnej konfiguracji między projektami Danaco

Zamiast długiej listy flag w wierszu poleceń, plik configu w katalogu głównym projektu:

```json
{
  "threshold": 10,
  "minLines": 5,
  "minTokens": 30,
  "mode": "weak",
  "ignore": ["**/node_modules/**", "**/dist/**", "**/*.min.js", "**/*.test.js"],
  "format": ["javascript", "typescript", "css"],
  "reporters": ["console", "html"],
  "output": "./raport-duplikacji"
}
```

Uruchomienie z takim configem to po prostu `jscpd .` (bez dodatkowych flag) — config w repozytorium
jest widoczny dla każdego kto pracuje nad projektem (człowieka czy agenta), więc próg i zasady są
udokumentowane w jednym miejscu, nie rozproszone po skryptach CI.

## Ignorowanie plików testowych — świadoma decyzja, nie domyślne zachowanie

W przeciwieństwie do `knip` (który ma wbudowane rozpoznawanie plików testowych jako punktów wejścia),
jscpd **traktuje pliki testowe tak samo jak resztę kodu**. To bywa pożądane (powielone bloki
`setup`/`assert` w testach też warto zrefaktoryzować do wspólnych helperów) albo niepożądane (typowy,
celowo powtarzalny wzorzec `describe`/`it` w wielu plikach testowych generuje dużo „duplikatów", które
nie są realnym problemem — to naturalna struktura frameworka testowego). Zdecyduj świadomie:

```json
{ "ignore": ["**/*.test.js", "**/*.spec.js"] }
```

jeśli powtarzalność szkieletu testów zaśmieca raport bez realnej wartości, albo zostaw testy w skanie,
jeśli projekt ma dużo skopiowanych (nie tylko strukturalnie podobnych, ale identycznych) fragmentów
logiki testowej wartych wydzielenia do wspólnych funkcji pomocniczych.

## Integracja z SARIF dla narzędzi bezpieczeństwa/jakości

Format `sarif` (Static Analysis Results Interchange Format) to standard używany przez wiele platform
do agregacji wyników analizy statycznej z różnych narzędzi w jednym miejscu:

```bash
jscpd src --reporters sarif --output raport --sarif-error-tokens 100
```

`--sarif-error-tokens` ustawia próg liczby tokenów, powyżej którego klon jest oznaczany jako `"error"`
zamiast domyślnego `"warning"` w pliku SARIF — przydatne przy integracji z narzędziami, które
rozróżniają wagę ustaleń (duże, poważne duplikaty jako błędy blokujące, drobne jako tylko ostrzeżenia
informacyjne).

## Kiedy duplikacja jest akceptowalna — praktyczna heurystyka

Nie każdy raport `jscpd` to sygnał do natychmiastowej refaktoryzacji. Warto rozróżniać:

- **Duplikacja przypadkowa** (dwie niepowiązane części kodu, które akurat wyglądają podobnie) — próg
  `--similarity` zbyt niski, ignoruj albo podnieś próg.
- **Duplikacja z dobrego powodu** (np. celowe skopiowanie logiki walidacji między frontendem a
  backendem, bo oba środowiska muszą działać niezależnie nawet przy awarii jednego z nich) —
  udokumentuj decyzję w kodzie (komentarz wyjaśniający, nie próba ukrycia przed jscpd), zaakceptuj w
  raporcie.
- **Duplikacja z zaniedbania** (kopiuj-wklej zamiast wydzielenia wspólnej funkcji, bez żadnego
  architektonicznego powodu) — to właściwy cel refaktoryzacji, dla którego `jscpd` jest najbardziej
  wartościowy jako narzędzie wykrywające.

## Uruchamianie jscpd na wielu projektach Danaco naraz — raport zbiorczy

Analogicznie do wzorca opisanego dla `knip`, warto mieć jeden skrypt zbierający poziom duplikacji ze
wszystkich ~30 projektów naraz, do okresowego przeglądu, nie jako bramka commita:

```bash
#!/usr/bin/env bash
for projekt in */; do   # w katalogu, w którym leżą projekty
  nazwa=$(basename "$projekt")
  if [ -d "$projekt/src" ]; then
    wynik=$(cd "$projekt" && jscpd src --reporters json --output /tmp/jscpd-raport --silent 2>/dev/null && \
      python3 -c "import json; d=json.load(open('/tmp/jscpd-raport/jscpd-report.json')); print(d['statistics']['total']['percentage'])" 2>/dev/null)
    echo "$nazwa: ${wynik:-brak danych}% duplikacji"
  fi
done
```

Dzięki temu zamiast subiektywnego wrażenia „ten projekt wygląda na mocno skopiowany" agent (albo
człowiek) dostaje twardą liczbę do porównania między projektami i priorytetyzacji, które repozytoria
najbardziej zasługują na sesję porządkową.

## Różnica jscpd vs przegląd przez `depcruise`/`knip` — kiedy uruchamiać co

Trzy narzędzia analizy statycznej całego projektu (nie pojedynczego pliku) w tym zestawie —
`depcruise`, `knip`, `jscpd` — odpowiadają na trzy różne pytania i warto je traktować jako komplet, nie
zamienniki:

| Narzędzie | Pytanie | Sygnał w wyniku |
|---|---|---|
| `depcruise` | Czy struktura zależności między modułami jest zgodna z zamierzoną architekturą? | Naruszenie reguły granic (np. `ui` importujące bezpośrednio z `baza-danych`) |
| `knip` | Co w tym projekcie jest martwe (nieużywane)? | Plik/eksport/zależność bez żadnego odwołania |
| `jscpd` | Co w tym projekcie jest powielone (użyte, ale zduplikowane)? | Identyczny/podobny fragment w wielu miejscach |

Żadne z nich nie zastępuje pozostałych — projekt może być jednocześnie wolny od martwego kodu (dobry
wynik `knip`), mieć poprawną architekturę (dobry wynik `depcruise`), a wciąż być pełen powielonej
logiki biznesowej (zły wynik `jscpd`), bo te trzy właściwości są od siebie niezależne. Pełny przegląd
porządkowy projektu Danaco powinien obejmować wszystkie trzy, uruchamiane po kolei w tym samym
przebiegu diagnostycznym.

## Interpretacja wysokiego procentu duplikacji w nowym, małym projekcie

Świeżo rozpoczęty projekt (np. testowy przykład w tym skillu: 40% duplikacji na dwóch małych plikach)
może pokazywać z pozoru alarmujący procent tylko dlatego, że próbka jest mała — jeden powielony blok
w projekcie liczącym 15 linii łącznie to matematycznie duży procent, ale nie realny problem skali. Nie
ekstrapoluj wprost procentu z małego projektu testowego na oczekiwania wobec dużego, realnego
repozytorium — zawsze kalibruj próg `--threshold` na podstawie pomiaru na **rzeczywistym** kodzie
projektu, nie na przykładzie demonstracyjnym.
