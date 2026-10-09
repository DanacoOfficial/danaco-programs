---
name: pnpm
description: "Menedżer pakietów Node.js (pnpm 12.4.2) — instaluje zależności JS/TS ze wspólnego magazynu z izolowanym, ścisłym node_modules (bez zależności fantomowych), obsługuje workspace'y (monorepo wielu pakietów, katalogi wersji `catalog:`, filtry `--filter`), kontrolę skryptów budowania zależności (`approve-builds`) i tryb jednorazowy (pnpx/pnpm dlx). Sięgaj po ten skill, gdy projekt ma `pnpm-lock.yaml` albo `pnpm-workspace.yaml`, gdy trzeba zainstalować zależności w CI (`--frozen-lockfile`), przenieść projekt z npm na pnpm (`pnpm import`), zbudować lub przetestować tylko zmienione pakiety monorepo, sprawdzić licencje i pochodzenie zależności (`licenses list`, `why`) albo jednorazowo uruchomić narzędzie z rejestru npm bez instalacji w projekcie."
---

# pnpm (+ pnpx) — menedżer pakietów Node.js

## 1. Do czego to służy i co odróżnia dobrą pracę

`pnpm` instaluje pakiety npm do wspólnego magazynu i buduje **ścisłe** `node_modules`: w katalogu
głównym projektu są wyłącznie zależności zadeklarowane w `package.json` (dowiązania symboliczne do
`node_modules/.pnpm/<pakiet>@<wersja>/…`). Kod, który importuje pakiet niezadeklarowany (zależność
„fantomową", dostępną w npm tylko dzięki spłaszczeniu drzewa), pod pnpm od razu się wywraca — to zaleta.

**Dobra praca z pnpm:**
- jeden menedżer na repozytorium (tylko `pnpm-lock.yaml`, brak `package-lock.json`), wersja pnpm
  przypięta w `package.json`;
- w CI i automatyzacji `pnpm install --frozen-lockfile` (domyślne przy `CI=true`);
- skrypty instalacyjne zależności zatwierdzone świadomie (`allowBuilds`), a nie hurtem;
- w monorepo: wspólne wersje w `catalog:`, budowa i testy tylko pakietów dotkniętych zmianą
  (`--filter`).

**Kiedy NIE używać:**
- Projekt ma `package-lock.json` i nie planujesz migracji → `npm` (skill `node`). Dwa lockfile'e w
  jednym repo to błąd.
- Jednorazowe narzędzie, które jest już w katalogu programów (eslint, prettier, tsc, vite…) → użyj
  wersji z `/danaco-nexus/danaco-programs/bin`, nie `pnpx`.
- Uruchamianie kodu → `node`; pnpm tylko instaluje i orkiestruje skrypty.
- Pakiet do strony offline → najpierw `danaco-zasoby szukaj NAZWA --rodzaj biblioteka`
  (`/danaco-nexus/danaco-programs/bin/danaco-zasoby`, magazyn `web-biblioteki`).

## 2. Uruchamianie na serwerze Nexusa

`/danaco-nexus/danaco-programs/bin/pnpm`, `pnpx`, `pn`, `pnx`. `pnpm --version` → **12.4.2** (sprawdzone
01.10.2026). Konfiguracja globalna (zmienne środowiskowe, sprawdzone 01.10.2026):

| Zmienna | Wartość | Skutek |
|---|---|---|
| `PNPM_CONFIG_STORE_DIR` | `/danaco-nexus/danaco-cache/konta/<konto>/pnpm/store` (od 02.10.2026; `/etc/environment` ma jeszcze `zasoby/pnpm/store`, zastępowany przez `pam_env.conf`, `51-danaco-cache.sh` i nakładkę) | magazyn pakietów konta (`pnpm store path` → `…/store/v11`) |
| `PNPM_CONFIG_PACKAGE_IMPORT_METHOD` | `clone-or-copy` | pliki są **kopiowane** do `node_modules` (ext4 nie ma klonowania), nie dowiązywane twardo — liczba dowiązań pliku = 1 |
| `PNPM_HOME`, `PNPM_CONFIG_CACHE_DIR` | `/danaco-nexus/danaco-cache/pnpm` | cache metadanych, `dlx`, pobrane wersje pnpm (`package-manager-store`) |
| `COREPACK_ENABLE_AUTO_PIN` | `0` | corepack nie dopisuje sam `packageManager` |

**Skąd czyta, dokąd pisze (stan 02.10.2026).** `/danaco-nexus/danaco-programs` jest tylko do odczytu (zasada
właściciela), więc dawny wspólny magazyn `zasoby/pnpm/store` (`root`, bez zapisu) nie przyjmuje pakietów —
każde konto ma własny magazyn `/danaco-nexus/danaco-cache/konta/<konto>/pnpm/store` (pierwsza instalacja pobiera pakiety
z sieci). Nakładka `pnpm` wczytuje pomocnik `bin/.zapis-konta.sh`: magazyn wskazany w programach zawsze
zastępuje magazynem konta, a gdy magazyn albo katalog metadanych nie przyjmuje zapisu (piaskownica Nexusa `run_program`: `/danaco-nexus/danaco-programs`
i `/danaco-nexus/danaco-cache` tylko do odczytu; terminal modułu Kod: `/danaco-nexus/danaco-cache` niezamontowany), przestawia
`PNPM_CONFIG_STORE_DIR` na `$DANACO_KONTO/pnpm/store` i `PNPM_CONFIG_CACHE_DIR` na `$DANACO_KONTO/pnpm/cache`
(`DANACO_KONTO` = katalog konta, a w piaskownicy `$HOME/.cache/danaco-konto` w katalogu zadania).
Sprawdzone 02.10.2026: `pnpm add is-number@6.0.0` — kod 0 jako `admin` i `agent` (magazyn wspólny) oraz
w symulacji piaskownicy `bwrap` z magazynem tylko do odczytu (magazyn prywatny; przed zmianą ten sam
przypadek kończył się `Failed to write cafs … Read-only file system` po ok. 2 min ponawiania). Skutek
w piaskownicy: pakiety spoza wspólnego magazynu pobierane są w każdym zadaniu od nowa.

Wniosek: przewaga pnpm na tym serwerze to szybkość (magazyn lokalny, bez pobierania) i ścisłość
`node_modules`, **nie** oszczędność miejsca — każdy projekt ma własne kopie plików (próba: express 4
→ `node_modules` 5,1 MB). Projekty i `node_modules` trzymaj w katalogu zadania lub `$TMPDIR`.

**Wersja pnpm per projekt.** `pnpm init` w 12.4.2 zapisuje w `package.json`:
```json
"devEngines": { "packageManager": { "name": "pnpm", "version": "12.8.1", "onFail": "download" } },
"packageManager": "pnpm@12.8.1",
"type": "module"
```
i od tej chwili **w tym katalogu** `pnpm --version` zwraca `12.8.1` — pnpm pobrał i uruchamia tę
wersję (`/danaco-nexus/danaco-cache/pnpm/package-manager-store`). Komunikat `Done in … using pnpm v12.8.1` jest
więc prawdziwy. Wersję raportuj z `pnpm --version` wywołanego w katalogu projektu.

## 3. Wiedza, która decyduje o jakości

### 3.1 Ścisłe `node_modules` i zależności fantomowe
Próba 01.10.2026: projekt z `express@4`; plik `import "debug"` (debug to zależność express, nie
projektu) → `ERR_MODULE_NOT_FOUND`. W npm ten sam kod by działał — do dnia, w którym express zmieni
zależności. Naprawa: zadeklaruj pakiet wprost (`pnpm add debug`). Nie włączaj `shamefully-hoist`
poza wyjątkami (stare narzędzia wymagające spłaszczonego drzewa).

### 3.2 Skrypty budowania zależności są domyślnie blokowane
`pnpm add esbuild@0.25` (pakiet z `postinstall`) w 12.4.2:
```
× adding a new package
╰─▶ Ignored build scripts: esbuild@0.25.12
help: Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
```
Kolejne `pnpm install` kończy się **kodem 1**, dopóki decyzja nie zapadnie — w CI to twardy błąd.
`pnpm approve-builds esbuild` (nieinteraktywnie, z nazwą) dopisuje do `pnpm-workspace.yaml`:
```yaml
allowBuilds:
  esbuild: true
```
uruchamia `postinstall` i od tej chwili `pnpm install` → kod 0. Odmowa: `pnpm approve-builds '!pakiet'`.
Zatwierdzaj tylko pakiety, które rzeczywiście potrzebują budowy (binarki natywne: esbuild, sharp,
better-sqlite3), a `pnpm-workspace.yaml` commituj — decyzja jest częścią przeglądu kodu.
`--all` zatwierdza wszystko hurtem — nie w nieznanym projekcie.

### 3.3 Lockfile w CI
- `pnpm install --frozen-lockfile` przy rozjeździe `package.json` z lockfile'em → kod 1 i podpowiedź,
  by zaktualizować `pnpm-lock.yaml` (sprawdzone).
- Przy `CI=true` ten tryb jest domyślny (sprawdzone: `CI=true pnpm install` → ten sam błąd).
- Aktualizacja świadoma: `pnpm update pakiet` (w zakresie), `pnpm update pakiet --latest` (zmiana
  główna), potem przegląd `git diff pnpm-lock.yaml` i testy.

### 3.4 Monorepo: protokół `workspace:` i katalogi wersji
- `"@d/ui": "workspace:*"` — zależność od pakietu z tego samego repo (dowiązanie
  `node_modules/@d/ui -> ../../../ui`, bez rejestru). Przy publikacji pnpm zamienia na numer wersji.
- `catalog:` — jedna wersja biblioteki dla wszystkich pakietów:
  ```yaml
  # pnpm-workspace.yaml
  packages:
    - packages/*
  catalog:
    zod: ^3.25.0
  ```
  a w pakietach `"zod": "catalog:"`. Lockfile zapisuje sekcję `catalogs: default: zod: specifier:
  ^3.25.0`. Podniesienie wersji = jedna zmiana zamiast N plików `package.json`.

## 4. Przegląd poleceń

| Polecenie | Co robi |
|---|---|
| `pnpm init` | `package.json` (ESM, przypięta wersja pnpm) |
| `pnpm add P` / `-D` / `pnpm remove P` | zależność prod / dev / usunięcie |
| `pnpm install [--frozen-lockfile] [--prod]` | instalacja z lockfile'a |
| `pnpm approve-builds P \| '!P' \| --all` | decyzja o skryptach budowania zależności |
| `pnpm run S` / `pnpm S` / `pnpm exec bin` | skrypt / skrót / binarka z `node_modules/.bin` |
| `pnpm -r run S` | skrypt we wszystkich pakietach workspace (kolejność wg grafu zależności) |
| `pnpm --filter WZORZEC run S` | wybrane pakiety (tabela w przepisie 6) |
| `pnpm why P`, `pnpm list --depth 0` | kto wymaga pakietu, co jest zainstalowane |
| `pnpm outdated`, `pnpm update [P] [--latest]` | nowsze wersje, aktualizacja |
| `pnpm audit [--prod]`, `pnpm licenses list` | podatności, licencje |
| `pnpm import` | `pnpm-lock.yaml` z `package-lock.json`/`yarn.lock` (migracja z zachowaniem wersji) |
| `pnpx P` = `pnpm dlx P` | jednorazowe uruchomienie (cache w `/danaco-nexus/danaco-cache/pnpm/dlx`) |
| `pnpm store path`, `pnpm store prune` | magazyn (prune — decyzja właściciela, magazyn wspólny) |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 w `$TMPDIR`)

