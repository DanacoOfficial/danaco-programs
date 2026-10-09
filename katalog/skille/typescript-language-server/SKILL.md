---
name: typescript-language-server
description: "Serwer języka (LSP) dla TypeScript/JavaScript poleceniem `typescript-language-server --stdio` na serwerze Danaco — dostarcza definicje, odwołania, hover z sygnaturą typu, diagnostykę błędów typów i zmianę nazw przez protokół LSP (JSON-RPC ze stdio, nie zwykłe CLI). Użyj tego skilla, gdy trzeba podłączyć edytor/narzędzie agentowe do analizy symboli TypeScript (skok do definicji, znajdź odwołania, typ pod kursorem), zdiagnozować „Could not find a valid TypeScript installation\", albo zrozumieć, DLACZEGO LSP nie startuje z globalnym TypeScript 7. Wyzwalacze: „zasięg symbolu w TS\", „kto wywołuje tę funkcję\", „gdzie zdefiniowany jest ten typ\", „LSP dla TypeScript\", „serena/agent nawiguje po kodzie TS\". Obowiązkowy dla `praca-rownolegla`. Towarzyszy mu `tsserver` (własny protokół TypeScript, nie LSP)."
---

# typescript-language-server — LSP dla TypeScript/JavaScript na serwerze Danaco

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`typescript-language-server` (wersja 6.0.0) implementuje Language Server Protocol (LSP) dla TS/JS,
opakowując `tsserver` (klasyczny serwer języka z pakietu `typescript`). Zamiast zwracać tekst jak
zwykłe CLI, komunikuje się przez **stdio protokołem JSON-RPC** w wiadomościach nagłówkowanych
`Content-Length` — klient (edytor, narzędzie agentowe jak `serena`) wysyła żądania (`initialize`,
`textDocument/definition`, `textDocument/hover`, `textDocument/references`, `textDocument/rename`),
a serwer odpowiada strukturami JSON i wysyła notyfikacje (`textDocument/publishDiagnostics` z błędami
typów na bieżąco). To narzędzie INFRASTRUKTURALNE — rzadko wołane wprost przez człowieka, częściej jako
silnik pod narzędziami agentowymi nawigującymi po dużym kodzie TS bez czytania każdego pliku.

**Mocne strony:** dokładna nawigacja oparta na REALNYM systemie typów (nie tekstowy `grep`, lecz
rozwiązywanie symboli przez kompilator), diagnostyka na żywo bez osobnego `tsc`, standardowy protokół
integrowalny z wieloma narzędziami. Obowiązkowy dla `praca-rownolegla` (rejestr) — to po niego sięgają
narzędzia LSP agentów.

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Jednorazowe sprawdzenie typów całego projektu z raportem** — `tsc --noEmit` (prostszy, zwraca
  tekst, bez protokołu LSP); LSP jest do INTERAKTYWNEJ, punktowej nawigacji/diagnostyki.
- **Lintowanie stylu/błędów logicznych** — `eslint`/`oxlint`.
- **Tekstowe szukanie symbolu** (szybkie, przybliżone) — `rg`/`grep`; LSP gdy potrzebna PRECYZJA
  (rozróżnia definicję od użycia o tej samej nazwie, rozumie import/typy).
- **Analiza zależności modułów** — `madge`/`dependency-cruiser`.

## 2. Ścieżki, wersje i CENTRALNY problem TypeScript 7 (ZWERYFIKOWANE)

| Element | Wartość |
|---|---|
| `typescript-language-server` | w PATH (pakiet node), wersja **6.0.0** |
| `tsserver` | w PATH, protokół własny TypeScript, **TS 6.0.3** |
| Globalny `tsc` | **7.0.2** — UWAGA: TypeScript 7 NIE MA `tsserver.js` |
| tsserver dla LSP (TS 6) | `/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod` (2 polecenia) |
| Metody LSP | `references/protokol-lsp-metody.md` |

