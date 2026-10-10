---
name: yaml-language-server
description: "Serwer języka (LSP) dla plików YAML: walidacja według JSON Schema (lokalny plik, przypisanie w ustawieniach albo komentarz $schema w pliku, katalog SchemaStore z sieci), wykrywanie duplikatów kluczy i błędów składni, opisy pól przy najechaniu, podpowiedzi kluczy ze schematu, formatowanie dokumentu, drzewo symboli; komunikacja JSON-RPC po stdio (--stdio). Używaj zawsze, gdy edytor albo agent z klientem LSP pracuje na YAML, gdy pada „sprawdź konfigurację YAML według schematu”, „skonfiguruj LSP dla YAML”, „podpowiedzi pól w docker-compose albo workflow”, także przy budowie własnego klienta LSP. Kontrolę składni i stylu w CI robi yamllint, workflow GitHub actionlint, zapytania yq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/yaml-language-server, Node.js), bez okna; SchemaStore i zdalne $schema wymagają sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0919
  program: yaml-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.24.0"
---

# yaml-language-server

Proces LSP (Red Hat) rozmawiający z klientem po stdio. Każdy plik YAML waliduje składniowo, a gdy
ma przypisany schemat JSON — także semantycznie (typy, zakresy, wymagane i niedozwolone pola).
Ustawienia przyjmuje przez `workspace/configuration` (sekcja `yaml`). Nie ma trybu „sprawdź plik i
zakończ” — każde użycie to sesja LSP.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | 1.24.0 (`--version`) |
| start | `yaml-language-server --stdio` (bez `--stdio` nie wie, którym kanałem mówić) |
| schematy | lokalne działają offline; `schemaStore.enable` pobiera katalog z internetu — wyłączaj w próbach |
| formatowanie | wbudowany Prettier, ustawienie `yaml.format.enable` |

Kiedy co innego: kontrola składni i stylu w CI — `yamllint`; workflow GitHub Actions —
`actionlint`; zapytania i edycja — `yq`; walidacja JSON Schema bez LSP — `jsonschema`; Bash —
`bash-language-server`.

## Przypisanie schematu

1. Komentarz w pierwszym wierszu pliku: `# yaml-language-server: $schema=./schemat.json` (ścieżka
   względna wobec pliku albo adres URL).
2. Ustawienie `yaml.schemas`: `{"./schemat.json": "konfiguracja/*.yaml"}` — wzorce plików.
3. SchemaStore (`yaml.schemaStore.enable: true`) — automatycznie dla znanych nazw (`docker-compose.yml`,
   `.github/workflows/*.yml`); wymaga sieci.

## Przepisy

`scripts/lsp-sesja.py` prowadzi sesję LSP i wypisuje diagnostykę (`plik:wiersz:kolumna: poziom
[źródło] komunikat`, kod 1 przy błędzie) oraz wyniki `--zadanie METODA:PLIK[:WIERSZ:KOLUMNA]`.
Przepisy zapisują mały schemat usługi (`nazwa` z opisem, `port` 1–65535, bez pól nadmiarowych).

### Walidacja według schematu z komentarza w pliku

```bash przepis
printf '%s\n' '{"type":"object","properties":{"nazwa":{"type":"string","description":"Nazwa usługi"},"port":{"type":"integer","minimum":1,"maximum":65535}},"required":["nazwa"],"additionalProperties":false}' > schemat.json
printf '# yaml-language-server: $schema=./schemat.json\nnazwa: sklep\nport: 70000\ntryb: test\nport: 80\n' > konf.yaml
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 5 --ustawienia '{"yaml":{"validate":true,"schemaStore":{"enable":false}}}' konf.yaml -- yaml-language-server --stdio || echo "kod=$?"
# oczekiwane: konf.yaml:5:1: błąd [YAML:0] Map keys must be unique
# oczekiwane: Value is above the maximum of 65535.
# oczekiwane: Property tryb is not allowed.
# oczekiwane: kod=1
```

Jeden przebieg łapie duplikat klucza (składnia), przekroczony zakres i pole spoza schematu.

### Schemat z ustawień, opis pola i podpowiedź

```bash przepis
printf '%s\n' '{"type":"object","properties":{"nazwa":{"type":"string","description":"Nazwa usługi"},"port":{"type":"integer","minimum":1,"maximum":65535}},"required":["nazwa"],"additionalProperties":false}' > schemat.json
printf 'nazwa: sklep\npo\n' > usluga.yaml
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 5 --ustawienia '{"yaml":{"validate":true,"hover":true,"completion":true,"schemaStore":{"enable":false},"schemas":{"./schemat.json":"usluga.yaml"}}}' --zadanie hover:usluga.yaml:1:2 --zadanie completion:usluga.yaml:2:3 usluga.yaml -- yaml-language-server --stdio || true
# oczekiwane: Nazwa usługi
# oczekiwane: "label": "port"
```

Ścieżki w `yaml.schemas` są liczone od katalogu roboczego klienta (`rootUri`). Opisy pól pochodzą z
`description` w schemacie — dobrze opisany schemat to dokumentacja konfiguracji w edytorze.

### Formatowanie i drzewo symboli

```bash przepis
printf 'nazwa:    sklep\nlista:\n    - a\n    -   b\n' > fmt.yaml
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 4 --ustawienia '{"yaml":{"format":{"enable":true},"schemaStore":{"enable":false}}}' --zadanie formatting:fmt.yaml --zadanie documentSymbol:fmt.yaml fmt.yaml -- yaml-language-server --stdio
# oczekiwane: "newText": "nazwa: sklep\nlista:\n  - a\n  - b\n"
# oczekiwane: "name": "lista", "kind": 18
```

`formatting` zwraca edycję tekstu (nie zapisuje pliku) — klient stosuje ją sam. Rodzaje symboli:
15 napis, 18 tablica, 2 i 19 obiekt.

## Ustawienia najczęściej potrzebne

| Ustawienie | Działanie |
|---|---|
| `yaml.validate` | walidacja (domyślnie włączona) |
| `yaml.schemas` | mapa schemat → wzorce plików |
| `yaml.schemaStore.enable` | katalog SchemaStore z sieci |
| `yaml.customTags` | własne znaczniki (`!Ref`, `!Sub` z CloudFormation, `!reference` z GitLab CI) |
| `yaml.format.enable`, `yaml.format.printWidth` | formatowanie i szerokość wiersza |
| `yaml.maxItemsComputed` | limit symboli i elementów w wielkich plikach |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces nie odpowiada | brak `--stdio` albo brak sesji LSP | `--stdio`, klient z sesją, `timeout` |
| brak walidacji schematu | schemat nieprzypisany albo SchemaStore bez sieci | komentarz `$schema` albo `yaml.schemas` z plikiem lokalnym |
| `Unresolved tag: !Ref` | znaczniki niestandardowe | `yaml.customTags` |
| podpowiedzi puste | plik bez schematu | przypisz schemat |
| formatowanie nic nie zwraca | `yaml.format.enable` wyłączone | włącz w ustawieniach |

## Pliki paczki

- `scripts/lsp-sesja.py` — uruchom, gdy trzeba sprawdzić pliki YAML przez serwer albo zadać mu
  żądanie (opis pola, podpowiedź, formatowanie, symbole) bez edytora.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yaml-language-server` · danaco-id-0919 · plik `SKILL.md`
