# Surowe protokoły: LSP (csharp-ls), MI i DAP (netcoredbg)

Materiał uzupełniający do `SKILL.md`. Trzy niezależne protokoły tekstowe/JSON używane w tym skillu —
przydatne jako wzorzec przy pisaniu własnego klienta dla innych serwerów LSP/DAP na serwerze Nexusa
(`zls`, `gopls`, `rust-analyzer`, `typescript-language-server`, `pyright-langserver` — wszystkie
używają dokładnie tego samego ramkowania LSP co `csharp-ls`).

## 1. Ramkowanie LSP/DAP: nagłówek `Content-Length`

Zarówno LSP (`csharp-ls`), jak i DAP w trybie `--interpreter=vscode` (`netcoredbg`) ramkują komunikaty
identycznie — nagłówek w stylu HTTP, pusty wiersz, potem dokładnie tyle bajtów UTF-8 treści JSON, ile
podano w `Content-Length`:

```
Content-Length: 143\r\n
\r\n
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{...}}
```

Kluczowe pułapki przy pisaniu własnego klienta:
- Liczyć **bajty** treści zakodowanej w UTF-8, nie znaki Pythona (`len(data.encode("utf-8"))`, nie
  `len(tekst)`) — inaczej polskie znaki (2 bajty w UTF-8) rozjadą długość i czytnik po stronie
  serwera zetnie/przesunie odczyt.
- Czytać dokładnie `Content-Length` bajtów treści w pętli (`read()` może zwrócić mniej niż żądano) —
  naiwne pojedyncze `read(length)` czasem się urywa przy większych komunikatach.
- Nagłówki kończą się `\r\n\r\n` (CRLF, nie LF) — czytnik szukający tylko `\n\n` czasem trafia
  przypadkiem, ale bezpieczniej sprawdzać dokładny wzorzec.

Implementacja referencyjna: `scripts/lsp_klient.py`, klasa `LspClient._read_loop`/`_send`.

## 2. LSP — pełna transkrypcja `initialize` dla csharp-ls (fragment)

```
>>> {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"processId": 2308051,
    "rootUri": "file:///.../konsola", "capabilities": {"textDocument": {"synchronization":
    {"didSave": true}, "hover": {"contentFormat": ["plaintext", "markdown"]}, "definition": {},
    "publishDiagnostics": {}}, "workspace": {"workspaceFolders": true}},
    "workspaceFolders": [{"uri": "file:///.../konsola", "name": "konsola"}]}}
<<< {"jsonrpc":"2.0","method":"window/logMessage","params":{"type":3,
    "message":"csharp-ls: initializing, version 0.28.0 (Klebiškis)+72671fc..."}}
<<< {"jsonrpc":"2.0","method":"window/logMessage","params":{"type":3,
    "message":"csharp-ls: csharp-ls is released under MIT license and is not affiliated with
    Microsoft Corp.; see https://github.com/razzmatazz/csharp-language-server"}}
<<< {"jsonrpc":"2.0","id":1,"result":{"capabilities":{"textDocumentSync":{"openClose":true,
    "change":2,"save":{"includeText":true}},"completionProvider":{"triggerCharacters":
    [".", "'"],"resolveProvider":true},"hoverProvider":true,"signatureHelpProvider":{...},
    "definitionProvider":true,"typeDefinitionProvider":true,"implementationProvider":true,
    "referencesProvider":true,"documentHighlightProvider":true,"documentSymbolProvider":true,
    "codeActionProvider":true,"codeLensProvider":{"resolveProvider":true},
    "workspaceSymbolProvider":true,"documentFormattingProvider":true,
    "documentRangeFormattingProvider":true,"documentOnTypeFormattingProvider":{...},
    "renameProvider":true,"foldingRangeProvider":true,"callHierarchyProvider":true,
    "semanticTokensProvider":{...}}}}
```

Serwer **nie** żąda dynamicznej rejestracji zdolności ani `workspace/configuration` w tym scenariuszu
— klient referencyjny i tak obsługuje takie żądania (zwraca `null` na każde nierozpoznane żądanie z
`id`), na wypadek innej wersji/konfiguracji, która by o to zapytała.

## 3. LSP — odkrycie projektu bez `.sln` (log serwera)

```
csharp-ls: attempting to find and load solution on path "/.../konsola"..
csharp-ls: 0 solution(s) found: []
csharp-ls: no single preferred .sln/.slnx file found on /.../konsola; fill l[ist manually?]
csharp-ls: looking for .csproj/fsproj files on /.../konsola..
csharp-ls: loading project "/.../konsola/Kalkulator.csproj"..
```

Sekwencja przychodzi jako notyfikacje `window/logMessage` (`type: 3` = Info) zaraz po `initialized` i
pierwszym `didOpen` — użyteczne jako pasek postępu ładowania projektu, gdy agent chce pokazać
klientowi, że coś się dzieje, zanim `definition`/`hover` zaczną zwracać wyniki.

## 4. MI — pełny słownik użytych poleceń i typowych odpowiedzi

