---
skill: pnpm
danaco-id: danaco-id-0818
program: pnpm
plik: references/monorepo-i-migracja.md
temat: "Polecenia pnpm, filtry monorepo, katalogi wersji, migracja z npm, kontrola przed wydaniem"
---

# Monorepo, migracja i kontrola zależności

## Kiedy czytać ten plik

Sięgnij tu, gdy potrzebujesz polecenia spoza przepisów `SKILL.md`, budujesz albo testujesz wybrane
pakiety monorepo, przenosisz projekt z npm na pnpm albo sprawdzasz zależności przed wydaniem.

## Polecenia

| Polecenie | Co robi |
|---|---|
| `pnpm init` | `package.json` (ESM, przypięta najnowsza wersja pnpm) |
| `pnpm add P` / `-D` / `pnpm remove P` | zależność produkcyjna / deweloperska / usunięcie |
| `pnpm install [--frozen-lockfile] [--prod]` | instalacja z lockfile |
| `pnpm approve-builds P \| '!P' \| --all` | decyzja o skryptach budowania zależności |
| `pnpm run S`, `pnpm S`, `pnpm exec BIN` | skrypt, skrót, binarka z `node_modules/.bin` |
| `pnpm -r run S` | skrypt we wszystkich pakietach workspace (kolejność według grafu) |
| `pnpm --filter WZORZEC run S` | wybrane pakiety |
| `pnpm why P`, `pnpm list --depth 0` | kto wymaga pakietu, co jest zainstalowane |
| `pnpm outdated`, `pnpm update [P] [--latest]` | nowsze wersje, aktualizacja |
| `pnpm audit [--prod]` | podatności |
| `pnpm import` | `pnpm-lock.yaml` z `package-lock.json` albo `yarn.lock` |
| `pnpx P` = `pnpm dlx P` | jednorazowe uruchomienie |
| `pnpm store path` | magazyn konta (`prune` tylko za zgodą właściciela) |

## Wzorce `--filter`

| Wzorzec | Wybiera |
|---|---|
| `@d/strona` | tylko ten pakiet |
| `@d/strona...` | pakiet i jego zależności |
| `...@d/ui` | pakiet i wszystko, co od niego zależy (co przetestować po zmianie w `ui`) |
| `'./packages/**'` | po ścieżce |
| `'[origin/main]'` | pakiety zmienione względem gałęzi |
| `'...[origin/main]'` | zmienione i zależne od nich — typowy wybór dla CI |

## Katalogi wersji i protokół `workspace:`

```yaml
# pnpm-workspace.yaml
packages:
  - packages/*
catalog:
  zod: ^3.25.0
```

W pakietach `"zod": "catalog:"`; podniesienie wersji to jedna zmiana zamiast wielu plików
`package.json`. `"@d/ui": "workspace:*"` dowiązuje pakiet z repozytorium
(`node_modules/@d/ui -> ../../../ui`); przy publikacji pnpm zamienia go na numer wersji.

## Migracja z npm

```bash
pnpm import        # pnpm-lock.yaml z package-lock.json, wersje zachowane
pnpm install
```

Potem usuń `package-lock.json` w osobnym commicie i uruchom testy — zależności fantomowe wyjdą
teraz i trzeba je dopisać (`pnpm add`).

## Kontrola przed wydaniem

```bash
pnpm install --frozen-lockfile && pnpm -r run lint && pnpm -r run test && pnpm -r run build
pnpm audit --prod
pnpm outdated
```

Uzupełnij `osv-scanner scan -L pnpm-lock.yaml` i `knip` (nieużywane zależności i eksporty).

## Lokalna wersja narzędzia

```bash
pnpm add -D typescript@5
pnpm exec tsc --version    # wersja z projektu, niezależna od globalnego tsc serwera
```

Kontrola projektu ma używać wersji z projektu — tej samej, co CI klienta.

## Magazyn i miejsce

`clone-or-copy` kopiuje pliki do każdego `node_modules` (ext4 nie klonuje), więc przewagą pnpm na tym
serwerze jest szybkość i ścisłość drzewa, nie oszczędność miejsca (express 4 — ok. 5 MB na projekt).
W piaskownicy Nexusa pakiety spoza magazynu pobierane są w każdym zadaniu od nowa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pnpm` · danaco-id-0818 · plik `references/monorepo-i-migracja.md`
