---
name: extract-msg
description: "Odczytuje wiadomości Outlook .msg (extract-msg 0.56): treść, nagłówki, nadawcę, odbiorców Do, DW i UDW, datę i załączniki, zapisuje je do plików tekstowych, JSON albo HTML. Używaj zawsze, gdy zadanie brzmi: otwórz plik .msg od klienta, wyciągnij załączniki z wiadomości Outlooka, przeczytaj treść maila zapisanego jako .msg, zrób zestawienie wielu wiadomości .msg, także gdy użytkownik nie wymienia extract_msg. Pliki .eml czyta moduł email Pythona albo markitdown, archiwa .pst — readpst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0401
  program: extract_msg
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.56.1"
---

# extract_msg

Plik `.msg` to kontener OLE Outlooka. Program tylko czyta — nie tworzy ani nie zmienia wiadomości.
Pola bywają zapisane z dopełnieniem znakami NUL, a odbiorcy powtarzają się, więc do dalszej pracy
bierz dane przez skrypt z paczki, nie z surowego wyjścia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `extract_msg` → nakładka w `/danaco-nexus/danaco-programs/bin` → środowisko `python-biuro` |
| wersja | extract-msg 0.56.1 (`python-biuro -c "import importlib.metadata as m; print(m.version('extract-msg'))"`) |
| biblioteka | `python-biuro -c "import extract_msg"` |
| PDF z treści | `--pdf` wymaga wkhtmltopdf, którego na serwerze nie ma — zapisz `--html` i złóż PDF `weasyprint` |

## Przepisy

### Treść na ekran i do katalogu nazwanego od pliku

```bash przepis
cp "$SKILL_DIR/assets/wiele-odbiorcow.msg" wiad.msg
extract_msg --dump-stdout wiad.msg | head -1
extract_msg --use-filename --out wynik wiad.msg
find wynik -type f
# oczekiwane: Test email body.
# oczekiwane: wynik/wiad/message.txt
```

Bez `--use-filename` katalog dostaje nazwę od daty i tematu, np. `00-00-00_0000 Test multiple To
recipient` — ucięty temat, spacje, a data bywa zerami nawet przy wiadomości z datą. Przy wielu
plikach zawsze `--use-filename`.

### JSON z nagłówkami i treścią

```bash przepis
cp "$SKILL_DIR/assets/wiele-odbiorcow.msg" wiad.msg
extract_msg --json --use-filename --out j wiad.msg
python-biuro -c "
import json; d = json.load(open('j/wiad/message.json'))
print(d['from']); print(repr(d['subject'][-3:]))"
# oczekiwane: Bob Sender <bob@example.com>
# oczekiwane: '\x00\x00\x00'
```

Pola `subject` i `body` z `--json` zawierają tu końcowe znaki NUL, a `to` pochodzi z nagłówka
i pokazuje tylko część odbiorców. Do porównań i raportów używaj skryptu niżej.

### Czyste podsumowanie: odbiorcy Do, DW, UDW bez powtórzeń

```bash przepis
cp "$SKILL_DIR/assets/wiele-odbiorcow.msg" wiad.msg
python-biuro "$SKILL_DIR/scripts/msg_do_json.py" wiad.msg --zalaczniki zal
# oczekiwane: "temat": "Test: multiple To recipients"
# oczekiwane: "do": ["alice@example.com", "carol@example.com"], "dw": ["dave@example.com"]
```

Próbka ma pięć wpisów odbiorców dla trzech osób; skrypt usuwa NUL, deduplikuje i dzieli według
typu (1 Do, 2 DW, 3 UDW). Z `--zalaczniki` zapisuje załączniki do `zal/<nazwa pliku>/`. Wynik to
jeden obiekt JSON na wiersz — wiele plików `.msg` od razu nadaje się do `jq -s`.

### Uszkodzony albo nie-Outlookowy plik

```bash przepis
printf 'To nie jest plik Outlooka\n' > zly.msg
python-biuro "$SKILL_DIR/scripts/msg_do_json.py" zly.msg 2>&1 || echo "kod=$?"
# oczekiwane: zly.msg: nie można odczytać: not an OLE2 structured storage file
# oczekiwane: kod=1
```

## W Pythonie

```python
import extract_msg
with extract_msg.openMsg("wiadomosc.msg") as m:
    print(m.subject, m.sender, m.date)          # date: datetime ze strefą albo None
    html = m.htmlBody                           # bytes albo None
    for a in m.attachments:
        a.save(customPath="zalaczniki")         # załącznik osadzony .msg to zagnieżdżona wiadomość
```

## Opcje warte znajomości

| Opcja | Działanie |
|---|---|
| `--attachments-only` | tylko załączniki; z `--no-folders` wszystkie płasko w `--out` |
| `--html` / `--rtf` / `--raw` | treść w danym formacie; błąd, gdy wiadomość go nie ma — dodaj `--allow-fallback` |
| `--skip-embedded` / `--extract-embedded` | pomija osadzone `.msg` albo zapisuje je jako pliki `.msg` |
| `--save-header` | nagłówki w osobnym pliku |
| `--zip plik.zip` | wynik do archiwum |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| katalogi `00-00-00_0000 …` | nazwa od daty i tematu | `--use-filename` |
| `\x00` w temacie lub treści | dopełnienie pól w pliku | `scripts/msg_do_json.py` albo `.replace("\x00", "")` |
| ten sam odbiorca kilka razy | powtórzone wpisy odbiorców | deduplikacja (skrypt) |
| błąd przy `--pdf` | brak wkhtmltopdf | `--html`, potem `weasyprint` |
| błąd przy `.eml` | to inny format (MIME) | moduł `email` Pythona albo `markitdown` |

Dane osobowe z poczty trzymaj w katalogu zadania, nie w `~`, i usuń po pracy.

## Pliki paczki

- `scripts/msg_do_json.py` — sięgnij, gdy potrzebujesz czystych pól, listy odbiorców według typu,
  zestawienia wielu wiadomości albo zapisu załączników; uruchamiaj przez `python-biuro`.
- `assets/wiele-odbiorcow.msg` — próbka z repozytorium msg-extractor (pięć wpisów odbiorców,
  pola z NUL) do przepisów i szybkiej kontroli programu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `extract-msg` · danaco-id-0401 · plik `SKILL.md`
