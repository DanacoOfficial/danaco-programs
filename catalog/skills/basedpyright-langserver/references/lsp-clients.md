---
skill: basedpyright-langserver
danaco-id: danaco-id-0635
program: basedpyright-langserver
plik: references/lsp-clients.md
temat: "Podłączenie basedpyright-langserver w edytorach i własnym kliencie, kolejność komunikatów LSP"
---

# Klienci LSP i przebieg sesji

## Kiedy czytać ten plik

Czytaj, gdy podłączasz serwer w edytorze, piszesz własnego klienta (agent, skrypt) albo diagnozujesz,
dlaczego klient nie dostaje diagnostyki lub odpowiedzi.

## Przebieg sesji

| Krok | Kierunek | Komunikat | Uwagi |
|---|---|---|---|
| 1 | klient → serwer | `initialize` (żądanie) | `rootUri`, **`workspaceFolders`**, `capabilities` klienta |
| 2 | serwer → klient | odpowiedź `initialize` | `capabilities` serwera, `serverInfo` (`basedpyright 1.40.1`) |
| 3 | klient → serwer | `initialized` (powiadomienie) | od tej chwili serwer analizuje projekt |
| 4 | serwer → klient | `workspace/configuration` (żądanie) | tylko gdy klient zadeklarował `workspace.configuration`; sekcje `python`, `basedpyright`, `pyright`; odpowiedź `null` = ustawienia z pliku projektu |
| 5 | klient → serwer | `textDocument/didOpen` | pełny tekst pliku |
| 6 | serwer → klient | `textDocument/publishDiagnostics` | powiadomienie z listą diagnostyk (waga 1 błąd, 2 ostrzeżenie, 3 informacja, 4 podpowiedź) |
| 7 | klient → serwer | `textDocument/hover`, `definition`, `references`, `rename`… | pozycje od 0 |
| 8 | klient → serwer | `textDocument/didChange` | po edycji; serwer publikuje nową diagnostykę |
| 9 | klient → serwer | `shutdown`, potem `exit` | bez `exit` proces nie kończy się |

Ramka: `Content-Length: N\r\n\r\n` + N bajtów UTF-8 z JSON. Długość liczona w bajtach, nie znakach —
polskie litery w kodzie zajmują po dwa bajty.

## Neovim (nvim-lspconfig)

```lua
vim.lsp.config("basedpyright", {
  cmd = { "basedpyright-langserver", "--stdio" },
  root_markers = { "pyrightconfig.json", "pyproject.toml", ".git" },
})
vim.lsp.enable("basedpyright")
```

Ustawienia trzymaj w `pyrightconfig.json` projektu; `settings = { basedpyright = { analysis = … } }`
w edytorze nadpisuje je tylko u jednej osoby.

## Helix (`languages.toml`)

```toml
[language-server.basedpyright]
command = "basedpyright-langserver"
args = ["--stdio"]

[[language]]
name = "python"
language-servers = ["basedpyright", "ruff"]
```

`ruff server` obok basedpyright daje lint i formatowanie; typy zostają przy basedpyright.

## Własny klient (agent, skrypt)

`scripts/lsp-sesja.py` z tej paczki to gotowy, minimalny klient: jeden plik, opcjonalnie jedna
pozycja. Przy dłuższej pracy trzymaj jeden proces serwera i wysyłaj `didChange` zamiast startować
serwer od nowa — start i analiza projektu to około sekundy na małym projekcie, na dużym dłużej.

Zasady, które oszczędzają czas przy pisaniu klienta:

- Czytaj stdout serwera w osobnym wątku albo pętli blokującej; `select` na buforowanym strumieniu
  Pythona gubi komunikaty już wczytane do bufora.
- Odróżniaj odpowiedź (ma `id`, nie ma `method`) od żądania serwera (ma `id` i `method`) i od
  powiadomienia (ma `method`, nie ma `id`).
- Odwołania (`textDocument/references`) z `context.includeDeclaration: true` obejmują deklarację,
  import i wszystkie użycia w folderze roboczym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basedpyright-langserver` · danaco-id-0635 · plik `references/lsp-clients.md`