**Sedno działania na tym serwerze (zweryfikowane):** `typescript-language-server` potrzebuje
`tsserver.js`, którego dostarczał TypeScript ≤ 6. Globalny TypeScript to 7.0.2 i `tsserver.js` w nim
NIE ISTNIEJE. Dlatego LSP musi dostać ścieżkę do tsserver z TS 6 — przez
`initializationOptions.tsserver.path` wskazujący `/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/
typescript/lib/tsserver.js`, ALBO przez lokalny `typescript ≤6` w `node_modules` projektu. Bez tego
`initialize` kończy się błędem **-32603** („Could not find a valid TypeScript installation").
Zweryfikowano: z poprawnym `tsserver.path` handshake zwraca `capabilities`.

## 3. Pliki tymczasowe i cache

- LSP jest procesem długo żyjącym (nie jednorazowym) — trzyma stan projektu w pamięci. Skrypty
  testowe (pliki `.jsonl` z żądaniami, logi) trzymaj w **`$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp`,
  nie w `~` (0750) ani `/danaco-nexus/danaco-programs`.
- **`--disableAutomaticTypingAcquisition`** (dla `tsserver`) i domyślne wyłączenie pobierania typów
  zapobiega próbom sieciowego ściągania `@types/*` — istotne w środowisku bez swobodnej sieci; bez
  tego serwer może próbować pobierać definicje typów.
- Serwer czyta `tsconfig.json` projektu — uruchamiaj z `rootUri` wskazującym katalog projektu, by
  rozwiązywanie symboli i diagnostyka były zgodne z konfiguracją projektu.
- Do testów kopiuj mini-projekt TS do `$TMPDIR`; nie analizuj plików wprost w `/danaco-nexus/danaco-programs`.

## 4. Przegląd wywołania i protokołu

**Polecenie:** `typescript-language-server --stdio` (jedyny sensowny tryb — komunikacja przez stdio).
Opcje: `--stdio`, `--log-level <1-4>` (1=error … 4=log; domyślnie 2=warn), `-V/--version`, `-h/--help`.
Cała funkcjonalność płynie przez PROTOKÓŁ, nie flagi.

**Ramkowanie wiadomości (kluczowe):** każda wiadomość LSP to nagłówek `Content-Length: N\r\n\r\n`
i N bajtów JSON. Bez poprawnego `Content-Length` serwer nie odczyta żądania.

**Cykl życia:** `initialize` (z `capabilities` i `initializationOptions.tsserver.path`) → serwer
odpowiada swoimi `capabilities` → `initialized` (notyfikacja) → `textDocument/didOpen` (podaj treść
pliku) → dopiero potem żądania nawigacji (`definition`/`references`/`hover`/`rename`) i notyfikacje
diagnostyki. Zamknięcie: `shutdown` → `exit`.

**`tsserver` (drugie polecenie):** własny protokół TypeScript (NIE LSP) — żądania JSON po jednym w
linii na stdin (`{"seq":1,"type":"request","command":"..."}`), bez `Content-Length`. Prostszy do
skryptowania jednorazowych zapytań, ale mniej standardowy niż LSP.

## 5. Przepisy krok po kroku

Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
Próby: `$TMPDIR/tsls/`.

### Przepis 1 — handshake `initialize` z poprawnym tsserver (TS6) — ZWERYFIKOWANE
```bash
TSPATH=/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js
m='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,
"capabilities":{},"initializationOptions":{"tsserver":{"path":"'"$TSPATH"'"}}}}'
{ printf 'Content-Length: %d\r\n\r\n%s' ${#m} "$m"; sleep 5; } \
  | timeout 8 typescript-language-server --stdio | grep -o capabilities
```
Zweryfikowano: zwraca `capabilities` (serwer wstał, zna tsserver TS6). To PODSTAWOWY test „czy LSP w
ogóle działa" na tym serwerze — jeśli nie widzisz `capabilities`, prawie na pewno brakuje
`tsserver.path` (sekcja 2). Zwróć uwagę na ramkowanie `Content-Length` i `sleep` (serwer potrzebuje
chwili na odpowiedź).

### Przepis 2 — dowód, że globalny TS7 nie ma tsserver.js — ZWERYFIKOWANE
```bash
tsc --version                                                    # Version 7.0.2
ls /danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js  # TS6: JEST
find /danaco-nexus/danaco-programs/kod/node -name tsserver.js 2>/dev/null | head             # kopie TS6 (madge, depcruise)
```
Zweryfikowano: globalny `tsc` to 7.0.2 (bez `tsserver.js`), a TS6 z ts-lsp ma `tsserver.js`. To
tłumaczy błąd `-32603` bez `tsserver.path`. Kopie TS6 są też w `node_modules` `madge`/`dependency-cruiser`
— dowolna z nich może posłużyć jako `tsserver.path`, ale kanoniczna jest ts-lsp.

### Przepis 3 — `tsserver` (protokół własny) do jednorazowego zapytania — WG REJESTRU
```bash
printf '{"seq":1,"type":"request","command":"status"}\n' \
  | timeout 10 tsserver --disableAutomaticTypingAcquisition 2>/dev/null | grep '"version"'
```
`tsserver` używa PROSTSZEGO protokołu (JSON po linii, bez `Content-Length`) — wygodniejszy do
jednorazowych zapytań skryptowych niż pełny LSP. `--disableAutomaticTypingAcquisition` wyłącza
pobieranie `@types/*` z sieci. Proba z rejestru sprawdza tak, że odpowiedź zawiera `"version"`.

### Przepis 4 — otwarcie pliku i skok do definicji — SPRAWDZONE 02.10.2026 (sekcja 5c)
```
// po initialize + initialized: podaj treść pliku
textDocument/didOpen { textDocument: {uri, languageId:"typescript", version:1, text:"..."} }
// potem zapytaj o definicję symbolu na pozycji (linia, kolumna)
textDocument/definition { textDocument:{uri}, position:{line, character} }
```
Serwer musi ZNAĆ treść pliku (`didOpen`) przed nawigacją — inaczej nie ma czego analizować. `definition`
zwraca lokalizację (uri + zakres) definicji symbolu pod pozycją. To sedno „skocz do definicji" — realne
rozwiązanie przez kompilator, nie tekstowe dopasowanie nazwy.

### Przepis 5 — znajdź wszystkie odwołania (`references`) — SPRAWDZONE 02.10.2026 (sekcja 5c)
```
textDocument/references { textDocument:{uri}, position:{line,character},
  context:{includeDeclaration:true} }
```
Zwraca WSZYSTKIE miejsca użycia symbolu w projekcie (nie tylko w otwartym pliku) — do oceny „co się
zepsuje, jeśli zmienię tę funkcję". Precyzyjniejsze niż `grep`, bo rozróżnia symbole o tej samej nazwie
w różnych zakresach. `includeDeclaration:true` dołącza samą definicję.

### Przepis 6 — typ pod kursorem (`hover`) — SPRAWDZONE 02.10.2026 (sekcja 5c)
```
textDocument/hover { textDocument:{uri}, position:{line,character} }
```
Zwraca sygnaturę typu i dokumentację symbolu — „co to za zmienna/funkcja i jaki ma typ" bez czytania
definicji. Podstawa podpowiedzi typu w edytorze i szybkiego zrozumienia obcego kodu.

### Przepis 7 — bezpieczna zmiana nazwy (`rename`) — SPRAWDZONE 02.10.2026 (sekcja 5c)
```
textDocument/rename { textDocument:{uri}, position:{line,character}, newName:"noweImie" }
```
Zwraca `WorkspaceEdit` z listą zmian we WSZYSTKICH plikach używających symbolu — refaktoryzacja
świadoma typów (zmieni tylko właściwy symbol, nie tekstowo pasujące nazwy). Klient stosuje zwrócone
edycje. Bezpieczniejsze niż `sed`, który nie odróżnia symbolu od przypadkowego dopasowania tekstu.

### Przepis 8 — diagnostyka błędów typów (notyfikacja) — SPRAWDZONE 02.10.2026 (sekcja 5c)
```
// serwer SAM wysyła po didOpen/zmianie, bez pytania:
textDocument/publishDiagnostics { uri, diagnostics:[{range, severity, message, code}] }
```
`publishDiagnostics` to NOTYFIKACJA (serwer wysyła z własnej inicjatywy po otwarciu/zmianie pliku) —
lista błędów typów z pozycją i komunikatem, na żywo. Odbierasz ją, nie wysyłasz żądania. To diagnostyka
„jak w edytorze", bez uruchamiania `tsc`.

### Przepis 9 — projekt z lokalnym TypeScript ≤6 (bez tsserver.path) — WZORZEC
```bash
# w katalogu projektu z node_modules/typescript w wersji <=6:
cd /projekt && typescript-language-server --stdio   # sam znajdzie tsserver w node_modules
```
Jeśli projekt MA lokalny `typescript ≤6`, LSP użyje jego `tsserver.js` automatycznie — nie trzeba
`tsserver.path`. Ale na tym serwerze globalny TS to 7, więc projekty bez lokalnego TS≤6 WYMAGAJĄ
`tsserver.path` (przepis 1). Sprawdź `ls node_modules/typescript/lib/tsserver.js` w projekcie.

### Przepis 10 — diagnostyka startu (`--log-level`) — WZORZEC
```bash
typescript-language-server --stdio --log-level 4 2>"$TMPDIR/lsp.log"
```
`--log-level 4` (log) zapisuje szczegóły na stderr — do diagnozy „dlaczego initialize pada" (widać, że
szuka tsserver i nie znajduje). Pierwszy krok, gdy handshake nie zwraca `capabilities`: podnieś log
i przeczytaj, jakiej instalacji TypeScript serwer szuka.

