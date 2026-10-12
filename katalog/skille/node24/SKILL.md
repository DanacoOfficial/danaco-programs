---
name: node24
description: "Uruchamia JavaScript na Node.js 24.21 LTS zainstalowanym obok domyślnego Node 26 (node24 zamiast node): dla platform i bibliotek, które nie wspierają Node 26 — Ghost 6, Vendure 3, Umami, Cal.com, moduły natywne zbudowane dla ABI 137. Używaj zawsze, gdy package.json ma engines.node ograniczone do 22 albo 24, gdy pada „NODE_MODULE_VERSION 137”, „aplikacja nie działa na Node 26”, „uruchom na LTS”, i razem z npm24 oraz npx24 w całym projekcie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0798
  program: node24
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "24.21.0"
---

# node24

Druga, starsza linia Node.js na serwerze. Domyślne `node` to v26.8.2 (ABI modułów 147), `node24`
to v24.21.0 LTS (ABI 137). Platformy o wolniejszym cyklu aktualizacji deklarują w `engines.node`
górny limit wersji, a moduły natywne zbudowane dla jednej wersji nie ładują się w drugiej.

## 1. Kiedy node24, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt z `engines.node` do 24, Ghost, Vendure, Umami, Cal.com | `node24` + `npm24` |
| zwykły projekt bez ograniczeń | `node` (v26) |
| kreator wymagający Node 24 | `npx24` |
| wiele wersji Node per projekt, przypięcie w `.tool-versions` | `mise` |
| instalacja i zarządzanie blogiem Ghost | `ghost` (korzysta z Node 24) |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/node24` → `kod/node24/program/bin/node` |
| wersja | `v24.21.0`, `process.versions.modules` = `137` |
| npm tej linii | `npm24`, `npx24` (npm 11.19.0) |
| domyślny Node | `node` → v26.8.2, ABI `147` |

`node24` to wyłącznie interpreter — nie zmienia `PATH`. Skrypty z `#!/usr/bin/env node` i polecenia
`node` wywołane z wnętrza programu dostaną Node 26, chyba że uruchomisz je przez `npm24 run`/
`npm24 exec` (które dopisują katalog Node 24 na początek `PATH`).

## 3. Zasady pracy

1. Cały projekt na jednej linii: `npm24 ci`, `npm24 run …`, `node24 plik.js`. Mieszanie z `npm`
   i `node` daje moduły natywne dla złego ABI.
2. Po zmianie linii Node usuń `node_modules` i zainstaluj ponownie (`npm24 ci`).
3. Pliki wykonywalne z `#!/usr/bin/env node` uruchamiaj jawnie: `node24 ./bin/narzedzie.js`.
4. Sprawdzaj, co projekt deklaruje: `node24 -p 'require("./package.json").engines'`.
5. Raportuj wersję z `node24 --version`, nie z `node --version`.

## 4. Przepisy

### Przepis 1: dwie linie Node obok siebie

```bash przepis
node24 --version
node --version
node24 -p 'process.versions.modules'
node -p 'process.versions.modules'
# oczekiwane: v24.21.0
# oczekiwane: v26.8.2
# oczekiwane: 137
# oczekiwane: 147
```

### Przepis 2: `engines` projektu i wybór linii

```bash przepis
printf '{"name":"blog","version":"1.0.0","engines":{"node":"^22.13.0 || ^24.0.0"}}\n' > package.json
cat > sprawdz.js <<'EOF'
const zakres = require("./package.json").engines.node;
const glowna = Number(process.versions.node.split(".")[0]);
const dozwolone = zakres.match(/\^(\d+)/g).map((z) => Number(z.slice(1)));
console.log(`Node ${glowna}: ${dozwolone.includes(glowna) ? "zgodny" : "niezgodny"} z ${zakres}`);
EOF
node24 sprawdz.js
node sprawdz.js
# oczekiwane: Node 24: zgodny
# oczekiwane: Node 26: niezgodny
```

### Przepis 3: moduł natywny dla ABI 137 nie ładuje się w Node 26

```bash przepis
# limit: 300
printf '{"name":"baza","version":"1.0.0"}\n' > package.json
npm24 install better-sqlite3@12.11.1 --no-audit --no-fund > /dev/null 2>&1
node24 -e 'const D = require("better-sqlite3"); console.log(new D(":memory:").prepare("select 1 + 1 as w").get())'
node -e 'require("better-sqlite3")(":memory:")' 2>&1 | grep -m1 -o 'NODE_MODULE_VERSION 137' || true
# oczekiwane: { w: 2 }
# oczekiwane: NODE_MODULE_VERSION 137
```

### Przepis 4: `node` wewnątrz skryptów projektu

```bash przepis
printf '{"name":"s","version":"1.0.0","scripts":{"wersja":"node --version"}}\n' > package.json
printf '#!/usr/bin/env node\nconsole.log(process.version)\n' > narzedzie.js
node24 narzedzie.js
npm24 run -s wersja
sh -c './narzedzie.js' 2> /dev/null || node narzedzie.js
# oczekiwane: v24.21.0
# oczekiwane: v26.8.2
```

`node24 plik.js` i `npm24 run` dają Node 24; samo uruchomienie pliku z `#!/usr/bin/env node`
trafia do domyślnego Node 26.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NODE_MODULE_VERSION 137 … requires 147` | moduł natywny z Node 24 załadowany w Node 26 | `node24`, nie `node` |
| `NODE_MODULE_VERSION 147 … requires 137` | `node_modules` z `npm` (Node 26) uruchomione w `node24` | usuń `node_modules`, `npm24 ci` |
| `EBADENGINE` przy instalacji | `npm` (Node 26) zamiast `npm24` | `npm24` |
| skrypt z `#!/usr/bin/env node` działa na 26 | `PATH` bez Node 24 | `node24 plik.js` albo `npm24 exec` |
| aplikacja Ghost nie wstaje | Node 26 albo zamknięty `HOME` dla Ghost-CLI | nakładka `ghost` sama przestawia `HOME` na katalog konta (`ghost-dom`); wołaj `ghost` po nazwie (paczka `ghost`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `node24` · danaco-id-0798 · plik `SKILL.md`
