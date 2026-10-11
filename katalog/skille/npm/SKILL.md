---
name: npm
description: "Instaluje zależności projektu JavaScript i TypeScript z package.json i package-lock.json (npm 11.19.1 z Node 26.8.2): npm ci w CI i na serwerze, npm install, skrypty npm run z hookami pre i post, npm pkg do edycji package.json, npm pack i paczki lokalne, npm ls i npm explain, npm audit. Używaj zawsze, gdy projekt ma package-lock.json albo package.json bez innego lockfile, gdy pada „zainstaluj zależności”, „npm run build”, „npm ci nie działa”, „EACCES przy npm install -g”, „lockfile niezgodny”, „skąd ta zależność”, także gdy użytkownik nie wymienia npm. Projekty z pnpm-lock.yaml prowadzi pnpm, z bun.lock bun."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0799
  program: npm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "11.19.1"
---

# npm

Menedżer pakietów dołączony do Node 26. Na serwerze działa przez nakładkę, która trzyma pamięć
podręczną poza zamkniętym katalogiem domowym; instalacje globalne są zablokowane, bo prefiks leży
w katalogu programów tylko do odczytu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/npm` — nakładka `sh`, wczytuje `.zapis-konta.sh`, ustawia `npm_config_cache` i wykonuje `kod/node/bin/npm` |
| wersja | npm 11.19.1, Node v26.8.2 |
| pamięć podręczna | `/danaco-nexus/danaco-cache/packages/npm` (wspólna); gdy nie przyjmuje zapisu (piaskownica), nakładka daje prywatną w katalogu konta |
| prefiks globalny | `/danaco-nexus/danaco-programs/kod/node` — `npm install -g` kończy się `EACCES` |
| sieć | rejestr npmjs.org dostępny |

## Kiedy npm, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt z `package-lock.json` albo bez lockfile | `npm` |
| projekt z `pnpm-lock.yaml`, monorepo z workspaces pnpm | `pnpm` |
| projekt z `bun.lock` | `bun install` |
| jednorazowe narzędzie z rejestru | `npx` (projekt npm), `pnpx` |
| platforma wymagająca Node LTS (Ghost, Vendure) | `npm24` |
| sam skrypt bez hooków `pre`/`post`, szybciej | `node --run` |

Nie mieszaj menedżerów w jednym projekcie: drugi lockfile i inny układ `node_modules` dają różne
wersje zależności na różnych maszynach.

## Zasady pracy

1. Na serwerze i w CI instaluj `npm ci`: bierze dokładnie wersje z lockfile, kasuje istniejące
   `node_modules` i kończy się błędem, gdy `package.json` i lockfile się rozjechały. `npm install`
   stosuj tylko wtedy, gdy celowo zmieniasz zależności.
2. W obcym repozytorium dodaj `--ignore-scripts`: skrypty `postinstall` pakietów wykonują się
   z prawami bieżącego konta.
3. `package.json` zmieniaj przez `npm pkg set|get|delete`, nie ręcznie i nie `sed` — zachowuje
   poprawny JSON i formatowanie.
4. W skryptach dodawaj `--no-audit --no-fund`: krótszy wynik i brak zapytań sieciowych o audyt.
5. Narzędzia potrzebne tylko w projekcie instaluj lokalnie (`npm install -D`) i wołaj `npx`;
   globalnie nic nie instalujesz.

## Przepisy

### Skrypty package.json z hookami

```bash przepis
npm init -y >/dev/null
npm pkg set scripts.prebuild="echo PRZED" scripts.build="echo BUDOWA"
npm run -s build
npm pkg get scripts.build
# oczekiwane: PRZED
# oczekiwane: BUDOWA
# oczekiwane: "echo BUDOWA"
```

`npm run` wykonuje też `prebuild` i `postbuild`; `-s` wycisza nagłówki `> echo …`. `node --run build`
uruchomi sam `build`, bez hooków.

### Pakiet lokalny bez rejestru (npm pack)

```bash przepis
# opcja-spoza-pomocy: --silent — npm help config (loglevel silent)
# opcja-spoza-pomocy: --offline — npm help config (offline: tylko pamięć podręczna)
mkdir -p lib-kwota && cd lib-kwota
printf '{"name":"lib-kwota","version":"1.0.0","main":"index.js","bin":{"kwota":"cli.js"}}\n' > package.json
printf 'module.exports = (n) => (n * 1.23).toFixed(2);\n' > index.js
printf '#!/usr/bin/env node\nconsole.log(require("./index.js")(Number(process.argv[2])));\n' > cli.js
npm pack --silent
cd .. && mkdir -p app && cd app && npm init -y >/dev/null
npm install --offline --no-audit --no-fund ../lib-kwota/lib-kwota-1.0.0.tgz >/dev/null
node -p 'require("lib-kwota")(100)'
npm exec -- kwota 10
# oczekiwane: lib-kwota-1.0.0.tgz
# oczekiwane: 123.00
# oczekiwane: 12.30
```

`npm pack` buduje dokładnie to, co trafiłoby do rejestru — sprawdzaj nim pakiet przed publikacją
(`npm pack --dry-run` wypisze listę plików). Polecenia z pola `bin` trafiają do `node_modules/.bin`.

### npm ci odrzuca rozjechany lockfile

```bash przepis
# opcja-spoza-pomocy: --offline — npm help config (offline: tylko pamięć podręczna)
mkdir -p lib && printf '{"name":"lib","version":"1.0.0"}\n' > lib/package.json
npm init -y >/dev/null
npm install --offline --no-audit --no-fund ./lib >/dev/null
npm ci --offline --no-audit --no-fund 2>&1 | tail -1
npm pkg set dependencies.lib=file:./inna-sciezka
npm ci --offline 2>&1 | grep -o 'EUSAGE' | head -1 || true
# oczekiwane: added 1 package
# oczekiwane: EUSAGE
```

Komunikat `npm ci can only install packages when your package.json and package-lock.json … are in
sync` znaczy, że ktoś zmienił zależności bez `npm install`. Napraw lokalnie `npm install`, zatwierdź
nowy lockfile, a na serwerze wróć do `npm ci`.

### Skąd ta zależność

```bash przepis
# opcja-spoza-pomocy: --offline — npm help config (offline: tylko pamięć podręczna)
mkdir -p dep && printf '{"name":"dep","version":"2.1.0"}\n' > dep/package.json
npm init -y >/dev/null
npm install --offline --no-audit --no-fund ./dep >/dev/null
npm ls --depth=0 | tail -1
npm explain dep | head -1
# oczekiwane: dep@2.1.0
# oczekiwane: dep@2.1.0
```

`npm ls --all` pokazuje całe drzewo, `npm explain pakiet` łańcuch, który go wciągnął, `npm ls pakiet`
wszystkie zainstalowane kopie (zdublowane wersje to częsta przyczyna podwójnego Reacta).

### Instalacja globalna jest zablokowana

```bash przepis
npm config get prefix
npm config get cache
# oczekiwane: /danaco-nexus/danaco-programs/kod/node
# oczekiwane: /danaco-nexus/danaco-cache/packages/npm
```

`npm install -g pakiet` kończy się `EACCES` na tym prefiksie. Narzędzie dla projektu instaluj
`npm install -D` i wołaj `npx`; gdy naprawdę potrzebujesz własnego globalnego katalogu, podaj
`--prefix "$TMPDIR/npm-global"` i dopisz jego `bin` do PATH.

## Wymaga sieci

```bash przepis-bez-uruchomienia
# powód: odpytuje rejestr npmjs.org; wynik zmienia się z każdą publikacją
npm audit --omit=dev
npm outdated
npm view react version
```

`npm audit fix` bez `--force` nie podnosi wersji głównych; `--force` może zepsuć projekt — najpierw
gałąź i testy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES` przy `npm install -g` | prefiks w katalogu programów (root) | instalacja lokalna i `npx` albo `--prefix` w `$TMPDIR` |
| `EACCES` na `~/.npm` | sesja bez nakładki (`/usr/bin/npm`, `kod/node/bin/npm` wprost) | wołaj `npm` z `bin/` albo ustaw `npm_config_cache` |
| `EUSAGE` przy `npm ci` | lockfile niezgodny z `package.json` | `npm install`, zatwierdź lockfile |
| `ENOTCACHED` z `--offline` | pakietu nie ma w pamięci podręcznej | uruchom bez `--offline` |
| `ERESOLVE unable to resolve dependency tree` | sprzeczne `peerDependencies` | popraw wersje; `--legacy-peer-deps` tylko świadomie |
| moduł natywny `NODE_MODULE_VERSION` | `node_modules` z innego Node | `npm rebuild` albo `npm ci` pod właściwym Node |
| pnpm-lock.yaml obok package-lock.json | dwa menedżery w projekcie | zostaw jeden, drugi lockfile usuń |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `npm` · danaco-id-0799 · plik `SKILL.md`
