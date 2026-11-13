---
name: ssh
description: "Łączy się z serwerem zdalnym klientem OpenSSH 10.2: polecenia i skrypty bez pytań (BatchMode), kopiowanie scp i sftp, tunele portów (-L, -R, -D), skok przez serwer pośredni (-J), multipleksowanie połączeń, aliasy serwerów Danaco, klucze i weryfikacja klucza hosta, podpis pliku kluczem SSH. Używaj zawsze, gdy trzeba wykonać polecenie na innym serwerze, sprawdzić kilka serwerów naraz, dostać się do bazy albo panelu dostępnego tylko na serwerze, przesłać plik, przygotować klucz wdrożeniowy albo zdiagnozować „SSH nie łączy”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0341
  program: ssh
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "OpenSSH_10.2p1"
---

# ssh

Klient OpenSSH. Ten sam kanał wykorzystują `scp`, `sftp`, `rsync -e ssh`, `git` (adresy `git@…`)
i `ansible`, więc opcje i diagnoza z tego pliku dotyczą ich wszystkich.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ssh` → `/danaco-nexus/danaco-programs/bin/ssh` |
| wersja | OpenSSH_10.2p1 Ubuntu-2ubuntu3.6, OpenSSL 3.5.5 |
| aliasy konta `danaco-official` | `danaco-nexus`, `danaco-kvm-gra2`, `danaco-nexus-public`, `danaco-kvm-gra2-public` (użytkownik `danaco-official`, klucz `/etc/danaco/secrets/servers/danaco-official-danaco-kvm`), `danaco-official-pc` (komputer właściciela, `ProxyCommand danaco-pc-route`); konfiguracja w `/etc/ssh/ssh_config.d/` |
| zaufanie hostom | `StrictHostKeyChecking yes` i `IdentitiesOnly yes` (nieznany albo zmieniony klucz hosta — odmowa) |
| kod wyjścia | kod polecenia zdalnego; **255** to błąd samego SSH (sieć, klucz, host) |
| serwer do prób | `scripts/sshd-proba.sh start` — jednorazowy `sshd` bez roota na 127.0.0.1 z aliasem `proba` |

Łącz się aliasem, nie adresem: użytkownik, klucz i skok są w jednym miejscu, a `ssh -G alias`
pokazuje, co SSH naprawdę zrobi. W piaskownicy klientów Nexusa sieć wychodzi tylko przez proxy
na portach 80 i 443 — `references/nexus-sandbox.md`.

Kiedy co innego: synchronizacja katalogów — `rsync -e ssh`; tunel, który ma sam wracać po
zerwaniu — `autossh`; wiele serwerów i powtarzalna konfiguracja — `ansible`; sieć prywatna
między maszynami — `tailscale`; długa sesja interaktywna odporna na rozłączenie — `ssh` i `tmux`
na serwerze; pliki przez HTTP — `curl`.

## Zasady w skryptach

- Zawsze `-o BatchMode=yes` (w aliasach Danaco ustaw jawnie): brak klucza daje błąd w ułamku
  sekundy zamiast pytania o hasło, które zawiesza zadanie.
- `-o ConnectTimeout=5` zamienia niedostępny serwer w szybki kod 255.
- `-T` przy poleceniach wsadowych (bez pseudoterminala, bez komunikatu „Pseudo-terminal will not
  be allocated”).
- Klucz nowego hosta dopisuj po weryfikacji odcisku, nigdy `StrictHostKeyChecking=no`; zmieniony klucz hosta
  weryfikuj odciskiem (`/danaco-nexus/danaco-programs/catalog/skills/ssh/references/danaco-servers.md`).
- `scp` i `sftp` mają port `-P` (wielka litera), `ssh` — `-p`.

## Przepisy

Każdy przepis stawia własny `sshd` na wolnym porcie 127.0.0.1 i zatrzymuje go na końcu.

### Polecenie zdalne i kod wyjścia

```bash przepis
"$SKILL_DIR/scripts/sshd-proba.sh" start > /dev/null
trap '"$SKILL_DIR/scripts/sshd-proba.sh" stop > /dev/null' EXIT
ssh -F sshd-proba/config -T proba 'echo "zdalnie jako $(id -un)"; exit 7' || echo "kod=$?"
ssh -F sshd-proba/config -T -p 1 proba true 2>/dev/null || echo "kod=$?"
# oczekiwane: zdalnie jako
# oczekiwane: kod=7
# oczekiwane: kod=255
```

### Kopiowanie scp i sftp wsadowo

```bash przepis
"$SKILL_DIR/scripts/sshd-proba.sh" start > /dev/null
trap '"$SKILL_DIR/scripts/sshd-proba.sh" stop > /dev/null' EXIT
mkdir -p zdalny && echo "faktura 2026" > lokalny.txt
scp -F sshd-proba/config lokalny.txt "proba:$PWD/zdalny/kopia.txt"
printf 'get %s/zdalny/kopia.txt pobrany.txt\nbye\n' "$PWD" > polecenia.sftp
sftp -F sshd-proba/config -b polecenia.sftp proba > /dev/null
cmp lokalny.txt pobrany.txt && echo identyczne
# oczekiwane: identyczne
```

`sftp` bez `-b` otwiera interaktywny znak zachęty i w skrypcie wisi do limitu czasu.

### Tunel do usługi widocznej tylko na serwerze

```bash przepis
"$SKILL_DIR/scripts/sshd-proba.sh" start > /dev/null
mkdir -p www && echo "panel tylko lokalny" > www/index.html
python3 -m http.server 38217 --bind 127.0.0.1 --directory www > /dev/null 2>&1 & www=$!
trap 'ssh -F sshd-proba/config -S tunel.sock -O exit proba 2>/dev/null; kill $www; "$SKILL_DIR/scripts/sshd-proba.sh" stop > /dev/null' EXIT
for _ in $(seq 30); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38217/ && break; sleep 0.2; done
ssh -F sshd-proba/config -f -N -M -S tunel.sock -o ExitOnForwardFailure=yes -L 38218:127.0.0.1:38217 proba
curl -s --noproxy '*' http://127.0.0.1:38218/
# oczekiwane: panel tylko lokalny
```

`-L lokalny:host:port` łączy port lokalny z `host:port` widzianym z serwera. `-M -S gniazdo`
pozwala zamknąć tunel `-O exit` bez szukania PID (`pkill -f` łatwo trafia we własną powłokę).
`ExitOnForwardFailure=yes` kończy SSH błędem, gdy port lokalny jest zajęty, zamiast cicho działać
bez tunelu.

### Multipleksowanie i podgląd konfiguracji

```bash przepis
"$SKILL_DIR/scripts/sshd-proba.sh" start > /dev/null
trap '"$SKILL_DIR/scripts/sshd-proba.sh" stop > /dev/null' EXIT
ssh -F sshd-proba/config -o ControlMaster=auto -o ControlPath=cm.sock -o ControlPersist=60 proba true
ssh -F sshd-proba/config -o ControlPath=cm.sock -O check proba 2>&1
ssh -F sshd-proba/config -o ControlPath=cm.sock -O exit proba 2>&1
ssh -G -F sshd-proba/config proba | grep -E '^(batchmode|stricthostkeychecking) '
# oczekiwane: Master running
# oczekiwane: Exit request sent.
# oczekiwane: batchmode yes
# oczekiwane: stricthostkeychecking accept-new
```

Przez gniazdo kolejne połączenie trwa 0,06 s zamiast 0,24 s (na serwerach Danaco 0,01 s zamiast
0,3–0,7 s) — opłaca się w pętlach `scp` i `rsync`. Ścieżka gniazda musi mieć mniej niż 108 znaków:
`$TMPDIR/…/cm-%C` kończy się „too long for Unix domain socket”, więc używaj krótkiej ścieżki
względnej albo `$XDG_RUNTIME_DIR/ssh-%C`. `ssh -G` wypisuje efektywną konfigurację bez łączenia.

## Wzorce na serwerach Danaco

```bash
ssh -o BatchMode=yes -o ConnectTimeout=5 -T danaco-kvm-gra2 'systemctl is-active incus'
printf '%s\n' danaco-nexus danaco-kvm-gra2 |
  xargs -P2 -I{} ssh -o BatchMode=yes -o ConnectTimeout=5 -T {} 'echo "$(hostname) $(cut -d" " -f1 /proc/loadavg)"'