| Polecenie MI | Odpowiedź sukcesu | Uwaga |
|---|---|---|
| `-file-exec-and-symbols ŚCIEŻKA` | `^done` | ŚCIEŻKA = apphost (plik wykonywalny bez rozszerzenia), NIE `.dll` — inaczej późniejszy `-exec-run` da `^error,msg="Error: 0x80070002"`. |
| `-break-insert PLIK:WIERSZ` | `^done,bkpt={number="1",...,warning="No executable code..."}` | Ostrzeżenie o braku kodu jest normalne przy pułapce jeszcze nie powiązanej z załadowanym modułem — znika po starcie (`=breakpoint-modified`). |
| `-exec-run` | `^running`, potem `*stopped,reason="entry-point-hit"` | Pierwsze zatrzymanie to zawsze początek `Main`, NIE Twoja pułapka — wymaga `-exec-continue`. |
| `-exec-continue` | `^running`, potem `*stopped,reason="breakpoint-hit",bkptno="1",...` albo `*stopped,reason="exited",exit-code="0"` | Sprawdzaj pole `reason`, nie tylko fakt otrzymania `*stopped`. |
| `-stack-list-variables 1` | `^done,variables=[{name="x",value="1"},...]` | Argument to goła liczba (0/1/2), NIE `--thread`/`--frame` (te dają `^error,msg="Error: 0x80070057"`). |
| `-stack-list-frames` | `^done,stack=[frame={level="0",func="...",line="10",...},frame={level="1",...}]` | Pełny stos wywołań, poziomy od 0 (najgłębszy) w górę. |
| `-var-create - * WYRAŻENIE` | `^done,name="var1",value="100",type="decimal",...` | `-` = automatyczna nazwa zmiennej MI, `*` = bieżąca ramka. Działa też dla wyrażeń złożonych (`a+b`, `obiekt.Pole`), nie tylko gołych nazw zmiennych. |
| `-gdb-exit` | (proces kończy działanie) | Odpowiednik `quit` w trybie `cli`. |
| `-stack-list-arguments 1` | `^error,msg="Unknown command: stack-list-arguments"` | NIE zaimplementowane w netcoredbg — użyj `-stack-list-variables`. |
| `-stack-list-locals 1` | `^error,msg="Unknown command: stack-list-locals"` | Jw. |

## 5. DAP — kolejność wiadomości (sztywna) dla sesji `launch`

```
--> initialize            (request)
<-- initialize             (response, success:true, body z capabilities adaptera)
--> launch{program,...}   (request, bez oczekiwania na odpowiedź przed dalszymi krokami)
<-- initialized             (event)
--> setBreakpoints{source,breakpoints:[{line}]}
<-- setBreakpoints          (response, body.breakpoints[] z "verified")
--> configurationDone
<-- stopped                 (event, reason:"breakpoint", threadId)
--> threads
<-- threads                 (response, body.threads[])
--> stackTrace{threadId}
<-- stackTrace               (response, body.stackFrames[], [0].id = frameId)
--> scopes{frameId}
<-- scopes                   (response, body.scopes[], [0].variablesReference)
--> variables{variablesReference}
<-- variables                 (response, body.variables[] -- name/value/type)
--> disconnect
```

Różnica względem MI: DAP nie ma pośredniego zatrzymania na `entry-point-hit`, jeśli `launch` dostał
`"stopAtEntry": false` — pierwsze zdarzenie `stopped` to od razu trafiona pułapka użytkownika. Kształt
komunikatu: żądania mają `{"seq": N, "type": "request", "command": "...", "arguments": {...}}`,
odpowiedzi `{"seq": M, "type": "response", "request_seq": N, "success": true, "command": "...",
"body": {...}}`, zdarzenia `{"seq": K, "type": "event", "event": "...", "body": {...}}` — inny zestaw
pól niż JSON-RPC/LSP (nie ma `jsonrpc`/`method`/`id`/`params`), mimo identycznego ramkowania
`Content-Length` na poziomie transportu.

## 6. Ponowne użycie tego samego wzorca dla innych serwerów LSP serwera Nexusa

`scripts/lsp_klient.py` nie zawiera niczego specyficznego dla C# — działa z każdym serwerem LSP po
stdio. Żeby użyć go z `zls` (Zig), `gopls` (Go) czy `rust-analyzer`, wystarczy zmienić:
1. Polecenie uruchamiające (`cmd=["zls"]` zamiast `["csharp-ls"]`).
2. `languageId` w `textDocument/didOpen` (`"zig"`, `"go"`, `"rust"`).
3. Zawartość testowanego pliku i pozycje (wiersz/kolumna) dopasowane do jego treści.

Reszta (ramkowanie, pętla odczytu w wątku, automatyczna odpowiedź na `workspace/configuration`,
`request_polling` do serwerów wolno ładujących projekt) jest identyczna — patrz skill `zls` w tej
samej partii, który używa analogicznego, samodzielnie napisanego klienta.