**Przepis 1 — rozpoznanie projektu.**
```bash
ls package.json pnpm-lock.yaml pnpm-workspace.yaml package-lock.json 2>/dev/null
node -p 'const p=require("./package.json"); [p.packageManager, JSON.stringify(p.devEngines)]'
pnpm --version
```
Dwa lockfile'e → ustal z zespołem/CI, który obowiązuje; drugi usuń w osobnym commicie.

**Przepis 2 — nowy projekt i wykrycie zależności fantomowej.**
```bash
pnpm init && pnpm add express@4        # Done in 254ms
echo 'import "debug"' > fantom.mjs && node fantom.mjs   # ERR_MODULE_NOT_FOUND
pnpm why debug                         # debug@2.6.9 ← body-parser ← express ← a
pnpm add debug                         # naprawa: zależność jawna
```

**Przepis 3 — zależność ze skryptem budowania.**
```bash
pnpm add esbuild@0.25                  # Ignored build scripts: esbuild@0.25.12
pnpm install; echo $?                  # 1
pnpm approve-builds esbuild            # postinstall: Done; allowBuilds w pnpm-workspace.yaml
pnpm install; echo $?                  # 0
pnpm exec esbuild --version            # 0.25.12
```

**Przepis 4 — instalacja w CI.**
```bash
pnpm install --frozen-lockfile         # kod 0, gdy lockfile aktualny
# po ręcznej zmianie package.json bez aktualizacji locka: kod 1
```
Pełna bramka: `pnpm install --frozen-lockfile && pnpm -r run lint && pnpm -r run test && pnpm -r run build`.

