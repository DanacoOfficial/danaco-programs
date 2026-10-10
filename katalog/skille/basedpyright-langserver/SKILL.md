---
name: basedpyright-langserver
description: "Serwer języka (LSP) dla Pythona z silnikiem basedpyright 1.40.1: diagnostyka typów na bieżąco, hover z sygnaturą, przejście do definicji, odwołania w całym projekcie, zmiana nazwy, podpowiedzi, inlay hints, hierarchia wywołań; transport --stdio, --node-ipc albo --socket. Używaj zawsze, gdy edytor, agent albo skrypt ma rozmawiać z Pythonem przez LSP, gdy pada „skonfiguruj LSP dla Pythona”, „gdzie jest używana ta funkcja”, „przejdź do definicji”, „zasięg zmiany nazwy symbolu”, „pyright-langserver”, „Neovim albo Helix z pyright”, także gdy użytkownik nie wymienia programu z nazwy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0635
  program: basedpyright-langserver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.40.1"
---

# basedpyright-langserver

Serwer LSP z pakietu basedpyright: ten sam analizator co `basedpyright` w wierszu poleceń, ale
działający jako proces rozmawiający JSON-RPC z edytorem albo agentem. Trzyma projekt w pamięci, więc
po otwarciu pliku diagnostyka, definicje i odwołania przychodzą w ułamku sekundy.

