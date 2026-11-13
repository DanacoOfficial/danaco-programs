---
name: tsserver
description: "Serwer analizy TypeScript i JavaScript z własnym protokołem JSON w wierszach na stdin (tsserver z TypeScript 6.0.3, nie LSP): diagnostyka typów pliku, typ pod pozycją (quickinfo), definicja, odwołania w projekcie, miejsca do zmiany nazwy. Prostszy do skryptów niż LSP — bez nagłówków Content-Length i bez handshake. Używaj zawsze, gdy skrypt agenta ma jednorazowo odpytać analizę TypeScript (kto używa funkcji, jaki typ ma wyrażenie, jakie błędy ma plik) bez edytora, i gdy narzędzie wymaga ścieżki do tsserver.js zgodnego z TypeScript 6."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0901
  program: tsserver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0.3"
---

# tsserver

Serwer, na którym opierają się edytory TypeScriptu. Czyta żądania po jednym obiekcie JSON w wierszu
(`{"seq":1,"type":"request","command":"…","arguments":{…}}`) i odpowiada wiadomościami
`{"type":"response","request_seq":1,"success":true,"body":…}` poprzedzonymi wierszem
`Content-Length`. Wiersze i kolumny liczy od 1 (`line`, `offset`).

## 1. Kiedy tsserver, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jednorazowe zapytanie skryptem: błędy pliku, typ, odwołania, zmiana nazwy | `tsserver` |
| agent albo edytor mówiący LSP | `typescript-language-server --stdio` |
| sprawdzenie typów całego projektu z kodem wyjścia | `tsc --noEmit` |
| indeks definicji i odwołań całego repozytorium | `scip-typescript` + `scip` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/tsserver` → `kod/narzedzia/ts-lsp/node_modules/typescript/bin/tsserver` |
| wersja | TypeScript `6.0.3` (żądanie `status`) |
| plik dla narzędzi | `/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js` |
| globalny `tsc` | 7.0.2 — inna linia; TypeScript 7 nie ma `tsserver.js` |

## 3. Zasady pracy

1. Zawsze `--disableAutomaticTypingAcquisition` — bez niej serwer próbuje pobierać `@types/*` z sieci.
2. Plik otwórz poleceniem `open`, zanim zapytasz o niego; projekt (tsconfig.json) serwer znajduje
   sam od katalogu pliku w górę, więc odwołania obejmują pliki nieotwarte.
3. Ścieżki w `arguments.file` podawaj bezwzględne.
4. Polecenia `*Sync` (`semanticDiagnosticsSync`, `syntacticDiagnosticsSync`) zwracają wynik w
   odpowiedzi; zwykłe `geterr` wysyła diagnostykę jako zdarzenia — w skryptach używaj wersji `Sync`.
5. Serwer kończy pracę po zamknięciu stdin — w skrypcie wyślij wszystkie żądania naraz i czytaj
   odpowiedzi po `request_seq` (tak robi `scripts/tsserver-zapytaj.py`).
6. Diagnostyka pochodzi z TypeScript 6.0.3; projekt z własnym `typescript` może dać inne wyniki —
   rozstrzyga `tsc` tej wersji, której używa CI.

## 4. Przepisy

`scripts/tsserver-zapytaj.py AKCJA PLIK [LINIA KOLUMNA]` — akcje `wersja`, `diagnostyka`, `info`,
`definicja`, `odwolania`, `zmien-nazwe`; `scripts/projekt-ts.sh KATALOG` tworzy projekt próbny.

### Przepis 1: surowe żądanie `status`

```bash przepis
# opcja-spoza-pomocy: --disableAutomaticTypingAcquisition — typescript/lib/_tsserver.js (argumenty serwera)
printf '{"seq":1,"type":"request","command":"status"}\n' | tsserver --disableAutomaticTypingAcquisition 2> /dev/null | grep -o '"version":"[0-9.]*"'
# oczekiwane: "version":"6.0.3"
```

### Przepis 2: diagnostyka pliku

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
python3 "$SKILL_DIR/scripts/tsserver-zapytaj.py" diagnostyka src/main.ts || echo "kod=$?"
# oczekiwane: 3:7: error TS2322: Type 'number' is not assignable to type 'string'.
# oczekiwane: kod=1
```

### Przepis 3: typ, definicja i odwołania

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
Z="$SKILL_DIR/scripts/tsserver-zapytaj.py"
python3 "$Z" info src/main.ts 2 7
python3 "$Z" definicja src/main.ts 2 12
python3 "$Z" odwolania src/vat.ts 1 17 | wc -l
# oczekiwane: const a: number
# oczekiwane: src/vat.ts:1:17
# oczekiwane: 4
```

### Przepis 4: miejsca do zmiany nazwy

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
python3 "$SKILL_DIR/scripts/tsserver-zapytaj.py" zmien-nazwe src/vat.ts 1 17
# oczekiwane: src/vat.ts: 1 miejsc
# oczekiwane: src/main.ts: 3 miejsc
```

Odpowiedź `rename` zawiera tylko miejsca (`locs`) — tekst zmienia klient, od końca pliku.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak odpowiedzi | niepoprawny JSON w wierszu albo brak `seq` | jeden obiekt w wierszu, `seq` i `type: "request"` |
| `success: false`, `No Project` | plik nie otwarty albo ścieżka względna | `open` z bezwzględną ścieżką |
| diagnostyka nie przychodzi w odpowiedzi | użyto `geterr` (zdarzenia) | `semanticDiagnosticsSync` |
| serwer pobiera `@types` | automatyczne pozyskiwanie typów | `--disableAutomaticTypingAcquisition` |
| inne błędy niż w `tsc` | TS 6.0.3 wobec 7.0.2 albo lokalnego TS projektu | porównaj z `tsc` wersji projektu |
| narzędzie LSP nie startuje | oczekuje `tsserver.js` | podaj ścieżkę z sekcji „Instalacja na serwerze” |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/tsserver-zapytaj.py` | jedno zapytanie do tsserver ze skryptu (przepisy 2–4) |
| `scripts/projekt-ts.sh` | projekt próbny TypeScript z funkcją `brutto` i błędem typu (`"$SKILL_DIR/scripts/projekt-ts.sh" KATALOG`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tsserver` · danaco-id-0901 · plik `SKILL.md`
