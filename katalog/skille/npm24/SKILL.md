---
name: npm24
description: "Instaluje zależności i uruchamia skrypty projektu na Node.js 24 LTS (npm 11.19.0 z Node 24.21, obok domyślnego npm z Node 26): npm24 ci, install, run, exec, z Node 24 w PATH skryptów package.json, wspólną pamięcią /danaco-nexus/danaco-cache/packages/npm i przeglądem skryptów instalacyjnych zależności (install-scripts ls, approve). Używaj zawsze, gdy projekt wymaga Node 22 albo 24 (engines.node, Ghost, Vendure, Umami, Cal.com, Plane), gdy npm zgłasza EBADENGINE albo moduły natywne mają zły NODE_MODULE_VERSION."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0800
  program: npm24
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "11.19.0"
---

# npm24

Menedżer pakietów linii Node 24. Nakładka dopisuje `kod/node24/program/bin` na początek `PATH`, więc
skrypty z `package.json`, `npm24 exec` i budowa modułów natywnych dostają Node 24.21 (ABI 137),
a nie domyślny Node 26.

## 1. Kiedy npm24, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zależności i skrypty projektu na Node 24 (`engines.node` do 24, Ghost, Vendure, Umami) | `npm24` |
| zwykły projekt na Node 26 z `package-lock.json` | `npm` |
| projekt z `pnpm-lock.yaml` | `pnpm` (npm24 zignoruje jego lockfile) |
| kreator projektu na Node 24 | `npx24` |
| uruchomienie aplikacji | `node24` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/npm24` (nakładka) → `kod/node24/program/bin/npm` |
| wersja | `11.19.0`, Node `v24.21.0` |
| pamięć | `npm_config_cache=/danaco-nexus/danaco-cache/packages/npm` — wspólna z `npm` (zamierzone, bez dublowania pobrań) |
| `PATH` skryptów | `kod/node24/program/bin` na początku |

## 3. Zasady pracy

1. Cały projekt przez `npm24` i `node24`. `node_modules` zbudowane przez `npm` mają moduły natywne
   dla Node 26 — po zmianie linii usuń `node_modules` i wykonaj `npm24 ci`.
2. W CI i automatyzacji `npm24 ci` (dokładnie według `package-lock.json`, kod 1 przy rozjeździe).
3. npm 11.19 wypisuje zależności ze skryptami instalacyjnymi jako nieprzejrzane
   (`npm warn install-scripts`). Przejrzyj je `npm24 install-scripts ls`, zatwierdź
   `npm24 install-scripts approve P` (wpis `allowScripts` w `package.json`) albo odrzuć `deny P`.
4. `EBADENGINE` przy `npm install` to sygnał, że projekt należy prowadzić przez `npm24`.
5. Nie ustawiaj osobnej pamięci dla `npm24` i nie czyść `/danaco-nexus/danaco-cache/packages/npm` w całości —
   korzystają z niej wszystkie konta.

## 4. Przepisy

### Przepis 1: skrypty projektu dostają Node 24

```bash przepis
printf '{"name":"blog","version":"1.0.0","scripts":{"wersja":"node -p process.version"}}\n' > package.json
# opcja-spoza-pomocy: --version — npm help npm (npm -v, --version)
npm24 --version
npm24 run -s wersja
npm24 exec -c 'node -p process.versions.modules'
npm24 config get cache
# oczekiwane: 11.19.0
# oczekiwane: v24.21.0
# oczekiwane: 137
# oczekiwane: /danaco-nexus/danaco-cache/packages/npm
```

### Przepis 2: `EBADENGINE` przy zwykłym npm, czysta instalacja przez npm24

```bash przepis
printf '{"name":"blog","version":"1.0.0","engines":{"node":"^24.0.0"}}\n' > package.json
npm install is-number@7.0.0 --no-audit --no-fund 2>&1 | grep -m1 -o 'EBADENGINE' || true
npm24 install is-number@7.0.0 --no-audit --no-fund > npm24.txt 2>&1
grep -c EBADENGINE npm24.txt || echo "npm24 bez EBADENGINE"
# oczekiwane: EBADENGINE
# oczekiwane: npm24 bez EBADENGINE
```

### Przepis 3: odtworzenie `node_modules` z lockfile

```bash przepis
printf '{"name":"sklep","version":"1.0.0"}\n' > package.json
npm24 install is-number@7.0.0 --no-audit --no-fund > /dev/null 2>&1
rm -r node_modules
npm24 ci --no-audit --no-fund 2>&1 | grep -o 'added [0-9]* package'
sed -i 's/"is-number": *"[^"]*"/"is-number":"7.0.0","is-odd":"3.0.1"/' package.json
npm24 ci --no-audit --no-fund > ci.txt 2>&1 || echo "rozjazd kod=$?"
# oczekiwane: added 1 package
# oczekiwane: rozjazd kod=1
```

### Przepis 4: przegląd i zatwierdzenie skryptu instalacyjnego zależności

```bash przepis
mkdir lok
printf '{"name":"lok","version":"1.0.0","scripts":{"postinstall":"node -e 1"}}\n' > lok/package.json
printf '{"name":"app","version":"1.0.0"}\n' > package.json
npm24 install ./lok --no-audit --no-fund 2>&1 | grep -m1 -o 'npm install-scripts ls' || true
npm24 install-scripts ls 2>&1 | grep -o 'lok@1.0.0 (postinstall'
npm24 install-scripts approve lok > /dev/null 2>&1
grep -o '"allowScripts":{[^}]*}' package.json
# oczekiwane: npm install-scripts ls
# oczekiwane: lok@1.0.0 (postinstall
# oczekiwane: "allowScripts":{"file:../lok":true}
```

Decyzja trafia do `package.json` (`allowScripts`) i jest częścią przeglądu kodu. Zatwierdzaj tylko
pakiety, które naprawdę budują kod natywny.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NODE_MODULE_VERSION 147 … requires 137` | `node_modules` z `npm` (Node 26) | `rm -r node_modules && npm24 ci` |
| `EBADENGINE` | instalacja zwykłym `npm` | `npm24` |
| `npm warn install-scripts` przy każdej instalacji | nieprzejrzane skrypty zależności | `install-scripts ls`, `approve` albo `deny` |
| `npm24 ci` kod 1 | `package.json` zmieniony bez aktualizacji `package-lock.json` | `npm24 install`, commit lockfile |
| rozjechane wersje w projekcie na pnpm | npm24 nie czyta `pnpm-lock.yaml` | `pnpm` |
| `npm` w skrypcie projektu uruchamia Node 26 | skrypt wywołany poza `npm24 run` | `npm24 run nazwa` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `npm24` · danaco-id-0800 · plik `SKILL.md`
