---
name: marksman
description: "Serwer języka (LSP) dla dokumentacji Markdown: zerwane odnośniki do plików i wiki-linki ([[strona]]) jako diagnostyka, przejście do nagłówka z odnośnika, wszystkie odwołania do sekcji, spis nagłówków dokumentu, podpowiedzi plików i kotwic; komunikacja JSON-RPC po stdio (marksman server). Używaj zawsze, gdy edytor albo agent z klientem LSP pracuje na wieloplikowej dokumentacji Markdown, gdy pada „znajdź martwe odnośniki między plikami .md”, „kto linkuje do tej sekcji”, „spis nagłówków dokumentacji”, „skonfiguruj LSP dla Markdown”. Styl Markdown sprawdza markdownlint-cli2, zewnętrzne adresy URL lychee, język vale."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/marksman, binarka .NET), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0782
  program: marksman
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2026-02-08"
---

# marksman

Serwer LSP, który traktuje katalog dokumentacji jak projekt: indeksuje nagłówki wszystkich
plików `.md`, rozwiązuje odnośniki do plików z kotwicą sekcji (`plik.md#sekcja`) i wiki-linki (`[[plik]]`) i zgłasza te,
które prowadzą donikąd. Nie ma trybu „sprawdź i zakończ” — każde użycie to sesja LSP.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `2026-02-08` (`--version`) |
| start | `marksman server` (stdio); bez podpolecenia wypisuje pomoc |
| obszar roboczy | katalog z `.marksman.toml` albo `.git` — **bez niego żadnej diagnostyki** |
| dziennik | `[INF]` na stderr — nie mieszaj stderr ze strumieniem LSP |

Kiedy co innego: styl i formatowanie Markdown — `markdownlint-cli2`; zewnętrzne adresy URL —
`lychee`; język i terminologia — `vale`; Bash i YAML — `bash-language-server`,
`yaml-language-server`.

## Przepisy

Dokumentację próbną (dwa pliki, poprawne i zerwane odnośniki) tworzy
`scripts/dokumentacja-proba.sh`; sesję LSP prowadzi `scripts/lsp-sesja.py` (diagnostyka jako
`plik:wiersz:kolumna: poziom [źródło:kod] komunikat`, kod 1 przy błędzie, żądania przez
`--zadanie METODA:PLIK[:WIERSZ:KOLUMNA]`, pozycje od 1).

### Zerwane odnośniki w dokumentacji

```bash przepis
bash "$SKILL_DIR/scripts/dokumentacja-proba.sh" >/dev/null
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 8 --jezyk markdown README.md konfiguracja.md -- marksman server || echo "kod=$?"
# oczekiwane: README.md:6:29: błąd [Marksman:2] Link to non-existent document 'nieistniejacy'
# oczekiwane: README.md:5:53: ostrzeżenie [Marksman:2] Link to non-existent document 'nie-ma.md'
# oczekiwane: kod=1
```

Zerwany wiki-link jest błędem, zerwany odnośnik do pliku — ostrzeżeniem. Odnośnik do istniejącego
pliku z nieistniejącą kotwicą sekcji nie jest zgłaszany — sekcje sprawdzaj przez `definition`.

### Bez znacznika obszaru roboczego — cisza

```bash przepis
bash "$SKILL_DIR/scripts/dokumentacja-proba.sh" --bez-znacznika >/dev/null
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 6 --jezyk markdown README.md konfiguracja.md -- marksman server && echo "brak diagnostyki kod=0"
# oczekiwane: brak diagnostyki kod=0
```

Bez `.marksman.toml` ani repozytorium git ten sam zestaw plików daje zero zgłoszeń — „cisza” nie
oznacza poprawnej dokumentacji. Przed kontrolą załóż pusty `.marksman.toml` w katalogu głównym
dokumentacji.

### Nawigacja: sekcja docelowa, odwołania, spis nagłówków

```bash przepis
bash "$SKILL_DIR/scripts/dokumentacja-proba.sh" >/dev/null
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 8 --jezyk markdown --zadanie definition:README.md:5:12 --zadanie references:konfiguracja.md:3:5 --zadanie documentSymbol:README.md README.md konfiguracja.md -- marksman server || true
# oczekiwane: konfiguracja.md", "range": {"start": {"line": 2, "character": 0}
# oczekiwane: README.md", "range": {"start": {"line": 4, "character": 7}
# oczekiwane: "name": "H2: Instalacja"
```

`definition` z odnośnika prowadzi do nagłówka `## Ustawienia` (wiersz 3, w LSP liczony od 0),
`references` z nagłówka pokazuje wszystkie miejsca, które do niego linkują — przed zmianą tytułu
sekcji wiesz, co poprawić.

## Konfiguracja

`.marksman.toml` w katalogu głównym dokumentacji wyznacza obszar roboczy — pusty plik wystarczy
i tak go używaj w przepisach. W edytorze: polecenie serwera `marksman server`, język `markdown`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| żadnej diagnostyki | brak `.marksman.toml` i `.git` | pusty `.marksman.toml` w katalogu głównym |
| proces wisi | brak sesji LSP albo `timeout` | klient z sesją, `timeout N` |
| klient dostaje śmieci | stderr (`[INF]`) zmieszany ze stdout | stderr osobno albo do `/dev/null` |
| zerwana kotwica nie jest zgłaszana | marksman sprawdza istnienie pliku, nie każdej sekcji | `definition` na odnośniku, `markdownlint-cli2` (MD051) |
| odnośniki do plików spoza katalogu nie działają | granica obszaru roboczego | `.marksman.toml` wyżej, w katalogu wspólnym |

## Pliki paczki

- `scripts/lsp-sesja.py` — uruchom, gdy trzeba sprawdzić dokumentację przez serwer albo zadać mu
  żądanie (definicja, odwołania, nagłówki) bez edytora.
- `scripts/dokumentacja-proba.sh` — uruchom w pustym katalogu, gdy potrzebujesz dokumentacji do
  prób; `--bez-znacznika` pomija `.marksman.toml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `marksman` · danaco-id-0782 · plik `SKILL.md`
