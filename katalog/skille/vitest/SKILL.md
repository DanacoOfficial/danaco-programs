---
name: vitest
description: "Uruchamia testy jednostkowe i integracyjne JavaScript i TypeScript na silniku Vite, z API zgodnym z Jest (describe, it, expect, vi.*), obsługą ESM, TypeScript i JSX bez konfiguracji transpilacji, snapshotami, benchmarkami, reporterami JUnit i JSON oraz pokryciem --coverage (vitest 5.0.3, Node 26). Używaj, gdy pada: testy jednostkowe projektu Vite, React albo Vue, testy TypeScript bez Babel, raport JUnit z testów JS do CI. Testy E2E w przeglądarce prowadzi playwright, ocenę siły testów stryker, a starsze projekty z konfiguracją Jest obsługuje jest."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie vitest; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1059
  program: vitest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "5.0.3"
---

# vitest — testy jednostkowe JavaScript i TypeScript

Vitest to framework testów na silniku Vite: rozumie ESM, TypeScript, JSX i aliasy bez osobnej
transpilacji, a API jest zgodne z Jest (`describe`, `it`, `expect`, `vi.*` zamiast `jest.*`). Na
serwerze to wersja 5.0.3 na Node 26.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| testy jednostkowe i komponentów JS/TS | `vitest` |
| testy E2E w prawdziwej przeglądarce, układ, wiele silników | `playwright` |
| ocena siły testów (mutacje) | `stryker` |
| projekt pozostaje przy Jest | `jest` |
| kontrola typów całego projektu | `tsc --noEmit` (vitest tego nie robi) |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `run` | jednorazowy przebieg (bez `run` startuje tryb obserwacji, który nie kończy się nigdy) |
| `-t WZORZEC` | tylko testy pasujące nazwą |
| `plik.test.ts` | konkretny plik |
| `--coverage` | pokrycie (wymaga `@vitest/coverage-v8` w projekcie) |
| `--reporter=junit --outputFile.junit=junit.xml` | raport JUnit do CI |
| `--maxWorkers=4` | ogranicz równoległość na współdzielonym serwerze |
| `--sequence.shuffle` | losowa kolejność — wykrywa testy zależne od kolejności |

## 3. Praca na serwerze

- Globalny `vitest` (5.0.3) uruchamia proste testy bez instalacji w projekcie. Pokrycie, DOM
  (happy-dom), Testing Library i `defineConfig` wymagają lokalnego `vitest` tej samej wersji w
  `node_modules` projektu (`pnpm exec vitest run`).
- Zawsze `vitest run` w skryptach i CI; sam `vitest` to tryb obserwacji.
- `--coverage` bez `@vitest/coverage-v8` w projekcie kończy się błędem „MISSING DEPENDENCY”.
- Pokrycie mówi, co wykonano, nie co sprawdzono — test bez asercji daje 100% pokrycia.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
vitest --version 2>&1 | head -1
# oczekiwane: 5.0.3
```

### Przepis 2: test przechodzący

```bash przepis
cat > suma.test.js <<'EOF'
import { test, expect } from 'vitest'

test('dodawanie', () => {
  expect(1 + 1).toBe(2)
})
EOF
vitest run > rap.txt 2>&1
grep -q '1 passed' rap.txt && echo przeszedl
# oczekiwane: przeszedl
# limit: 180
```

### Przepis 3: wykrycie testu nieudanego

```bash przepis
cat > zly.test.js <<'EOF'
import { test, expect } from 'vitest'

test('zly', () => {
  expect(2 + 2).toBe(5)
})
EOF
vitest run > rap.txt 2>&1 || true
grep -q '1 failed' rap.txt && echo wykryto-blad
# oczekiwane: wykryto-blad
# limit: 180
```

### Przepis 4: wybór testu po nazwie

```bash przepis
cat > wiele.test.js <<'EOF'
import { test, expect } from 'vitest'

test('alfa', () => { expect(1).toBe(1) })
test('beta', () => { expect(2).toBe(2) })
EOF
vitest run -t alfa > rap.txt 2>&1
grep -q '1 passed' rap.txt && echo wybrano-jeden
# oczekiwane: wybrano-jeden
# limit: 180
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi bez końca | brak `run` (tryb obserwacji) | zawsze `vitest run` |
| `MISSING DEPENDENCY @vitest/coverage-v8` | `--coverage` bez wtyczki w projekcie | zainstaluj wtyczkę lokalnie tej samej wersji |
| `import 'vitest/config'` nie działa globalnie | globalny vitest nie widzi pakietu config | config jako zwykły obiekt albo lokalny vitest |
| raport JUnit trafia na ekran | brak `--outputFile.junit` | podaj plik wyjściowy |
| testy niestabilne | ukryta sieć, dysk albo prawdziwy czas | atrapy i sztuczny czas (`vi.useFakeTimers`) |

## 6. Weryfikacja wyniku

1. `vitest --version` wypisuje 5.0.3.
2. Przebieg kończy się podsumowaniem `Test Files` i `Tests` z liczbą passed/failed; kod wyjścia 0
   tylko przy wszystkich przechodzących.
3. W CI używaj `vitest run` z raportem JUnit; pokrycie dodatkowo weryfikuj progiem.

## Pliki paczki

- `references/testy-wlasciwosciowe-fast-check.md` — gdy testy przykładowe nie wystarczają i chcesz sprawdzić regułę losowymi wejściami (fast-check).
- `scripts/wlasciwosci-probne.sh` — zakłada projekt próbny z fast-check (rabat z progiem i dwa testy właściwościowe); potem vitest run.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vitest` · danaco-id-1059 · plik `SKILL.md`
