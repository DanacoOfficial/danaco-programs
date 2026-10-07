---
name: ssh
description: "Połączenia SSH, kopiowanie plików (scp, sftp), klucze (ssh-keygen), tunelowanie portów w `run_program`. UWAGA — pośrednik sieci piaskownicy Nexusa przepuszcza WYŁĄCZNIE porty 80 i 443 (zmiana W2b, `NEXUS_POSREDNIK_PORTY`); zwykłe SSH na port 22 przez pośrednika jest ZABLOKOWANE (403), nie da się go tunelować. Użyj tego skilla, gdy trzeba połączyć się z serwerem po SSH z poziomu `run_program`, przesłać plik przez scp/sftp, wygenerować/sprawdzić klucz, skonfigurować tunelowanie portu, przekierować `git`/`rsync` na transport SSH, albo gdy SSH na porcie 22 nie działa i trzeba dobrać obejście (HTTPS dla gita, SSH-przez-443 tam gdzie serwer docelowy to wspiera). Przeczytaj rozdział 2 PRZED próbą użycia `ssh`/`scp`/`sftp` w `run_program` — inaczej połączenie na porcie 22 zwróci błąd pośrednika, nie błąd sieci. Z sesji konta (admin, agent): aliasy serwerów Danaco, polecenia na wielu serwerach, multipleksowanie, weryfikacja klucza hosta, podpis pliku kluczem SSH."
---

# ssh (+ scp, sftp, klucze, tunelowanie) — połączenia SSH na serwerze Nexusa

## 1. Do czego służy i kiedy sięgać

`ssh` łączy się z serwerem zdalnym po szyfrowanym protokole, uruchamia tam polecenia albo daje
powłokę; `scp`/`sftp` kopiują pliki tym samym kanałem; `ssh-keygen` generuje/sprawdza klucze;
tunelowanie (`-L`/`-R`/`-D`) przekierowuje porty przez połączenie SSH. Dla agenta Nexusa wartość
jest **realna, ale wymaga świadomego przygotowania sieci** — to odróżnia ten skill od pozostałych
w tej partii.

**Mocne strony (gdy sieć jest poprawnie przygotowana, rozdział 2):**
- Uwierzytelnianie kluczem publicznym bez hasła — `-o BatchMode=yes` gwarantuje, że `ssh` NIGDY
  nie zapyta o hasło/potwierdzenie (błąd zamiast wiecznego oczekiwania), kluczowe w
  `run_program` bez terminala.
- `scp`/`sftp` dają **weryfikowalny** transfer plików (test: plik wysłany i pobrany z powrotem
  był bajt-w-bajt identyczny z oryginałem, `diff` bez różnic) po tym samym, jednym połączeniu co
  `ssh`.
- `sftp -b plik-poleceń` daje w pełni **nieinteraktywny** tryb wsadowy (`put`/`get`/`ls`/`bye`
  jeden po drugim) — bezpieczne w skrypcie bez ryzyka utknięcia na prompcie.
- Tunelowanie (`-L`) pozwala dosięgnąć port dostępny TYLKO z perspektywy zdalnego hosta —
  przetestowane: usługa HTTP widoczna wyłącznie lokalnie na zdalnym hoście stała się dostępna
  lokalnie u klienta przez `-L`.

**Kiedy NIE używać / czym zastąpić:**
- Transfer plików HTTP(S) (pobranie z URL-a) — `curl`/`wget` (osobny skill), prostsze i działają
  przez pośrednika sieci Nexusa BEZ dodatkowego przygotowania (port 443/80, dozwolony wprost).
- Klonowanie/aktualizacja repozytorium git — **zawsze najpierw `git clone https://…`** (skill
  `git`), port 443, działa przez pośrednika od razu. `git clone git@host:…` (transport SSH, port
  22) **nie działa przez pośrednika piaskownicy** (rozdział 2.3) — sięgaj po SSH dla gita tylko
  gdy repozytorium naprawdę nie ma zdalnego adresu HTTPS, i wtedy najpierw sprawdź, czy docelowy
  host wspiera SSH na porcie 443 (GitHub wspiera, `ssh.github.com:443` — rozdział 2.4).
