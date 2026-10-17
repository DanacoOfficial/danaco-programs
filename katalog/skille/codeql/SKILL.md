---
name: codeql
description: "Głęboki audyt bezpieczeństwa kodu przepływem danych (CodeQL 2.27.1): kiedy CodeQL, a kiedy semgrep (pomiar czasu i trafień na tym samym projekcie), budowa bazy dla Pythona, JavaScript/TypeScript, Go i Javy z czasem i rozmiarem, zestawy security-extended i code-scanning, czytanie SARIF ze ścieżką źródło-ujście, odróżnianie trafień prawdziwych od fałszywych (SQL injection, path traversal, XSS, deserializacja), własne zapytanie QL z testem, modele źródeł i ujść własnego frameworka, poprawka z ponowną analizą, CI i kontrola. Używaj przy audycie przed wydaniem, gdy dane od użytkownika mogą płynąć przez wiele funkcji i plików, i przy narzędziach wiersza poleceń."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie codeql (nakładka: pamięć pakietów i planów zapytań w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0059
  program: codeql
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.27.1"
---

# codeql: audyt przepływu danych od źródła do ujścia

CodeQL zamienia kod w bazę (drzewo składni, graf wywołań, przepływ danych) i odpytuje ją zapytaniami QL. W odróżnieniu od
dopasowania wzorców śledzi wartość od źródła (parametr żądania HTTP) do ujścia (`execute`, `send_file`, `println`)
przez wiele funkcji i plików, i rozpoznaje zabezpieczenia (kodowanie wyjścia, parametry zapytania). Wartość paczki to nie obsługa polecenia,
lecz **wynik**: każdy alert oceniony, prawdziwe naprawione w przyczynie, poprawka potwierdzona ponowną analizą na świeżej bazie.

## Jak myśleć o zadaniu

1. **Wybierz narzędzie do pytania.** Szybki skan, tryb PR, reguła własna w YAML: `semgrep`. Czy dane od użytkownika docierają do ujścia przez
   funkcje i pliki: CodeQL. Pomiar na tym samym projekcie (Python, JavaScript, Go, Java, 15 podatności): CodeQL 15 z 15, 4 fałszywe miejsca
   (szum jakościowy), precyzja 0,79; semgrep bez strojenia 12 z 15, 13 fałszywych, precyzja 0,48. Szczegóły: `references/codeql-czy-semgrep.md`.
2. **Pusty wynik to nie czysty audyt.** Zero wyników znaczy tyle, że znane zapytania nie znalazły przepływu od znanych źródeł. Skrypt CLI bez
   `--threat-model=all`, własny framework bez modelu, baza bez plików dają zero wyników z podatnym kodem.
3. **Alert oceń, zanim go naprawisz albo odrzucisz.** Trzy pytania (źródło, zabezpieczenie po drodze, ujście): `references/czytanie-sarif.md`.
   „Bezpieczny” punkt końcowy `str(request.get_json())` we Flasku był prawdziwym XSS; CodeQL miał rację, a agent nie.
4. **Poprawiaj przyczynę, potwierdź nową bazą.** Alert znika także po poprawce pozornej; ocenia ją człowiek, nie zniknięcie alertu.
5. **Model luk wypełnij modelem, potem zapytaniem.** Własne `surowe_sql` i `pobierz_parametr`: 0 wyników → 1 po 8 liniach YAML.
6. **Czas mierz, nie szacuj.** Baza próbki 5–12 MB, budowa 4–14 s, analiza 10–25 s na język; semgrep na tym samym projekcie 21–199 s zależnie od obciążenia.

## Na tym serwerze

| Element | Wartość (sprawdzone 11.10.2026) |
|---|---|
| polecenie | `codeql` → nakładka `/danaco-nexus/danaco-programs/bin/codeql` → `bezpieczenstwo/codeql/program/codeql/codeql` |
| wersja | 2.27.1; pakiety zapytań na dysku (`codeql/python-queries` i pozostałe języki), bez pobierania |
| pamięć | nakładka ustawia `CODEQL_CONFIG_FILE` z `--common-caches /danaco-nexus/danaco-cache/konta/<konto>/codeql/pamiec`; bez niej `query run` kończy się `AccessDeniedException` na `~/.codeql` |
| języki | `codeql resolve languages`: python, javascript, java, csharp, go, cpp, ruby, rust, swift, actions |
| kody wyjścia | 0 — analiza wykonana (także z wynikami); 2 — błąd (`A fatal error occurred`) |
| wątki | `--threads=4` i `nice`; powyżej 4 wątków (duży projekt) to ciężka próba: `ciezka-proba.sh`, zadanie w tle, proces po zapisanym PID |
| miejsce | bazy i SARIF w `$TMPDIR` albo katalogu projektu poza kodem, nigdy w `~` |

## Przepływ pracy (skrót)

| Krok | Co | Plik |
|---|---|---|
| 1 | zakres, język, typ aplikacji, wybór narzędzia | `references/przeplyw-pracy.md`, `references/codeql-czy-semgrep.md` |
| 2 | baza: tryb według języka, czas i rozmiar | `scripts/budowa-bazy.sh`, `references/budowa-bazy.md` |
| 3 | zestaw i model zagrożeń | `references/zestawy-i-modele.md` |
| 4 | odczyt SARIF, ocena każdego alertu | `scripts/sarif-miejsca.py`, `references/czytanie-sarif.md` |
| 5 | luka w pokryciu: model albo własne zapytanie z testem | `references/modele-ramy-wlasne.md`, `references/wlasne-zapytanie-ql.md` |
| 6 | poprawka przyczyny i ponowna analiza | `references/poprawka-i-reanaliza.md` |
| 7 | kontrola, CI, potok z innymi skanerami | `scripts/kontrola-codeql.sh`, `references/ci-i-kontrola.md` |
| 8 | pomiar TP/FP/FN i lista kontrolna | `scripts/pomiar-trafien.py`, `references/kryteria-jakosci.md` |

Komendy podstawowe: `codeql database create BAZA --language=JĘZYK --source-root=KAT --threads=4 --overwrite`, potem
`codeql database analyze BAZA ZAPYTANIA --format=sarif-latest --output=PLIK --threads=4`. ZAPYTANIA to pakiet, zestaw `.qls`
(`codeql/python-queries:codeql-suites/python-security-extended.qls`), plik `.ql` albo zapytanie z pakietu
(`codeql/python-queries:Security/CWE-078/CommandInjection.ql`). Języki interpretowane nie wymagają budowy; Java i C# działają z `--build-mode=none`,
Go z autobuildem, C/C++ i Rust z `--command`.

## Przepisy

Przepisy używają projektu próbnego `assets/probka` (sklep w Pythonie, JavaScript, Go i Javie: SQL injection, path traversal, XSS,
deserializacja, każdy z bezpiecznym sobowtórem; adnotacje `[V:]` podatność, `[S:]` bezpieczny) oraz `assets/ramy-wewnetrzne` (własny framework).

### Budowa bazy z pomiarem czasu i rozmiaru

```bash przepis
"$SKILL_DIR/scripts/budowa-bazy.sh" python "$SKILL_DIR/assets/probka/python" baza-py
"$SKILL_DIR/scripts/budowa-bazy.sh" javascript "$SKILL_DIR/assets/probka/javascript" baza-js
# oczekiwane: python
# oczekiwane: javascript
# oczekiwane: MB
# limit: 600
```

Wiersz: język, czas budowy, rozmiar, katalog. Rozmiar rośnie z każdą analizą (dziennik `log/`), więc mierz zaraz po budowie.

### Ścieżka przepływu: SARIF z ujściem, źródłem i krokami

```bash przepis
"$SKILL_DIR/scripts/budowa-bazy.sh" javascript "$SKILL_DIR/assets/probka/javascript" baza >/dev/null
codeql database analyze baza codeql/javascript-queries:Security/CWE-089/SqlInjection.ql --threads=4 --format=sarif-latest --output=w.sarif >/dev/null 2>&1
python3 -I "$SKILL_DIR/scripts/sarif-miejsca.py" w.sarif --kroki | tr -s ' '
# oczekiwane: js/sql-injection ujscie serwer.js:15
# oczekiwane: serwer.js:14
# limit: 600
```

`--kroki` wypisuje każdy krok od `req.query.nazwa` do `baza.query`. Źródło w linii 14, ujście w linii 15.

### Własne zapytanie QL z testem

```bash przepis
cp -r "$SKILL_DIR/assets/zapytania" zapytania && cd zapytania
printf 'surowe-sql-z-parametru.ql\n' > testy/Test.qlref
grep -v '^//' testy/oczekiwany-wynik.txt | sed '/^$/d' > testy/Test.expected
codeql test run testy --threads=4 2>&1 | tail -3
# oczekiwane: All 1 tests passed
# limit: 900
```

Test porównuje wynik zapytania z `testy/Test.expected` (powstaje z `oczekiwany-wynik.txt` bez wierszy komentarza): jedno ujście (linia `[V:sqli]`), sobowtóry bezpieczne bez alertu.
Pierwsze uruchomienie kompiluje zapytanie (ok. 50 s). Opis: `references/wlasne-zapytanie-ql.md`.

### Model własnego frameworka: 0 wyników, potem 1

```bash przepis
"$SKILL_DIR/scripts/budowa-bazy.sh" python "$SKILL_DIR/assets/ramy-wewnetrzne" baza >/dev/null
Q=codeql/python-queries:Security/CWE-089/SqlInjection.ql
codeql database analyze baza $Q --threads=4 --format=csv --output=bez.csv >/dev/null 2>&1
codeql database analyze baza $Q --threads=4 --rerun --additional-packs="$SKILL_DIR/assets/modele" --model-packs=danaco/modele-ramy@0.0.1 --format=csv --output=z.csv >/dev/null 2>&1
echo "bez modelu: $(wc -l < bez.csv)"
echo "z modelem: $(wc -l < z.csv) w linii $(cut -d, -f6 z.csv | tr -d '"')"
# oczekiwane: bez modelu: 0
# oczekiwane: z modelem: 1 w linii 7
# limit: 600
```

### Poprawka i ponowna analiza: miejsca 4 → 0

```bash przepis
cp -r "$SKILL_DIR/assets/probka/python" przed && cp -r "$SKILL_DIR/assets/probka/python" po
sed -i -e "s|kursor.execute(f\"SELECT \* FROM produkty WHERE nazwa = '{nazwa}'\")  # \[V:sqli\]|kursor.execute(\"SELECT * FROM produkty WHERE nazwa = ?\", (nazwa,))|" \
  -e 's|send_file(os.path.join(KATALOG_PLIKOW, nazwa))  # \[V:sciezka\]|send_file(safe_join(KATALOG_PLIKOW, nazwa))|' \
  -e 's|make_response("<h1>Witaj, " + imie + "</h1>")  # \[V:xss\]|make_response("<h1>Witaj, " + str(escape(imie)) + "</h1>")|' \
  -e 's|pickle.loads(request.data)  # \[V:deserializacja\]|json.loads(request.data)|' po/sklep.py
"$SKILL_DIR/scripts/kontrola-codeql.sh" python przed --sarif przed.sarif | head -1 || echo "kod przed=$?"
"$SKILL_DIR/scripts/kontrola-codeql.sh" python po --sarif po.sarif | head -1
# oczekiwane: miejsca=4 (error 4
# oczekiwane: miejsca=0 (error 0
# limit: 900
```

Poprawki: parametr zapytania, `safe_join`, kodowanie `escape`, `json.loads` zamiast `pickle`. Analiza na nowej bazie (`kontrola-codeql.sh` buduje ją za każdym razem).

### Kontrola z zestawem bez szumu i kodem wyjścia

```bash przepis
"$SKILL_DIR/scripts/kontrola-codeql.sh" javascript "$SKILL_DIR/assets/probka/javascript" --zestaw "$SKILL_DIR/assets/zestaw-bez-szumu.qls" --sarif w.sarif || echo "kod=$?"
# oczekiwane: KONTROLA CODEQL: miejsca=4 (error 4, warning 0)
# oczekiwane: js/path-injection
# oczekiwane: kod=1
# limit: 600
```

Bez `zestaw-bez-szumu.qls` te same pliki dają 8 miejsc: cztery ostrzeżenia o braku limitu żądań dochodzą do czterech podatności.

### Porównanie z semgrepem i pomiar trafień na tym samym projekcie

```bash przepis
"$SKILL_DIR/scripts/porownanie-semgrep.sh" "$SKILL_DIR/assets/probka" wyniki 2>&1 | tr -s ' ' > porownanie.txt
grep -E 'razem' porownanie.txt
# oczekiwane: CodeQL razem:
# oczekiwane: Semgrep razem:
# oczekiwane: razem 15 4 0 0.79 1.00
# oczekiwane: razem 12 13 3 0.48 0.80
# limit: 900
```

Czasy zależą od obciążenia serwera: powtórz pomiar przed wpisaniem liczby do raportu. Interpretacja: `references/codeql-czy-semgrep.md`.

### Wstrzyknięcie polecenia: model domyślny i model all

```bash przepis
mkdir src && cat > src/app.py <<'EOF'
import os
import sys
from flask import Flask, request

app = Flask(__name__)


@app.route("/uruchom")
def uruchom():
    os.system("cat " + request.args.get("plik"))


def glowna():
    os.system("cat " + sys.argv[1])
EOF
codeql database create baza --language=python --source-root=src --threads=4 --overwrite >/dev/null 2>&1
Q=codeql/python-queries:Security/CWE-078/CommandInjection.ql
codeql database analyze baza "$Q" --threads=4 --format=csv --output=domyslny.csv >/dev/null 2>&1
codeql database analyze baza "$Q" --threads=4 --threat-model=all --rerun --format=csv --output=all.csv >/dev/null 2>&1
echo "domyslny: $(cut -d, -f6 domyslny.csv | tr -d '"' | tr '\n' ' ')"
echo "all: $(cut -d, -f6 all.csv | tr -d '"' | sort -n | tr '\n' ' ')"
# oczekiwane: domyslny: 10
# oczekiwane: all: 10 14
# limit: 600
```

Linia 10 (parametr żądania Flask) jest wykryta domyślnie, linia 14 (`sys.argv`) dopiero z
`--threat-model=all`.

### Własne zapytanie

```bash przepis
mkdir src zapytania
printf 'import os\nos.system("ls")\nos.system("pwd")\n' > src/a.py
printf 'name: firma/zapytania\nversion: 0.0.1\ndependencies:\n  codeql/python-all: "*"\n' > zapytania/qlpack.yml
cat > zapytania/os-system.ql <<'EOF'
/**
 * @name Wywołanie os.system
 * @kind problem
 * @problem.severity warning
 * @id firma/os-system
 */
import python
import semmle.python.ApiGraphs
from API::CallNode c
where c = API::moduleImport("os").getMember("system").getACall()
select c, "Wywołanie os.system — użyj subprocess.run z listą argumentów"
EOF
codeql database create baza --language=python --source-root=src --threads=4 --overwrite >/dev/null 2>&1
codeql database analyze baza zapytania/os-system.ql --threads=4 --format=csv --output=w.csv >/dev/null 2>&1
cut -d, -f5,6 w.csv | tr -d '"'
# oczekiwane: /a.py,2
# oczekiwane: /a.py,3
# limit: 600
```

Zapytanie potrzebuje `qlpack.yml` z zależnością od biblioteki języka (`codeql/python-all`, `codeql/javascript-all`…);
metadane `@kind problem` i `@id` są wymagane przez `database analyze`. Do jednorazowego podglądu bez
metadanych: `codeql query run --database=baza --output=w.bqrs plik.ql` i `codeql bqrs decode --format=csv w.bqrs`.

## Granice: odsyłaj, nie dubluj

`semgrep`, `opengrep`: skan wzorcami, tryb PR, reguły YAML; `joern`: interaktywny graf kodu; `trivy`, `osv-scanner`: zależności i obrazy; `gitleaks`: sekrety;
`zizmor`: workflow GitHub Actions; `zap`: działająca aplikacja; `danaco-quality-check`: testy, lint, typy i mutanty zmiany. Kolejność w potoku: `references/ci-i-kontrola.md`.

## Pliki paczki

- `references/przeplyw-pracy.md`: czytaj na początku zlecenia; kroki od zakresu do potwierdzonej poprawki.
- `references/codeql-czy-semgrep.md`: czytaj przy wyborze narzędzia; pomiar czasu i trafień na tym samym projekcie.
- `references/budowa-bazy.md`: czytaj przed `database create`; tryby według języka, czas, rozmiar, pułapki budowy.
- `references/zestawy-i-modele.md`: czytaj przy wyborze zestawu i modelu zagrożeń; wynik pusty lub zaszumiony.
- `references/czytanie-sarif.md`: czytaj przy ocenie alertów; ścieżka przepływu, trzy pytania, trafienia prawdziwe i fałszywe.
- `references/wlasne-zapytanie-ql.md`: czytaj, gdy standardowe zapytania milczą; zapytanie przepływu z testem `codeql test run`.
- `references/modele-ramy-wlasne.md`: czytaj przy własnym frameworku; źródła i ujścia jako rozszerzenie modeli.
- `references/poprawka-i-reanaliza.md`: czytaj przy naprawie alertu; poprawka przyczyny i potwierdzenie nową bazą.
- `references/ci-i-kontrola.md`: czytaj przy automatyzacji; CI GitHub, kontrola, kolejność skanerów.
- `references/kryteria-jakosci.md`: czytaj przed oddaniem raportu; progi i lista kontrolna.
- `references/bledy-typowe-agenta.md`: czytaj przed analizą i wnioskami; 18 błędów z naprawą.
- `references/diagnoza.md`: czytaj, gdy polecenie kończy się błędem lub wynik jest pusty.
- `scripts/budowa-bazy.sh`: buduje bazę jednego języka i wypisuje czas oraz rozmiar; użyj zamiast gołego `database create`.
- `scripts/kontrola-codeql.sh`: baza, analiza, SARIF i kod wyjścia według wagi; użyj w CI, haku i do potwierdzenia poprawki.
- `scripts/sarif-miejsca.py`: ujście, źródło i kroki przepływu z SARIF; użyj przy ocenie alertów.
- `scripts/pomiar-trafien.py`: TP, FP, FN, precyzja i czułość dla SARIF i JSON semgrepa na próbce z adnotacjami; użyj przed wyłączeniem zapytania.
- `scripts/porownanie-semgrep.sh`: ten sam projekt przez CodeQL i semgrepa z pomiarem czasu i trafień; użyj do uzasadnienia wyboru narzędzia.
- `assets/probka/python/sklep.py`, `assets/probka/javascript/serwer.js`, `assets/probka/go/main.go`, `assets/probka/go/go.mod`: projekt próbny z podatnościami i sobowtórami; sprawdzian zestawów, nie edytuj bez przeliczenia liczb w `references/codeql-czy-semgrep.md`.
- `assets/probka/java/src/pl/danaco/sklep/SklepServlet.java`, `assets/probka/java/stub/javax/servlet/ServletRequest.java`, `assets/probka/java/stub/javax/servlet/http/HttpServlet.java`, `assets/probka/java/stub/javax/servlet/http/HttpServletRequest.java`, `assets/probka/java/stub/javax/servlet/http/HttpServletResponse.java`: próbka Javy i źródła typów serwletu potrzebne do rozpoznania żądań.
- `assets/ramy-wewnetrzne/aplikacja.py`: kod ze „źródłem” i „ujściem” własnego frameworka; przykład do modelu i zapytania.
- `assets/modele/qlpack.yml`, `assets/modele/modele/ramy-wewnetrzne.yml`: pakiet modelu źródeł i ujść; wzór dla własnego frameworka.
- `assets/zapytania/codeql-workspace.yml`, `assets/zapytania/qlpack.yml`, `assets/zapytania/surowe-sql-z-parametru.ql`: pakiet własnego zapytania przepływu; wzór nowego zapytania.
- `assets/zapytania/testy/qlpack.yml`, `assets/zapytania/testy/Test.py`, `assets/zapytania/testy/oczekiwany-wynik.txt`: test zapytania (kod z adnotacjami i oczekiwany wynik); złóż `Test.qlref` i `Test.expected` jak w przepisie i uruchom `codeql test run testy`.
- `assets/zestaw-bez-szumu.qls`: zestaw `security-extended` bez zapytania o limit żądań; wzór filtra szumu.
- `assets/codeql-config.yml`: konfiguracja CI z filtrem zapytań i pakietem własnym; kopiuj do `.github/codeql/`.
- `assets/ci-github.yml`: workflow code scanning z macierzą języków; kopiuj do `.github/workflows/`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `SKILL.md`
