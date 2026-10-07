---
name: polaczenia-i-przesyl-danych
description: Przesył plików kodem słownym przez własny przekaźnik (croc), utrzymywanie tunelu SSH mimo zrywanych połączeń (autossh) i migracja/synchronizacja skrzynek pocztowych IMAP (imapsync) — trzy wąskie narzędzia do przenoszenia danych między maszynami.
---

# Połączenia i przesył danych (croc, autossh, imapsync)

## 1. Co to jest i kiedy sięgać

- **croc 11.5.4** — przesył plików/katalogów kodem słownym, szyfrowanie end-to-end (PAKE),
  wznawianie, własny przekaźnik (relay). Gdy odbiorca nie ma konta SSH ani wspólnej sieci.
- **autossh 1.4g** — nadzoruje `ssh -L/-R/-D` i odtwarza tunel po zerwaniu.
- **imapsync 2.314** — kopiuje i synchronizuje skrzynki IMAP między serwerami (migracja poczty).

**Kiedy nie:** serwery z dostępem SSH → `rsync`/`scp` (skille `rsync`, `ssh`); stała sieć
prywatna → `tailscale-headscale`; synchronizacja katalogów w czasie → `syncthing`; poczta z pliku
PST → `readpst` (`odzysk-i-porzadkowanie-danych`). Publicznego przekaźnika croc
(`croc.schollz.com`, domyślny!) nie używaj do danych klientów.

## 2. croc — przesył kodem słownym (sprawdzone 02.10.2026)

### Bezpieczny wzorzec
```bash
umask 077
python3 -c "import secrets;print('-'.join(secrets.token_hex(3) for _ in range(3)))" > kod
python3 -c "import secrets;print(secrets.token_hex(8))" > relaypass
CROC_PASS="$(< relaypass)" nohup croc relay --port PORT > relay.log 2>&1 < /dev/null & echo $! > relay.pid
# nadawca:
CROC_PASS="$(< relaypass)" CROC_SECRET="$(< kod)" croc --relay HOST:PORT send --no-local plik_lub_katalog
# odbiorca:
CROC_PASS="$(< relaypass)" CROC_SECRET="$(< kod)" croc --relay HOST:PORT --yes --overwrite --out odbior/
```
Fakty z prób (przekaźnik na 127.0.0.1):
- **Przekaźnik zajmuje 5 portów** (`PORT`…`PORT+4`) — zapora/proxy musi przepuścić całą pulę.
- **Hasło przekaźnika domyślnie `pass123`** (`--pass`, `CROC_PASS`) — każdy, kto zna adres, może
  używać twojego przekaźnika. Z własnym hasłem odbiorca ze złym hasłem dostał `could not connect
  to …: bad password`, rc=1; z dobrym — transfer.
- **Nadawca bez `--no-local` otwiera własny przekaźnik na `*:9009–9013` na wszystkich
  interfejsach** (sprawdzone `ss -ltn`) — poza pulą portów zadania i wystawiony na zewnątrz.
  Z `--no-local`: 0 takich portów, transfer działa.
- Kod tylko przez `CROC_SECRET`: `--code`/kod pozycyjny jest w 11.x zablokowany (widoczny w `ps`),
  a `--classic` wymaga interaktywnego potwierdzenia, którego `--yes` nie obejmuje.
- Wydajność lokalna: **200 MB w 1,5 s**, `sha256sum` zgodne; katalog 200 plików z `--zip` w 1,1 s,
  wszystkie 200 odebrane.

### Kryteria dobrego przekazania plików klientowi
1. Integralność: `sha256sum` przed i po (albo plik `SHA256SUMS` w paczce).
2. Kod przekazany innym kanałem niż informacja o pliku; po odbiorze przekaźnik zatrzymany.
3. Dane wrażliwe dodatkowo szyfrowane plikowo (`age`/`gpg`) — croc chroni transmisję, nie plik
   po odebraniu.
4. Duże transfery przez wolne łącza: `--throttleUpload 5M`, wznowienie przy ponownym
   uruchomieniu (bez `--overwrite` odbiorca pyta o wznowienie).

## 3. autossh — tunel, który wraca (sprawdzone 02.10.2026)

Próba na prywatnym `sshd` uruchomionym z konta (bez dotykania `~/.ssh`):
```bash
ssh-keygen -q -t ed25519 -N '' -f hostkey; ssh-keygen -q -t ed25519 -N '' -f klient
cp klient.pub authorized_keys
cat > sshd_config <<EOF
Port PORT_SSH
ListenAddress 127.0.0.1
HostKey $PWD/hostkey
AuthorizedKeysFile $PWD/authorized_keys
PasswordAuthentication no
UsePAM no
StrictModes no
PidFile $PWD/sshd.pid
EOF
/usr/sbin/sshd -f $PWD/sshd_config -E $PWD/sshd.log          # sshd jako zwykły użytkownik
AUTOSSH_GATETIME=0 AUTOSSH_LOGFILE=$PWD/autossh.log autossh -M 0 -N -p PORT_SSH \
  -o ExitOnForwardFailure=yes -o ServerAliveInterval=5 -o ServerAliveCountMax=2 \
  -o StrictHostKeyChecking=no -o UserKnownHostsFile=$PWD/known -i klient \
  -L PORT_LOK:127.0.0.1:PORT_USLUGI $(whoami)@127.0.0.1 & echo $! > autossh.pid
```
Zachowanie zmierzone (`autossh.log`):
| Zdarzenie | Wynik |
|---|---|
| zabicie sesji po stronie serwera (zerwanie) | `ssh exited with error status 255; restarting ssh`, tunel działa po 1 s |
| `kill -9` procesu `ssh` | `ssh exited on signal 9, restarting ssh`, tunel po 1 s |
| **`kill` (SIGTERM) procesu `ssh`** | `ssh exited with status 0; autossh exiting` — **brak restartu** |
Wnioski: autossh restartuje tylko po błędzie; czyste zakończenie `ssh` (kod 0) kończy też autossh.
Zatrzymanie tunelu = `kill $(cat autossh.pid)` (zamyka oba procesy — sprawdzone).