- **Tunelowanie SSH do dowolnego hosta na porcie 22 przez pośrednika piaskownicy** — od zmiany W2b
  to **nie jest już możliwe do obejścia** samym `ProxyCommand`/`nc`; pośrednik odrzuca CONNECT na
  każdy port poza 80/443 kodem 403, niezależnie od tego, co jest w środku tunelowanego ruchu.
- Synchronizacja drzewa plików między dwoma katalogami LOKALNYMI — `rsync` bez `-e ssh` (skill
  `rsync`); tunelowanie SSH dla `rsync` do hosta zdalnego ma te same ograniczenia portu co niżej.
- Administracja PRAWDZIWĄ infrastrukturą serwera Nexusa (ten sam serwer, na którym działa agent)
  — poza zakresem pracy agenta w rozmowie; ten skill dotyczy połączeń agenta z hostami
  ZEWNĘTRZNYMI (np. serwer klienta), nie samoadministracji.

## 2. Uruchamianie na serwerze Nexusa — TO JEST SEDNO TEGO SKILLA

### 2.1. Wersja

```
$ ssh -V
OpenSSH_10.2p1 Ubuntu-2ubuntu3.6, OpenSSL 3.5.5
```

### 2.2. Dlaczego zwykłe `ssh host` w `run_program` nic nie zrobi

`run_program` uruchamia programy **bez bezpośredniej sieci** — jedyna droga do internetu to
pośrednik HTTP(S) na `127.0.0.1:3128`, wystawiony przez `HTTP_PROXY`/`HTTPS_PROXY`. `curl`/
`wget`/`git` (transport HTTPS) honorują te zmienne SAME z siebie (skille `curl`, `git`). **`ssh`
nie czyta `HTTP_PROXY`** — otwiera surowe połączenie TCP do portu 22 (albo innego podanego), a
bez bezpośredniej sieci w piaskownicy to połączenie po prostu nigdzie nie dojdzie.

### 2.3. Zmiana W2b: pośrednik przepuszcza TYLKO porty 80 i 443 — tunel na port 22 NIE działa

**To jest zmiana względem wcześniejszej wersji tego skilla — poprzedni zalecany wzorzec (tunel
`nc -X connect -x` do portu 22 przez pośrednika) już NIE DZIAŁA i nie ma obejścia dla hostów,
które nie oferują SSH na porcie 443.**

Pośrednik sieci Nexusa (`posrednik_sieci.py`) nadal obsługuje metodę HTTP `CONNECT` (tunelowanie
dowolnego ruchu TCP), ale od zmiany W2b **sprawdza numer portu docelowego** przed połączeniem —
funkcja `_cel()` odrzuca każdy port spoza listy w ustawieniu `NEXUS_POSREDNIK_PORTY` (domyślnie
`"80,443"`) kodem **403**, z komunikatem `port N jest zablokowany — pośrednik łączy tylko z
portami: 80, 443`, ZANIM w ogóle spróbuje połączyć się z adresem docelowym. To sprawdzenie jest
**niezależne od tego, co płynie w tunelowanym ruchu** — nie ma znaczenia, że wewnątrz jest
protokół SSH, liczy się wyłącznie numer portu w żądaniu `CONNECT host:port`.

**Test przeprowadzony na tym serwerze** — wierne odtworzenie reguły filtrowania portów z
`posrednik_sieci.py` (gałąź z W2b), uruchomione lokalnie z prawdziwym dostępem do sieci (nie jest
to test wobec żywego pośrednika piaskownicy — ten działa tylko wewnątrz uruchomionej sesji agenta
— ale logika filtra jest identyczna, przepisana z kodu źródłowego, nie zgadywana):

