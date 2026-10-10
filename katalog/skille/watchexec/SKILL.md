---
name: watchexec
description: "Uruchamia polecenie przy każdej zmianie plików w obserwowanych katalogach: filtr rozszerzeń (-e) i wzorców, pomijanie plików z .gitignore, restart długo działającego procesu (-r, serwer deweloperski), opóźnienie startu do pierwszej zmiany (--postpone), kolejkowanie zmian w czasie pracy polecenia, przekazanie ścieżek zmienionych plików do polecenia (--emit-events-to), tryb odpytywania (--poll). Używaj zawsze, gdy pada „uruchamiaj testy przy każdej zmianie kodu”, „restartuj serwer po zapisie pliku”, „przebuduj po zmianie źródeł”, „tryb watch”, także w automatyzacji reagującej na nowe pliki. Reakcja z kodu Pythona to watchmedo; jednorazowe uruchomienie — samo polecenie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/watchexec), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0913
  program: watchexec
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.7.3"
---

# watchexec

Obserwuje katalogi (inotify, albo odpytywanie z `--poll`), zbiera zdarzenia w krótkim oknie
(`--debounce`, domyślnie 50 ms) i uruchamia polecenie. Działa do przerwania — w pracy agenta
zawsze w tle z `timeout` albo z zatrzymaniem po zakończeniu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | watchexec 2.7.3 |
| start | domyślnie uruchamia polecenie od razu; `--postpone` czeka na pierwszą zmianę |
| filtr | domyślnie pomija pliki z `.gitignore`, `.ignore` i katalog `.git` |
| polecenie | domyślnie przez powłokę (`sh -c`); `-n` bez powłoki |

Kiedy co innego: reakcja z kodu Pythona, podgląd rodzajów zdarzeń — `watchmedo`; zadania
projektowe (testy, lint) uruchamiane z watchexec — `just`; jednorazowe uruchomienie — samo polecenie.

## Przepisy

### Polecenie po zmianie pliku o wybranym rozszerzeniu

```bash przepis
mkdir d
timeout 6 watchexec -w d -e txt --postpone -- 'echo ZMIANA' > wynik.log 2>&1 &
sleep 2
echo raz > d/a.txt
sleep 2
echo log > d/b.log
wait || true
grep -cx ZMIANA wynik.log
# oczekiwane: 1
```

Zmiana `b.log` nie wyzwoliła polecenia, bo filtr `-e txt` przepuszcza tylko `.txt`. `timeout`
kończy obserwację kodem 124 — w skryptach z `set -e` dopisuj `|| true` przy `wait`.

### Ścieżki zmienionych plików w poleceniu

```bash przepis
mkdir d
timeout 6 watchexec -w d -e txt --postpone --emit-events-to=environment -- 'echo "zmienione: $WATCHEXEC_COMMON_PATH/$WATCHEXEC_WRITTEN_PATH$WATCHEXEC_CREATED_PATH"' > wynik.log 2>&1 &
sleep 2
echo raz > d/nowy.txt
wait || true
grep -o 'zmienione: .*nowy.txt' wynik.log | sed 's|.*/d/|d/|'
# oczekiwane: d/nowy.txt
```

Z `--emit-events-to=environment` polecenie dostaje zmienne `WATCHEXEC_COMMON_PATH` (wspólny
przedrostek) i `WATCHEXEC_CREATED_PATH`, `WATCHEXEC_WRITTEN_PATH`, `WATCHEXEC_REMOVED_PATH`…
(ścieżki względne, rozdzielone `:`). `--emit-events-to=file` zapisuje zdarzenia do pliku, którego
ścieżkę podaje `WATCHEXEC_EVENTS_FILE` — lepsze przy wielu plikach naraz.

### Restart długo działającego procesu

```bash przepis
mkdir d
timeout 7 watchexec -w d -r --postpone -- 'echo start; sleep 30' > wynik.log 2>&1 &
sleep 2
echo 1 > d/a
sleep 2
echo 2 > d/a
wait || true
grep -cx start wynik.log
# oczekiwane: 2
```

`-r` zatrzymuje poprzedni przebieg (domyślnie `SIGTERM`, `--stop-signal`, `--stop-timeout`) i
startuje nowy — wzorzec dla serwera deweloperskiego: `watchexec -r -e py -- python3 app.py`.
Bez `-r` zmiany w czasie działania polecenia są kolejkowane według `--on-busy-update`
(`queue`, `do-nothing`, `restart`, `signal`).

## Typowe wywołania

```bash
watchexec -e py,toml -- pytest -q                            # testy przy każdej zmianie
watchexec -r -e go -- go run ./cmd/serwer                     # restart serwera
watchexec -w src -w szablony -i 'dist/**' -- just build       # kilka katalogów, wykluczenie
watchexec --poll 500ms -w /mnt/udzial -- ./przetworz.sh       # system plików bez inotify
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie uruchamia się od razu po starcie | domyślne zachowanie | `--postpone` |
| zmiana nie wyzwala polecenia | plik w `.gitignore` albo poza filtrem `-e` | `--no-vcs-ignore`, sprawdź `-e`, `-i` |
| proces agenta wisi | watchexec działa do przerwania | `timeout N` albo zatrzymanie po pracy |
| podwójne uruchomienia przy zapisie z edytora | zapis przez plik tymczasowy i zmianę nazwy | `--debounce 300ms` |
| brak zdarzeń na udziale sieciowym lub w kontenerze | inotify nie działa | `--poll` |
| zmienne `WATCHEXEC_*` puste | brak `--emit-events-to=environment` | dodaj opcję |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `watchexec` · danaco-id-0913 · plik `SKILL.md`
