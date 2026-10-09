---
name: yq
description: "yq v4.53.6 (mikefarah, Go) — odczyt, edycja w miejscu (-i) i konwersja YAML, JSON, TOML, XML, CSV/TSV, INI, properties, HCL i zmiennych powłoki składnią podobną do jq; zachowuje komentarze, obsługuje wiele dokumentów (Kubernetes), scalanie konfiguracji (*, *+, *?, *n, *d), kotwice (explode), front matter Markdown (-f), rozbijanie na pliki (-s). Użyj, gdy pada „zmień pole w docker-compose.yml / workflow CI / pyproject.toml”, „odczytaj wartość z YAML w skrypcie”, „YAML na JSON i odwrotnie”, „scal konfigurację bazową z produkcyjną”, „podmień obraz we wszystkich manifestach”, „odkoduj sekret Kubernetes”, „XML/TOML/CSV do JSON”, „wczytaj konfigurację do zmiennych powłoki”, „zmień front matter w SKILL.md”. Duże dane JSON (MB+) → jq; CSV z zerami wiodącymi → qsv/duckdb; styl i duplikaty kluczy → yamllint."
---

# yq — YAML, JSON, TOML, XML i CSV z wiersza poleceń

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`yq` (Mike Farah, Go) czyta plik do drzewa węzłów, wykonuje wyrażenie w języku podobnym do `jq` i wypisuje
wynik w wybranym formacie. W odróżnieniu od `jq` pracuje na wielu formatach i **zachowuje komentarze**
YAML przy edycji w miejscu (`-i`). Na tym serwerze to podstawowe narzędzie do:
- odczytu i zmiany pojedynczych pól w `docker-compose.yml`, `.github/workflows/*.yml`, manifestach
  Kubernetes, `pyproject.toml`, `.bramka.toml`, `pom.xml`, plikach `.ini` i `.properties`;
- konwersji formatów (YAML ↔ JSON ↔ TOML ↔ XML ↔ CSV/TSV ↔ properties ↔ zmienne powłoki);
- scalania konfiguracji bazowej z nadpisaniami środowiska;
- pracy na plikach wielodokumentowych (`---`): filtr po `kind`, rozbicie na pliki;
- edycji front matter plików Markdown (np. `SKILL.md`) bez naruszania treści.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Sytuacja | Narzędzie | Powód (sprawdzone) |
|---|---|---|
| duże dane JSON, raporty, strumienie | `jq` 1.8.1 (`/usr/bin/jq`, skill `jq`) | na 10 MB: `jq` 0,17 s / 110 MB RAM, `yq` 0,77 s / 749 MB |
| kontrola stylu YAML, **duplikaty kluczy**, `yes/no` | `yamllint` (skill `yamllint`) | `yq` przepuszcza zduplikowany klucz bez błędu (przepis 16) |
| semantyka GitHub Actions | `actionlint` (skill `actionlint`) | `yq` nie zna wyrażeń `${{ }}` ani akcji |
| formatowanie YAML/JSON w projekcie | `prettier` (skill `prettier`) | `yq` normalizuje tylko to, co przepisuje |
| CSV z zerami wiodącymi (kody, SKU), duże CSV | `qsv` (skill `qsv`), `duckdb`, `mlr` | `yq -p csv` zamienia `007` na `7` |
| zapytania SQL na danych | `duckdb` (skill `duckdb`), `sqlite3` | agregacje, złączenia |
| walidacja względem schematu | `yq -o json` + `jsonschema` w `/usr/bin/python3` (przepis 18) | `yq` nie ma walidatora schematu |
| XML z przestrzeniami nazw, XPath, walidacja XSD | `xmllint` (`/danaco-nexus/danaco-programs/bin/xmllint`) | model XML w `yq` to mapa z prefiksami `+@` |
| podstawienie zmiennych w szablonie tekstowym | `envsubst` | gdy nie trzeba rozumieć struktury |
| przejrzenie całego pliku | `cat`, `less` | bez przetwarzania |