## 1. Kiedy serwer LSP, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| edytor (Neovim, Helix, VS Code-podobne), agent z klientem LSP | `basedpyright-langserver --stdio` |
| jednorazowa kontrola typów projektu, hak, CI | `basedpyright` (wiersz poleceń) |
| gdzie jest używany symbol, definicja, typ w miejscu kursora — ze skryptu | `scripts/lsp-sesja.py` z tej paczki |
| tekstowe wyszukiwanie wystąpień nazwy | `rg` (nie rozróżnia zasięgu ani typów) |
| zależności między modułami całego projektu | `ruff analyze graph` |
| bardzo duże repozytorium, szybszy serwer | `pyrefly lsp` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/basedpyright-langserver` → `kod/node/lib/node_modules/basedpyright/langserver.index.js` |
| wersja | `serverInfo` z odpowiedzi `initialize`: `basedpyright 1.40.1` |
| alias | `pyright-langserver` — ten sam plik (to nie serwer pyright Microsoftu) |
| transport | `--stdio`, `--node-ipc`, `--socket=PORT`; bez nich proces kończy się błędem, także z `--help` (kod 1) |
| konfiguracja | `pyrightconfig.json` albo `[tool.basedpyright]` w katalogu przekazanym jako folder roboczy |

Możliwości zgłaszane w `initialize`: `hoverProvider`, `definitionProvider`, `declarationProvider`,
`typeDefinitionProvider`, `implementationProvider`, `referencesProvider`, `renameProvider`,
`completionProvider`, `signatureHelpProvider`, `documentSymbolProvider`, `workspaceSymbolProvider`,
`codeActionProvider`, `callHierarchyProvider`, `inlayHintProvider`, `semanticTokensProvider`,
`documentHighlightProvider`, `executeCommandProvider`.

## 3. Zasady pracy

1. Przekaż w `initialize` także `workspaceFolders`, nie tylko `rootUri`. Sprawdzone: z samym
   `rootUri` serwer pominął `pyrightconfig.json` (`typeCheckingMode = "standard"`) i zgłosił 7
   ostrzeżeń trybu `recommended`; z `workspaceFolders` — 1 podpowiedź (`hint`).
2. Pozycje w LSP liczą się od 0 (wiersz i znak). Skrypt z paczki przyjmuje numerację od 1, jak edytor.
3. Diagnostyka przychodzi jako powiadomienie `textDocument/publishDiagnostics` po `didOpen`,
   nie jako odpowiedź na żądanie. Klient musi czytać strumień do skutku.
4. Odpowiadaj na żądania serwera (`workspace/configuration`, `client/registerCapability`), jeśli je
   zadeklarowałeś w `capabilities` — inaczej serwer czeka.
5. Ustawienia trzymaj w pliku projektu (ten sam plik czyta CLI), a nie w ustawieniach edytora —
   wtedy edytor, agent i CI widzą te same zgłoszenia.
6. Na koniec `shutdown`, potem powiadomienie `exit`. Proces bez `exit` zostaje w tle.

## 4. Przepisy

### Przepis 1: diagnostyka pliku przez LSP

```bash przepis
echo '{"typeCheckingMode": "standard"}' > pyrightconfig.json
printf 'def brutto(netto: float, vat: float = 0.23) -> float:\n    return netto * (1 + vat)\n\n\nsuma: str = brutto(100)\nprint(brutto(50))\n' > ceny.py
python3 "$SKILL_DIR/scripts/lsp-sesja.py" ceny.py
# oczekiwane: serwer: basedpyright 1.40.1
# oczekiwane: diagnostyka: 5:13 error reportAssignmentType
# oczekiwane: diagnostyk: 1
```

Skrypt uruchamia serwer z `--stdio`, wysyła `initialize` z katalogiem bieżącym jako folderem
roboczym, otwiera plik i wypisuje opublikowaną diagnostykę (wiersz:kolumna od 1, waga, reguła).

### Przepis 2: definicja i odwołania w całym projekcie

```bash przepis
echo '{"typeCheckingMode": "standard"}' > pyrightconfig.json
printf 'def brutto(netto: float) -> float:\n    return netto * 1.23\n' > ceny.py
printf 'from ceny import brutto\n\nx = brutto(10)\ny = brutto(20)\n' > raport.py
python3 "$SKILL_DIR/scripts/lsp-sesja.py" raport.py 3:5
# oczekiwane: hover: (function) def brutto(netto: float) -> float
# oczekiwane: definicja: ceny.py:1
# oczekiwane: odwołania: 4 (ceny.py:1, raport.py:1, raport.py:3, raport.py:4)
```

Odwołania obejmują deklarację, import i wywołania we wszystkich plikach folderu roboczego. To pewniejszy
zasięg zmiany niż `rg brutto`, które trafi też w komentarze i inne symbole o tej nazwie.

### Przepis 3: konfiguracja projektu zmienia diagnostykę

```bash przepis
printf 'def f(a, b):\n    return a\n' > m.py
echo '{"typeCheckingMode": "standard"}' > pyrightconfig.json
python3 "$SKILL_DIR/scripts/lsp-sesja.py" m.py | tail -1
echo '{"typeCheckingMode": "strict"}' > pyrightconfig.json
python3 "$SKILL_DIR/scripts/lsp-sesja.py" m.py | tail -1
# oczekiwane: diagnostyk: 1
# oczekiwane: diagnostyk: 7
```

W `standard` zostaje tylko podpowiedź `reportUnusedParameter` (poziom `hint`, CLI jej nie pokazuje);
`strict` dokłada błędy o nieznanych typach i brakujących adnotacjach.

### Przepis 4: surowa wymiana initialize (ramka Content-Length)

```bash przepis
m='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,"capabilities":{}}}'
{ printf 'Content-Length: %d\r\n\r\n%s' ${#m} "$m"; sleep 4; } | timeout 9 basedpyright-langserver --stdio | grep -o '"[a-zA-Z]*Provider"' | sort -u | tr '\n' ' ' || true
# oczekiwane: "renameProvider"
# oczekiwane: "inlayHintProvider"
```

Każdy komunikat to nagłówek `Content-Length: N`, pusty wiersz i N bajtów JSON. `sleep` trzyma
otwarte wejście, a `timeout` kończy serwer, który bez `exit` działałby dalej.

### Przepis 5: błąd uruchomienia bez transportu i alias

```bash przepis
{ basedpyright-langserver 2>&1 || true; } | head -1
echo '{}' > pyrightconfig.json && printf 'x = 1\n' > a.py
LSP_SERWER=pyright-langserver python3 "$SKILL_DIR/scripts/lsp-sesja.py" a.py | head -1
# oczekiwane: Connection input stream is not set
# oczekiwane: serwer: basedpyright 1.40.1
```

`pyright-langserver` przedstawia się jako basedpyright — to ten sam plik. Zmienna `LSP_SERWER`
skryptu pozwala podstawić inny serwer zgodny z pyright.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Connection input stream is not set` | brak opcji transportu | `--stdio` (albo `--node-ipc`, `--socket=PORT`) |
| ustawienia z `pyrightconfig.json` nie działają w edytorze | klient wysłał tylko `rootUri` | dodaj `workspaceFolders` w `initialize` |
| odwołania tylko z otwartego pliku | brak folderu roboczego | `workspaceFolders` z katalogiem projektu |
| klient wisi po `initialize` | serwer czeka na odpowiedź na `workspace/configuration` | odpowiadaj na żądania albo nie deklaruj tej możliwości |
| zgłoszenia przesunięte o wiersz | LSP liczy od 0 | dodaj 1 przy wyświetlaniu |
| inne zgłoszenia niż w CI | edytor ma własne ustawienia `basedpyright.analysis` | trzymaj ustawienia w pliku projektu |
| proces zostaje po zamknięciu klienta | brak `shutdown` i `exit` | wyślij oba albo zabij proces |
| `reportMissingImports` dla pakietów projektu | serwer nie zna środowiska | `venvPath`/`venv` w `pyrightconfig.json` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/lsp-sesja.py` | jedna sesja LSP ze skryptu: diagnostyka pliku, hover, definicja i odwołania symbolu (`python3 "$SKILL_DIR/scripts/lsp-sesja.py" PLIK [WIERSZ:KOLUMNA]`) |
| `references/klienci-lsp.md` | podłączenie serwera w Neovim, Helix i kliencie własnym, kolejność komunikatów protokołu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basedpyright-langserver` · danaco-id-0635 · plik `SKILL.md`