### Przepis 11 — kompletna minimalna sesja (init → didOpen → definition) — SPRAWDZONE 02.10.2026 (sekcja 5c)
```bash
# Wzorzec pełnej wymiany dla klienta skryptowego (schemat wiadomości w kolejności):
# 1) initialize (id:1) z tsserver.path -> odpowiedź z capabilities
# 2) initialized (notyfikacja, bez id)
# 3) textDocument/didOpen z uri "file:///.../a.ts" i pełną treścią pliku
# 4) textDocument/definition (id:2) na pozycji symbolu -> lokalizacja definicji
# 5) shutdown (id:3) -> exit (notyfikacja)
```
To pełny szkielet, jaki realizuje każdy klient LSP: bez kroków 1–3 krok 4 zwróci pusto (serwer nie ma
ani zainicjowanej sesji, ani treści pliku). W praktyce składasz te wiadomości biblioteką LSP albo
narzędziem agentowym — ręczny `printf` (przepis 1) służy tylko do potwierdzenia handshake'u. Kluczowe:
każda z tych wiadomości musi mieć własny nagłówek `Content-Length`, a `uri` w `didOpen` i `definition`
musi być IDENTYCZNE (format `file://` z absolutną ścieżką) — niezgodność uri to częsta przyczyna
„definicja nie znaleziona" mimo poprawnej pozycji. Sesję zamykaj `shutdown`+`exit`, by tsserver
zwolnił pamięć zbudowanego modelu projektu.