```bash
# CONNECT na port 22 — ZABLOKOWANE
$ nc -X connect -x 127.0.0.1:18899 github.com 22 -w 5
nc: Proxy error: "HTTP/1.1 403 Odmowa"
```
Zweryfikowano: żaden `ProxyCommand`/`nc`/`socat` nie obejdzie tego — odmowa zapada w pośredniku,
zanim pakiet TCP w ogóle wyjdzie w stronę hosta docelowego.

```bash
# CONNECT na port 443 (na hosta, który tam realnie serwuje SSH) — PRZEPUSZCZONE
$ timeout 15 ssh -o ProxyCommand="/usr/bin/nc -X connect -x 127.0.0.1:18899 %h %p" \
    -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -p 443 -T git@ssh.github.com
Warning: Permanently added '[ssh.github.com]:443' (ED25519) to the list of known hosts.
git@ssh.github.com: Permission denied (publickey).
```
`Permission denied (publickey)` to **sukces tunelu** — połączenie TCP przez proxy na port 443
się udało, SSH wymienił bannery i klucze hosta (stąd wpis w `known_hosts`), próba uwierzytelnienia
kluczem odrzucona tylko dlatego, że użyty klucz testowy nie jest zarejestrowany na tym koncie
GitHub. Sam mechanizm tunelu+handshake SSH przez port 443 działa end-to-end.

### 2.4. Obejścia — w kolejności pierwszeństwa

1. **Transport HTTPS zamiast SSH, gdziekolwiek to możliwe** — `git clone https://host/repo.git`
   (port 443, dozwolony wprost, bez tunelowania) zamiast `git clone git@host:repo.git` (port 22).
   To pierwszy wybór niemal zawsze: GitHub/GitLab/Bitbucket/własne serwery Danaco wystawiają
   HTTPS dla tych samych repozytoriów co SSH. Uwierzytelnienie przez token (`https://token@host/…`
   albo `git config credential.helper`) zamiast klucza SSH — patrz skill `git`.
2. **SSH na porcie 443 — TYLKO gdy docelowy serwer sam to wspiera.** Nie każdy host oferuje sshd
   na 443 — to świadoma decyzja operatora usługi, nie coś, co da się wymusić z klienta. GitHub
   wspiera to jawnie właśnie dla sieci blokujących port 22 — `ssh.github.com` zamiast
   `github.com`, port 443 zamiast 22:
   ```bash
   ssh -o ProxyCommand="/usr/bin/nc -X connect -x 127.0.0.1:3128 %h %p" \
       -o BatchMode=yes -i sciezka/do/klucza -p 443 \
       -T git@ssh.github.com
   ```
   albo we `~/.ssh/config`/`-F` (gdy `HOME` piaskownicy na to pozwala):
   ```
   Host github.com
       HostName ssh.github.com
       Port 443
       ProxyCommand /usr/bin/nc -X connect -x 127.0.0.1:3128 %h %p
   ```
   Przed użyciem na innym hoście niż GitHub **sprawdź, czy ten host w ogóle słucha SSH na 443**
   (`nc -X connect -x 127.0.0.1:3128 host 443 -w 5` i patrz, czy przychodzi baner `SSH-2.0-…` czy
   zwykła odpowiedź HTTPS) — bez tego port 443 hosta to zwykle tylko HTTPS, nie SSH, i tunel się
   otworzy, ale handshake SSH się nie uda (obcy protokół po drugiej stronie).
3. **Gdy host nie wspiera ani HTTPS, ani SSH-na-443** — SSH na port 22 do tego hosta jest
   z poziomu `run_program` **nieosiągalny**, kropka. To nie jest coś do naprawienia samym `ssh`;
   zadanie wymaga innego kanału (np. własny endpoint HTTP(S) hosta, webhook, API) albo pracy poza
   piaskownicą agenta.

**Ten sam wzorzec (obejście 2) działa dla `scp`/`sftp`** (budują się na protokole SSH, przyjmują
`-o ProxyCommand=…`/`-P 443` identycznie) i dla `git`/`rsync` przez transport SSH, gdy HTTPS
naprawdę nie wchodzi w grę — `GIT_SSH_COMMAND="ssh -o ProxyCommand='…' -p 443"` dla gita,
`rsync -e "ssh -o ProxyCommand='…' -p 443"` dla rsync (cross-referencja w skillach `git`/`rsync`)
— ale zawsze dopiero PO sprawdzeniu, że host docelowy faktycznie serwuje SSH na porcie 443.

