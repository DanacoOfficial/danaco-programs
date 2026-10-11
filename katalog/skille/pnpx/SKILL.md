---
name: pnpx
description: "Uruchamia jednorazowo polecenie z pakietu npm bez dodawania go do projektu (pnpx = pnpm dlx, pnpm 12.8.1): pobiera pakiet do tymczasowego środowiska w pamięci podręcznej, --package dla pakietu o innej nazwie niż polecenie, -c dla potoku w powłoce, --allow-build dla skryptów budowania. Używaj zawsze, gdy pada „uruchom kreator projektu” (create-vite, create-next-app), „jednorazowo uruchom narzędzie z npm”, „sprawdź inną wersję narzędzia bez instalacji”, w projektach na pnpm zamiast npx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0819
  program: pnpx
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "12.8.1"
---

# pnpx

Nakładka `/danaco-nexus/danaco-programs/bin/pnpx` wywołuje `pnpm dlx "$@"`: rozwiązuje pakiet,
kopiuje go z magazynu konta do katalogu tymczasowego w `/danaco-nexus/danaco-cache/packages/pnpm/dlx/…`
i uruchamia jego polecenie. Projekt w katalogu bieżącym zostaje nietknięty (bez `package.json`,
`node_modules` i lockfile).

## 1. Kiedy pnpx, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kreator projektu, narzędzie jednorazowo, inna wersja narzędzia do porównania | `pnpx` |
| narzędzie potrzebne projektowi na stałe (wersja w lockfile, CI) | `pnpm add -D` + `pnpm exec` |
| narzędzie obecne w katalogu programów (eslint, prettier, tsc, oxlint) | wersja z `/danaco-nexus/danaco-programs/bin` |
| projekt na npm | `npx` |
| narzędzie CLI w Pythonie | `uvx` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pnpx` → `pnpm dlx` (nakładka pnpm: magazyn konta, `umask 002`) |
| wersja | `pnpx --version` = `pnpm --version` → `12.8.1` |
| pakiety | magazyn `/danaco-nexus/danaco-cache/konta/<konto>/pnpm/store/v11`, środowiska tymczasowe `/danaco-nexus/danaco-cache/packages/pnpm/dlx` |
| alias | `pnx` — dowiązanie prosto do programu, z pominięciem nakładki |

## 3. Zasady pracy

1. Przypinaj wersję (`pnpx create-vite@7.1.0`, `pnpx cowsay@1.6.0`) — `@latest` daje inny wynik
   z dnia na dzień i nie da się go odtworzyć w raporcie.
2. Gdy polecenie nazywa się inaczej niż pakiet: `pnpx --package=typescript@5.9.3 tsc --version`.
   Bez `--package` pnpx szuka pakietu o nazwie polecenia.
3. Pakiet bez plików wykonywalnych kończy się `No binaries found in <pakiet>` i kodem 1.
4. Potok i kilka poleceń z tego samego pakietu: `-c` (tryb powłoki) z `--package`.
5. Pakiety ze skryptami budowania mogą wymagać `--allow-build=<pakiet>`.
6. Kreatory projektów są interaktywne — podawaj nazwę katalogu i szablon w argumentach
   (`pnpx create-vite@7.1.0 sklep --template react-ts`), inaczej czekają na klawiaturę.
7. Pierwsze wywołanie pakietu spoza magazynu pobiera go z sieci; kolejne korzystają z magazynu.

## 4. Przepisy

### Przepis 1: narzędzie jednorazowo, bez śladu w katalogu

```bash przepis
pnpx cowsay@1.6.0 Faktura > "$TMPDIR/krowa-$$.txt" 2> /dev/null
grep -F '< Faktura >' "$TMPDIR/krowa-$$.txt" && rm "$TMPDIR/krowa-$$.txt"
ls -A | wc -l
# oczekiwane: < Faktura >
# oczekiwane: 0
```

### Przepis 2: polecenie o innej nazwie niż pakiet

```bash przepis
pnpx --package=typescript@5.9.3 tsc --version 2> /dev/null | grep Version
tsc --version
# oczekiwane: Version 5.9.3
# oczekiwane: Version
```

Pierwszy wiersz to wersja z rejestru, drugi — `tsc` z katalogu programów serwera; tak porównasz
zachowanie dwóch wersji bez instalacji w projekcie.

### Przepis 3: pakiet bez plików wykonywalnych

```bash przepis
pnpx is-number@7.0.0 > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'No binaries found in is-number' wynik.txt
# oczekiwane: kod=1
# oczekiwane: No binaries found in is-number
```

### Przepis 4: tryb powłoki z potokiem

```bash przepis
pnpx -c --package=cowsay@1.6.0 'cowsay -f tux Nexus | grep -c Nexus' 2> /dev/null
pnpx --version
# oczekiwane: 1
# oczekiwane: 12.
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| uruchomiony zły program albo `404` | nazwa polecenia inna niż pakietu | `--package=pakiet@wersja polecenie` |
| `No binaries found in …`, kod 1 | pakiet nie ma `bin` | sprawdź nazwę pakietu z narzędziem |
| kreator czeka bez końca | tryb interaktywny | nazwa katalogu i `--template` w argumentach |
| za każdym razem inny wynik | wersja nieprzypięta | `pakiet@wersja` |
| `Ignored build scripts` | skrypt budowania zablokowany | `--allow-build=pakiet` |
| narzędzie w projekcie ma inną wersję niż w CI | `pnpx` zamiast zależności projektu | `pnpm add -D`, `pnpm exec` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pnpx` · danaco-id-0819 · plik `SKILL.md`
