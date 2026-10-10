---
name: yq
description: "yq v4.53.6 (mikefarah, Go) odczytuje, edytuje w miejscu (-i) z zachowaniem komentarzy i konwertuje YAML, JSON, TOML, XML, CSV, TSV, INI, properties, HCL i zmienne powłoki składnią podobną do jq; obsługuje pliki wielodokumentowe (Kubernetes), scalanie konfiguracji (*, *+), kotwice (explode) i front matter Markdown (-f). Sięgaj po ten skill, gdy trzeba zmienić pole w docker-compose.yml, workflow CI, pyproject.toml albo manifeście, odczytać wartość z YAML w skrypcie, zamienić YAML na JSON lub odwrotnie, scalić konfigurację bazową z produkcyjną, podmienić obraz we wszystkich manifestach, zmienić front matter SKILL.md. To nie pythonowe yq — przykłady z yq -y nie działają. Duży JSON to jq, CSV z zerami wiodącymi to qsv lub duckdb, duplikaty kluczy i styl to yamllint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0238
  program: yq
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "4.53.6"
---

# yq

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `yq` → `/danaco-nexus/danaco-programs/bin/yq` → `/danaco-nexus/danaco-programs/kod/narzedzia/yq` (statyczny plik Go) |
| implementacja | mikefarah/yq v4.53.6; pythonowego `yq` (nakładki na jq) na serwerze nie ma |
| konfiguracja, cache | brak; pisze tylko plik z `-i` i pliki z `-s` |

Składnia v4: `yq '.a.b' plik`. Przykłady z sieci dla innych odmian nie działają: `yq -y`, `yq -r … | jq`
(Python) ani `yq r plik a.b`, `yq w …` (mikefarah v3). Operatora `paths` z jq nie ma — zamiennik
`.. | path | join(".")`.

Kiedy co innego: JSON od kilku MB — `jq` (10 MB: jq 0,17 s i 110 MB RAM, yq 0,77 s i 750 MB);
duplikaty kluczy i styl YAML — `yamllint` (yq ich nie zgłasza, wygrywa ostatni klucz); semantyka
GitHub Actions — `actionlint`; CSV — `qsv`, `mlr`, `duckdb`; XML z przestrzeniami nazw i XPath — `xmllint`.

## Zasady, które zmieniają wynik

- **`-i` zapisuje tylko do pierwszego pliku z listy.** `yq -i '…' a.yaml b.yaml` dopisuje oba wyniki
  do `a.yaml`, a `b.yaml` zostaje bez zmian. Wiele plików — pętla.
- **Brak pola to `null`, nie błąd.** W skryptach `-e` (kod 1 i `Error: no matches found`).
- **Wyjście `auto` = format wejścia.** `yq plik.json` wypisze JSON, `yq '.x' pom.xml` skleja skalary
  w XML; do YAML dopisz `-oy`, do JSON `-o json`.
- **YAML 1.2:** `yes`, `on`, `no` to napisy, `010` to 10. Wersje, kody i porty zapisuj w cudzysłowie
  (`"1.10"`, `"8080:80"`), bo narzędzia YAML 1.1 czytają je inaczej.
- **Komentarze zostają, układ nie zawsze:** odstęp przed komentarzem w wierszu jest normalizowany,
  bloki `>-` bywają przepisane do jednej linii. Po `-i` zawsze `git diff`.
- **`<<:` (kotwice scalające)** bez `--yaml-fix-merge-anchor-to-spec` nadpisują jawne klucze i
  drukują ostrzeżenie na stderr; z flagą zachowanie jest zgodne ze specyfikacją.
- `strenv(X)` daje zawsze napis, `env(X)` parsuje wartość jak YAML; `--security-disable-env-ops`
  wyłącza oba (dla wyrażeń z niezaufanych źródeł).

## Przepisy

### Odczyt w skrypcie i edycja w miejscu z zachowaniem komentarza

```bash przepis
printf '# stos\nservices:\n  web:\n    image: nginx:1.27   # serwer\n' > compose.yml
yq -e '.services.web.image' compose.yml
yq -e '.services.brak' compose.yml 2>/dev/null || echo "kod=$? — brak pola"
yq -i '.services.web.image = "nginx:1.29"' compose.yml && cat compose.yml
# oczekiwane: nginx:1.27
# oczekiwane: kod=1 — brak pola
# oczekiwane: image: nginx:1.29 # serwer
```

### `-i` z kilkoma plikami: poprawnie tylko w pętli

```bash przepis
printf 'v: 1\n' > p1.yaml; printf 'v: 1\n' > p2.yaml
yq -i '.v = 2' p1.yaml p2.yaml; echo "p2 po jednym wywołaniu: $(yq '.v' p2.yaml)"
for f in p1.yaml p2.yaml; do printf 'v: 1\n' > "$f"; yq -i '.v = 3' "$f"; done
echo "po pętli: $(yq '.v' p1.yaml) $(yq '.v' p2.yaml)"
# oczekiwane: p2 po jednym wywołaniu: 1
# oczekiwane: po pętli: 3 3
```

