---
name: bunx
description: "Uruchamia polecenie z pakietu npm przez Bun 1.4.2 bez dopisywania go do projektu (bunx = bun x): najpierw node_modules/.bin projektu, potem pobranie do wspólnej pamięci /danaco-nexus/danaco-cache/packages/bun; --bun wymusza środowisko Bun zamiast Node dla skryptów z #!/usr/bin/env node, -p wskazuje pakiet, gdy polecenie ma inną nazwę, --no-install zabrania pobierania. Używaj zawsze, gdy w projekcie Bun trzeba jednorazowo uruchomić narzędzie albo kreator z npm, przyspieszyć narzędzie CLI uruchomieniem pod Bun albo gdy bunx uruchamia Node zamiast Bun, także gdy użytkownik nie wymienia bunx. W projektach npm używaj npx, w pnpm pnpx, narzędzi Pythona uvx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0648
  program: bunx
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.4.2"
---

# bunx

`bunx` to plik `bun` wywołany pod inną nazwą (`bun x`). Uruchamia polecenie pakietu npm: z projektu,
a gdy go tam nie ma — pobiera pakiet do wspólnej pamięci Bun i uruchamia go bez zmiany `package.json`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/bunx` → `kod/bun/aktualna/bun` (Bun 1.4.2) |
| pamięć pakietów | `BUN_INSTALL_CACHE_DIR=/danaco-nexus/danaco-cache/packages/bun/install/cache` z `/etc/profile.d/51-danaco-cache.sh` |
| sieć | rejestr npmjs.org dostępny |
| opcje | `--bun`, `-p/--package`, `--no-install`, `--verbose`, `--silent` (pomoc `bunx --help`) |

## Kiedy bunx, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jednorazowe narzędzie lub kreator z npm w projekcie Bun | `bunx pakiet@wersja` |
| narzędzie CLI pisane pod Node, a chcesz szybszego startu w Bun | `bunx --bun narzedzie` |
| projekt npm albo pnpm | `npx`, `pnpx` — ten sam menedżer co projekt |
| narzędzie potrzebne na stałe | `bun add -d narzedzie` i `bun run` |
| narzędzie już w PATH serwera (eslint, tsc, prettier) | samo polecenie |
| narzędzie Pythona z PyPI | `uvx` |

## Zasady pracy

1. Przypinaj wersję (`bunx cowsay@1.6.0`): sama nazwa bierze kopię z pamięci podręcznej.
2. Bez `--bun` skrypt z nagłówkiem `#!/usr/bin/env node` uruchamia się w Node — tak samo jak
   w `npx`. `--bun` przełącza go na Bun; sprawdź wynik, bo addony natywne pod Bun bywają niezgodne.
3. `--no-install` stosuj w skryptach, które nie mogą niczego pobrać — brak polecenia kończy się
   kodem 1 zamiast instalacji.
4. Literówka w nazwie pakietu uruchamia cudzy pakiet z rejestru — przy nieznanych nazwach sprawdź
   pakiet (`npm view nazwa`) przed pierwszym uruchomieniem.
5. `-p` przyjmuje nazwę pakietu z rejestru; ścieżki `file:` nie działają („Package does not provide
   a binary”). Pakiet lokalny dodaj do projektu `bun add ./sciezka` albo uruchom przez `npx --package`.

## Przepisy

### Wersja

```bash przepis
# opcja-spoza-pomocy: --version — bun --help (opcja globalna Bun)
bunx --version
bun x --version
# oczekiwane: 1.4.2
```

### Node czy Bun dla skryptu narzędzia

```bash przepis
printf '{"name":"app"}\n' > package.json
mkdir -p node_modules/.bin
printf '#!/usr/bin/env node\nconsole.log(typeof Bun === "undefined" ? "uruchomione w node" : "uruchomione w bun");\n' > node_modules/.bin/srodowisko
chmod +x node_modules/.bin/srodowisko
bunx srodowisko
bunx --bun srodowisko
# oczekiwane: uruchomione w node
# oczekiwane: uruchomione w bun
```

Polecenie z `node_modules/.bin` projektu wygrywa z pobieraniem z rejestru.

### Zakaz pobierania

```bash przepis
bunx --no-install nieistniejace-narzedzie-xyz > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'Stopping because --no-install was passed' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Stopping because --no-install was passed
```

## Wymaga sieci

```bash przepis-bez-uruchomienia
# powód: pobiera pakiety z rejestru npmjs.org
bunx cowsay@1.6.0 muu
bunx -p @angular/cli ng new aplikacja
bunx --bun vite build
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| stara wersja narzędzia | kopia w pamięci Bun | `pakiet@wersja` |
| narzędzie działa w Node mimo bunx | nagłówek `#!/usr/bin/env node` | `--bun` |
| `Package  does not provide a binary named …` | `-p` ze ścieżką `file:` | `bun add ./sciezka` albo `npx --package file:$PWD/…` |
| `Permission denied` na `~/.bun` | sesja bez zmiennych `BUN_*` | `. /etc/profile.d/51-danaco-cache.sh` |
| inny wynik niż w CI | narzędzie z pamięci, a nie z projektu | `bun add -d` i `bun run` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bunx` · danaco-id-0648 · plik `SKILL.md`
