---
skill: danaco-trash-fuse
danaco-id: danaco-id-0096
program: danaco-trash-fuse
plik: references/apparmor-systemd-deployment.md
temat: "Wdrożenie warstwy kosza: uprawnienia roota, AppArmor fusermount3, cykl życia kosza po stronie usług, stan wdrożenia i współpraca z nakładką rm"
---

# Wdrożenie warstwy kosza: AppArmor, root i usługi kosza

## Kiedy czytać ten plik

Czytaj go, gdy montaż kończy się `Permission denied` mimo `sudo`, gdy zgłasza
`allow_other only allowed if 'user_allow_other'`, gdy trzeba napisać regułę AppArmor dla punktu montażu, albo
gdy trzeba ustalić, co dzieje się z koszem po stronie usług serwera (zakładanie katalogów, opróżnianie) i jak
sprawdzić stan wdrożenia. Plan wdrożenia i kandydaci na poprawki kodu są w `SKILL.md`. Wszystkie zmiany w
`/etc`, AppArmor i systemd są decyzją właściciela serwera.

## Spis treści

1. Uprawnienia: dlaczego root
2. AppArmor ogranicza punkty montażu
3. Cykl życia kosza poza programem
4. Stan wdrożenia i współpraca z nakładką rm

## 1. Uprawnienia: dlaczego root

Program montuje z opcją `AllowOther`, wpisaną na stałe w kodzie źródłowym (`/danaco-nexus/danaco-programs/agents/narzedzia-danaco/kosz-fuse/main.go`),
a nie jako flaga wiersza poleceń. Jądro wymaga do tego roota albo wpisu `user_allow_other` w `/etc/fuse.conf`.
Na serwerze wpis jest zakomentowany. Konto zwykłe kończy próbę montażu komunikatem:

```
fusermount3: option allow_other only allowed if 'user_allow_other' is set in /etc/fuse.conf
montaz nieudany: fusermount exited with code 256
```

To nie jest błąd programu, tylko zamierzone zachowanie jądra. Program jest zaprojektowany jako usługa systemd
działająca jako root, żeby kosz był widoczny i dostępny dla wszystkich kont sesyjnych korzystających z katalogu
projektów. Nie obchodź komunikatu zmianą `/etc/fuse.conf` bez zgody administratora.

## 2. AppArmor ogranicza punkty montażu

`go-fuse` montuje przez `/usr/bin/fusermount3`, a ten działa pod profilem AppArmor
`/etc/apparmor.d/fusermount3`. Profil dopuszcza montaż FUSE wyłącznie pod:

- `@{HOME}/**`,
- `/mnt/**`,
- `/media/**`,
- `/run/user/<uid>/**`,
- `/tmp/**`,
- lokalnie dopuszczony `/danaco/**/win_toolchain/vs_files/` (dla Chromium).

Montaż jako root z punktem w `/danaco-nexus/danaco-cache/accounts/danaco-official/tmp/...` zakończył się (sprawdzone 1 października 2026):

```
/usr/bin/fusermount3: mount failed: Permission denied
montaz nieudany: fusermount exited with code 256
```

W dzienniku jądra (`sudo journalctl -k | grep fusermount3`) widać
`apparmor="DENIED" operation="mount" info="failed mntpnt match" profile="fusermount3"`.

Skutek: montaż nad `/danaco-nexus/danaco-projects` nie zadziała ani z `sudo`, ani z `user_allow_other`, dopóki właściciel
nie doda reguły w `/etc/apparmor.d/local/fusermount3` (profil ma `include if exists <local/fusermount3>`),
na przykład:

```
mount fstype=fuse.danaco-kosz options=(nosuid,nodev) options in (rw,noatime) -> /danaco/<punkt>/,
umount /danaco/<punkt>/,
```

i nie przeładuje profilu poleceniem `apparmor_parser -r /etc/apparmor.d/fusermount3`. Do prób wystarcza
pusty punkt montażu w `/tmp/**`; źródło i kosz mogą leżeć gdzie indziej, ale na tym samym systemie plików.

## 3. Cykl życia kosza poza programem

- `danaco-trash-permissions.timer` (co 15 minut) uruchamia `/usr/local/sbin/danaco-trash-permissions`: zakłada `/danaco-nexus/danaco-trash` z prawami
  `root:admin 3770` (setgid grupy, sticky: nikt nie skasuje cudzego wpisu) oraz katalogi projektów.
- `danaco-trash-cleanup.timer` (codziennie) uruchamia `/usr/local/sbin/danaco-trash-cleanup`: kasuje wpisy leżące w
  koszu ponad dobę (`find -ctime +0`, decyzja właściciela z 29 września 2026).
- Program tylko przenosi. Nie ma wbudowanego czyszczenia starych wpisów, więc polityka retencji to osobny
  mechanizm; bez niego `/danaco-nexus/danaco-trash` rośnie bez ograniczeń.
- Nakładka `rm` nie przenosi do kosza plików z `/tmp`, `/var/tmp`, `$TMPDIR` kont
  (`/danaco-nexus/danaco-cache/accounts/*/tmp`) i kilku katalogów roboczych Nexusa. Tam `rm` kasuje od razu.
- Natychmiastowe opróżnienie wpisu to polecenie właściciela, poza zakresem agenta.

## 4. Stan wdrożenia i współpraca z nakładką rm

Stan sprawdzony 10 października 2026 na danaco-nexus: warstwa FUSE nie jest wdrożona. `/danaco-nexus/danaco-projects`
to zwykły katalog, nie ma jednostki systemd montującej `danaco-trash-fuse`, a `/proc/self/mounts` nie pokazuje żadnego
`fuse.danaco-kosz`. Kasowanie przez SFTP chroni osobno biblioteka `/usr/local/lib/danaco-kosz-sftp.so`. Działają jedynie `danaco-trash-cleanup.timer` i `danaco-trash-permissions.timer`.

Dopóki warstwa nie jest zamontowana, ochronę zapewnia tylko nakładka `/danaco-nexus/danaco-programs/bin/rm`, działająca
wyłącznie dla polecenia `rm` wywołanego przez `PATH`. `find -delete`, `unlink()`, programy kasujące wprost,
SFTP i `/usr/bin/rm` kasują nieodwracalnie. Po wdrożeniu warstwy nakładka sama to wykryje: sprawdza w
`/proc/self/mounts` wpis ` /danaco-nexus/danaco-projects fuse.danaco-kosz ` i przekazuje kasowanie do `/bin/rm`, żeby nie
przenosić pliku dwa razy.

Sprawdzenie stanu:

```bash
grep ' /danaco-nexus/danaco-projects fuse.danaco-kosz ' /proc/self/mounts || echo "warstwa FUSE nieaktywna"
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-trash-fuse` · danaco-id-0096 · plik `references/apparmor-systemd-deployment.md`
