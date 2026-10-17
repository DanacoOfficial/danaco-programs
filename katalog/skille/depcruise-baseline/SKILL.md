---
name: depcruise-baseline
description: "Zapisuje obecne naruszenia reguł dependency-cruiser jako znane (wycofywany alias depcruise --baseline, dependency-cruiser 18.5.0) do pliku .dependency-cruiser-known-violations.json, żeby depcruise --ignore-known zgłaszał tylko nowe naruszenia architektury. Używaj zawsze, gdy pada „zamroź istniejące naruszenia reguł zależności”, „wprowadź reguły architektury w starym projekcie bez ściany błędów”, „kontrola w CI tylko na nowe naruszenia”, „zaktualizuj linię bazową po naprawach”; w nowych skryptach wybieraj depcruise --baseline z trybem --baseline-mode shrink-only."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0685
  program: depcruise-baseline
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.5.0"
---

# depcruise-baseline

Linia bazowa znanych naruszeń reguł dependency-cruiser. Stary projekt ma zwykle dziesiątki naruszeń,
których nie naprawisz naraz; linia bazowa zapisuje je jako znane, a `depcruise --ignore-known` blokuje
tylko pogorszenie. Program jest wycofywanym aliasem `depcruise --baseline` (komunikat w pomocy:
`Deprecated. Use dependency-cruiser --baseline instead.`), więc działa tak samo i ma te same pliki.

## 1. Kiedy depcruise-baseline, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zapis linii bazowej w istniejących skryptach | `depcruise-baseline src` |
| zapis linii bazowej w nowych skryptach i CI | `depcruise src --baseline` |
| zmniejszenie linii bazowej po naprawach bez dopisywania nowych | `depcruise src --baseline --baseline-mode shrink-only` |
| kontrola reguł z pominięciem znanych naruszeń | `depcruise src --ignore-known` |
| raport HTML lub graf z zapisanego wyniku | `depcruise-fmt` |
| projekt bez naruszeń | linia bazowa zbędna — zwykłe `depcruise src` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/depcruise-baseline` → `dependency-cruiser/bin/depcruise-baseline.mjs` |
| wersja | `depcruise-baseline --version` → `18.5.0` |
| opcje | `-c, --config [plik]`, `-f, --output-to [plik]` (domyślnie `.dependency-cruiser-known-violations.json`, `-` = stdout) |
| konfiguracja | bez `-c` szuka `.dependency-cruiser.js`, `.cjs`, `.mjs`, `.json` w bieżącym katalogu |

Wcześniejsza wersja (18.3.1) potrafiła zapisać pusty plik, który potem psuł `--ignore-known`
(`should be valid json`). 18.5.0 zapisuje poprawny plik i wypisuje podsumowanie `new / same / stale`;
kontrolę `test -s` zostaw w skryptach jako tani bezpiecznik.

## 3. Zasady pracy

1. Uruchamiaj w korzeniu projektu: plik powstaje w bieżącym katalogu, a wzorce `path` w regułach są
   względne do tego katalogu.
2. Plik linii bazowej dołącz do repozytorium — CI musi mieć te same znane naruszenia.
3. W CI zawsze `depcruise … --ignore-known`; bez tej opcji znane naruszenia nadal są błędami.
4. Linia bazowa ma się kurczyć. Po naprawach użyj `--baseline-mode shrink-only` (usuwa naprawione,
   nie dopisuje nowych); pełne przepisanie (`full`, domyślne) dopisuje też nowe naruszenia — używaj go
   świadomie, np. po dodaniu nowej reguły.
5. Nowe wpisy w pliku w przeglądzie zmiany to pogorszenie architektury, nie postęp — kwestionuj je.
6. Linia bazowa opisuje kod projektu, więc dziedziczy jego poufność.

## 4. Przepisy

Projekt próbny `assets/projekt-probny`: jedno naruszenie warstwy (`ui-nie-do-danych`), cykl
`domena` ↔ `dane` (błąd) i sierota (ostrzeżenie). Przepisy pracują na kopii.

### Przepis 1: zapis linii bazowej aliasem

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise-baseline src 2>&1 | grep -E 'baseline  :|new     :'
test -s .dependency-cruiser-known-violations.json && echo "plik niepusty"
# oczekiwane: baseline  : 3 violations
# oczekiwane: new     : 3
# oczekiwane: plik niepusty
```