Decyzje konfiguracyjne:
- `-M 0` + `ServerAliveInterval`/`ServerAliveCountMax` — wykrywanie martwego połączenia przez ssh
  (po ~Interval × CountMax s), zamiast portów monitorujących autossh.
- `ExitOnForwardFailure=yes` — bez tego ssh „działa”, choć port nie został przekierowany.
- `AUTOSSH_GATETIME=0` — inaczej błąd w pierwszych 30 s kończy autossh zamiast restartu.
- Nie używaj `-f` z `$!` — `-f` robi fork po połączeniu i `$!` wskazuje proces, który zaraz znika.
- Trwały tunel u klienta: jednostka systemd (`Restart=always`) z osobnym kluczem tylko do
  przekierowań (`restrict,port-forwarding,permitopen="host:port"` w `authorized_keys` serwera).
- Klucz próbny i `authorized_keys` trzymaj w katalogu zadania — nigdy nie dopisuj kluczy
  testowych do `~/.ssh`.

## 4. imapsync — migracja poczty

Na tym serwerze nie ma serwera IMAP do próby pełnej synchronizacji — sprawdzone są kody błędów i
opcje (`imapsync --help`), przebieg migracji układasz wg poniższego planu i wykonujesz na
serwerach klienta.

### Plan migracji skrzynki (kolejność ma znaczenie)
1. **Inwentaryzacja**: `imapsync … --justfoldersizes` — liczba i rozmiar wiadomości per folder
   po obu stronach (zapisz jako punkt odniesienia).
2. **Mapowanie folderów**: `--dry --justfolders --automap` — sprawdź, czy „Sent Items”/„Wysłane”,
   „Deleted Items”/„Kosz” trafią do właściwych folderów celu; korekty `--f1f2 'Wysłane=Sent'` lub
   `--regextrans2`; wyklucz śmieci `--exclude '^Junk|^Spam'`.
3. **Pierwsza synchronizacja** (może trwać godziny): bez `--delete2`, z `--errorsmax 50`, log
   zachowany.
4. **Przełączenie MX** (DNS), potem **druga synchronizacja** tuż po przełączeniu — dociąga to, co
   przyszło w międzyczasie; imapsync nie dubluje wiadomości (wg dokumentacji porównuje `Message-Id` i
   `Received`, `--useheader` zmienia klucz).
5. **Weryfikacja**: ponowne `--justfoldersizes` — liczby per folder zgodne (różnice tylko o
   wiadomości odrzucone z powodu rozmiaru/błędów, wypisane w logu).
6. `--delete2` (usuwa w celu to, czego nie ma w źródle) — tylko świadomie, gdy cel ma być lustrem.

Bezpieczeństwo: hasła **`--passfile1`/`--passfile2`** (pliki 0600), nigdy `--password1` w wierszu
polecenia (widać w `ps` i w logu); szyfrowanie `--ssl1/--ssl2` (port 993) albo `--tls1/--tls2`
(STARTTLS na 143). Konta Gmail/Microsoft 365: `--gmail1`, `--office2` ustawiają hosty i opcje
(wymagają haseł aplikacji lub OAuth — FAQ w pakiecie).

### Diagnoza (sprawdzone)
- Ostatnia linia logu podaje kod i nazwę: `Exiting with return value 101
  (EXIT_CONNECTION_FAILURE_HOST1)` — nieistniejący host; `grep "Exiting with return value"`.
- imapsync najpierw sonduje SSL na tym samym porcie („Probing imap ssl on host …”) — dodatkowe
  połączenie; serwer bez SSL na tym porcie: `--nosslcheck`.
- Kod wyjścia czytaj z pliku logu albo zaraz po poleceniu (`polecenie > log 2>&1; echo $?`) —
  `| tail` podmienia kod.

## 5. Wspólne zasady

- Procesy w tle: PID z `$!` do pliku, zatrzymanie `kill PID`, potomkowie `pgrep -P PID`; nigdy
  `pkill -f wzorzec` (może trafić we własną powłokę lub cudzą instancję).
- Porty tylko z puli zadania i tylko `127.0.0.1` przy próbach; po zakończeniu `ss -ltn` — wolne.
- Sekrety (kody croc, hasła przekaźnika, IMAP) w plikach 0600, w poleceniach przez `$(< plik)`.

## 6. Licencje

croc — MIT; autossh — licencja BSD-podobna (autor Carson Harding); imapsync — „NO LIMIT PUBLIC
LICENSE” (plik `LICENSE` instalacji; wcześniejsza wersja skilla błędnie podawała BSD).