## 5a. Protokół LSP w pigułce (jak rozmawiać z serwerem)

LSP to JSON-RPC 2.0 przez stdio z ramkowaniem `Content-Length`. Trzy typy wiadomości: ŻĄDANIE (ma `id`,
oczekuje odpowiedzi — `initialize`, `definition`), ODPOWIEDŹ (z tym samym `id`, w polu `result` albo
`error`), NOTYFIKACJA (bez `id`, jednokierunkowa — `initialized`, `didOpen`, `publishDiagnostics`).
Każdą wiadomość poprzedza nagłówek `Content-Length: <bajty>\r\n\r\n`, po którym idzie dokładnie tyle
bajtów JSON. Najczęstszy błąd przy ręcznym skryptowaniu to zła długość albo brak `\r\n\r\n` — serwer
wtedy „wisi", czekając na resztę wiadomości.

Cykl życia jest OBOWIĄZKOWY: nie da się zapytać o `definition`, zanim serwer nie przejdzie
`initialize` → (odpowiedź z capabilities) → `initialized` → `textDocument/didOpen` z treścią pliku.
`didOpen` jest kluczowe — serwer analizuje treść, którą MU PODASZ, a nie czyta pliku z dysku sam (choć
rozwiązuje importy/tsconfig z projektu wskazanego w `rootUri`). Pozycje w żądaniach są 0-indeksowane
(pierwsza linia to `line:0`, pierwszy znak `character:0`) — częste źródło pomyłki „o jeden". W praktyce
tego protokołu nie klepie się ręcznie do produkcji — robi to klient (edytor, `serena`, biblioteka LSP);
ręczny `printf` z sekcji 5 służy do TESTU, że serwer żyje i ma poprawny tsserver. Pełną listę metod
i kształt struktur trzyma `references/protokol-lsp-metody.md`.

