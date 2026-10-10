---
skill: ssh
danaco-id: danaco-id-0341
program: ssh
plik: references/serwery-danaco.md
temat: "Serwery Danaco z kont admin i agent: aliasy, weryfikacja klucza hosta, klucze ed25519, podpis pliku kluczem SSH"
---

# Serwery Danaco: aliasy, tożsamość hostów, klucze i podpisy

## Kiedy czytać ten plik

Gdy pracujesz z konta admin lub agent na serwerach Danaco albo komputerze właściciela, gdy SSH
zgłasza zmieniony klucz hosta, gdy trzeba wygenerować klucz wdrożeniowy albo podpisać plik.

## Aliasy

Konfiguracja konta (`~/.ssh/config`) zawiera aliasy `danaco-nexus`, `danaco-server`,
`danaco-system`, `danaco-web`, `danaco-data` (użytkownik `admin`, port 22, klucz techniczny
`~/.ssh/serwery_ed25519`) oraz `komputer` — komputer właściciela przez
`ProxyCommand /usr/local/sbin/danaco-komputer-droga %h %p`. Systemowo obowiązuje
`StrictHostKeyChecking accept-new` (nowy host dopisany, zmieniony klucz — odmowa) i
`HashKnownHosts yes` (w `known_hosts` są skróty, nie nazwy; szukaj `ssh-keygen -F host`).
Sprawdzone 10.10.2026: `ssh -o BatchMode=yes -o ConnectTimeout=5 danaco-server hostname` zwraca
`danaco-server`, kod 0.

Zasady: czytaj z wielu serwerów równolegle, zmieniaj sekwencyjnie; każdy wiersz wyniku poprzedzaj
`hostname`; powyżej kilku poleceń i serwerów przejdź na playbook `ansible`.

## Tożsamość serwera zamiast wyłączania sprawdzania

```bash
H=$(ssh -G danaco-web | awk '/^hostname /{print $2}')
ssh-keyscan -t ed25519 -T 5 "$H" > skan.txt && ssh-keygen -lf skan.txt
ssh-keygen -F "$H" > /dev/null && echo "host znany"
```

Odcisk ze skanu porównaj z odczytanym na samym serwerze innym kanałem (konsola dostawcy:
`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`). Po reinstalacji serwera komunikat
`REMOTE HOST IDENTIFICATION HAS CHANGED` naprawiasz dopiero po tej weryfikacji: `ssh-keygen -R "$H"`.
Nigdy `StrictHostKeyChecking=no` — wyłącza ochronę przed podszyciem się pod serwer.

## Klucze

```bash
ssh-keygen -t ed25519 -N '' -C "wdrozenie@projekt" -f klucz-wdrozenia
ssh-keygen -lf klucz-wdrozenia.pub          # odcisk do porównania bez ujawniania klucza
chmod 600 klucz-wdrozenia
```

ed25519 to domyślny wybór (plik prywatny 411 B wobec 1811 B dla RSA 2048); RSA tylko dla starych
systemów. Klucz bez frazy (`-N ''`) jest potrzebny w automatyzacji — ogranicz go po stronie serwera
w `authorized_keys` (`restrict,command="…",from="adres"`). Klucz prywatny z prawami szerszymi niż
600 jest ignorowany (`Permissions … are too open`). Klucze kont nigdy nie trafiają na ekran ani do
plików poza miejscami 0600.

## Podpis pliku kluczem SSH

```bash
ssh-keygen -Y sign -f klucz -n plik raport.txt               # tworzy raport.txt.sig
echo "proba@danaco $(cat klucz.pub)" > dozwoleni
ssh-keygen -Y verify -f dozwoleni -I proba@danaco -n plik -s raport.txt.sig < raport.txt
```

Sprawdzone 10.10.2026: `Good "plik" signature for proba@danaco with ED25519 key SHA256:…`, kod 0;
po zmianie pliku `Signature verification failed: incorrect signature`, kod 255. Przestrzeń nazw
`-n` musi być ta sama przy podpisie i weryfikacji — dzięki temu podpisu commita nie da się użyć
jako podpisu pliku. Git podpisuje commity tym mechanizmem (`gpg.format=ssh`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssh` · danaco-id-0341 · plik `references/serwery-danaco.md`
