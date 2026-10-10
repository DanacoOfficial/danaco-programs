---
name: unoserver
description: "unoserver 3.7 uruchamia LibreOffice 26.2 jako usługę konwersji na czas pracy (XML-RPC na wybranym porcie), dzięki czemu każda konwersja przez unoconvert trwa ułamek sekundy zamiast startu soffice; obsługuje własny profil, limit czasu konwersji, zatrzymanie po N żądaniach i plik PID. Używaj zawsze, gdy trzeba skonwertować serię dokumentów biurowych (DOCX, PPTX, XLSX, ODT, RTF) do PDF, PDF/A, PDF/UA albo między formatami, gdy konwersje idą w pętli skryptu, albo gdy trzeba uruchomić i bezpiecznie zatrzymać serwer LibreOffice. Pojedynczy plik skonwertuje soffice --headless, a samo zlecenie konwersji to unoconvert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0467
  program: unoserver
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.7"
---

# unoserver

Serwer startuje raz (5–8 s), potem każda konwersja przez `unoconvert` trwa ok. 0,2 s. Uruchamiaj
własny serwer na wolnych portach z własnym profilem i zatrzymuj go po pracy — inne konta
i agenci też używają LibreOffice.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `unoserver` → środowisko `dokumenty/unoserver/srodowisko` z `--executable /usr/lib/libreoffice/program/soffice` |
| wersje | unoserver 3.7, LibreOffice 26.2.6.3 |
| klient | `unoconvert --port PORT …` (osobny program) |
| kroje zamienne | Carlito (Calibri), Caladea (Cambria), Liberation (Arial, Times New Roman, Courier New) |

Kiedy co innego: jeden plik — `soffice --headless --convert-to pdf plik.docx`; dokument z szablonu
i danych — `carbone-render`; Markdown do DOCX lub PDF — `pandoc`; PDF do edytowalnego dokumentu —
nie LibreOffice (`docling`, `pdftotext`).

## Opcje

| Opcja | Działanie |
|---|---|
| `--interface 127.0.0.1`, `--port P` | adres i port XML-RPC dla `unoconvert` |
| `--uno-port P2` | port wewnętrzny LibreOffice (inny niż `--port`) |
| `--user-installation KATALOG` | własny profil LibreOffice — ścieżka bezwzględna, bez `file://` |
| `--libreoffice-pid-file PLIK` | PID procesu LibreOffice (do zatrzymania) |
| `--conversion-timeout S` | zabija LibreOffice, gdy konwersja trwa dłużej |
| `--stop-after N` | kończy pracę po N żądaniach |
| `-f PLIK`, `--quiet` | dziennik |

## Przepisy

### Start na wolnych portach, konwersja, zatrzymanie

```bash przepis
P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start serwer)
printf 'Umowa\n\nZażółć gęślą jaźń.\n' > umowa.txt
timeout 60 unoconvert --quiet --port "$P" --convert-to pdf umowa.txt umowa.pdf
pdftotext umowa.pdf - | head -1
sh $SKILL_DIR/scripts/serwer-uno.sh stop serwer
ss -ltn | grep -c "127.0.0.1:$P " || true
# oczekiwane: Umowa
# oczekiwane: zatrzymany
# oczekiwane: 0
# limit: 300
```

Skrypt wybiera dwa wolne porty, trzyma profil w `serwer/profil`, czeka na faktyczną gotowość
(wpis `Server PID` w dzienniku i otwarty port) i zapisuje PID-y. Zatrzymanie: SIGTERM dla
unoserver, a po 10 s SIGKILL dla procesu LibreOffice — `oosplash` potrafi zawisnąć z martwym
`soffice.bin` i wtedy unoserver czeka bez końca.

### Seria konwersji jednym serwerem

```bash przepis
P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start serwer)
mkdir -p we wy; for i in 1 2 3 4 5; do printf 'Dokument %s\n' $i > we/d$i.txt; done
for f in we/*.txt; do timeout 60 unoconvert --quiet --port "$P" --convert-to pdf "$f" "wy/$(basename "${f%.txt}").pdf" || echo "BŁĄD: $f"; done
ls wy | wc -l
sh $SKILL_DIR/scripts/serwer-uno.sh stop serwer
# oczekiwane: 5
# oczekiwane: zatrzymany
# limit: 300
```

Wysyłaj konwersje kolejno — serwer i tak je szereguje, a równoległe żądania do jednego serwera
są wolniejsze. Większą przepustowość dają dwa lub trzy serwery z osobnymi katalogami (każdy
`serwer-uno.sh start serwer-N`).

### Ścieżka profilu i brak serwera

```bash przepis
timeout 20 unoserver --port 1 --uno-port 2 --user-installation profil-wzgledny > l.txt 2>&1 || true
grep -o "relative paths can't be expressed as file URIs" l.txt
timeout 10 unoconvert --quiet --port 1 umowa.txt x.pdf > /dev/null 2>&1 || echo kod=$?
# oczekiwane: relative paths can't be expressed as file URIs
# oczekiwane: kod=124
```

Profil podawaj ścieżką bezwzględną. `unoconvert` bez działającego serwera nie zgłasza błędu, tylko
ponawia połączenie — zawsze wołaj go z `timeout` (kod 124 oznacza brak serwera albo zły port).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValueError: relative paths can't be expressed as file URIs` | względna ścieżka profilu | ścieżka bezwzględna |
| `unoconvert` wisi | serwer jeszcze startuje albo inny port | czekanie na gotowość, `timeout` |
| port zajęty | domyślne 2003/2002 albo serwer innego konta | wolne porty (skrypt) |
| po pracy działa `oosplash`/`soffice.bin` | serwer nie zatrzymany albo `oosplash` zawisł | `serwer-uno.sh stop` |
| `pkill -f port` zabija własną powłokę | wzorzec trafia w wiersz polecenia | zatrzymanie po PID |

## Pliki paczki

- `scripts/serwer-uno.sh` — start na wolnych portach z gotowością i zatrzymanie po PID; używaj zawsze zamiast ręcznego `unoserver &`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unoserver` · danaco-id-0467 · plik `SKILL.md`
