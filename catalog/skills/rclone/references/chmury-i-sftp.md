---
skill: rclone
danaco-id: danaco-id-0332
program: rclone
plik: references/chmury-i-sftp.md
temat: "Konfiguracja zdalnych (S3, Drive, WebDAV), SFTP do serwerów Danaco przez alias ssh, serve http, montowanie"
---

# Chmury, SFTP i udostępnianie

Kiedy czytać ten plik: przy zakładaniu zdalnego dla chmury klienta, przy kopiowaniu na serwery
Danaco przez SFTP, przy wystawieniu katalogu przez HTTP i przy pytaniu o montowanie.

## Zakładanie zdalnego bez trybu interaktywnego

```bash
export RCLONE_CONFIG="$PWD/.rclone.conf"            # plik projektu, prawa 0600, w .gitignore
rclone config create kopia s3 provider=AWS region=eu-central-1 \
  access_key_id="$KLUCZ" secret_access_key="$SEKRET" --non-interactive
rclone lsd kopia:
```

Parametry backendu: `rclone help backend s3` (także `drive`, `onedrive`, `webdav`, `b2`, `sftp`).
Lista wszystkich typów: `rclone help backends` (70 na tym serwerze, 10.10.2026). Sekrety
podawaj ze zmiennych albo pliku 0600, nigdy wpisane w skrypt.

Google Drive i OneDrive logują przez OAuth w przeglądarce. Na serwerze bez okna: użytkownik
uruchamia na swoim komputerze `rclone authorize "drive"`, a otrzymany token wstawiasz:
`rclone config create klient drive token='{"access_token":…}' --non-interactive`.

## SFTP do serwerów Danaco przez alias z ~/.ssh/config (sprawdzone 01.10.2026)

```bash
export RCLONE_CONFIG=/dev/null
Z=':sftp,ssh="ssh danaco-kvm-gra2":/tmp/proba'     # zdalny w wierszu, transport przez zewnętrzne ssh
rclone copy src/ "$Z"                         # 3 × 2 MB w 2,3 s
rclone check src/ "$Z"                        # 0 differences found, 3 matching files
rclone purge "$Z"
```

Opcja `ssh=` przekazuje połączenie programowi `ssh`, więc obowiązują alias, klucz, `ProxyJump`
i sprawdzanie klucza hosta z `~/.ssh/config`. Komunikat „No host key validation is being
performed” dotyczy wbudowanego klienta i w tym trybie jest mylący. Między serwerami Danaco
drzewo z prawami i deltą przenosi lepiej `rsync -a`; rclone wybieraj przy chmurach, szyfrowaniu
`crypt` i filtrach.

## Katalog jako serwer HTTP

```bash
rclone serve http katalog --addr 127.0.0.1:0 &      # port wybrany automatycznie, podany w logu
# NOTICE: … HTTP Server started on [http://127.0.0.1:40745/]
```

Strona główna to lista plików. Nasłuchuj tylko na `127.0.0.1`; inny adres i port — po zgodzie
właściciela. Zatrzymanie: `kill` procesu. Podobnie `serve webdav`, `serve sftp`, `serve s3`.

## Montowanie

`rclone mount zdalny: punkt` wymaga FUSE i działa jak system plików; przy pracy skryptowej
prościej i pewniej `copy`/`sync` do katalogu w `$TMPDIR`. Odmontowanie: `fusermount -u punkt`.

## Wybór między copy, sync i bisync w chmurze

Przy pierwszej pracy na danych klienta zaczynaj od `copy` — niczego nie usuwa, więc błąd w ścieżce
kończy się co najwyżej zbędnymi plikami. `sync` uruchamiaj dopiero po przejrzeniu wyniku
`--dry-run` i z `--backup-dir`, żeby nadpisane i usunięte pliki dało się odzyskać. `bisync`
wybieraj tylko wtedy, gdy obie strony naprawdę zmieniają się niezależnie, i uruchamiaj go
regularnie — długa przerwa między przebiegami zwiększa ryzyko konfliktów, które rclone rozwiązuje
kopiami z dopiskiem w nazwie.

## Typowe zadania

- Kopia zaszyfrowana w chmurze klienta: zdalny `crypt` na zdalnym S3 → `rclone sync dane
  sejf:biezace --backup-dir sejf:archiwum/$(date +%F)` → `rclone check dane sejf:biezace`.
  `--backup-dir` musi leżeć na tym samym zdalnym co cel i poza nim.
- Wiele małych plików do chmury płatnej za operację: najpierw `tar` albo `7z`, potem jedno `copy`.
- Wybrane pliki: `rclone copy --include '*.pdf' --max-age 30d zdalny:faktury ./faktury`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rclone` · danaco-id-0332 · plik `references/chmury-i-sftp.md`