### 2.5. Czego NIE ma w `run_program` — klucze i konfiguracja

`HOME` w `run_program` to świeży, pusty katalog (`.dom`) — **nie ma** `~/.ssh/id_*`,
`~/.ssh/config`, `~/.ssh/known_hosts`. Każde połączenie SSH w `run_program` musi:
- podać klucz jawnie: `-i sciezka/do/klucza` (klucz prywatny dostarczony przez
  `pliki_tekstowe` — pamiętaj o `chmod 600`, SSH **odmawia** użycia klucza z uprawnieniami
  szerszymi niż właściciel, patrz przepis 6),
- wyłączyć interaktywne pytania: `-o BatchMode=yes` (błąd zamiast pytania o hasło/frazę klucza)
  i `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null` (albo `accept-new`, gdy
  akceptowalne jest zaufanie przy pierwszym połączeniu) — bez `known_hosts` domyślne
  `StrictHostKeyChecking=ask` zawiesiłoby się na pytaniu, którego nikt nie odpowie, do `limit_s`.

## 3. Przegląd opcji istotnych w praktyce

| Element | Do czego |
|---|---|
| `-i klucz` | wskaż klucz prywatny jawnie (bez `~/.ssh` nie ma czego szukać domyślnie) |
| `-p N` (`ssh`) / `-P N` (`scp`) / `-P N` (`sftp` — inna litera niż `ssh`!) | port, gdy inny niż 22 — **uwaga na niespójność wielkości liter między programami** |
| `-o BatchMode=yes` | nigdy nie pytaj interaktywnie — błąd zamiast oczekiwania, obowiązkowe w `run_program` |
| `-o StrictHostKeyChecking=no/accept-new` + `-o UserKnownHostsFile=/dev/null` | pomiń weryfikację klucza hosta (świadomie — patrz rozdział 5 o ryzyku) zamiast pytania, na które nikt nie odpowie |
| `-o ProxyCommand='polecenie'` | jak POŁĄCZYĆ się z hostem — tu podstawia się tunel przez `nc`+pośrednik, TYLKO port 443 (rozdział 2.4) |
| `-o ConnectTimeout=N` | twardy limit czasu SAMEGO łączenia (nie całej sesji) |
| `-T` | bez alokacji pseudo-terminala — właściwe dla poleceń wsadowych (nie interaktywnej powłoki) |
| `-N` | bez wykonywania polecenia zdalnego — tylko tunelowanie (z `-L`/`-R`) |
| `-f` | przejdź w tło PO uwierzytelnieniu (przydatne z `-N -L` do tunelu działającego w tle) |
| `-L port_lokalny:host_docelowy:port_docelowy` | tunel: połączenie do portu lokalnego trafia (przez SSH) do `host:port` Z PERSPEKTYWY zdalnego serwera |
| `-G` | pokaż EFEKTYWNĄ konfigurację (po uwzględnieniu wszystkich `-o`/plików config) BEZ łączenia się — do diagnostyki, co `ssh` faktycznie by zrobił |
| `ssh-keygen -t ed25519 -f plik -N '' -C komentarz` | wygeneruj klucz bez frazy hasła (`-N ''`), typ ed25519 (krótszy, szybszy, bezpieczny — domyślny wybór dziś) |
| `ssh-keygen -lf klucz.pub` | odcisk (fingerprint) klucza — do weryfikacji/porównania bez ujawniania treści klucza |
| `sftp -b plik-poleceń` | tryb wsadowy — plik z poleceniami `put`/`get`/`ls`/`bye`, jeden na linię |

