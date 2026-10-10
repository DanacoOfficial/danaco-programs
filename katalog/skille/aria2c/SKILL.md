---
name: aria2c
description: "aria2 1.37 (aria2c) pobiera pliki wieloma połączeniami naraz z HTTP, HTTPS, FTP, SFTP, BitTorrent i Metalink: podział pliku na części (-x, -s), wznawianie (-c), lista adresów z własnymi nazwami (-i z out=), kontrola sumy SHA-256 po pobraniu (--checksum), kody wyjścia zależne od przyczyny błędu. Używaj zawsze, gdy trzeba pobrać duży plik albo wiele plików z listy, wznowić przerwane pobieranie, sprawdzić sumę kontrolną pobranego wydania, pobrać torrent lub magnet, gdy pada „pobierz szybciej”, „wznów pobieranie”, „pobierz listę plików”. Pojedyncze żądanie API to curl, cała strona rekurencyjnie wget, chmury i synchronizacja rclone, FTP z mirrorem lftp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0247
  program: aria2c
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.37.0"
---

# aria2c

aria2c to program do pobierania, nie klient API: dzieli plik na części pobierane równolegle,
zapisuje stan w pliku `.aria2` obok niepełnego pobrania i potrafi je wznowić. Komunikaty są po
polsku. Pobieraj do `$TMPDIR` albo katalogu projektu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `aria2c` → pakiet systemowy, „aria2 wersja 1.37.0” |
| sieć | bezpośrednia; adresy `file://` nie są obsługiwane („Nierozpoznane URI”) |
| kody wyjścia | 0 sukces; 3 zasób nie istnieje (404); 32 zła suma kontrolna; inne niezerowe — błąd sieci lub zapisu |

Kiedy co innego: jedno żądanie API, nagłówki, JSON — `curl`; pobranie strony rekurencyjnie —
`wget`; chmury (S3, Drive, WebDAV) i synchronizacja — `rclone`; FTP z odwzorowaniem katalogów —
`lftp`; serwery Danaco — `rsync` albo `scp`.

## Przepisy

Przepisy pobierają z lokalnego serwera HTTP uruchamianego skryptem `scripts/serwer-lokalny.sh`.

### Pobranie kilkoma połączeniami i sprawdzenie sumy

```bash przepis
mkdir www && seq 1 200000 > www/liczby.txt && S=$(sha256sum www/liczby.txt | cut -d' ' -f1)
eval "$(bash "$SKILL_DIR/scripts/serwer-lokalny.sh" www)"
aria2c -q -x 4 -s 4 -d pob --checksum=sha-256=$S "http://127.0.0.1:$PORT/liczby.txt" && echo "pobrano, suma zgodna"
aria2c -q -d pob2 --checksum=sha-256=$(echo inna | sha256sum | cut -d' ' -f1) "http://127.0.0.1:$PORT/liczby.txt" || echo "kod=$?"
kill "$PID"
# oczekiwane: pobrano, suma zgodna
# oczekiwane: kod=32
```

`-x` to maksymalna liczba połączeń do jednego serwera, `-s` — liczba części pliku; przy dużych
plikach 4–8, przy małych nie dają zysku. Suma podana w `--checksum` jest sprawdzana po pobraniu,
a niezgodność kończy się kodem 32 — tak sprawdzaj wydania programów i obrazy.

### Ponowne pobranie: kopia albo wznowienie

```bash przepis
mkdir www && seq 1 1000 > www/plik.txt
eval "$(bash "$SKILL_DIR/scripts/serwer-lokalny.sh" www)"
aria2c -q -d pob "http://127.0.0.1:$PORT/plik.txt"
aria2c -q -d pob "http://127.0.0.1:$PORT/plik.txt"
aria2c -q -c -d pob "http://127.0.0.1:$PORT/plik.txt"
ls pob | tr '\n' ' '; echo
kill "$PID"
# oczekiwane: plik.1.txt plik.txt
```

Bez `-c` drugie pobranie istniejącego pliku zapisuje kopię `plik.1.txt`; z `-c` aria2c wznawia
albo uznaje plik za kompletny. Nadpisanie: `--allow-overwrite=true`. Plik `.aria2` obok
niepełnego pobrania przechowuje stan — nie usuwaj go, jeśli chcesz wznowić.

### Lista adresów z nazwami plików

```bash przepis
mkdir www && seq 1 10 > www/a.txt && seq 11 20 > www/b.txt
eval "$(bash "$SKILL_DIR/scripts/serwer-lokalny.sh" www)"
printf 'http://127.0.0.1:%s/a.txt\n  out=styczen.txt\nhttp://127.0.0.1:%s/b.txt\n  out=luty.txt\n' "$PORT" "$PORT" > lista.txt
aria2c -q -j 2 -d pob -i lista.txt
ls pob | tr '\n' ' '; echo
kill "$PID"
# oczekiwane: luty.txt styczen.txt
```

W pliku listy wiersz z adresem, a pod nim wcięte opcje dla tego pliku (`out=`, `dir=`,
`checksum=`). `-j` ogranicza liczbę pobrań jednocześnie.

### Brakujący zasób

```bash przepis
mkdir www
eval "$(bash "$SKILL_DIR/scripts/serwer-lokalny.sh" www)"
aria2c -q -d pob "http://127.0.0.1:$PORT/nie-ma.txt" || echo "kod=$?"
kill "$PID"
# oczekiwane: kod=3
```

W skrypcie sprawdzaj kod wyjścia — przy `-q` aria2c nie wypisuje nic nawet przy błędzie.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-d KATALOG`, `-o NAZWA` | katalog i nazwa pliku |
| `-x N`, `-s N`, `-k 1M` | połączenia do serwera, liczba części, minimalny rozmiar części |
| `-c` | wznowienie |
| `-i PLIK`, `-j N` | lista adresów, pobrania równoległe |
| `--checksum=sha-256=SUMA` | kontrola sumy po pobraniu |
| `--max-download-limit=5M` | limit przepustowości (współdzielony serwer) |
| `--header="Authorization: Bearer …"` | nagłówek HTTP; token z pliku 0600, nie wpisany na stałe w skrypt |
| `--seed-time=0` | torrent i magnet: zakończ po pobraniu zamiast dalej udostępniać |
| `-q`, `--console-log-level=warn` | ciszej w skrypcie |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pojawia się `plik.1.txt` | ponowne pobranie bez `-c` | `-c` albo `--allow-overwrite=true` |
| program nie kończy się po torrencie | domyślne udostępnianie po pobraniu | `--seed-time=0` |
| `Nierozpoznane URI lub nieobsługiwany protokół` | adres `file://` | `cp` dla plików lokalnych |
| `kod=32` | suma kontrolna niezgodna | sprawdź źródło i sumę z wydania |
| `kod=3` | brak zasobu (404) | popraw adres |
| serwer odrzuca wiele połączeń | limit po stronie serwera | `-x 1 -s 1` |

## Pliki paczki

- `scripts/serwer-lokalny.sh` — serwer HTTP na wolnym porcie dla katalogu (`eval` daje `PORT`
  i `PID`); użyj, by przetestować pobieranie bez sieci zewnętrznej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `aria2c` · danaco-id-0247 · plik `SKILL.md`
