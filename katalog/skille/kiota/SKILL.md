---
name: kiota
description: "Generuje lekkich klientów REST z opisu OpenAPI (Microsoft Kiota 1.35) dla Pythona, TypeScript, C#, Go, Javy, PHP, Ruby i Darta: ścieżki API jako łańcuch wywołań (klient.produkty.by_id(7).get()), modele, wymienny adapter HTTP i uwierzytelnianie, zawężenie do części API (--include-path), odświeżanie z pliku kiota-lock.json (kiota update), podgląd drzewa ścieżek (kiota show) i lista pakietów uruchomieniowych (kiota info). Używaj zawsze, gdy pada „kiota”, „klient API z OpenAPI w stylu Microsoft Graph”, „SDK tylko dla części dużego API”, „wygeneruj klienta TypeScript albo Python z openapi.yaml”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/kiota); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0764
  program: kiota
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.35.0"
---

# kiota — klienci REST z OpenAPI

Kiota tworzy klienta, w którym ścieżka API jest łańcuchem wywołań: `/produkty/{id}` GET to
`klient.produkty.by_id(7).get()`. Wygenerowany kod jest cienki — HTTP, serializację i
uwierzytelnianie dostarczają pakiety uruchomieniowe Kiota (w Pythonie `microsoft-kiota-bundle`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kiota` → nakładka `bin/kiota` (`KIOTA_TUTORIAL_ENABLED=false`) → `kod/kiota/program/kiota` (.NET, samodzielny) |
| wersja | 1.35.0 |
| języki `-l` | `CSharp`, `Dart`, `Go`, `HTTP`, `Java`, `PHP`, `Python`, `Ruby`, `TypeScript` |
| czas | ok. 2 s na małą specyfikację |
| pakiety Pythona | instaluj doraźnie: `uv run --no-project --with microsoft-kiota-bundle …` |

Polecenia: `generate`, `show`, `info`, `update`, `search`/`download` (rejestry API, sieć).

## Przepisy

### Drzewo ścieżek i generowanie klienta Python

```bash przepis
cp "$SKILL_DIR/assets/sklep-api.yaml" api.yaml
kiota show -d api.yaml 2>/dev/null
kiota generate -l python -d api.yaml -o klient -c SklepKlient -n klient --clean-output 2>&1 | tail -1
find klient -name '*.py' | sort
# oczekiwane: └─{id}
# oczekiwane: Client base url set to http://127.0.0.1:18733
# oczekiwane: klient/sklep_klient.py
# oczekiwane: klient/models/produkt.py
```

`-c` to nazwa klasy klienta, `-n` przestrzeń nazw (w Pythonie nazwa pakietu, co najmniej 2 znaki).
Adres z `servers` trafia do klienta jako domyślny; bez `servers` Kiota ostrzega, że adres bazowy
trzeba ustawić w adapterze.

### Wywołanie na serwerze próbnym

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/sklep-api.yaml" api.yaml
kiota generate -l python -d api.yaml -o klient -c SklepKlient -n klient > /dev/null 2>&1
mkdir -p dane/produkty && echo '{"id": 7, "nazwa": "Kubek"}' > dane/produkty/7.json
python3 "$SKILL_DIR/scripts/serwer-json.py" dane 18733 60 &
sleep 1
PYTHONPATH=. uv run -q --no-project --with microsoft-kiota-bundle python "$SKILL_DIR/scripts/wywolaj-klienta.py" http://127.0.0.1:18733 7
# oczekiwane: Produkt 7 Kubek
```

Serwer musi odpowiadać `Content-Type: application/json`; przy `application/octet-stream` adapter
rzuca `Content type application/octet-stream does not have a factory registered to be parsed`.
Tokeny: `BaseBearerTokenAuthenticationProvider` zamiast `AnonymousAuthenticationProvider`.

### Pakiety uruchomieniowe i zawężenie API

```bash przepis
cp "$SKILL_DIR/assets/sklep-api.yaml" api.yaml
kiota info -l python -d api.yaml 2>/dev/null | grep -o 'microsoft-kiota-bundle'
kiota generate -l typescript -d api.yaml -o klient-ts -c SklepKlient --include-path '/produkty/**' > /dev/null 2>&1
ls klient-ts
test -d klient-ts/klienci || echo "ścieżka /klienci pominięta"
# oczekiwane: microsoft-kiota-bundle
# oczekiwane: sklepKlient.ts
# oczekiwane: ścieżka /klienci pominięta
```

`--include-path` i `--exclude-path` przyjmują wzorce glob, a `#GET` po wzorcu wybiera operację —
klient tylko dla potrzebnej części dużego API jest mały i szybciej się kompiluje. Dla TypeScript
`kiota info -l typescript` wskaże `@microsoft/kiota-bundle`.

### Odświeżenie po zmianie specyfikacji

```bash przepis
cp "$SKILL_DIR/assets/sklep-api.yaml" api.yaml
kiota generate -l python -d api.yaml -o klient -c SklepKlient -n klient > /dev/null 2>&1
python3 -c "import json; l = json.load(open('klient/kiota-lock.json')); print(l['kiotaVersion'], l['clientClassName'], l['language'])"
kiota update -o klient 2>&1 | tail -1
# oczekiwane: 1.35.0 SklepKlient Python
# oczekiwane: Update of 1 clients completed successfully
```

`kiota-lock.json` zapamiętuje specyfikację, opcje i wersję generatora — `kiota update` regeneruje
klienta tymi samymi ustawieniami. Commituj go razem z kodem klienta.

## Pułapki

- **Kod klienta nie działa sam** — bez pakietów uruchomieniowych import kończy się
  `ModuleNotFoundError`; listę daje `kiota info -l <język>`.
- **Brak `servers`** — adres bazowy ustaw w adapterze (`adapter.base_url`).
- **`--clean-output`** czyści katalog wyjściowy — nie trzymaj tam własnych plików.
- **Wersja pakietów uruchomieniowych** musi pasować do wersji generatora; przy aktualizacji Kiota
  odśwież oba.
- **Modele mają `additional_data`** (domyślnie) — nieznane pola odpowiedzi nie giną; `--exclude-backward-compatible`
  dla nowych klientów usuwa przestarzałe elementy.

## Kiedy nie kiota

- szkielet serwera, dokumentacja albo język spoza listy — `openapi-generator`;
- lint specyfikacji — `spectral`; zmiany łamiące — `oasdiff`;
- typy z przykładowego JSON bez specyfikacji — `quicktype`; test działającego API — `schemathesis`.

## Pliki paczki

- `assets/sklep-api.yaml` — specyfikacja próbna (`/produkty/{id}`, `/klienci`, model `Produkt`).
- `scripts/serwer-json.py` — serwer HTTP na 127.0.0.1 zwracający pliki `.json` jako `application/json`
  przez zadany czas; do próby klienta bez prawdziwego API.
- `scripts/wywolaj-klienta.py` — wzór wywołania klienta Pythona (adapter, adres bazowy, `by_id().get()`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kiota` · danaco-id-0764 · plik `SKILL.md`
