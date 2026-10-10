---
name: rclone
description: "rclone 1.75 kopiuje, synchronizuje i weryfikuje pliki między dyskiem a ponad 70 backendami (Google Drive, OneDrive, S3, Backblaze B2, WebDAV, SFTP, FTP, lokalny dysk): copy, sync z usuwaniem nadmiaru (--dry-run), bisync dwukierunkowy, check porównujący sumy, szyfrowanie nazw i treści warstwą crypt, serve http, zdalne opisane w wierszu bez pliku konfiguracji. Używaj zawsze, gdy pliki klienta są w chmurze, trzeba zrobić kopię na S3 albo Drive, zsynchronizować katalog z chmurą, zaszyfrować dane przed wysłaniem, sprawdzić zgodność kopii, gdy pada „rclone”, „wyślij do chmury”, „sync z S3”. Serwery przez SSH to rsync, hosting tylko z FTP lftp, pojedynczy plik z HTTP aria2c."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0332
  program: rclone
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.75.1"
---

# rclone

Składnia: `rclone POLECENIE ŹRÓDŁO CEL [flagi]`, gdzie ścieżka to `zdalny:ścieżka` albo zwykła
ścieżka lokalna. Zdalne (remote) definiuje plik konfiguracji albo opis w wierszu
(`:sftp,…:/ścieżka`). Różnica `copy`, `sync` i `bisync` decyduje o tym, czy coś zostanie usunięte.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rclone` → v1.75.1, 70 backendów (`rclone help backends`) |
| konfiguracja | domyślnie `~/.config/rclone/rclone.conf` (z tokenami); w projekcie `--config plik` albo `RCLONE_CONFIG`, plik 0600 poza repozytorium |
| sieć | bezpośrednia; SFTP do serwerów Danaco przez alias z `~/.ssh/config` (`references/chmury-i-sftp.md`) |
| kody wyjścia | 0 sukces; 1 m.in. różnice w `check`; inne niezerowe — błędy transferu |

Kiedy co innego: serwery przez SSH z prawami plików i deltą — `rsync -a`; hosting tylko z FTP —
`lftp mirror -R`; pojedynczy plik z HTTP — `aria2c`, `curl`; przekazanie pliku osobie — `croc`.

| Polecenie | Usuwa w celu? | Kiedy |
|---|---|---|
| `copy` | nie | dogranie nowych i zmienionych plików |
| `sync` | tak — cel staje się lustrem źródła | kopia lustrzana; przed pierwszym razem `--dry-run` |
| `bisync` | propaguje zmiany i usunięcia w obie strony | katalog zmieniany po obu stronach; pierwszy raz `--resync` |
| `check` | nie | dowód zgodności po kopii (sumy albo rozmiary) |

## Przepisy

Przepisy pracują na dysku lokalnym (`RCLONE_CONFIG` w katalogu próby); te same polecenia
działają z `zdalny:ścieżka` zamiast katalogu.

### Kopia, lustro i podgląd usunięć

```bash przepis
export RCLONE_CONFIG="$PWD/rclone.conf"
mkdir -p zrodlo/pod lustro && echo 'Faktura zażółć' > zrodlo/a.txt && echo trzy > zrodlo/pod/c.txt && echo stary > lustro/nadmiar.txt
rclone sync zrodlo lustro --dry-run 2>&1 | grep -o 'nadmiar.txt: Skipped delete as --dry-run is set'
rclone sync zrodlo lustro -v 2>&1 | grep -o 'nadmiar.txt: Deleted'
ls -R lustro | tr '\n' ' '; echo
# oczekiwane: nadmiar.txt: Skipped delete as --dry-run is set
# oczekiwane: nadmiar.txt: Deleted
# oczekiwane: a.txt pod
```

### Weryfikacja kopii

```bash przepis
export RCLONE_CONFIG="$PWD/rclone.conf"
mkdir zrodlo && echo raz > zrodlo/a.txt && echo dwa > zrodlo/b.txt
rclone copy zrodlo kopia && rclone check zrodlo kopia 2>&1 | grep -o '2 matching files'
echo zmiana >> zrodlo/b.txt
rclone check zrodlo kopia > wynik.txt 2>&1 || echo "kod=$?"
grep -o '1 differences found' wynik.txt
# oczekiwane: 2 matching files
# oczekiwane: kod=1
# oczekiwane: 1 differences found
```

Brak błędu w `copy` nie jest dowodem — `check` porównuje sumy (albo rozmiary, gdy backend nie
ma sum) i kończy się kodem 1 przy różnicach. `--one-way` sprawdza tylko pliki źródła.

### Szyfrowanie warstwą crypt

```bash przepis
export RCLONE_CONFIG="$PWD/rclone.conf"
mkdir zrodlo && echo 'Umowa z klientem: zażółć' > zrodlo/umowa.txt
rclone config create sejf crypt remote="$PWD/szyfr" password="$(rclone obscure 'haslo-proby')" --non-interactive > /dev/null
rclone copy zrodlo sejf:
ls szyfr | grep -c umowa || true
rclone cat sejf:umowa.txt
# oczekiwane: 0
# oczekiwane: Umowa z klientem: zażółć
```

W katalogu `szyfr` leżą pliki o zaszyfrowanych nazwach i treści; odczyt przez `sejf:` zwraca
oryginał. Warstwa `crypt` może leżeć na dowolnym zdalnym (S3, Drive) — dane trafiają do chmury
tylko zaszyfrowane. `rclone obscure` nie jest szyfrowaniem: chroni hasło w pliku konfiguracji
tylko przed przypadkowym odczytem — plik konfiguracji trzymaj z prawami 0600. Utrata hasła
`crypt` oznacza utratę danych.

### Synchronizacja dwukierunkowa

```bash przepis
export RCLONE_CONFIG="$PWD/rclone.conf"
mkdir a b && echo wspolny > a/wspolny.txt
rclone bisync a b --resync > /dev/null 2>&1 && ls b
echo nowy > b/z-drugiej-strony.txt
rclone bisync a b > /dev/null 2>&1 && ls a | tr '\n' ' '; echo
# oczekiwane: wspolny.txt
# oczekiwane: wspolny.txt z-drugiej-strony.txt
```

Pierwsze uruchomienie pary katalogów wymaga `--resync`; później `bisync` przenosi zmiany
w obie strony. Stan pary trzyma w pamięci podręcznej konta — przerwany przebieg wznawiaj
`--recover` albo `--resync`.

## Flagi, które się przydają

| Flaga | Znaczenie |
|---|---|
| `--dry-run`, `-i` | podgląd, potwierdzanie każdej operacji |
| `-P`, `-v` | postęp, szczegóły |
| `--include`, `--exclude`, `--max-age 7d`, `--min-size 1M` | wybór plików |
| `--transfers 4`, `--checkers 8`, `--bwlimit 10M` | równoległość i limit łącza |
| `--backup-dir zdalny:archiwum/2026-10-10` | przy `sync` przenosi nadpisywane i usuwane pliki zamiast kasować (ten sam zdalny, poza katalogiem celu) |
| `--config plik` | konfiguracja projektu zamiast domyślnej |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zniknęły pliki w celu | `sync` przy niepełnym źródle | `--dry-run`, `--backup-dir`, do dogrywania `copy` |
| `Config file … not found - using defaults` | brak pliku konfiguracji | niegroźne przy ścieżkach lokalnych i zdalnych w wierszu |
| `config create` zadaje pytania | brak `--non-interactive` | wszystkie parametry jako `klucz=wartość` i `--non-interactive` |
| Drive lub OneDrive wymaga logowania w przeglądarce | OAuth | `rclone authorize "drive"` na komputerze z przeglądarką, token wklej do konfiguracji |
| `NOTICE: No host key validation` przy SFTP | komunikat wbudowanego klienta | przy `ssh=` weryfikację robi OpenSSH (`references/chmury-i-sftp.md`) |
| `bisync` odmawia pracy | brak stanu pary albo przerwany przebieg | `--resync` (świadomie) albo `--recover` |

## Pliki paczki

- `references/chmury-i-sftp.md` — czytaj przy konfiguracji S3, Drive, WebDAV, przy pracy z
  serwerami Danaco przez SFTP, przy `serve http` i montowaniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rclone` · danaco-id-0332 · plik `SKILL.md`