## 5b. Problem TypeScript 7 i jak go rozwiązać (dogłębnie)

To najważniejszy, specyficzny dla tego serwera fakt. TypeScript przechodzi na nowy silnik i wersja 7
(globalna `tsc 7.0.2`) NIE zawiera już `tsserver.js` — pliku, na którym opiera się cała rodzina
narzędzi LSP/edytorów. `typescript-language-server 6.0.0` jest napisany pod `tsserver` z TS ≤ 6, więc
z globalnym TS7 nie ma czego uruchomić i `initialize` zwraca `-32603` z komunikatem o braku poprawnej
instalacji TypeScript. Na serwerze przygotowano pod to dedykowaną instalację TS6: `ts-lsp`
(`/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js`), której ścieżkę
podaje się w `initialize` jako `initializationOptions.tsserver.path`.

Trzy scenariusze rozwiązania, w kolejności preferencji: (1) projekt MA lokalny `typescript ≤6` w
`node_modules` — LSP użyje go sam, nic nie trzeba (przepis 9); (2) projekt nie ma lokalnego TS≤6 —
podaj `tsserver.path` do ts-lsp w `initializationOptions` (przepis 1); (3) narzędzie agentowe (`serena`)
ma własną konfigurację, gdzie wskazujesz tę ścieżkę raz. Czego NIE robić: nie licz na to, że globalny
`tsc 7` „w końcu zadziała" — nie zadziała, bo brak `tsserver.js` to cecha TS7, nie usterka instalacji.
I nie próbuj downgrade'ować globalnego TypeScriptu (bez sudo, i psułoby to inne narzędzia oczekujące
TS7) — użyj wskazywania ścieżki, do czego serwer jest przygotowany. Gdy diagnozujesz „LSP nie działa
z TypeScriptem", 90% przypadków to właśnie brakujący `tsserver.path` — sprawdź to NAJPIERW (przepis 10
z `--log-level 4` pokaże, czego serwer szuka).

## 5c. Przepisy 4–8 i 11 sprawdzone na żywym serwerze (02.10.2026)