### Przepis 2: znane naruszenia pomijane, nowe blokowane

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise-baseline src > /dev/null 2>&1
depcruise src --ignore-known 2>&1 | grep 'known violations ignored'
printf 'import { zapiszFakture } from "../dane/repo.js";\nexport const nowy = zapiszFakture;\n' > src/ui/nowy.js
depcruise src --ignore-known 2> /dev/null || echo "nowe naruszenie: kod=$?"
# oczekiwane: 3 known violations ignored
# oczekiwane: nowe naruszenie: kod=1
```

### Przepis 3: bez `--ignore-known` linia bazowa nie działa

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise-baseline src > /dev/null 2>&1
depcruise src > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=2
```

### Przepis 4: zmniejszanie linii bazowej po naprawie

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src --baseline > /dev/null 2>&1
printf 'export function numerFaktury(f) {\n  return f.numer;\n}\n' > src/domena/faktura.js
printf 'import { numerFaktury } from "../domena/faktura.js";\nexport const lista = [numerFaktury];\n' > src/ui/nowy.js
depcruise src --baseline --baseline-mode shrink-only 2>&1 | grep -E 'baseline  :|stale'
# oczekiwane: baseline  : 2 violations
# oczekiwane: stale   : 1
```

Usunięcie importu `faktura.js` → `repo.js` przerwało cykl; `shrink-only` usunął ten wpis z pliku
i nie dopisał niczego nowego.

### Przepis 5: linia bazowa na stdout do porównania

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise-baseline src -f - 2> /dev/null > teraz.json
python3 -c "import json; print(sorted({v['rule']['name'] for v in json.load(open('teraz.json'))}))"
# oczekiwane: ['no-circular', 'no-orphans', 'ui-nie-do-danych']
```

`-f -` nie nadpisuje pliku w repozytorium — wygodne do porównania stanu gałęzi z zatwierdzoną linią bazową.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| znane naruszenia nadal zgłaszane | brak `--ignore-known` w kontroli | `depcruise src --ignore-known` |
| `known-violations … should be valid json` | pusty lub uszkodzony plik (stara wersja, przerwany zapis) | zapisz ponownie `depcruise src --baseline` |
| plik w złym katalogu | uruchomienie poza korzeniem projektu | uruchom w korzeniu, przenieś plik |
| nowe naruszenia „zniknęły” po aktualizacji pliku | tryb `full` dopisał je do linii bazowej | w CI tylko `--baseline-mode shrink-only` |
| nowa reguła nie jest objęta linią bazową | reguła dodana po zapisie | zapisz linię bazową ponownie |
| CI przechodzi przy nowym naruszeniu | reguła ma `severity: "warn"` | `error` dla obowiązujących reguł |
| w pomocy `Deprecated` | alias wycofywany | w nowych skryptach `depcruise --baseline` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/linia-bazowa-i-ci.md` | budowa pliku linii bazowej, tryby `full`, `shrink-only`, `format`, wdrożenie w starym projekcie, monorepo, kontrola w CI i hak przed commitem |
| `assets/projekt-probny/.dependency-cruiser.cjs` | reguły projektu próbnego (warstwy, cykle, sieroty) |
| `assets/projekt-probny/src/ui/widok.js` | moduł UI importujący warstwę danych na skróty |
| `assets/projekt-probny/src/domena/faktura.js` | moduł domeny, część cyklu z warstwą danych |
| `assets/projekt-probny/src/dane/repo.js` | moduł danych, część cyklu z domeną |
| `assets/projekt-probny/src/sierota.js` | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-baseline` · danaco-id-0685 · plik `SKILL.md`