### Konwersje i typy

```bash przepis
printf 'a: yes\nwersja: "1.10"\nport: 010\n' > t.yaml
yq -o json -I 0 t.yaml
echo '{"x":{"y":[1,2]}}' > d.json
yq -oy d.json | head -1
printf 'id,kod\n1,007\n' > t.csv && yq -p csv -o json -I 0 t.csv
# oczekiwane: {"a":"yes","wersja":"1.10","port":10}
# oczekiwane: x:
# oczekiwane: [{"id":1,"kod":7}]
```

`-p csv` gubi zera wiodące (`--csv-auto-parse=false` tego nie zmienia) — kody, SKU i NIP-y z CSV
czytaj `qsv` albo `duckdb … all_varchar=true`.

### Scalanie konfiguracji: tablice zastąpione (`*`) albo dołączone (`*+`)

```bash przepis
printf 'app:\n  porty: [8080]\n  baza: {host: localhost, port: 5432}\n' > baza.yaml
printf 'app:\n  porty: [443]\n  baza: {host: db.prod}\n' > prod.yaml
yq ea -o json -I 0 '. as $i ireduce ({}; . * $i)' baza.yaml prod.yaml
yq ea -o json -I 0 'select(fi == 0) *+ select(fi == 1) | .app.porty' baza.yaml prod.yaml
# oczekiwane: {"app":{"porty":[443],"baza":{"host":"db.prod","port":5432}}}
# oczekiwane: [8080,443]
```

Inne operatory: `*?` tylko istniejące klucze, `*n` tylko nowe, `*d` tablice scalane po indeksie.

### Manifesty wielodokumentowe

```bash przepis
printf 'kind: Deployment\nspec: {template: {spec: {containers: [{image: reg/sklep:1.4}]}}}\n---\nkind: Secret\ndata: {HASLO: dGFqbmU=}\n' > k8s.yaml
yq -N '.kind' k8s.yaml | paste -sd' '
yq '(.. | select(has("image")) | .image) |= sub(":[^:]+$"; ":1.5")' k8s.yaml | yq -N 'select(.kind == "Deployment") | .. | select(has("image")) | .image'
yq 'select(.kind == "Secret") | .data.HASLO | @base64d' k8s.yaml
# oczekiwane: Deployment Secret
# oczekiwane: reg/sklep:1.5
# oczekiwane: tajne
```

Odkodowany sekret nie powinien trafić do logów CI.

### Front matter Markdown bez naruszenia treści

```bash przepis
printf -- '---\nname: x\nopis: stary\n---\n\n# Treść\n' > s.md
yq -f extract '.name' s.md
yq -i -f process '.opis = "nowy"' s.md && tail -1 s.md && yq -f extract '.opis' s.md
# oczekiwane: x
# oczekiwane: # Treść
# oczekiwane: nowy
```

### TOML, zmienne powłoki, kotwice

```bash przepis
printf '[project]\nname = "sklep"\nversion = "0.3.1"\n' > pyproject.toml
yq -i '.project.version = "0.3.2"' pyproject.toml && yq -oy '.project.version' pyproject.toml
printf 'baza:\n  host: localhost\n  port: 5432\n' > c.yaml && eval "$(yq -o shell '.baza' c.yaml)" && echo "$host:$port"
printf 'a: &a {k: 1}\nb:\n  k: 2\n  <<: *a\n' > m.yaml && yq --yaml-fix-merge-anchor-to-spec 'explode(.) | .b.k' m.yaml
# oczekiwane: 0.3.2
# oczekiwane: localhost:5432
# oczekiwane: 2
```

`-o shell` + `eval` tylko dla zaufanych plików.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| drugi plik bez zmian, pierwszy z dwoma dokumentami | `-i` na liście plików | pętla |
| `null` w zmiennej skryptu | literówka w ścieżce | `-e` |
| JSON zamiast YAML na wyjściu | wyjście `auto` | `-oy` |
| `1.10` zapisane jako `1.1`, `007` jako `7` | wartość potraktowana jako liczba | cudzysłów w YAML; CSV przez qsv/duckdb |
| `Error: … lexer: invalid input text "yes…"` | goła wartość w wyrażeniu | `"yes"` w cudzysłowie |
| `found character that cannot start any token` | tabulator we wcięciu YAML | spacje |
| `format_datetime("%Y")` nie działa | wzorce Go | `"2006-01-02"` |
| GB pamięci na pliku 10 MB | drzewo węzłów z komentarzami | `jq` lub `duckdb` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yq` · danaco-id-0238 · plik `SKILL.md`
