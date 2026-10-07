# Metody LSP i opcje inicjalizacji — pogłębienie

## Najważniejsze metody protokołu poza hover/diagnostyką

**`textDocument/definition`** — skok do definicji symbolu pod pozycją kursora:
```json
{"jsonrpc": "2.0", "id": 4, "method": "textDocument/definition",
 "params": {"textDocument": {"uri": "file:///.../plik.ts"}, "position": {"line": 3, "character": 16}}}
```
Odpowiedź: lokalizacja (uri + zakres) definicji symbolu — dla `dodaj(1, "zle")` wskazałoby na miejsce
deklaracji `function dodaj(...)`. Podstawowa operacja nawigacyjna, dużo dokładniejsza niż `grep` po
nazwie (rozróżnia symbole o tej samej nazwie w różnych zasięgach).

**`textDocument/references`** — wszystkie miejsca, gdzie dany symbol jest używany:
```json
{"jsonrpc": "2.0", "id": 5, "method": "textDocument/references",
 "params": {"textDocument": {"uri": "file:///.../plik.ts"}, "position": {"line": 0, "character": 9},
            "context": {"includeDeclaration": false}}}
```
Kluczowe przed refaktoryzacją/zmianą sygnatury funkcji — pokazuje **wszystkie** wywołania w całym
projekcie (nie tylko w jednym pliku), rozwiązane semantycznie, nie tekstowo (nie złapie przypadkowo
zmiennej o tej samej nazwie w innym, niepowiązanym zasięgu).

**`textDocument/rename`** — bezpieczne przemianowanie symbolu we wszystkich miejscach użycia:
```json
{"jsonrpc": "2.0", "id": 6, "method": "textDocument/rename",
 "params": {"textDocument": {"uri": "file:///.../plik.ts"}, "position": {"line": 0, "character": 9},
            "newName": "obliczSume"}}
```
Zwraca `WorkspaceEdit` (mapę uri → lista edycji tekstu) obejmujący **wszystkie** pliki projektu, gdzie
symbol jest używany — bezpieczniejsze niż `sd`/`sed` po tekście, bo nie ruszy przypadkowego innego
symbolu o tej samej nazwie w innym zasięgu.

**`textDocument/completion`** — podpowiedzi uzupełniania kodu w danej pozycji:
```json
{"jsonrpc": "2.0", "id": 7, "method": "textDocument/completion",
 "params": {"textDocument": {"uri": "file:///.../plik.ts"}, "position": {"line": 5, "character": 3}}}
```
Zwraca listę kandydatów (nazwy, typy, dokumentację) pasujących do kontekstu — użyteczne dla narzędzi
agentowych generujących/uzupełniających kod z pewnością co do dostępnego API w danym miejscu, zamiast
zgadywania z pamięci modelu.

**`textDocument/documentSymbol`** — struktura symboli w pliku (funkcje, klasy, zmienne najwyższego
poziomu) — użyteczne do szybkiego zrozumienia zawartości nieznanego, dużego pliku bez czytania go w
całości, analogicznie do tego, co robi `ctags`, ale z pełnym zrozumieniem semantyki TypeScript.

**`workspace/symbol`** — wyszukiwanie symbolu **w całym projekcie** po nazwie/fragmencie nazwy, nie
tylko w jednym otwartym pliku — przydatne, gdy nie wiadomo, w którym pliku dana funkcja/klasa jest
zdefiniowana.

## `initializationOptions` specyficzne dla typescript-language-server

Parametry przekazywane w `params.initializationOptions` żądania `initialize`, kontrolujące
zachowanie samego serwera (nie standardowa część protokołu LSP, specyficzne dla tej implementacji):

```json
{
  "initializationOptions": {
    "tsserver": {
      "path": "/sciezka/do/kompatybilnego/tsserver.js",
      "logDirectory": "/tmp/tsserver-logi",
      "logVerbosity": "verbose"
    },
    "preferences": {
      "includeCompletionsForModuleExports": true,
      "importModuleSpecifierPreference": "relative"
    },
    "maxTsServerMemory": 4096
  }
}
```

**`tsserver.path`** to **alternatywa** dla lokalnej instalacji `typescript` opisanej w głównym pliku
(sekcja 2, krytyczna pułapka) — zamiast wymagać `npm install -D typescript@5` w każdym projekcie,
można jawnie wskazać ścieżkę do jednego, współdzielonego, kompatybilnego `tsserver.js` na serwerze
(np. z instalacji `ts-lsp` wymienionej w mapie katalogów, jeśli faktycznie zawiera klasyczny
`tsserver.js` — **zweryfikuj to osobno** dla konkretnej instalacji, zanim polegasz na tym jako
rozwiązaniu domyślnym; w testach do tego skilla naprawa przez lokalną instalację `typescript@5` była
tą faktycznie zweryfikowaną i potwierdzoną ścieżką).

**`maxTsServerMemory`** (w MB) — limit pamięci procesu `tsserver`, warty ustawienia na współdzielonym
serwerze produkcyjnym przy pracy nad dużymi projektami TypeScript (monorepo, dużo plików), żeby
uniknąć nadmiernego zużycia pamięci przez pojedynczą sesję LSP kosztem innych usług na serwerze.

## Budowanie wiadomości Content-Length — pułapka kodowania UTF-8

Kluczowy, łatwy do przeoczenia szczegół przy własnej implementacji klienta (jak w `scripts/
test_lsp.py`): nagłówek `Content-Length` musi podawać długość treści **w bajtach po zakodowaniu
UTF-8**, nie liczbę znaków. Dla treści z polskimi znakami (ą, ć, ę, ł, ń, ó, ś, ź, ż — każdy to 2
bajty w UTF-8) długość w bajtach jest większa niż długość w znakach:

```python
body = json.dumps(obj, ensure_ascii=False).encode("utf-8")  # kodowanie PRZED liczeniem długości
header = f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8")
```

Jeśli treść pliku TypeScript zawiera polskie komentarze/stringi (typowe w kodzie projektów Danaco) i
klient policzy długość na znakach Pythona/JS zamiast bajtach UTF-8, serwer odczyta za mało/za dużo
bajtów przy kolejnej wiadomości, co prowadzi do trudnych do zdiagnozowania błędów parsowania
(„wiszący" serwer, błędy JSON) — ten skill celowo używa `ensure_ascii=False` i liczenia po `.encode()`
w skrypcie referencyjnym, żeby uniknąć tej klasy błędów przy pracy z polskojęzyczną treścią kodu.

## Kiedy pisać własnego klienta LSP, a kiedy sięgnąć po istniejące narzędzie

Ręczne budowanie sesji JSON-RPC (jak w `scripts/test_lsp.py`) jest wartościowe do:
- Diagnostyki „czy LSP w ogóle działa dla tego projektu" (patrz krytyczna pułapka w głównym pliku).
- Jednorazowego, prostego zapytania bez potrzeby integrowania pełnego klienta.
- Zrozumienia dokładnie, co dana wersja serwera zwraca dla konkretnego zapytania (przydatne przy
  diagnozowaniu nietypowego zachowania innego narzędzia, które z tego LSP korzysta).

Dla codziennej, powtarzalnej pracy agentowej z nawigacją po kodzie, sprawdź najpierw indeksy kodu serwera
(`scip-typescript` + `scip`, `zoekt`) — dają definicje i odwołania bez utrzymywania sesji LSP — zamiast
utrzymywać własną, niestandardową implementację klienta LSP dla każdego zadania z osobna.