**Przepis 5 — migracja z npm.**
```bash
pnpm import              # z package-lock.json; Done in 60ms
pnpm install             # Done in 18ms
```
Wersje z `package-lock.json` zostają zachowane (sprawdzone: `zod@3.25.76` w obu lockfile'ach). Potem
usuń `package-lock.json`, uruchom testy — zależności fantomowe wyjdą teraz (3.1) i trzeba je dopisać.

**Przepis 6 — monorepo z katalogiem wersji i filtrami.**
Struktura: `packages/ui` (`"zod": "catalog:"`), `packages/strona` (`"@d/ui": "workspace:*"`,
`"zod": "catalog:"`), `pnpm-workspace.yaml` jak w 3.4.
```bash
pnpm install                                   # Done in 88ms
pnpm -r run build                              # build-ui, potem build-strona
pnpm --filter '@d/strona...' run build         # strona + jej zależności: ui, strona
pnpm --filter '...@d/ui' run build             # ui + pakiety od niej zależne: ui, strona
```

| Wzorzec `--filter` | Wybiera |
|---|---|
| `@d/strona` | tylko ten pakiet |
| `@d/strona...` | pakiet i jego zależności |
| `...@d/ui` | pakiet i wszystko, co od niego zależy (co przetestować po zmianie w `ui`) |
| `'./packages/**'` | po ścieżce |
| `'[origin/main]'` | pakiety zmienione względem gałęzi (repozytorium git) |
| `'...[origin/main]'` | zmienione i ich zależne — typowy wybór dla CI |

**Przepis 7 — kontrola zależności przed wydaniem.**
```bash
pnpm audit --prod              # No known vulnerabilities found
pnpm licenses list             # tabela Package | License
pnpm outdated
```
Uzupełnij: `osv-scanner scan -L pnpm-lock.yaml` (skill `osv-scanner`), `knip` (nieużywane
zależności i eksporty, skill `knip`).

**Przepis 8 — lokalna wersja narzędzia zamiast globalnej.**
```bash
pnpm add -D typescript@5       # 0,6 s
pnpm exec tsc --version        # Version 5.9.3 (globalny tsc na serwerze: 7.0.2)
```
Bramka projektu używa wersji z projektu — tej samej, co CI klienta.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERR_MODULE_NOT_FOUND` / `Cannot find module` po przejściu z npm | zależność fantomowa | `pnpm add` brakującego pakietu (3.1) |
| `Ignored build scripts: …`, `pnpm install` → kod 1 | skrypt budowania niezatwierdzony | `pnpm approve-builds P` (3.2) |
| `--frozen-lockfile` → kod 1 w CI | `package.json` zmieniony bez locka | `pnpm install` lokalnie, commit `pnpm-lock.yaml` |
| inna wersja pnpm niż `12.4.2` | `devEngines`/`packageManager` w projekcie | zamierzone; zmiana wersji = edycja tych pól |
| `ERR_PNPM_PEER_DEP_ISSUES` / ostrzeżenia peer | niezgodne peer dependencies | wyrównaj wersje; `pnpm why`; `peerDependencyRules` tylko świadomie |
| skrypt nie uruchomił się w części pakietów | brak skryptu w ich `package.json` | `Scope: N of M` w logu — sprawdź pominięte |
| narzędzie nie działa z pnpm | wymaga spłaszczonego drzewa | `public-hoist-pattern` dla tego pakietu, nie `shamefully-hoist` globalnie |

## 7. Łączenie z innymi programami i weryfikacja wyniku

- `node` (skill `node`) — runtime; `node --run` uruchamia skrypty szybciej, ale bez hooków.
- `tsc`, `eslint`, `prettier`, `vitest`, `vite` — przez `pnpm exec` z wersją projektu.
- `osv-scanner`, `trivy` — skan `pnpm-lock.yaml`; `zgodnosc-licencyjna-kodu` — licencje.
- **Weryfikacja:** `pnpm install --frozen-lockfile` kod 0; brak `package-lock.json` obok
  `pnpm-lock.yaml`; `allowBuilds` zawiera tylko uzasadnione pakiety; testy przechodzą bez
  `shamefully-hoist`; w monorepo `pnpm --filter '...[origin/main]' run test` przed scaleniem.

## 8. Licencja

`pnpm` — MIT. Zależności mają własne licencje: `pnpm licenses list` przed wdrożeniem materiału klienta.