ssh -J danaco-kvm-gra2 -o BatchMode=yes uzytkownik@10.0.0.5 true          # skok przez bastion
ssh -o BatchMode=yes -N -L 5433:127.0.0.1:5432 danaco-kvm-gra2          # baza z drugiego serwera
rsync -a -e 'ssh -o BatchMode=yes' katalog/ danaco-kvm-gra2:/srv/strona/
```

Odczyty z wielu serwerów rób równolegle, zmiany —
sekwencyjnie, z przerwaniem na pierwszym błędzie.

## Diagnoza „nie łączy”

1. `ssh -G alias | grep -E '^(hostname|port|user|identityfile|proxyjump|proxycommand) '` — czy
   konfiguracja jest taka, jak zamierzona.
2. `ssh -v -o BatchMode=yes alias true 2>&1 | grep -E 'Connecting|Authenticat|Offering|denied'` —
   gdzie się zatrzymuje: sieć, klucz hosta czy uwierzytelnienie.
3. `Permission denied (publickey)` — klucz nie jest w `authorized_keys` albo ma prawa szersze niż
   600 (`Permissions … are too open`, klucz zignorowany).
4. `Connection timed out` — zapora albo zły port; `Connection refused` — nic nie słucha.
5. `REMOTE HOST IDENTIFICATION HAS CHANGED` — zweryfikuj nowy odcisk innym kanałem, dopiero potem
   `ssh-keygen -R host`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt wisi bez komunikatu | pytanie o hasło lub klucz hosta | `-o BatchMode=yes` |
| kod 255 | błąd SSH, nie polecenia | diagnoza wyżej |
| `-P` nie działa w `ssh` | port to `-p` w `ssh`, `-P` w `scp` i `sftp` | właściwa litera |
| tunel „działa”, ale port martwy | zajęty port lokalny bez `ExitOnForwardFailure` | `-o ExitOnForwardFailure=yes` |
| `too long for Unix domain socket` | długa `ControlPath` | ścieżka krótsza niż 108 znaków |
| zmienne `$X` podstawione lokalnie | polecenie w cudzysłowie podwójnym | apostrofy wokół polecenia zdalnego |
| tunel zostaje po skrypcie | `-f -N` bez zamknięcia | `-M -S gniazdo` i `-O exit` w `trap` |

## Pliki paczki

- `scripts/sshd-proba.sh` — sięgaj po niego, gdy trzeba sprawdzić polecenie `ssh`, `scp`, `sftp`,
  tunel albo `rsync -e ssh` bez dotykania prawdziwego serwera.
- `references/danaco-servers.md` — sięgaj przy pracy na serwerach Danaco: aliasy, komputer
  właściciela, weryfikacja odcisku klucza hosta, klucze ed25519, podpis pliku `ssh-keygen -Y`.
- `references/nexus-sandbox.md` — sięgaj, gdy SSH ma działać z piaskownicy klienta Nexusa
  (proxy tylko 80 i 443, SSH przez port 443).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssh` · danaco-id-0341 · plik `SKILL.md`
