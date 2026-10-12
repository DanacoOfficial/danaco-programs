---
name: lftp
description: "lftp 4.9 to klient FTP, FTPS, SFTP i HTTP sterowany skryptem poleceń (-c, -e, -f): mirror pobiera drzewo katalogów, mirror -R wysyła zbudowaną stronę na serwer (--delete usuwa pliki nadmiarowe, --dry-run pokazuje plan), pget pobiera plik kilkoma połączeniami, lftpget pobiera jeden adres. Używaj zawsze, gdy hosting klienta daje tylko FTP albo FTPS, gdy pada „wgraj stronę przez FTP”, „wyślij dist na serwer”, „pobierz katalog z FTP klienta”, „lista plików na FTP w skrypcie”. Serwer z SSH to rsync, chmury i S3 rclone, pojedynczy plik z HTTP curl albo aria2c."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0293
  program: lftp
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.9.3"
---

# lftp

lftp wykonuje polecenia w swoim języku: `open` łączy z serwerem, `mirror` odwzorowuje katalog,
`put`, `get`, `pget`, `cls` działają jak w powłoce. Agent zawsze podaje polecenia w `-c "…"`
(wykonaj i zakończ) albo `-e "…; quit"`, nigdy nie zostaje w trybie interaktywnym. Komunikaty są
po polsku.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lftp` (pakiet systemowy) „LFTP | Wersja 4.9.3”; `lftpget` — pobranie jednego adresu |
| sieć | bezpośrednia; FTP (port 21) i SFTP działają z sesji konta |
| protokoły | `ftp://`, `ftps://`, `sftp://`, `http://`, `https://`, `file://` (ten ostatni — do próby skryptu lokalnie) |
| ponawianie | domyślnie lftp ponawia połączenie bardzo długo — w skryptach `set net:max-retries 2; set net:timeout 20` |

Kiedy co innego: serwer z SSH — `rsync -a` (delta, prawa plików); chmury, S3, WebDAV —
`rclone`; jeden plik z HTTP — `curl`, `aria2c`; poczta — `imapsync`.

## Przepisy

### Wdrożenie strony: plan i wysłanie z usunięciem nadmiaru

```bash przepis
mkdir -p dist/css serwer/public_html && echo '<h1>Strona</h1>' > dist/index.html && echo 'body{}' > dist/css/s.css
echo stary > serwer/public_html/stary.html
lftp -c "open file://$PWD/serwer; mirror -R --delete dist/ public_html" && echo "wysłano"
ls serwer/public_html | tr '\n' ' '; echo
# oczekiwane: wysłano
# oczekiwane: css index.html
```

`file://` pozwala sprawdzić skrypt wdrożenia lokalnie; na hostingu ten sam skrypt z
`open -u jan ftp.klient.pl`. `--delete` usuwa na serwerze wszystko, czego nie ma lokalnie — przed
pierwszym wdrożeniem przejrzyj plan: `--dry-run` wypisuje planowane `get`, `mkdir`, `rm`.
W lftp 4.9.3 połączenie `--delete` z `--verbose` albo `--dry-run` kończy się awarią pamięci
(„corrupted size vs. prev_size”, sprawdzone 10.10.2026 na `file://`: 20 z 20 prób z `--verbose`)
— operacje sprzed awarii są wykonane, ale kod wyjścia jest błędny. Wysyłaj z `--delete` bez
`--verbose` (20 z 20 prób poprawnych), a plan sprawdzaj `--dry-run` bez `--delete` i osobnym
porównaniem `cls` z lokalnym `ls`. Szybciej i bez wysyłania niezmienionych plików:
`--only-newer`, równolegle: `--parallel=4`.

### Pobranie przez HTTP: lista, pget, lftpget, mirror