## 4. Przepisy (przetestowane na tym serwerze — połączenia lokalne do izolowanego `sshd` testowego na porcie 2222, poza produkcyjnym `sshd` serwera na porcie 22; mechanizm blokady portu 22 przez pośrednik i obejście przez port 443 zweryfikowane osobno wobec github.com/ssh.github.com, rozdział 2.3–2.4 — TE przepisy 1–7 nie przechodzą przez pośrednika, testują samą mechanikę `ssh`/`scp`/`sftp`)

### Przepis 1 — połączenie i wykonanie polecenia zdalnego, w pełni nieinteraktywnie

```bash
ssh -i klucz -p 2222 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o LogLevel=ERROR user@host 'polecenie'
```
Test: `POLACZONO`, `hostname`, `pwd` zdalnego hosta wypisane poprawnie, bez ŻADNEGO promptu.
`-o LogLevel=ERROR` wycisza standardowe komunikaty diagnostyczne SSH (banery, ostrzeżenia o
dodaniu klucza hosta) — czystszy wynik do dalszego parsowania.

### Przepis 2 — `ssh -G`: podgląd efektywnej konfiguracji bez łączenia

```bash
ssh -G -i klucz -p 2222 -o BatchMode=yes user@host | grep -E '^(hostname|port|identityfile) '
```
Wynik: `hostname 127.0.0.1`, `port 2222`, `identityfile klucz` — dokładnie to, czego SSH by
użyło, wypisane BEZ próby faktycznego połączenia. Przydatne do diagnostyki „dlaczego się nie
łączy” — zweryfikuj najpierw, że konfiguracja jest taka, jak zamierzano, zanim szukasz
problemu w samej sieci/tunelu.

### Przepis 3 — `scp`: transfer pliku w obie strony, weryfikacja integralności

```bash
scp -i klucz -P 2222 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    plik_lokalny user@host:sciezka/zdalna.txt
scp -i klucz -P 2222 … user@host:sciezka/zdalna.txt pobrany.txt
```
Test: plik wysłany, potwierdzony na zdalnym hoście (`cat`), pobrany z powrotem — `diff` między
oryginałem a pobranym plikiem **bez różnic**. `scp` używa **wielkiej** `-P` dla portu (w
odróżnieniu od małego `-p` w `ssh` — częsta literówka przy kopiowaniu polecenia między
programami).

### Przepis 4 — `sftp` w trybie wsadowym (nieinteraktywnym)

```bash
cat > polecenia.sftp <<EOF
put lokalny.txt zdalny.txt
ls zdalny.txt
get zdalny.txt pobrany.txt
bye
EOF
sftp -i klucz -P 2222 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -b polecenia.sftp user@host
```
Test: cztery polecenia wykonane po kolei bez żadnej interakcji, plik pobrany z powrotem
identyczny z wysłanym. `sftp` też używa **wielkiej** `-P` (jak `scp`, inaczej niż `ssh`). Tryb
wsadowy (`-b`) jest jedynym bezpiecznym sposobem użycia `sftp` w `run_program` — bez niego
`sftp` otwiera interaktywny prompt `sftp>`, który w skrypcie bez terminala zawiśnie do
`limit_s`.

### Przepis 5 — tunelowanie portu (`-L`): dostęp do usługi widocznej tylko ze zdalnego hosta

```bash
ssh -i klucz -p 2222 -o BatchMode=yes … -f -N -L 18080:127.0.0.1:9091 user@host
curl -sS http://127.0.0.1:18080/plik   # trafia w rzeczywistości do portu 9091 NA HOŚCIE ZDALNYM
```
Test: usługa HTTP nasłuchująca WYŁĄCZNIE na `127.0.0.1:9091` zdalnego hosta (niedostępna
bezpośrednio z zewnątrz) stała się dostępna lokalnie pod `127.0.0.1:18080` — `curl` na port
lokalny zwrócił `200`. `-f -N` uruchamia tunel W TLE po uwierzytelnieniu, bez wykonywania
żadnego polecenia zdalnego — pamiętaj o jawnym zamknięciu procesu SSH tunelu na końcu skryptu
(`pkill`/zapisany PID), inaczej zostaje aktywny do końca `run_program`.