Narzędzie: `references/lsp_zapytanie.py` (jedno zapytanie o pozycję; czeka na odpowiedź
`initialize` przed `didOpen`; LINIA/KOLUMNA od 1) oraz klient diagnostyki
`/danaco-nexus/danaco-programs/katalog/skille/serwery-jezyka-lsp/references/lsp_diagnostyka.py`.
```bash
INIT='{"tsserver":{"path":"/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js"}}'
S="typescript-language-server --stdio"
python3 references/lsp_zapytanie.py --init "$INIT" definition src/main.ts 2 12 -- $S
python3 references/lsp_zapytanie.py --init "$INIT" references src/vat.ts 1 17 -- $S
python3 references/lsp_zapytanie.py --init "$INIT" hover src/main.ts 2 7 -- $S
python3 references/lsp_zapytanie.py --init "$INIT" rename src/vat.ts 1 17 obliczBrutto -- $S
python3 …/lsp_diagnostyka.py --czekaj 6 --ustawienia "$INIT" src/main.ts -- $S
```
Projekt: `src/vat.ts` (`export function brutto(netto: number, stawka: number): number`),
`src/main.ts` (`import { brutto } from "./vat"`, `const a = brutto(100, 0.23)`,
`const b: string = brutto(50, 0.08)`), `tsconfig.json` ze `strict`.

| Zapytanie | Wynik |
|---|---|
| `definition` na `brutto` w `main.ts:2` | `vat.ts`, zakres `0:16–0:22` (nazwa funkcji) |
| `references` na deklaracji | `vat.ts 1:17`, `main.ts 1:10` (import), `main.ts 2:11`, `main.ts 3:19` |
| `hover` na `a` | `const a: number` |
| `rename` → `obliczBrutto` | edycje: `vat.ts` ×1, `main.ts` ×3 (import i oba wywołania) |
| diagnostyka | `main.ts:3:7: błąd [typescript:2322] Type 'number' is not assignable to type 'string'.`, kod 1 |

`rename` zwraca **edycje do zastosowania** (słownik plik → lista zmian), niczego nie zapisuje —
agent stosuje je sam (od końca pliku, by nie przesuwać pozycji). Plik `tsserver.js` w `ts-lsp`
ma 272 bajty (przekierowanie do właściwej implementacji TS 6) — to normalne.

## 6. Łączenie z innymi programami serwera

- **`serena` i narzędzia agentowe LSP** — główny konsument; nawigują po kodzie TS przez ten serwer.
  Skonfiguruj im `tsserver.path` do ts-lsp raz.
- **`tsc`** (`--noEmit`) — jednorazowe sprawdzenie typów całego projektu (raport tekstowy); LSP do
  interaktywnej, punktowej analizy. Globalny `tsc` to 7.0.2.
- **`tsserver`** (drugie polecenie tego skilla) — prostszy protokół do jednorazowych zapytań skryptowych.
- **`eslint`/`oxlint`** — styl i błędy logiczne (LSP daje typy i nawigację, nie reguły stylu).
- **`madge`/`dependency-cruiser`** — zależności modułów (mają własne kopie TS6).
- **`bramka`** — bramka jakości KODU obejmuje TS przez `oxlint`/`tsc`/`vitest` (testy dotknięte zmianą).
  LSP jest komplementarny: nawigacja/diagnostyka interaktywna, nie bramka CI. Po refaktorze przez
  `rename` uruchom `bramka`, by potwierdzić, że nic się nie zepsuło.
- **`rg`/`grep`** — szybkie tekstowe szukanie, gdy precyzja typów niepotrzebna.
- **Weryfikacja:** handshake zwraca `capabilities` (przepis 1); `--log-level 4` do diagnozy startu.

## 7. Wydajność

- **Proces długo żyjący** — koszt to głównie START (wczytanie projektu, budowa modelu typów przez
  tsserver), potem żądania są szybkie. Nie restartuj serwera per zapytanie; utrzymuj jedną sesję.
- **Duży projekt = wolniejszy start i więcej pamięci** (tsserver buduje program TypeScript w pamięci) —
  dla monorepo rozważ zawężenie `rootUri`/tsconfig do potrzebnego podprojektu.
- **`didOpen` dużych plików** i pierwsza diagnostyka są najcięższe; kolejne żądania na tym samym
  pliku są tanie (model już zbudowany).