Uwaga na nazwę: to `yq` w Go (składnia v4: `yq '.a.b' plik`). Przykłady ze starszego `yq` w Pythonie
(`yq -y`, `yq r plik a.b`, `yq w …`) tu nie działają.

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie | `yq` → `/danaco-nexus/danaco-programs/bin/yq` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/yq` |
| Program | statycznie skompilowany plik ELF (Go), bez zależności |
| Wersja | `yq --version` → `yq (https://github.com/mikefarah/yq/) version v4.53.6` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/dane.json`, `"polecenie": "yq"`, dział `dane` |
| Wywołanie z rejestru | `yq -i '.services.web.image = "nginx:1.29-alpine"' docker-compose.yml` |
| Próba z rejestru | `echo 'a: {b: 1}' \| yq -e '.a.b == 1'` |
| Dokumentacja | `yq --help`, `yq eval-all --help`; pełna: mikefarah.gitbook.io/yq (poza serwerem) |

## 3. Pliki tymczasowe i cache

`yq` nie ma cache ani plików konfiguracyjnych — nie pisze do `~`. Zapisuje tylko:
- plik wskazany przy `-i` (tylko **pierwszy** z listy — przepis 5);
- pliki z `-s/--split-exp` w bieżącym katalogu (tworzy potrzebne podkatalogi).

Próby, kopie robocze i wyniki pośrednie trzymaj w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`
(np. `mkdir -p "$TMPDIR/yq-proba"`), nigdy w repozytorium projektu ani w `~`. Przed `-i` na ważnym pliku:
plik pod gitem (potem `git diff`) albo kopia w `$TMPDIR` — `yq` nie robi kopii zapasowej.
Zmienne `strenv()`/`env()` czytają środowisko procesu; w skryptach CI wyłączysz je
`--security-disable-env-ops`.

## 4. Przegląd opcji, poleceń i operatorów

Polecenia: `yq [eval] WYRAŻENIE pliki…` (domyślne, każdy dokument osobno), `yq eval-all|ea` (wszystkie
dokumenty wszystkich plików naraz — scalanie, liczenie; więcej pamięci), `completion`, `help`.

| Opcja | Znaczenie |
|---|---|
| `-i` | zapisz wynik do pliku (tylko pierwszy plik!) |
| `-p FORMAT` / `-o FORMAT` | wejście / wyjście: `yaml`(`y`), `kyaml`, `json`(`j`), `toml`, `xml`(`x`), `csv`(`c`), `tsv`(`t`), `props`(`p`), `ini`(`i`), `hcl`(`h`), `lua`, `base64`, `uri`, wyjście także `shell`(`s`); domyślnie `auto` — według rozszerzenia pliku, dla stdin YAML |
| `-P` | styl „idiomatyczny” (bez stylu flow/cudzysłowów) — przy wejściu JSON dodaj `-oy` |
| `-I N` | wcięcie wyjścia (domyślnie 2; `-I 0` z `-o json` = jedna linia) |
| `-r` | wypisz skalar bez cudzysłowów (domyślnie włączone dla YAML; przy `-o json` trzeba podać) |
| `-e` | kod wyjścia 1, gdy wynik to `null`, `false` albo brak dopasowań |
| `-n` | bez wejścia — budowa dokumentu od zera |
| `-N` | bez separatorów `---` między dokumentami |
| `-0` | wyniki rozdzielone znakiem NUL (dla `xargs -0`) |
| `-s WYR` | każdy wynik do pliku o nazwie z wyrażenia (+ rozszerzenie formatu) |
| `-f extract\|process` | front matter: `extract` — tylko YAML z nagłówka, `process` — zmień nagłówek, resztę zostaw |
| `--from-file PLIK` | wyrażenie z pliku; `--expression WYR` — gdy wyrażenie wygląda jak nazwa pliku |
| `--yaml-fix-merge-anchor-to-spec` | kotwice `<<:` zgodnie ze specyfikacją YAML (przepis 13) |
| `--csv-separator`, `--csv-auto-parse` | separator CSV; `--csv-auto-parse=false` wyłącza parsowanie komórek wyglądających jak YAML/JSON (`"[a, b]"`), **nie** liczb |
| `--ini-preserve-quotes` | zachowaj cudzysłowy w wartościach INI |
| `--properties-separator`, `--shell-key-separator` | separator `klucz = wartość` / `_` w nazwach zmiennych |
| `--xml-attribute-prefix` (`+@`), `--xml-content-name` (`+content`) | odwzorowanie XML |
| `--security-disable-env-ops`, `--security-disable-file-ops` | wyłącz `env()`/`strenv()` oraz `load()` |
| `-v`, `-C`/`-M` | tryb gadatliwy; kolory wymuszone / wyłączone |

Najczęstsze operatory (każdy sprawdzony w przepisach):

| Operator | Działanie |
|---|---|
| `.a.b`, `.["x-wspolne"]`, `.lista[0]`, `.lista[]`, `.lista[1:]` | nawigacja |
| `=`, `\|=`, `+=` | przypisanie, aktualizacja względem bieżącej wartości, dopisanie |
| `select(w)`, `map(f)`, `has("k")`, `keys`, `length`, `to_entries`, `with_entries` | filtrowanie i przekształcanie |
| `del(ścieżka)`, `with(ścieżka; zmiany)` | usunięcie, kilka zmian w jednym poddrzewie |
| `*`, `*+`, `*?`, `*n`, `*d` | scalanie map (przepis 7) |
| `..`, `path`, `tag`, `style`, `document_index`/`di`, `fileIndex`/`fi` | metadane węzłów |
| `sort`, `sort_by(f)`, `sort_keys(..)`, `unique`, `reverse` | porządkowanie |
| `sub(re; zam)`, `test(re)`, `capture(re)`, `split(s)`, `join(s)`, `downcase` | tekst |
| `"\(wyr)"`, `strenv(X)`, `env(X)`, `load("plik")` | interpolacja, środowisko, inny plik |
| `@json`, `@yaml`, `@csv`, `@sh`, `@uri`, `@base64`, `@base64d` | kodowanie |
| `explode(.)`, `line_comment`, `head_comment`, `... comments=""` | kotwice i komentarze |
| `to_number`, `to_string`, `now`, `tz(…)`, `format_datetime(…)` | typy i daty |

W `yq` nie ma operatora `paths` z `jq` — zamiast niego `.. | path | join(".")`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Uruchamiane w `mkdir -p "$TMPDIR/yq-proba" && cd "$TMPDIR/yq-proba"`. Plik bazowy przepisów 1–6:

```bash
cat > docker-compose.yml <<'EOF'
# Stos aplikacji sklepu
services:
  web:
    image: nginx:1.27-alpine   # serwer WWW
    ports:
      - "8080:80"
    environment:
      TRYB: produkcja
      WERSJA: "1.0"
  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: tajne
volumes:
  dane: {}
EOF
```

### Przepis 1. Odczyt wartości w skrypcie i kontrola braku

```bash
yq '.services.web.image' docker-compose.yml          # nginx:1.27-alpine
yq '.services | keys' docker-compose.yml             # - web  - db
yq '.services.brak' docker-compose.yml; echo $?      # null  0   ← brak pola to NIE błąd
yq -e '.services.brak' docker-compose.yml; echo $?   # Error: no matches found  1
obraz=$(yq -e '.services.web.image' docker-compose.yml) || { echo "brak obrazu"; exit 1; }
```

W skryptach zawsze `-e`, inaczej literówka w ścieżce daje ciche `null`.

### Przepis 2. Edycja w miejscu i przegląd różnicy

```bash
git init -q . && git add docker-compose.yml && git commit -qm start
yq -i '.services.web.environment.TRYB = "test"' docker-compose.yml
git diff | grep '^[-+][^-+]'
# -    image: nginx:1.27-alpine   # serwer WWW
# +    image: nginx:1.27-alpine # serwer WWW       ← yq znormalizował odstęp przed komentarzem
# -      TRYB: produkcja
# +      TRYB: test
```

Komentarze zostają (także nagłówek `# Stos aplikacji sklepu`), ale odstępy przed komentarzem w linii
są ujednolicane do jednej spacji — w `git diff` pojawią się dodatkowe linie. Przy przeglądzie zmian
patrz na `git diff --word-diff`.

### Przepis 3. Typy wartości: kiedy cudzysłów jest konieczny

```bash
yq -n '.a = "1.0" | .b = 1.0 | .c = 1.10 | .d = "08" | .e = 010 | .t = true'
# a: "1.0"   b: 1.0   c: 1.10   d: "08"   e: 010   t: true
printf 'a: yes\nb: on\nc: 010\nd: 0o10\nf: 08\nh: 1_000\n' > typy.yaml
yq -o json -I 0 typy.yaml    # {"a":"yes","b":"on","c":10,"d":8,"f":8.0,"h":1000}
yq '.[] | tag' typy.yaml     # !!str !!str !!int !!int !!float !!int
yq '.services.web.ports[0] style=""' docker-compose.yml   # - 8080:80  ← cudzysłów zniknął!
```

`yq` czyta YAML 1.2: `yes`/`on` to tekst, `010` to dziesiętne 10 (nie ósemkowe), `08` staje się
liczbą 8.0. Wersje, kody i porty `"8080:80"` zapisuj w cudzysłowach i **nie zdejmuj** ich `style=""` —
bez cudzysłowów `8080:80` jest w YAML 1.1 liczbą sześćdziesiątkową, a `1.10` jako liczba to 1.1.
Typ sprawdza `tag`, wymusza `to_string`/`to_number`.

### Przepis 4. Wartości ze zmiennych środowiska (CI, wdrożenie)

```bash
export OBRAZ="nginx:1.29" PORT=9090
yq '.services.web.image = strenv(OBRAZ)' docker-compose.yml | grep image | head -1
#     image: nginx:1.29 # serwer WWW
yq -n '.a = env(PORT) | .b = strenv(PORT)'          # a: 9090   b: "9090"
yq --security-disable-env-ops -n '.a = env(PORT)'   # Error: env operations have been disabled (kod 1)
```

`strenv()` zawsze daje tekst (bezpieczne dla haseł, tagów obrazów), `env()` parsuje wartość jak YAML
(liczba, lista). Wartości ze zmiennych nie trzeba cytować w powłoce — nie ma ryzyka wstrzyknięcia
składni do wyrażenia.

### Przepis 5. Wiele plików: pułapka `-i` i poprawna pętla

```bash
printf 'v: 1\n' > p1.yaml; printf 'v: 1\n' > p2.yaml
yq -i '.v = 2' p1.yaml p2.yaml; cat p1.yaml p2.yaml
# v: 2 / --- / v: 2   ← OBA wyniki trafiły do p1.yaml
# v: 1                ← p2.yaml bez zmian
for f in p1.yaml p2.yaml; do yq -i '.v = 3' "$f"; done     # poprawnie: każdy plik osobno
```

`-i` zapisuje do **pierwszego** pliku z listy. Masowe zmiany zawsze w pętli (albo `find … -print0 |
xargs -0 -n1 yq -i '…'`) i pod gitem.

### Przepis 6. YAML ↔ JSON

```bash
yq -o json docker-compose.yml | jq '.services | keys'       # YAML → JSON → dalej jq
yq -o json -I 0 '.services.web' docker-compose.yml          # jedna linia
yq -o json -r '.services.web.image' docker-compose.yml      # bez cudzysłowów (bez -r: "nginx:…")
echo '{"a":{"b":[1,2]},"c":"x"}' > d.json
yq d.json            # wynik nadal JSON (wyjście auto = rozszerzenie .json)
yq -P -oy d.json     # a: / b: / - 1 / - 2 / c: x
```

Przy plikach `.json`, `.toml`, `.xml` wyjście `auto` przyjmuje format wejścia — do YAML zawsze `-oy`.

### Przepis 7. Scalanie konfiguracji: bazowa + produkcja

```bash
cat > baza.yaml <<'EOF'
app:
  nazwa: sklep
  porty: [8080]
  baza: {host: localhost, port: 5432}
  funkcje: [koszyk, platnosci]
EOF
cat > prod.yaml <<'EOF'
app:
  porty: [443]
  baza: {host: db.prod}
  funkcje: [raporty]
  nowe: tak
EOF
yq ea '. as $i ireduce ({}; . * $i)' baza.yaml prod.yaml -o json -I 0
```

Wyniki operatorów (pole `app`):

| Wyrażenie | `porty` | `baza` | `funkcje` | `nowe` |
|---|---|---|---|---|
| `. * $i` (głębokie scalenie, tablice zastąpione) | `[443]` | `{host: db.prod, port: 5432}` | `[raporty]` | `tak` |
| `. *+ $i` (tablice dołączane) | `[8080,443]` | jw. | `[koszyk,platnosci,raporty]` | `tak` |
| `select(fi==0) *? select(fi==1)` (tylko istniejące klucze) | `[443]` | jw. | `[raporty]` | — |
| `select(fi==0) *n select(fi==1)` (tylko nowe klucze) | `[8080]` | `{host: localhost, port: 5432}` | bez zmian | `tak` |
| `select(fi==0) *d select(fi==1)` (tablice po indeksie) | `[443]` | jw. | `[raporty,platnosci]` | `tak` |

Po `*+` duplikaty usuwa `| .app.funkcje |= unique`. Scalenie w miejscu do pierwszego pliku:
`yq ea -i 'select(fi == 0) * select(fi == 1)' baza.yaml prod.yaml`.

### Przepis 8. Manifesty Kubernetes: wiele dokumentów w jednym pliku

```bash
cat > k8s.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata: {name: sklep-web}
spec:
  replicas: 2
  template:
    spec:
      containers:
        - name: web
          image: registry.local/sklep:1.4.2
---
apiVersion: v1
kind: Service
metadata: {name: sklep-web}
spec:
  ports: [{port: 80}]
---
apiVersion: v1
kind: Secret
metadata: {name: sklep-haslo}
data:
  HASLO: dGFqbmU=
EOF
yq -N '.kind' k8s.yaml                                         # Deployment Service Secret (bez ---)
yq 'select(.kind == "Deployment") | .spec.replicas' k8s.yaml    # 2
yq 'select(di == 1) | .metadata.name' k8s.yaml                  # sklep-web (drugi dokument)
yq ea '[.] | length' k8s.yaml                                   # 3
yq '(.. | select(has("image")) | .image) |= sub(":[^:]+$"; ":1.5.0")' k8s.yaml | grep image
#           image: registry.local/sklep:1.5.0
yq 'select(.kind == "Secret") | .data | map_values(@base64d)' k8s.yaml   # HASLO: tajne
mkdir -p rozbite && cd rozbite && yq -s '.kind + "-" + .metadata.name' ../k8s.yaml && ls
# Deployment-sklep-web.yml  Secret-sklep-haslo.yml  Service-sklep-web.yml
```

`..` przechodzi całe drzewo — podmiana tagu obrazu działa niezależnie od zagnieżdżenia (Deployment,
CronJob, initContainers). Odkodowany sekret nie powinien trafiać do logów CI.

### Przepis 9. Workflow GitHub Actions: dodanie kroku i zmiennej

```bash
printf 'on:\n  push:\n    branches: [main]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: make test\n' > ci.yml
yq -i '.jobs.test.steps += [{"name": "Lint", "run": "ruff check ."}]' ci.yml
yq -i '.jobs.test.steps |= ([.[0]] + [{"uses": "actions/setup-python@v5", "with": {"python-version": "3.13"}}] + .[1:])' ci.yml
yq -i '.jobs.test.env.TRYB = "ci" | .on.push.branches += ["develop"]' ci.yml
actionlint ci.yml && echo OK        # OK
yq '.jobs.test.steps[] | select(has("uses")) | .uses' ci.yml   # actions/checkout@v4, actions/setup-python@v5
```

Klucz `on:` zostaje kluczem tekstowym `on` (w YAML 1.1 byłby `true`). Wstawienie w środek listy:
`[.[0]] + [nowy] + .[1:]`; usunięcie po warunku: `.steps |= map(select(.name != "Lint"))`.
`"3.13"` pozostaje w cudzysłowie — bez niego wersja Pythona byłaby liczbą.

### Przepis 10. TOML: `pyproject.toml`, `.bramka.toml`

```bash
cat > pyproject.toml <<'EOF'
[project]
name = "sklep"
version = "0.3.1"
dependencies = ["fastapi>=0.115", "sqlalchemy>=2.0"]

[tool.ruff]
line-length = 100
EOF
yq '.project.version' pyproject.toml          # 0.3.1
yq '.project.dependencies[]' pyproject.toml   # fastapi>=0.115 / sqlalchemy>=2.0
yq -i '.project.version = "0.3.2"' pyproject.toml && git diff   # zmieniona tylko linia version
printf '[bramka]\nod = "main"\n\n[licencje]\ntryb = "ostrzegaj"\n' > .bramka.toml
yq -oy '.licencje.tryb' .bramka.toml          # ostrzegaj
```

Przy `-p toml` bez `-o` `yq` ostrzega na stderr (`yq default output is now 'auto' … Please use -oy`) —
podawaj `-oy` albo pomiń `-p`, gdy rozszerzenie to `.toml`. Edycja `-i` zachowała układ tego pliku.

### Przepis 11. XML (`pom.xml`) — odczyt, atrybuty, zmiana

```bash
cat > pom.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<project>
  <groupId>pl.danaco</groupId>
  <version>2.1.0</version>
  <dependencies>
    <dependency scope="test"><artifactId>junit</artifactId><version>5.11</version></dependency>
    <dependency><artifactId>slf4j</artifactId><version>2.0</version></dependency>
  </dependencies>
</project>
EOF
yq -oy '.project.version' pom.xml                    # 2.1.0
yq -oy '.project.dependencies.dependency[] | .artifactId + " " + (.["+@scope"] // "compile")' pom.xml
# junit test / slf4j compile
yq '.project.version = "2.2.0"' pom.xml | head -4    # wynik nadal XML z deklaracją <?xml …?>
```

Bez `-oy` skalary z pliku `.xml` wypisują się **sklejone bez nowych linii** (`2.1.0junit testslf4j…`),
bo wyjście `auto` to XML. Atrybuty mają prefiks `+@`, tekst obok atrybutów — `+content`. Element
występujący raz jest mapą (`!!map`), wielokrotnie — listą (`!!seq`); przy zmiennej liczbie elementów
zabezpiecz się `([] + .dependency) | .[]` — działa w obu przypadkach (sprawdzone).

### Przepis 12. CSV/TSV, properties, INI i zmienne powłoki

```bash
printf 'sku,nazwa,cena,dostepny\nA1,Kubek,19.99,true\nB2,Talerz,35,false\nC3,"Miska, duża",12.5,true\n' > produkty.csv
yq -p csv -o json -I 0 produkty.csv
# [{"sku":"A1","nazwa":"Kubek","cena":19.99,"dostepny":true}, … {"nazwa":"Miska, duża",…}]
yq -p csv -o csv '[.[] | select(.dostepny == true)]' produkty.csv   # nagłówek + A1 + C3
yq -p csv -o tsv produkty.csv | head -2
printf 'id,kod\n1,007\n' > t.csv; yq -p csv -o json -I 0 t.csv      # [{"id":1,"kod":7}]  ← zera znikają
printf 'baza.host=localhost\nbaza.port=5432\n' > app.properties; yq -oy app.properties   # port: "5432"
yq -o props baza.yaml               # app.nazwa = sklep / app.porty.0 = 8080 / …
printf '[baza]\nhost = localhost\nport = 5432\n' > app.ini; yq '.baza.port = 6432' app.ini
eval "$(yq -o shell '.app.baza' baza.yaml)"; echo "host=$host port=$port"   # host=localhost port=5432
```

`-o shell` daje przypisania `klucz_podklucz=wartość` gotowe do `eval` — tylko dla zaufanych plików.
Przy edycji INI cudzysłowy wartości znikają, chyba że podasz `--ini-preserve-quotes`.

### Przepis 13. Kotwice i klucz scalający `<<:` (compose)

```bash
cat > kotwice.yaml <<'EOF'
x-wspolne: &wspolne
  restart: always
  logging: {driver: json-file}
services:
  web:
    <<: *wspolne
    image: nginx
  api:
    <<: *wspolne
    image: api:1
    restart: "no"
EOF
yq 'explode(.) | del(.["x-wspolne"]) | .services.api' kotwice.yaml   # restart: "no" + logging + image
printf 'a: &a {k: 1}\nb:\n  k: 2\n  <<: *a\n' > m2.yaml
yq 'explode(.) | .b.k' m2.yaml 2>/dev/null                           # 1   ← niezgodne ze specyfikacją
yq --yaml-fix-merge-anchor-to-spec 'explode(.) | .b.k' m2.yaml       # 2   ← jawny klucz wygrywa
```

Bez flagi każde użycie `<<:` drukuje na stderr ostrzeżenie `--yaml-fix-merge-anchor-to-spec is false`,
a `<<:` umieszczony **po** jawnym kluczu nadpisuje go. Przy plikach compose, gdzie liczy się
zachowanie zgodne ze specyfikacją, dodawaj tę flagę. `explode(.)` rozwija aliasy do pełnych kopii.

### Przepis 14. Front matter Markdown (np. `SKILL.md`)

```bash
cp /danaco-nexus/danaco-programs/katalog/skille/ninja/SKILL.md fm.md          # kopia, nie oryginał
yq -f extract '.name' fm.md                    # ninja
yq -f extract '.description | length' fm.md   # liczba znaków opisu
yq -i -f process '.name = "x"' fm.md           # zmienia tylko nagłówek YAML
for f in /danaco-nexus/danaco-programs/katalog/skille/*/SKILL.md; do
  n=$(yq -f extract '.name' "$f"); d=$(basename "$(dirname "$f")")
  [ "$n" = "$d" ] || echo "ROZNE $d $n"
done
```

Treść po nagłówku została identyczna (sprawdzone porównaniem w Pythonie), ale opis zapisany stylem
`>-` w kilku liniach `yq` przepisał do **jednej długiej linii** — znaczenie to samo, układ inny.
Do masowego czytania nagłówków `extract` jest bezpieczny; przy `-i` sprawdzaj `git diff`.

### Przepis 15. Komentarze, klucze i porządek

```bash
yq '.services.web.image | line_comment' docker-compose.yml   # serwer WWW
yq 'head_comment' docker-compose.yml                         # Stos aplikacji sklepu
yq '... comments=""' docker-compose.yml                      # plik bez komentarzy
yq -o json -I 0 'sort_keys(..)' baza.yaml                    # klucze alfabetycznie na każdym poziomie
yq '.. | select(tag == "!!int") | path | join(".")' baza.yaml   # app.porty.0 / app.baza.port
yq '.services | to_entries | .[] | "\(.key) -> \(.value.image)"' docker-compose.yml
# web -> nginx:1.27-alpine / db -> postgres:17
yq 'with(.services.web; .image = "x" | .environment.TRYB = "test")' docker-compose.yml
```

`with(ścieżka; …)` skraca serię zmian w jednym poddrzewie; `sort_keys(..)` przed porównaniem dwóch
konfiguracji usuwa różnice kolejności.

### Przepis 16. Duplikaty kluczy — czego `yq` nie zgłosi

```bash
printf 'TRYB: produkcja\nDEBUG: yes\nTRYB: test\n' > dup.yaml
yq '.' dup.yaml; echo $?        # przepisuje oba klucze TRYB, kod 0
yq '.TRYB' dup.yaml             # test   ← wygrywa ostatni
yq -o json dup.yaml             # {"TRYB": "produkcja", "DEBUG": "yes", "TRYB": "test"}  ← JSON z duplikatem
yq -o json dup.yaml | jq -c .   # {"TRYB":"test","DEBUG":"yes"}
yamllint -d relaxed dup.yaml    # 3:1 error duplication of key "TRYB" in mapping (key-duplicates), kod 1
```

Przed wdrożeniem YAML-a pisanego ręcznie uruchom `yamllint` — `yq` służy do zmian, nie do kontroli.

### Przepis 17. Błędy składni — szybka walidacja pliku

```bash
printf 'a:\n  b: 1\n c: 2\n' > zly.yaml;  yq '.' zly.yaml
# Error: bad file 'zly.yaml': go-yaml load error in parser (while parsing a block mapping) at L1.C1-L3.C2: did not find expected key
printf 'a: [1, 2\n' > zly2.yaml;         yq '.' zly2.yaml
# … (while parsing a flow sequence) at L1.C4-L2.C1: did not find expected ',' or ']'
printf 'a:\n\t- b\n' > tab.yaml;          yq . tab.yaml
# … at L2.C1: found character that cannot start any token      ← tabulator we wcięciu
for f in *.yaml; do yq 'true' "$f" >/dev/null || echo "ZŁY: $f"; done
```

Kod wyjścia 1 i numer linii/kolumny (`L3.C2`). Tabulatory we wcięciu YAML są niedozwolone.

### Przepis 18. Walidacja względem JSON Schema

```bash
cat > schemat.json <<'EOF'
{"type":"object","required":["app"],"properties":{"app":{"type":"object","required":["nazwa","porty"],
 "properties":{"nazwa":{"type":"string"},"porty":{"type":"array","items":{"type":"integer","maximum":65535}}}}}}
EOF
printf 'app:\n  nazwa: sklep\n  porty: [8080, 99999]\n' > zla-konf.yaml
yq -o json baza.yaml | /usr/bin/python3 -c 'import json,sys,jsonschema; jsonschema.validate(json.load(sys.stdin), json.load(open("schemat.json"))); print("zgodny")'
# zgodny
yq -o json zla-konf.yaml | /usr/bin/python3 -c '…jak wyżej…'
# jsonschema.exceptions.ValidationError: 99999 is greater than the maximum of 65535
```

Pełna ścieżka `/usr/bin/python3` jest ważna: `python3` z PATH (po `sciezki.sh`) to środowisko
`kod/python/srodowiska/narzedzia` **bez** pakietu `jsonschema` (`ModuleNotFoundError`), systemowy ma
`jsonschema 4.19.2`.

### Przepis 19. Tekst, daty, kodowanie

```bash
yq -n '"sklep-1.4.2" | capture("(?P<nazwa>[a-z]+)-(?P<wersja>.+)")' -o json -I 0   # {"nazwa":"sklep","wersja":"1.4.2"}
yq -n '"a,b,c" | split(",") | join("-")'     # a-b-c
yq -n '"tajne" | @base64'                    # dGFqbmU=
yq -n '"x y&z" | @uri'                       # x+y%26z
yq -n 'now | tz("Europe/Warsaw") | format_datetime("2006-01-02")'   # 2026-09-29 (format Go)
yq -0 '.services[].image' docker-compose.yml | xargs -0 -n1 echo obraz:
yq -n '.w = "wersja \(1+1)"'                 # w: wersja 2
```

`format_datetime` używa wzorców Go (`2006-01-02 15:04:05`), nie `%Y-%m-%d`.

### Przepis 20. HCL (Terraform) i KYAML — odczyt

```bash
printf 'variable "region" {\n  default = "eu-central-1"\n}\nresource "aws_s3_bucket" "b" {\n  bucket = "sklep-${var.region}"\n  tags = { env = "prod" }\n}\n' > main.tf
yq -p hcl -oy main.tf
# variable: region: default: "eu-central-1" / resource: aws_s3_bucket: b: bucket: "sklep-${var.region}" …
yq -o kyaml baza.yaml | head -4    # { app: { nazwa: "sklep", porty: [ 8080, ], …
```

HCL czyta się do mapy (interpolacje `${…}` zostają tekstem) — do przeglądu i wyciągania wartości,
nie do przepisywania plików Terraform.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `jq` | `yq -o json plik.yaml \| jq …` przy złożonych zapytaniach i dużych danych; z powrotem `jq … \| yq -p json -oy` |
| `yamllint` | kontrola stylu i duplikatów przed/po edycji (przepis 16) |
| `actionlint` | po każdej zmianie workflow (przepis 9) |
| `prettier` | formatowanie YAML po serii zmian `yq`, gdy projekt ma prettier w hakach |
| `git` | `git diff` / `git diff --word-diff` po `-i` (przepis 2) |
| `qsv`, `duckdb`, `mlr`, `sqlite3` | CSV z zerami wiodącymi (`duckdb -c "select * from read_csv('t.csv', all_varchar=true)"` zachowało `007`), duże tabele, SQL — `yq` tylko do małych CSV |
| `xmllint` | XML z przestrzeniami nazw, XPath, walidacja |
| `/usr/bin/python3` + `jsonschema` | walidacja schematu (przepis 18) |
| `lefthook`, `pre-commit` | hak: `yq 'true' {staged_files}` jako szybka kontrola składni, `yamllint` jako kontrola stylu |
| `gron` | gdy trzeba zobaczyć płaskie ścieżki JSON (`gron plik.json`), a `yq -o props` nie wystarcza |

`bramka` nie sprawdza YAML ani TOML (obsługuje Python, JS/TS, Go, Rust). `yq` przydaje się przy niej
do odczytu i zmiany `.bramka.toml` (przepis 10), np. `yq -i '.licencje.tryb = "blokuj"' .bramka.toml`.
Na serwerze nie ma `docker`, `kubectl` ani `helm` — walidacji semantycznej compose/Kubernetes nie
wykonasz tu tymi narzędziami; do polityk bezpieczeństwa manifestów służy `checkov` (skill `checkov`).

## 7. Wydajność

Pomiar (`/usr/bin/time`), plik 100 000 obiektów: `duzy.yaml` 10,8 MB, `duzy.json` 10,1 MB:

| Polecenie | Czas | Pamięć (RSS) |
|---|---|---|
| `yq '.produkty \| length' duzy.yaml` | 0,82 s | 678 MB |
| `yq '[.produkty[] \| select(.dostepny)] \| length' duzy.yaml` | 1,11 s | 948 MB |
| `yq -o json '.' duzy.yaml` | 3,19 s | 1,9 GB |
| to samo zapytanie `yq` na `duzy.json` | 0,77 s | 749 MB |
| `jq '[.produkty[] \| select(.dostepny)] \| length' duzy.json` | 0,17 s | 110 MB |

Zasady:
- `yq` trzyma cały dokument w pamięci jako drzewo węzłów z komentarzami i stylem — ok. 60–190× rozmiaru
  pliku. Pliki konfiguracyjne (kilobajty) przetwarza w milisekundach; od kilku MB wybieraj `jq`
  (JSON) albo `duckdb`/`qsv` (tabele).
- `eval-all` wczytuje wszystkie dokumenty naraz („consumes more memory than eval” — pomoc programu);
  do filtrów per dokument używaj zwykłego `eval`.
- Konwersja do JSON jest najdroższa (3,19 s / 1,9 GB) — przy dużych plikach konwertuj raz i dalej
  pracuj `jq`.
- Pętla `for f in …; do yq -i …; done` uruchamia proces na plik — przy setkach plików to nadal
  sekundy (start programu: 2,1 ms ± 0,5 według `hyperfine -N 'yq --version'`).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt dostaje `null` zamiast wartości | literówka w ścieżce; brak pola to nie błąd | `yq -e` (kod 1 i `Error: no matches found`) |
| po `yq -i … a.yaml b.yaml` plik `a.yaml` ma dwa dokumenty, `b.yaml` bez zmian | `-i` pisze tylko do pierwszego pliku | pętla po plikach (przepis 5); `git checkout a.yaml` |
| `Error: 1:64: lexer: invalid input text "yes \| …"` | w wyrażeniu goła wartość spoza składni (`yes`) | `"yes"` w cudzysłowie albo `true` |
| wersja `1.10` zapisana jako `1.1`, port `"8080:80"` bez cudzysłowu | typ liczbowy / zdjęty styl | przypisuj tekst w cudzysłowie; nie używaj `style=""` na portach (przepis 3) |
| `yq -p csv` zmienia `007` na `7` | CSV parsuje liczby; `--csv-auto-parse=false` tego nie wyłącza | `qsv`, `duckdb` (`all_varchar`) albo `mlr` |
| skalary z `.xml` sklejone w jedną linię | wyjście `auto` = XML | `-oy` albo `-o json` |
| `yq d.json -P` wypisuje JSON | wyjście `auto` = format wejścia | `-P -oy` |
| ostrzeżenie `yq default output is now 'auto' …` | `-p toml`/`-p xml` bez `-o` przy pasującym rozszerzeniu | dodaj `-oy` lub usuń `-p` |
| ostrzeżenie `--yaml-fix-merge-anchor-to-spec is false` | plik używa `<<:` | dodaj flagę (wynik zgodny ze specyfikacją, przepis 13) |
| `Error: env operations have been disabled` | `--security-disable-env-ops` przy `env()`/`strenv()` | usuń flagę albo przekaż wartość inaczej (`--from-file` z gotowym wyrażeniem) |
| `Error: bad file '…': go-yaml load error … did not find expected key` | złe wcięcie | popraw linię z `L…C…`; `yamllint` pokaże więcej |
| `… found character that cannot start any token` | tabulator we wcięciu | zamień na spacje |
| `lexer: invalid input text "s \| join…"` przy `paths` | brak operatora `paths` w `yq` | `.. \| path \| join(".")` |
| dodatkowe linie w `git diff` po `-i` (komentarze, `>-`) | normalizacja odstępu przed komentarzem, przepisanie bloków `>`/`\|` | przejrzyj `git diff --word-diff`; w plikach z bogatym formatowaniem zmieniaj ręcznie albo przez `prettier` po zmianie |
| wartości z duplikatem klucza „znikają” | `yq`/JSON bierze ostatni klucz | `yamllint` (przepis 16) |
| przykład z internetu `yq r plik a.b` nie działa | składnia starego `yq` (Python/v3) | v4: `yq '.a.b' plik` |
| `yq` na dużym pliku zajmuje GB pamięci | drzewo węzłów w RAM | `jq`/`duckdb` (rozdz. 7) |

## 9. Checklista

- [ ] Plik pod gitem albo kopia w `$TMPDIR` przed `-i`; po zmianie `git diff`.
- [ ] Odczyty w skryptach z `-e`; wartości z CI przez `strenv()`.
- [ ] Wersje, kody, porty, hasła — jako tekst w cudzysłowie; sprawdzone `tag`.
- [ ] Wiele plików — pętla, nie `-i a b c`.
- [ ] Wyjście jawne (`-oy`, `-o json`) przy wejściu JSON/TOML/XML.
- [ ] Kotwice `<<:` — `--yaml-fix-merge-anchor-to-spec`.
- [ ] Po edycji YAML-a: `yamllint` (duplikaty, styl), po workflow: `actionlint`.
- [ ] Duże dane (MB+) — `jq`/`duckdb`, nie `yq`.
- [ ] CSV z zerami wiodącymi — `qsv`/`duckdb`, nie `yq`.
- [ ] Sekrety po `@base64d` nie trafiają do logów.
- [ ] Próby i wyniki pośrednie w `$TMPDIR`, nie w projekcie ani w `~`.

## 10. Ścieżka nauki

1. **Odczyt (15 min).** Przepis 1: ścieżki, `keys`, `[]`, `-e`. Ćwiczenie: wypisz obrazy wszystkich usług
   z `docker-compose.yml` jednym wyrażeniem (`.services[].image`).
2. **Bezpieczna edycja.** Przepisy 2–5: `-i` + `git diff`, typy i cudzysłowy, `strenv`, pułapka wielu
   plików. Ćwiczenie: podbij wersję w `pyproject.toml` i obraz w compose jednym skryptem z `-e`.
3. **Konwersje.** Przepisy 6, 10–12, 20: auto-wyjście, `-oy`/`-o json`, TOML, XML (`+@`), CSV, INI,
   properties, `-o shell`.
4. **Struktura i wiele dokumentów.** Przepisy 7–9, 15: scalanie (`*`, `*+`, `*?`, `*n`, `*d`),
   `select`, `..`, `di`/`fi`, `-s`, `with`, `to_entries`, wstawianie w listę.
5. **Kontrola jakości.** Przepisy 13, 14, 16–18: kotwice zgodne ze specyfikacją, front matter,
   duplikaty (`yamllint`), błędy składni, JSON Schema.
6. **Zaawansowane.** `--from-file` z biblioteką wyrażeń w repozytorium, `load()` do łączenia plików,
   `ireduce` do agregacji wielu plików, `capture`/`sub` do migracji wartości, `format_datetime`
   z wzorcami Go. Pomiar na własnych danych (`/usr/bin/time -f '%e s %M KB'`) przed użyciem `yq`
   w potoku na dużych plikach.

## 11. Licencja

yq (mikefarah) — licencja MIT. Program nie łączy się z siecią i nie ma telemetrii.