### Przepis 6 — `ssh-keygen`: generowanie klucza i odcisk

```bash
ssh-keygen -t ed25519 -f klucz -N '' -C "opis@kontekst"
ssh-keygen -lf klucz.pub
```
Test: klucz ed25519 wygenerowany bez frazy hasła (`-N ''` — konieczne w automatyzacji, fraza
hasła wymagałaby interaktywnego wpisania przy KAŻDYM użyciu klucza), odcisk `SHA256:…` wypisany
do weryfikacji tożsamości klucza bez ujawniania treści prywatnej. Dla porównania wygenerowano
też klucz RSA 2048-bitowy — plik klucza prywatnego **1811 bajtów** (RSA) wobec **411 bajtów**
(ed25519) — ed25519 jest krótszy, szybszy w operacjach kryptograficznych i uznawany za
bezpieczniejszy wybór domyślny w 2026 roku; RSA głównie dla zgodności ze starszymi systemami.

### Przepis 7 — uprawnienia pliku klucza: SSH odmawia luźnych uprawnień

```bash
chmod 600 klucz     # OBOWIĄZKOWE po zapisaniu klucza z pliki_tekstowe (domyślne uprawnienia zapisu bywają szersze)
```
`ssh`/`scp`/`sftp` **odmawiają** użycia klucza prywatnego czytelnego dla grupy/innych
(`Permissions … are too open`) — plik klucza dostarczony przez `pliki_tekstowe` w `run_program`
nie ma z góry gwarantowanych uprawnień 600, więc `chmod 600` po zapisaniu jest obowiązkowym
pierwszym krokiem, nie opcjonalnym zabezpieczeniem.

## 4a. Praca na serwerach Danaco z sesji konta (admin, agent) — sprawdzone 01.10.2026

Poza piaskownicą `run_program` konta mają zwykłą sieć i konfigurację `~/.ssh/config`: aliasy
`danaco-nexus`, `danaco-server`, `danaco-system`, `danaco-web`, `danaco-data` (użytkownik `admin`,
klucz techniczny `~/.ssh/serwery_ed25519`), komputer właściciela `komputer` przez skok
`ProxyJump danaco-server`. Systemowo `StrictHostKeyChecking accept-new` (nowy host dopisywany,
ZMIENIONY klucz hosta — odmowa) i `HashKnownHosts yes`. Zasada: łącz się aliasem, nie adresem —
konfiguracja (klucz, użytkownik, skok) jest w jednym miejscu, `ssh -G alias` pokazuje efekt.

### Przepis A. Polecenie na kilku serwerach naraz, z czytelnym wynikiem

```bash
printf '%s\n' danaco-server danaco-system danaco-web danaco-data |
  xargs -P4 -I{} ssh -o BatchMode=yes -o ConnectTimeout=5 {} \
    'echo "$(hostname) load=$(cut -d" " -f1 /proc/loadavg) dysk=$(df --output=pcent / | tail -1)"'
```

Pomiar: cztery serwery po kolei 2,6 s, równolegle (`-P4`) 0,49 s. Każdy wiersz zaczyna się od
`hostname` — bez tego wyniki równoległe nie dają się przypisać. `ConnectTimeout=5` zamienia
niedostępny serwer w szybki błąd (kod 255) zamiast minut czekania. Zmiany (nie odczyty) rób
sekwencyjnie i przerywaj na pierwszym błędzie — równoległa zmiana psuje wszystkie serwery naraz.
Powyżej kilku poleceń i serwerów — playbook (skill `ansible`).

### Przepis B. Wiele krótkich połączeń — multipleksowanie

```bash
CP="$TMPDIR/cm-%C"     # %C = skrót; ścieżka gniazda musi mieć < 108 znaków
ssh -o ControlMaster=auto -o ControlPath="$CP" -o ControlPersist=60 danaco-web true
ssh -o ControlPath="$CP" danaco-web 'polecenie'      # kolejne połączenia przez gniazdo
ssh -o ControlPath="$CP" -O check danaco-web           # Master running (pid=…)
ssh -o ControlPath="$CP" -O exit danaco-web            # zamknięcie
```