- **Automatic Typing Acquisition** (pobieranie `@types`) potrafi spowalniać i wymaga sieci — wyłączaj
  (`--disableAutomaticTypingAcquisition` dla tsserver, odpowiednik w initializationOptions dla LSP)
  w środowisku bez swobodnej sieci.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `initialize` → błąd `-32603` / „Could not find a valid TypeScript installation" | globalny TS7 bez `tsserver.js`, brak `tsserver.path` | podaj `initializationOptions.tsserver.path` do ts-lsp (sekcja 2/przepis 1) |
| serwer „wisi", nie odpowiada | zły/brak `Content-Length` albo brak `\r\n\r\n` | popraw ramkowanie (przepis 1, sekcja 5a) |
| `definition`/`hover` zwraca pusto | pominięto `didOpen` (serwer nie zna treści) | wyślij `textDocument/didOpen` przed nawigacją |
| pozycja „o jeden" nietrafiona | LSP jest 0-indeksowany (linia i znak) | `line`/`character` liczone od 0 |
| serwer próbuje pobierać `@types` / wolno startuje | Automatic Typing Acquisition + sieć | wyłącz ATA (przepis 3 / initializationOptions) |
| diagnostyka niezgodna z `tsc` | inny `tsconfig`/wersja tsserver niż projekt | ustaw `rootUri` na projekt; użyj TS zgodnego z projektem |
| „nie działa z TypeScriptem" ogólnie | 90% przypadków: brak `tsserver.path` | `--log-level 4`, przeczytaj, czego szuka; wskaż ts-lsp |
| `Permission denied` przy logu/plikach | zapis do `~` (0750) | do `$TMPDIR`/projektu |

## 9. Checklista

1. Środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
2. **tsserver dla TS6**: projekt ma lokalny `typescript ≤6`? jeśli nie — `initializationOptions.tsserver.path`
   = ts-lsp (globalny TS7 nie ma `tsserver.js`).
3. Handshake: `initialize` zwraca `capabilities` (przepis 1) — jeśli nie, `--log-level 4`.
4. Ramkowanie `Content-Length: N\r\n\r\n` + dokładnie N bajtów JSON.
5. Cykl: `initialize` → `initialized` → `didOpen` (treść!) → dopiero nawigacja.
6. Pozycje 0-indeksowane (linia i znak).
7. `rootUri` = katalog projektu (zgodność z `tsconfig`).
8. Wyłącz Automatic Typing Acquisition w środowisku bez sieci.
9. Jedna długo żyjąca sesja (nie restart per zapytanie).
10. Po `rename`/refaktorze — `bramka` na potwierdzenie; artefakty w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Problem TS7 NAJPIERW.** Sekcja 2/5b + przepisy 1–2: dlaczego LSP nie startuje z globalnym TS7 i jak
   wskazać ts-lsp. Bez tego nic nie ruszy.
2. **Protokół.** Sekcja 5a: ramkowanie `Content-Length`, żądanie/odpowiedź/notyfikacja, cykl życia,
   0-indeksowanie. Uruchom przepis 1 i zobacz `capabilities`.
3. **Nawigacja.** Przepisy 4–7: `didOpen` → `definition`/`references`/`hover`/`rename`. Zrozum, że to
   analiza typów, nie tekst.
4. **Diagnostyka.** Przepis 8: `publishDiagnostics` jako notyfikacja (odbierasz, nie pytasz).
5. **tsserver vs LSP.** Przepis 3: prostszy protokół tsserver do jednorazowych zapytań skryptowych.
6. **Realne użycie.** Sekcja 6: to `serena`/narzędzia agentowe są klientem; ręczny `printf` służy do
   testu, nie do produkcji.
7. **Granice.** Kiedy LSP (precyzja, nawigacja), a kiedy `tsc`/`eslint`/`rg`/`bramka`; miejsce w
   `praca-rownolegla`.

## Licencja

typescript-language-server: **MIT**; TypeScript (Microsoft): **Apache-2.0** — oba bez ograniczeń użycia
komercyjnego. Wywoływanie jako serwer/proces na serwerze jest wolne od przeszkód licencyjnych.
