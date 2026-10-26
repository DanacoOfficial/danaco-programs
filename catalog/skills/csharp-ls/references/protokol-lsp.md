---
skill: csharp-ls
danaco-id: danaco-id-0677
program: csharp-ls
plik: references/protokol-lsp.md
temat: "Protokół LSP z csharp-ls: ramki, kolejność wiadomości, zapytania, możliwości serwera i zachowanie przy ładowaniu"
---

# Protokół LSP z csharp-ls

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własnego klienta LSP albo musisz zrozumieć surowy ruch z `--rpclog`, a skrypt paczki nie pokrywa Twojego zapytania.

## Spis treści

1. Ramki
2. Kolejność wiadomości
3. Zapytania
4. Żądania serwera do klienta
5. Wczytywanie projektu
6. Zamykanie

## 1. Ramki

Każda wiadomość to nagłówek `Content-Length: N\r\n\r\n` i N bajtów JSON-RPC 2.0 w UTF-8. Odpowiedź ma to
samo `id` co żądanie; powiadomienie nie ma `id`. Długość liczysz w bajtach, nie w znakach — polskie
litery w tekście pliku zmieniają ją.

## 2. Kolejność wiadomości

1. `initialize` (żądanie) z `processId`, `rootUri` katalogu projektu, `capabilities`, `workspaceFolders`.
2. `initialized` (powiadomienie).
3. `textDocument/didOpen` z pełnym tekstem pliku, `languageId: "csharp"`, `version: 1`.
4. Zapytania i odbiór `textDocument/publishDiagnostics` (powiadomienia asynchroniczne).
5. `shutdown` i `exit`.

Odpowiedź na `initialize` zawiera możliwości serwera: definicję, odwołania, podpowiedź, symbole
dokumentu, zmianę nazwy, akcje kodu, tokeny semantyczne, hierarchię wywołań i formatowanie dokumentu.

## 3. Zapytania

| Metoda | Parametry | Wynik |
|---|---|---|
| `textDocument/definition` | `textDocument.uri`, `position` | lokalizacja lub lista lokalizacji |
| `textDocument/references` | j.w. oraz `context.includeDeclaration` | lista lokalizacji (z deklaracją, gdy `true`) |
| `textDocument/hover` | `textDocument.uri`, `position` | `contents` w Markdown z sygnaturą |
| `textDocument/documentSymbol` | `textDocument.uri` | drzewo symboli pliku |
| `textDocument/rename` | `position`, `newName` | `WorkspaceEdit` z zmianami we wszystkich plikach |
| `textDocument/codeAction` | `range`, `context.diagnostics` | dostępne poprawki |
| `workspace/symbol` | `query` | symbole z całego rozwiązania |

`position` ma pola `line` i `character` liczone od zera. Lokalizacja zawiera `uri` oraz `range`
(początek i koniec); numer wiersza do wyświetlenia to `range.start.line + 1`.

## 4. Żądania serwera do klienta

Serwer wysyła własne żądania (z `id` i `method`), na przykład `workspace/configuration` i
`client/registerCapability`. Klient musi odpowiedzieć obiektem z tym samym `id` i polem `result`
(`null` wystarcza). Brak odpowiedzi blokuje część funkcji serwera.

## 5. Wczytywanie projektu

Po `didOpen` serwer ładuje projekt w tle: wypisuje przez `window/logMessage` kolejne kroki
(„attempting to find and load solution”, „looking for .csproj/fsproj files”, „loading project …”).
Zapytania wysłane w tym czasie zwracają `null` lub pustą listę. Kryterium gotowości to pierwsza
niepusta odpowiedź na `definition` albo pierwsza notyfikacja `publishDiagnostics`.

## 6. Zamykanie

Wyślij `shutdown`, poczekaj na odpowiedź, wyślij `exit`. Serwer kończy się z kodem 0. Proces, który
uruchomiłeś, możesz dodatkowo zakończyć po jego numerze; nie używaj `pkill -f` ze wzorcem nazwy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csharp-ls` · danaco-id-0677 · plik `references/protokol-lsp.md`