Pomiar: zwykłe `ssh danaco-web true` 0,30–0,68 s, przez gniazdo 0,01 s. Opłaca się przy pętlach
po plikach (`rsync -e "ssh -o ControlPath=$CP"`, wiele `scp`). Gniazdo trzymaj w `$TMPDIR` (prawa
700), nigdy we wspólnym `/tmp`; zamknij `-O exit` po pracy.

### Przepis C. Tożsamość serwera — weryfikacja odcisku zamiast `StrictHostKeyChecking=no`

```bash
H=$(ssh -G danaco-web | awk '/^hostname /{print $2}')
ssh-keyscan -t ed25519 -T 5 "$H" > skan.txt; ssh-keygen -lf skan.txt   # 256 SHA256:r9fH…
ssh-keygen -F "$H" -f ~/.ssh/known_hosts >/dev/null && echo "znany"     # wpis istnieje
```

Odcisk ze skanu porównaj z odciskiem odczytanym na samym serwerze innym kanałem
(`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` w konsoli dostawcy). `REMOTE HOST
IDENTIFICATION HAS CHANGED` po reinstalacji serwera: potwierdź nowy odcisk tą drogą, dopiero potem
`ssh-keygen -R "$H"`. Nigdy nie „naprawiaj” tego komunikatu wyłączeniem sprawdzania.

### Przepis D. Podpis pliku kluczem SSH (bez GPG)

```bash
ssh-keygen -Y sign -f klucz -n plik raport.txt              # → raport.txt.sig
# plik zaufanych: „tożsamość klucz_publiczny” w jednym wierszu
ssh-keygen -Y verify -f dozwoleni -I proba@danaco -n plik -s raport.txt.sig < raport.txt
```

Sprawdzone: `Good "plik" signature for proba@danaco with ED25519 key SHA256:…`, kod 0; po zmianie
pliku `Signature verification failed: incorrect signature`, kod 255. Przestrzeń nazw (`-n`) musi
być ta sama przy podpisie i weryfikacji — zapobiega użyciu podpisu np. commita jako podpisu pliku.
Git podpisuje commity tym samym mechanizmem (`gpg.format=ssh`).

### Przepis E. Kody wyjścia i diagnoza

`ssh host polecenie` zwraca kod polecenia zdalnego; **255** = błąd samego SSH (sieć, klucz, host).
`ssh -o ConnectTimeout=3 -p 2 danaco-web true` → `connect to host … port 2: Connection timed out`.
Diagnoza po kolei: `ssh -G alias` (co SSH zrobi), `ssh -v alias true 2>&1 | grep -E
'Authenticat|Offering|denied'` (który klucz poszedł), `nc -vz host 22` (czy port w ogóle
odpowiada). Klucz z prawami szerszymi niż 600 jest ignorowany (przepis 7).

## 5. Jakość, wydajność, limity i typowe błędy

- **Bez `ProxyCommand` (rozdział 2.3) `ssh`/`scp`/`sftp` w `run_program` nie łączą się z NICZYM**
  — sieć w piaskownicy nie ma bezpośredniego dostępu poza pośrednikiem, a pośrednik rozumie tylko
  HTTP(S)/`CONNECT`; `ProxyCommand` z `nc -X connect -x` jest niezbędny nawet dla port 443.
- **Port docelowy inny niż 80/443 = odmowa pośrednika (403), nie błąd sieci ani SSH** — od zmiany
  W2b tunelowanie na port 22 jest zablokowane bezwarunkowo (rozdział 2.3); zanim zaczniesz
  debugować klucze/uwierzytelnienie przy nieudanym połączeniu przez `ProxyCommand`, sprawdź gołym
  `nc -X connect -x 127.0.0.1:3128 host port`, czy w ogóle dostajesz `200 Connection established`
  — `403` na tym etapie oznacza port poza dozwoloną listą, nie problem z samym SSH.
