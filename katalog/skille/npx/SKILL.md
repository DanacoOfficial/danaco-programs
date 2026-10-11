---
name: npx
description: "Uruchamia polecenie z pakietu npm bez instalowania go w projekcie (npx = npm exec, npm 11.19.1 z Node 26.8.2): najpierw node_modules/.bin projektu, potem PATH, na końcu pobranie do pamięci /danaco-nexus/danaco-cache/packages/npm/_npx; kreatory projektów npx create-…, wersja przypięta pakiet@wersja, --package z poleceniem o innej nazwie, -c z kilkoma poleceniami. Używaj zawsze, gdy trzeba jednorazowo uruchomić narzędzie z rejestru npm, kreator nowego projektu, polecenie z node_modules/.bin projektu albo gdy npx zawiesza się na pytaniu „Ok to proceed?”, także gdy użytkownik nie wymienia npx. W projektach pnpm używaj pnpx, a narzędzi już obecnych w PATH serwera wołaj wprost."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0801
  program: npx
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "11.19.1"
---

# npx

`npx` to skrót `npm exec`. Szuka polecenia w `node_modules/.bin` projektu, potem w PATH, a gdy go nie
znajdzie, pobiera pakiet do pamięci podręcznej npm i uruchamia go stamtąd — bez zmiany `package.json`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/npx` — nakładka `sh` jak `npm`, ustawia `npm_config_cache` i wykonuje `kod/node/bin/npx` |
| wersja | 11.19.1 (wersja npm), Node v26.8.2 |
| pobrane pakiety | `/danaco-nexus/danaco-cache/packages/npm/_npx/<skrót>/` — wspólne dla kont, sprzątane z pamięcią npm |
| narzędzia JS serwera | eslint, tsc, prettier, vite, knip i inne są już w PATH (`kod/node/lib/node_modules`) — wołaj je wprost |

## Kiedy npx, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| polecenie z `node_modules/.bin` projektu npm | `npx narzedzie` albo skrypt w `package.json` |
| jednorazowe narzędzie albo kreator z rejestru | `npx --yes pakiet@wersja` |
| projekt pnpm | `pnpx` (`pnpm dlx`) |
| narzędzie, które jest w PATH serwera | samo polecenie, bez `npx` |
| jednorazowe narzędzie Pythona z PyPI | `uvx` |
| narzędzie potrzebne na stałe w projekcie | `npm install -D` i skrypt `npm run` |

## Zasady pracy

1. W skryptach i sesjach bez terminala zawsze `--yes`: bez niego npx pyta „Ok to proceed?” przed
   pobraniem i przerywa się albo wisi.
2. Przypinaj wersję (`pakiet@1.6.0`, kreatory `create-vite@latest`). Sama nazwa użyje kopii już
   leżącej w `_npx`, choćby starej.
3. `--no-install` gwarantuje, że nic nie zostanie pobrane: polecenie musi być w projekcie albo w PATH.
4. Ścieżkę do pakietu lokalnego (`--package`) podawaj bezwzględną — względna jest rozwiązywana od
   innego katalogu niż bieżący i kończy się `ENOENT` albo „tarball data … seems to be corrupted”.
5. Argumenty dla narzędzia oddzielaj `--`, gdy mogą wyglądać jak opcje npm.

## Przepisy

### Wersja i polecenie przez -c

```bash przepis
# opcja-spoza-pomocy: --version — npx --version wypisuje wersję npm
npx --version
npx -c 'node --version'
# oczekiwane: 11.19.1
# oczekiwane: v26.8.2
```

`-c` uruchamia całe polecenie powłoki ze ścieżką `node_modules/.bin` projektu w PATH.

### Polecenie z pakietu lokalnego

```bash przepis
# opcja-spoza-pomocy: --yes — npm help exec (opcja yes)
mkdir -p lib-kwota
printf '{"name":"lib-kwota","version":"1.0.0","bin":{"kwota":"cli.js"}}\n' > lib-kwota/package.json
printf '#!/usr/bin/env node\nconsole.log((Number(process.argv[2]) * 1.23).toFixed(2));\n' > lib-kwota/cli.js
npx --yes --package "file:$PWD/lib-kwota" -- kwota 10
# oczekiwane: 12.30
```

`--package` instaluje wskazany pakiet tymczasowo, a polecenie po `--` może mieć inną nazwę niż pakiet.

### Pierwszeństwo node_modules/.bin projektu

```bash przepis
# opcja-spoza-pomocy: --no-install — npm help exec (odpowiednik --no)
# opcja-spoza-pomocy: --version — npx --version wypisuje wersję npm
npm init -y >/dev/null
mkdir -p node_modules/.bin
printf '#!/bin/sh\necho "lokalne narzędzie projektu"\n' > node_modules/.bin/narzedzie
chmod +x node_modules/.bin/narzedzie
npx --no-install narzedzie
npx --no-install eslint --version
# oczekiwane: lokalne narzędzie projektu
# oczekiwane: v10.
```

Najpierw wygrywa wersja z projektu, potem PATH serwera (tu `eslint` z katalogu programów).

### Brak polecenia bez prawa pobrania

```bash przepis
# opcja-spoza-pomocy: --no-install — npm help exec (odpowiednik --no)
npx --no-install nieistniejace-narzedzie-xyz > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'E404' wynik.txt | head -1
# oczekiwane: kod=1
# oczekiwane: E404
```

## Wymaga sieci

```bash przepis-bez-uruchomienia
# opcja-spoza-pomocy: --yes — npm help exec (opcja yes)
# opcja-spoza-pomocy: --template — opcja kreatora create-vite
# powód: pobiera pakiety z rejestru npmjs.org i tworzy nowy projekt
npx --yes create-vite@latest sklep --template react-ts
npx --yes cowsay@1.6.0 muu
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zawieszenie albo przerwanie na „Ok to proceed?” | brak `--yes` w trybie bez terminala | `npx --yes …` |
| stara wersja narzędzia | kopia w `_npx` | `pakiet@wersja` albo `@latest` |
| `ENOENT` dla pakietu lokalnego | względna ścieżka `--package` | `file:$PWD/katalog` albo ścieżka bezwzględna |
| `EACCES` na `~/.npm` | wywołanie `kod/node/bin/npx` z pominięciem nakładki | `npx` z `bin/` albo `npm_config_cache` |
| inny wynik niż w CI | npx wziął narzędzie z PATH, a nie z projektu | zainstaluj w projekcie `npm install -D` |
| opcja narzędzia zjedzona przez npm | brak `--` | `npx pakiet -- --opcja` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `npx` · danaco-id-0801 · plik `SKILL.md`
