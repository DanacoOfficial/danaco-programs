---
name: pnpm
description: "Instaluje zależności JavaScript i TypeScript menedżerem pnpm 12 z magazynu konta i ścisłym node_modules (bez zależności fantomowych): pnpm-lock.yaml, --frozen-lockfile w CI, kontrola skryptów budowania zależności (approve-builds, allowBuilds), workspace i monorepo z protokołem workspace:, katalogami wersji catalog: i filtrami --filter, migracja z npm (pnpm import), audit, why. Używaj zawsze, gdy projekt ma pnpm-lock.yaml albo pnpm-workspace.yaml, gdy pada „zainstaluj zależności”, „monorepo”, „zbuduj tylko zmienione pakiety”, „Ignored build scripts”, „ERR_MODULE_NOT_FOUND po przejściu z npm”, także dla poleceń pn i pnx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0818
  program: pnpm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "12.8.1"
---

# pnpm

Instaluje pakiety npm do magazynu i buduje **ścisłe** `node_modules`: w katalogu głównym projektu są
tylko zależności zadeklarowane w `package.json`, reszta w `node_modules/.pnpm/`. Kod importujący
pakiet niezadeklarowany (dostępny w npm tylko dzięki spłaszczeniu drzewa) od razu się wywraca — to
zaleta, bo błąd wychodzi teraz, a nie przy aktualizacji cudzej zależności.