```bash przepis
mkdir -p www/a && seq 1 1000 > www/a/liczby.txt
eval "$(bash "$SKILL_DIR/scripts/serwer-lokalny.sh" www)"
lftp -c "open http://127.0.0.1:$PORT; cls a/"
mkdir -p pob && lftp -c "pget -n 4 -O pob http://127.0.0.1:$PORT/a/liczby.txt" && wc -l < pob/liczby.txt
lftp -c "open http://127.0.0.1:$PORT; mirror a lustro" && ls lustro
kill "$PID"
# oczekiwane: a/liczby.txt
# oczekiwane: 1000
# oczekiwane: liczby.txt
```

`pget -O KATALOG` wymaga istniejącego katalogu — inaczej „Nie ma takiego pliku ani katalogu”.

### Ograniczenie ponawiania w skrypcie

```bash przepis
timeout 60 lftp -c "set net:max-retries 1; set net:timeout 5; pget -O . http://127.0.0.1:1/x" > o.txt 2>&1 || echo "kod=$?"
grep -o 'przekroczona maksymalna liczba prób' o.txt
# oczekiwane: kod=1
# oczekiwane: przekroczona maksymalna liczba prób
```

Bez `net:max-retries` lftp przy odrzuconym połączeniu ponawia próby przez wiele minut — skrypt
wygląda na zawieszony. Zawsze ustawiaj limit i zewnętrzny `timeout`.

### Hasło spoza linii poleceń

```bash przepis
mkdir -p dist && echo x > dist/index.html
LFTP_PASSWORD=tajne lftp --env-password -u jan -e "set net:max-retries 1; ls; quit" "file://$PWD/dist" | grep -o 'index.html'
# oczekiwane: index.html
```

`-u jan,haslo` widać w liście procesów; `--env-password` bierze hasło ze zmiennej
`LFTP_PASSWORD` (ustawianej z pliku 0600, nie wpisywanej w skrypt). `--env-password` wymaga
`-e` zamiast `-c`.

## Skrypt wdrożenia na FTPS

```bash
export LFTP_PASSWORD=$(cat ~/.sekrety/ftp-klient)       # plik 0600
lftp --env-password -u jan -e "
  set ftp:ssl-force true; set ssl:verify-certificate true;
  set net:max-retries 2; set net:timeout 20;
  mirror -R --delete --only-newer --parallel=4 dist/ /public_html;
  quit" ftp.klient.pl
```

`ftp:ssl-force true` nie dopuści do wysłania hasła jawnym tekstem, gdy serwer nie ma TLS. Hosting
z samym SFTP: `sftp://` w adresie (klucze z `~/.ssh`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `corrupted size vs. prev_size`, kod 134 | błąd lftp 4.9.3 widziany 10.10.2026: `--delete` razem z `--verbose` albo `--dry-run`; próba 12.10.2026 na `file://` nie odtworzyła awarii (bez awarii w 20 przebiegach z `--verbose` i w 3 z `--dry-run`) | nadal ostrożnie: `--delete` bez `--verbose`; plan: `--dry-run` bez `--delete`; sprawdź kod wyjścia |
| zniknęły pliki na serwerze | `mirror -R --delete` przy niepełnym katalogu lokalnym | `--dry-run` przed wdrożeniem |
| skrypt „wisi” minutami | domyślne ponawianie połączenia | `set net:max-retries 2; set net:timeout 20`, `timeout` |
| `pget: … Nie ma takiego pliku ani katalogu` | katalog `-O` nie istnieje | `mkdir -p` przed `pget` |
| `-c … są w konflikcie z pozostałymi opcjami` | `-c` razem z `-u` albo `--env-password` | `-e "…; quit" HOST` |
| hasło w liście procesów | `-u jan,haslo` | `--env-password` |
| `Fatal error: Certificate verification` | certyfikat serwera niezaufany | sprawdź certyfikat; `ssl:verify-certificate false` tylko świadomie i jednorazowo |

## Pliki paczki

- `scripts/serwer-lokalny.sh` — serwer HTTP na wolnym porcie dla katalogu (`eval` daje `PORT`
  i `PID`); użyj, by sprawdzić skrypt pobierania bez sieci zewnętrznej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lftp` · danaco-id-0293 · plik `SKILL.md`