- **Tunelowanie `-L`/`-R` (przepis 5) do hosta zdalnego wymaga NAJPIERW nawiązania połączenia SSH
  z tym hostem** — samo ustawienie tunelu nie omija ograniczenia portu: jeśli host docelowy nie
  słucha SSH na 443, tunel się nie założy niezależnie od tego, co ma płynąć przez `-L`.
- **`StrictHostKeyChecking=no` wyłącza ochronę przed atakiem pośrednika (MITM)** — akceptowalne
  dla połączenia do hosta, którego tożsamość i tak nie jest tu niezależnie weryfikowana (typowy
  przypadek agenta łączącego się z infrastrukturą klienta po raz pierwszy w ramach zadania), ale
  ŚWIADOMIE: gdy tożsamość zdalnego hosta ma krytyczne znaczenie (np. wielokrotne połączenia do
  tego samego serwera produkcyjnego), rozważ zapisanie i porównanie odcisku klucza hosta
  (`ssh-keyscan` + `ssh-keygen -lf`) zamiast bezwarunkowego pomijania weryfikacji.
- **`BatchMode=yes` jest obowiązkowe**, nie opcjonalne — bez niego każde pytanie (hasło, fraza
  klucza, potwierdzenie klucza hosta) wisi do `limit_s` zamiast dać czytelny błąd w ułamku
  sekundy.
- **Niespójność `-p`/`-P` między `ssh` a `scp`/`sftp`** (przepisy 1, 3, 4) — częsta literówka
  przy kopiowaniu poleceń między tymi trzema programami; zawsze sprawdzaj, z którym programem
  akurat pracujesz.
- **Klucz z niewłaściwymi uprawnieniami cicho blokuje połączenie** (przepis 7) — pierwszy krok
  diagnostyki „SSH nie chce się połączyć mimo poprawnego klucza” to zawsze `ls -la klucz` i
  `chmod 600`.
- **`git`/`rsync` przez transport SSH mają TE SAME ograniczenie portu** — `GIT_SSH_COMMAND="ssh -o
  ProxyCommand='…' -p 443"` dla gita, `rsync -e "ssh -o ProxyCommand='…' -p 443"` dla rsync —
  i to samo pytanie najpierw: czy host docelowy w ogóle serwuje SSH na 443 (rozdział 2.4);
  jeśli nie, jedyna droga to HTTPS, nie SSH.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`git` — pierwszy wybór to HTTPS, nie SSH**: patrz skill `git` — `git clone https://…` działa
  przez pośrednika bez żadnego z ograniczeń tego rozdziału; sięgaj po `git` przez SSH (rozdział
  2.4) tylko gdy HTTPS naprawdę nie jest dostępny dla danego repozytorium.
- **`rsync` przez SSH**: skill `rsync` (rozdział 1, „czym zastąpić”) — te same ograniczenie portu
  co w rozdziale 2.4 tego skilla.
- **`ssh-keygen` → `scp`/`pliki_tekstowe`**: wygenerowany klucz publiczny trzeba dostarczyć na
  docelowy serwer (`authorized_keys`) ZANIM klucz prywatny posłuży do uwierzytelnienia — to
  krok poza zasięgiem samego `ssh` (zwykle ręczna czynność administratora docelowego serwera
  albo API dostawcy infrastruktury).
- **Weryfikacja wyniku:** sprawdzaj kod wyjścia `ssh` (0 = polecenie zdalne zwróciło 0; SSH samo
  w sobie propaguje kod wyjścia polecenia zdalnego, nie tylko „połączenie się udało”) — kod 255
  to zawsze błąd SAMEGO SSH (sieć/uwierzytelnienie/host), odróżnialny od kodu zwróconego przez
  polecenie zdalne. Dla `scp`/`sftp` porównuj sumę kontrolną/rozmiar przesłanego pliku
  (`sha256sum`) po transferze, nie tylko brak komunikatu błędu.

## 7. Licencja

OpenSSH: **licencja BSD** (permisywna, bez ograniczeń komercyjnych). Wolne oprogramowanie, brak
modeli, brak komponentów o licencji niekomercyjnej.