## 1. Kiedy pnpm, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt z `pnpm-lock.yaml`, monorepo, nowy projekt JS/TS | `pnpm` |
| jednorazowe narzędzie z rejestru npm | `pnpx` (`pnpm dlx`) |
| projekt z `package-lock.json` bez planu migracji | `npm` |
| narzędzie już obecne w katalogu programów (eslint, prettier, tsc) | wersja z `/danaco-nexus/danaco-programs/bin` albo `pnpm exec` z wersją projektu |
| nieużywane zależności i eksporty | `knip` |
| podatności w lockfile | `osv-scanner scan -L pnpm-lock.yaml` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pnpm` (nakładka) → `kod/node/bin/pnpm` |
| wersja | `pnpm --version` → `12.8.1` (poza projektem z przypiętą wersją) |
| magazyn | `PNPM_CONFIG_STORE_DIR=/danaco-nexus/danaco-cache/konta/<konto>/pnpm/store` (`pnpm store path` → `…/store/v11`) |
| metadane, `dlx`, pobrane wersje pnpm | `PNPM_HOME=PNPM_CONFIG_CACHE_DIR=/danaco-nexus/danaco-cache/packages/pnpm` |
| import plików | `clone-or-copy` — kopie, nie twarde dowiązania (każdy projekt ma własne kopie) |
| aliasy | `pn` (= `pnpm`), `pnx` (= `pnpm dlx`) — dowiązania prosto do programu, z pominięciem nakładki |

Nakładka `pnpm` ustawia `umask 002`, sposób importu i przekierowuje magazyn na katalog konta (także
w piaskownicy, gdzie katalog programów jest tylko do odczytu). Polecenia `pn` i `pnx` jej nie
przechodzą — w skryptach pisz `pnpm` i `pnpx`.

## 3. Zasady pracy

1. Jeden menedżer i jeden lockfile na repozytorium. `package-lock.json` obok `pnpm-lock.yaml` to błąd.
2. W CI `pnpm install --frozen-lockfile` (przy `CI=true` domyślnie): rozjazd `package.json`
   i lockfile kończy się kodem 1.
3. Skrypty budowania zależności są blokowane (`Ignored build scripts`), a kolejne `pnpm install`
   kończy się kodem 1, dopóki nie zapadnie decyzja. Zatwierdzaj tylko pakiety, które naprawdę budują
   binarki (esbuild, sharp, better-sqlite3): `pnpm approve-builds P` dopisuje `allowBuilds` do
   `pnpm-workspace.yaml` — commituj go. `--all` nie w nieznanym projekcie.
4. `pnpm init` przypina w `package.json` najnowszą wersję pnpm (`packageManager`, `devEngines` z
   `onFail: download`) i od tej chwili w katalogu działa ta wersja, pobrana z sieci. Wersję raportuj
   z `pnpm --version` wywołanego w katalogu projektu.
5. Zależność fantomowa (`ERR_MODULE_NOT_FOUND` po migracji z npm): zadeklaruj pakiet wprost
   (`pnpm add P`), nie włączaj `shamefully-hoist`.
6. Nie uruchamiaj `pnpm store prune` bez decyzji właściciela.
7. Monorepo: wspólne wersje w `catalog:`, zależności wewnętrzne `workspace:*`, budowa i testy tylko
   pakietów dotkniętych zmianą (`--filter '...[origin/main]'`).

## 4. Przepisy

### Przepis 1: ścisłe `node_modules` — zależność fantomowa

```bash przepis
# limit: 300
printf '{"name":"sklep","version":"1.0.0","type":"module"}\n' > package.json
pnpm add -s express@4 > /dev/null 2>&1
echo 'import "debug"' > fantom.mjs
node fantom.mjs 2>&1 | grep -m1 -o 'ERR_MODULE_NOT_FOUND' || true
pnpm why debug > why.txt && grep -m1 -o 'express@4[0-9.]*' why.txt
pnpm add -s debug > /dev/null 2>&1 && node fantom.mjs && echo "debug zadeklarowany"
# oczekiwane: ERR_MODULE_NOT_FOUND
# oczekiwane: express@4
# oczekiwane: debug zadeklarowany
```

### Przepis 2: lockfile w CI

```bash przepis
printf '{"name":"sklep","version":"1.0.0"}\n' > package.json
pnpm add -s is-number@7.0.0 > /dev/null 2>&1
pnpm install --frozen-lockfile > /dev/null 2>&1 && echo "zgodny kod=0"
sed -i 's/"is-number": *"7.0.0"/"is-number":"7.0.0","is-odd":"3.0.1"/' package.json
pnpm install --frozen-lockfile > wynik.txt 2>&1 || echo "rozjazd kod=$?"
CI=true pnpm install > ci.txt 2>&1 || echo "CI=true kod=$?"
# oczekiwane: zgodny kod=0
# oczekiwane: rozjazd kod=1
# oczekiwane: CI=true kod=1
```

### Przepis 3: skrypt budowania zależności

```bash przepis
# limit: 300
printf '{"name":"narzedzia","version":"1.0.0"}\n' > package.json
pnpm add esbuild@0.25.12 2>&1 | grep -o 'Ignored build scripts: esbuild@0.25.12' || true
pnpm install > /dev/null 2>&1 || echo "przed decyzja kod=$?"
pnpm approve-builds esbuild > /dev/null 2>&1
cat pnpm-workspace.yaml
pnpm exec esbuild --version
# oczekiwane: Ignored build scripts: esbuild@0.25.12
# oczekiwane: przed decyzja kod=1
# oczekiwane: esbuild: true
# oczekiwane: 0.25.12
```

### Przepis 4: monorepo z katalogiem wersji i filtrami

```bash przepis
"$SKILL_DIR/scripts/utworz-monorepo.sh" m && cd m
pnpm install > /dev/null 2>&1
pnpm -r run build 2>&1 | grep '^build-'
pnpm --filter '@d/strona' run build 2>&1 | grep -c '^build-'
pnpm --filter '...@d/ui' run build 2>&1 | grep -c '^build-'
readlink packages/strona/node_modules/@d/ui
# oczekiwane: build-ui
# oczekiwane: build-strona
# oczekiwane: ../../../ui
```

`@d/strona` buduje tylko siebie (1), `...@d/ui` — `ui` i wszystko, co od niego zależy (2). Tabela
wzorców `--filter`: `references/monorepo-i-migracja.md`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERR_MODULE_NOT_FOUND` po przejściu z npm | zależność fantomowa | `pnpm add` brakującego pakietu |
| `Ignored build scripts`, `pnpm install` kod 1 | skrypt budowania niezatwierdzony | `pnpm approve-builds P` |
| `--frozen-lockfile` kod 1 w CI | `package.json` zmieniony bez locka | `pnpm install` lokalnie, commit `pnpm-lock.yaml` |
| inna wersja pnpm w projekcie (np. 12.10.1) | `packageManager`/`devEngines` z `pnpm init` | zamierzone; zmiana = edycja tych pól |
| ostrzeżenia peer dependencies | niezgodne wersje | `pnpm why P`, wyrównaj wersje |
| `Scope: N of M` i brak wyniku części pakietów | pakiety bez danego skryptu | sprawdź pominięte |
| stare narzędzie nie działa ze ścisłym drzewem | wymaga spłaszczenia | `public-hoist-pattern` dla tego pakietu |
| `pnpm why … \| grep -m1` kończy się zrzutem pamięci | pnpm pada na zamkniętym potoku | zapisz wynik do pliku, potem `grep` |
| pliki z prawami 644 dla grupy po `pn` | `pn`/`pnx` omijają nakładkę z `umask 002` | `pnpm`, `pnpx` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/monorepo-i-migracja.md` | polecenia pnpm, wzorce `--filter`, `catalog:`, migracja z npm (`pnpm import`), kontrola przed wydaniem (audit, outdated), lokalna wersja narzędzia |
| `scripts/utworz-monorepo.sh` | tworzy monorepo próbne: `@d/ui` z zależnością z katalogu wersji i `@d/strona` zależna od `@d/ui` (`"$SKILL_DIR/scripts/utworz-monorepo.sh" KATALOG`, przepis 4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pnpm` · danaco-id-0818 · plik `SKILL.md`
