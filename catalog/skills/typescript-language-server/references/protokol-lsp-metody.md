---
skill: typescript-language-server
danaco-id: danaco-id-0903
program: typescript-language-server
plik: references/protokol-lsp-metody.md
temat: "Żądania LSP, initializationOptions typescript-language-server i ramkowanie wiadomości"
---

# Metody LSP i opcje inicjalizacji

## Kiedy czytać ten plik

Sięgnij tu, gdy piszesz własnego klienta LSP albo konfigurujesz narzędzie agentowe, potrzebujesz
metody spoza `scripts/lsp-klient.py` (`documentSymbol`, `workspace/symbol`) albo opcji
`initializationOptions` serwera.

## Rodzaje wiadomości

LSP to JSON-RPC 2.0 przez stdio. **Żądanie** ma `id` i czeka na **odpowiedź** z tym samym `id`
(`result` albo `error`); **notyfikacja** nie ma `id` (`initialized`, `didOpen`, `publishDiagnostics`).
Każdą wiadomość poprzedza `Content-Length: <bajty>\r\n\r\n`.

## Najważniejsze metody

```json
{"jsonrpc": "2.0", "id": 4, "method": "textDocument/definition",
 "params": {"textDocument": {"uri": "file:///projekt/src/main.ts"}, "position": {"line": 1, "character": 11}}}
```

```json
{"jsonrpc": "2.0", "id": 5, "method": "textDocument/references",
 "params": {"textDocument": {"uri": "file:///projekt/src/vat.ts"}, "position": {"line": 0, "character": 16},
            "context": {"includeDeclaration": true}}}
```

```json
{"jsonrpc": "2.0", "id": 6, "method": "textDocument/rename",
 "params": {"textDocument": {"uri": "file:///projekt/src/vat.ts"}, "position": {"line": 0, "character": 16},
            "newName": "obliczBrutto"}}
```

| Metoda | Zwraca |
|---|---|
| `textDocument/definition` | lokalizacja (uri + zakres) definicji |
| `textDocument/references` | wszystkie użycia w projekcie, rozwiązane semantycznie |
| `textDocument/hover` | sygnatura typu i dokumentacja |
| `textDocument/rename` | `WorkspaceEdit`: uri → lista edycji tekstu |
| `textDocument/completion` | kandydaci uzupełnienia w pozycji |
| `textDocument/documentSymbol` | struktura symboli pliku |
| `workspace/symbol` | symbole całego projektu po fragmencie nazwy |
| `textDocument/publishDiagnostics` | notyfikacja serwera z błędami po `didOpen` i zmianach |

Zamknięcie sesji: żądanie `shutdown`, potem notyfikacja `exit` — tsserver zwalnia pamięć modelu.

## `initializationOptions` typescript-language-server

```json
{
  "initializationOptions": {
    "tsserver": {
      "path": "/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js",
      "logDirectory": "/sciezka/tsserver-logi",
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

`tsserver.path` jest na tym serwerze wymagany, gdy projekt nie ma własnego `typescript` ≤6.
`maxTsServerMemory` (MB) ogranicza pamięć tsservera przy dużych monorepo na wspólnym serwerze.
Logi tsservera kieruj do `$TMPDIR` albo katalogu projektu.

## Ramkowanie w UTF-8

Długość w nagłówku to liczba bajtów po zakodowaniu, nie liczba znaków:

```python
tresc = json.dumps(obiekt, ensure_ascii=False).encode("utf-8")
naglowek = f"Content-Length: {len(tresc)}\r\n\r\n".encode("ascii")
```

Liczenie znaków przy polskich literach w kodzie (każda to 2 bajty) przesuwa granice kolejnych
wiadomości: serwer czeka na brakujące bajty albo zgłasza błąd JSON.

## Własny klient czy gotowe narzędzie

Ręczna sesja jest dobra do diagnozy („czy LSP działa dla tego projektu”) i pojedynczych zapytań.
Do stałej nawigacji agentowej po dużym kodzie wygodniejsze są indeksy (`scip-typescript` + `scip`,
`zoekt`) albo narzędzie agentowe z wbudowanym klientem LSP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typescript-language-server` · danaco-id-0903 · plik `references/protokol-lsp-metody.md`
