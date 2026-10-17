---
name: madge
description: "Buduje graf zależności modułów JavaScript i TypeScript bez pliku reguł (madge 8.0.0): cykliczne importy (--circular, kod wyjścia 1), moduły osierocone (--orphans) i liściowe (--leaves), moduły zależne od pliku (--depends), aliasy ścieżek z tsconfig.json, wynik JSON i DOT oraz obraz grafu SVG przez Graphviz. Używaj zawsze, gdy pada „znajdź cykliczne importy”, „circular dependency”, „kto importuje ten plik”, „narysuj graf modułów”, „które pliki nikt nie importuje”, dla szybkiego rozpoznania struktury projektu przed refaktoryzacją."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0778
  program: madge
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "8.0.0"
---

# madge

Szybkie rozpoznanie grafu importów bez konfiguracji: jedno polecenie pokazuje cykle, sieroty albo
moduły, które ucierpią na zmianie pliku. Nie egzekwuje reguł architektury — to robi `depcruise`.

## 1. Kiedy madge, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| lista cykli, sieroty, „kto importuje ten plik”, szybki obraz grafu | `madge` |
| reguły warstw i granic jako kontrola w CI, linia bazowa naruszeń | `depcruise` |
| raporty i grafy z zapisanego wyniku depcruise | `depcruise-fmt` |
| nieużywane pliki, eksporty i zależności `package.json` | `knip` |
| skopiowany kod | `jscpd` |
| graf importów Pythona | `pydeps`, `ruff analyze graph` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/madge` → `kod/node/lib/node_modules/madge/bin/cli.js` |
| wersja | `8.0.0` |
| obrazy | Graphviz `dot` (`/usr/bin/dot`) — wymagany przez `-i` |

## 3. Zasady pracy

1. **Zawsze podawaj `--extensions`.** Domyślnie madge czyta tylko `.js`: na projekcie TypeScript
   wypisuje `Processed 0 files` i `No circular dependency found!` z kodem 0 — fałszywie zielony wynik.
   Dla TS: `--extensions ts,tsx`, dla mieszanych `js,jsx,ts,tsx`.
2. Aliasy ścieżek (`@/lib/…`) rozwiązuje tylko z `--ts-config tsconfig.json` (albo `--webpack-config`);
   bez tego import aliasu znika z grafu bez ostrzeżenia. `--warning` wypisuje pominięte pliki.
3. `--circular` kończy się kodem 1, gdy znajdzie cykl — w skryptach z `set -e` dopisz `|| true`
   albo sprawdzaj kod jawnie. Pozostałe tryby kończą się kodem 0.
4. Ścieżki w wyniku są względne do katalogu podanego w argumencie (`src/`), także w `--depends`.
5. W skryptach i CI `--no-spinner` (bez znaków sterujących) i `--json` do dalszej obróbki.
6. `-i graf.svg` rysuje ciemne tło (`#111111`); do dokumentacji lepszy `--dot` i własne
   `dot -Tsvg`. Duże grafy zawężaj `--exclude` i argumentem z podkatalogiem.

## 4. Przepisy

### Przepis 1: cykl w projekcie TypeScript i fałszywie zielony wynik bez `--extensions`

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
madge --no-spinner --circular src/ 2>&1 | grep -E 'Processed|No circular'
madge --no-spinner --circular --extensions ts --ts-config tsconfig.json src/ || echo "kod=$?"
# oczekiwane: Processed 0 files
# oczekiwane: No circular dependency found!
# oczekiwane: 1) dane/repo.ts > ui/widok.ts
# oczekiwane: kod=1
```

### Przepis 2: sieroty, liście i moduły zależne od pliku

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
madge --no-spinner --orphans --extensions ts --ts-config tsconfig.json src/ | grep '\.ts$'
madge --no-spinner --depends dane/repo.ts --extensions ts --ts-config tsconfig.json src/ | grep '\.ts$'
# oczekiwane: index.ts
# oczekiwane: sierota.ts
# oczekiwane: ui/widok.ts
```

`--orphans` pokazuje moduły, których nikt nie importuje — punkt wejścia (`index.ts`) też tu trafi,
więc listę czytaj z wiedzą o punktach wejścia. `--depends` odpowiada na pytanie, co przetestować po
zmianie pliku.

### Przepis 3: alias ścieżki z `tsconfig.json`

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
madge --no-spinner --json --extensions ts src/index.ts 2> /dev/null | python3 -c "import json,sys; print('bez tsconfig:', json.load(sys.stdin)['index.ts'])"
madge --no-spinner --json --extensions ts --ts-config tsconfig.json src/index.ts 2> /dev/null | python3 -c "import json,sys; print('z tsconfig:', json.load(sys.stdin)['index.ts'])"
# oczekiwane: bez tsconfig: ['ui/widok.ts']
# oczekiwane: z tsconfig: ['lib/pomoc.ts', 'ui/widok.ts']
```

### Przepis 4: graf DOT i obraz SVG

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
madge --no-spinner --dot --extensions ts --ts-config tsconfig.json src/ 2> /dev/null > graf.dot
dot -Tsvg graf.dot -o graf.svg && grep -c '<svg' graf.svg
madge --no-spinner -s --extensions ts --ts-config tsconfig.json src/ 2> /dev/null | grep -E 'index.ts'
# oczekiwane: 1
# oczekiwane: index.ts
```

`-s` wypisuje liczbę zależności każdego modułu — szybka lista najbardziej splątanych plików.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Processed 0 files`, `No circular dependency found!` | brak `--extensions` w projekcie TS | `--extensions ts,tsx` |
| import aliasu `@/…` nie pojawia się w grafie | brak `--ts-config` | `--ts-config tsconfig.json` |
| skrypt przerywa się po `--circular` | kod 1 przy znalezionym cyklu | `|| true` albo sprawdzenie kodu |
| `index.ts` na liście sierot | punkt wejścia nie jest importowany | pomijaj punkty wejścia przy ocenie |
| `-i` nie tworzy obrazu | brak Graphviz w środowisku | `--dot` i `dot -Tsvg` |
| znaki sterujące w logu CI | animacja postępu | `--no-spinner` |
| potrzebna kontrola architektury | madge nie ma reguł | `depcruise` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/projekt-probny.sh` | tworzy projekt TypeScript z cyklem, sierotą i aliasem `@/` (`"$SKILL_DIR/scripts/projekt-probny.sh" KATALOG`, przepisy 1–4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `madge` · danaco-id-0778 · plik `SKILL.md`
