---
skill: ssh
danaco-id: danaco-id-0341
program: ssh
plik: references/piaskownica-nexusa.md
temat: "SSH z piaskownicy klientów Nexusa: pośrednik tylko na portach 80 i 443, SSH przez port 443"
---

# SSH z piaskownicy klientów Nexusa

## Kiedy czytać ten plik

Gdy polecenie SSH, `scp`, `sftp`, `git@…` albo `rsync -e ssh` ma działać w zadaniu uruchamianym
w piaskownicy Nexusa (narzędzie `run_program`), a nie w sesji konta admin lub agent.

## Ograniczenie sieci

Piaskownica nie ma bezpośredniej sieci; jedyna droga to pośrednik HTTP na `127.0.0.1:3128`
(`HTTP_PROXY`, `HTTPS_PROXY`). `ssh` nie czyta tych zmiennych — otwiera surowe połączenie TCP,
które nigdzie nie dochodzi. Pośrednik obsługuje `CONNECT`, ale przepuszcza tylko porty z ustawienia
`NEXUS_POSREDNIK_PORTY` (domyślnie 80 i 443). `CONNECT host:22` kończy się odpowiedzią
`HTTP/1.1 403 Odmowa` w pośredniku, zanim pakiet wyjdzie do hosta — żaden `ProxyCommand`, `nc`
ani `socat` tego nie obejdzie.

## Obejścia w kolejności

1. **HTTPS zamiast SSH** — `git clone https://host/repo.git` z tokenem zamiast `git@host:repo`.
   Działa od razu przez pośrednika.
2. **SSH na porcie 443, tylko gdy host go oferuje** — GitHub udostępnia `ssh.github.com:443`:

   ```bash
   ssh -o ProxyCommand="/usr/bin/nc -X connect -x 127.0.0.1:3128 %h %p" \
       -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=./known_hosts \
       -i ./klucz -p 443 -T git@ssh.github.com
   ```

   Odpowiedź `Permission denied (publickey)` oznacza, że tunel i wymiana kluczy zadziałały, a klucz
   nie jest zarejestrowany. Przed użyciem innego hosta sprawdź, czy na 443 odpowiada baner
   `SSH-2.0-…`, a nie HTTPS. Dla gita: `GIT_SSH_COMMAND="ssh -o ProxyCommand='…' -p 443"`, dla
   rsync: `rsync -e "ssh -o ProxyCommand='…' -p 443"`.
3. **Host bez HTTPS i bez SSH na 443** — z piaskownicy nieosiągalny; potrzebny inny kanał (API,
   webhook) albo praca z sesji konta.

## Brak konfiguracji konta

`HOME` piaskownicy jest pusty: nie ma `~/.ssh/config`, kluczy ani `known_hosts`. Każde wywołanie
podaje jawnie `-i klucz` (po zapisaniu `chmod 600`), `-o BatchMode=yes` i
`-o UserKnownHostsFile=./known_hosts` z `accept-new` — inaczej domyślne pytanie o klucz hosta
zawiesi zadanie do limitu czasu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssh` · danaco-id-0341 · plik `references/piaskownica-nexusa.md`
