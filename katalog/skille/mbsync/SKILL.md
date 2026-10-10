---
name: mbsync
description: "mbsync (isync 1.5.1): synchronizuje skrzynki IMAP z lokalnym katalogiem Maildir w jednym albo obu kierunkach, z zapamiętanym stanem flag i usunięć, także Maildir z Maildirem; tryb tylko pobierania (Sync Pull, Expunge None) do bezpiecznej kopii skrzynki klienta, lista par skrzynek (-l), hasło przez PassCmd z pliku. Używaj zawsze, gdy trzeba pobrać kopię skrzynki IMAP do analizy (notmuch), regularnie synchronizować pocztę do Maildira, przygotować konfigurację synchronizacji dla klienta albo zdiagnozować błąd połączenia lub konfiguracji mbsync. Migrację między dwoma serwerami IMAP wykonuje imapsync, pojedyncze operacje na skrzynce himalaya."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0302
  program: mbsync
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.5.1"
---

# mbsync

mbsync łączy dwa „magazyny” (IMAP albo Maildir) kanałem i zapisuje stan synchronizacji, więc
kolejne przebiegi przenoszą tylko zmiany: nowe wiadomości, flagi i usunięcia. Domyślnie działa w
obie strony — dlatego kopię skrzynki klienta rób zawsze w trybie tylko pobierania, żeby pomyłka po
stronie lokalnej nie skasowała niczego na serwerze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mbsync` → nakładka `bin/mbsync` (pakiet isync w `poczta/isync/program`) |
| wersja | `mbsync --version` → `isync 1.5.1` |
| konfiguracja | zawsze `mbsync -c plik` — domyślny `~/.mbsyncrc` w zamkniętym domu nie powstanie |
| ścieżki | wersja przenośna nie podlega profilowi AppArmor pakietu systemowego: Maildir może leżeć w katalogu projektu |
| sieć | z sesji konta porty IMAP (143, 993) są osiągalne |
| aliasy | `mbsync-get-cert` (pobiera certyfikat serwera IMAP), `mdconvert` (konwersja formatu Maildir) |

Kiedy co innego: migracja skrzynek między dwoma serwerami IMAP — `imapsync`; odczyt, wyszukanie
i wysyłka bez lokalnej kopii — `himalaya`; przeszukiwanie pobranej poczty — `notmuch`; wysyłka —
`msmtp`; plik PST z Outlooka — `readpst`.

## Przepisy

### Kopia Maildir → Maildir w trybie tylko pobierania

```bash przepis
mkdir -p zrodlo/cur zrodlo/new zrodlo/tmp kopia
printf 'From: Anna <anna@klient.pl>\nTo: biuro@danaco.test\nSubject: Faktura 12\nMessage-ID: <f12@klient.pl>\nDate: Thu, 01 Oct 2026 10:00:00 +0200\n\nW załączeniu faktura.\n' > zrodlo/new/1001.klient
printf 'MaildirStore zrodlo\nPath %s/zrodlo/\nInbox %s/zrodlo/\n\nMaildirStore kopia\nPath %s/kopia/\nInbox %s/kopia/\n\nChannel proba\nFar :zrodlo:\nNear :kopia:\nCreate Near\nSync Pull\nSyncState *\n' "$PWD" "$PWD" "$PWD" "$PWD" > mbsyncrc
mbsync -c mbsyncrc -a 2>/dev/null
mbsync -c mbsyncrc -a 2>/dev/null
grep -rl 'Subject: Faktura 12' kopia/new | wc -l
# oczekiwane: Near: +1 *0 #0 -0
# oczekiwane: Near: +0 *0 #0 -0
# oczekiwane: 1
```

W podsumowaniu `+` to nowe wiadomości, `*` zmiany flag, `#` aktualizacje, `-` usunięcia; `Far`
to strona zdalna, `Near` lokalna. Drugi przebieg bez zmian to dowód, że stan (`.mbsyncstate`)
działa. Maildir → Maildir przydaje się do kopii i do próby konfiguracji kanału bez serwera.

### Flaga przeczytania przechodzi do kopii

```bash przepis
mkdir -p zrodlo/cur zrodlo/new zrodlo/tmp kopia
printf 'MaildirStore zrodlo\nPath %s/zrodlo/\nInbox %s/zrodlo/\n\nMaildirStore kopia\nPath %s/kopia/\nInbox %s/kopia/\n\nChannel proba\nFar :zrodlo:\nNear :kopia:\nCreate Near\nSync Pull\nSyncState *\n' "$PWD" "$PWD" "$PWD" "$PWD" > mbsyncrc
printf 'Subject: Oferta\nMessage-ID: <o1@klient.pl>\n\nTreść\n' > zrodlo/new/2001.klient
mbsync -c mbsyncrc -a > /dev/null 2>&1
mv zrodlo/new/2001.klient* zrodlo/cur/2001.klient,U=1:2,S
mbsync -c mbsyncrc -a 2>/dev/null
find kopia -path '*/cur/*' -name '*:2,S' | wc -l
mbsync -c mbsyncrc -l -a
# oczekiwane: Near: +0 *1 #0 -0
# oczekiwane: 1
# oczekiwane: INBOX <=> INBOX
```

Flagi Maildir (`S` przeczytana, `F` oznaczona, `R` z odpowiedzią, `T` do usunięcia) są w nazwie
pliku po `:2,`; mbsync przenosi je jako `*`. `-l` wypisuje pary skrzynek kanału bez
synchronizacji — sprawdzaj je przed pierwszym przebiegiem ze skrzynką klienta.

### Konfiguracja IMAP: brak katalogu i odmowa połączenia

```bash przepis
sed -e "s#KATALOG#$PWD#g" -e "s#HOST#127.0.0.1#" -e "s#LOGIN#skrzynka@klient.pl#" -e 's/^Port 993/Port 28994/' "$SKILL_DIR/assets/imap-kopia.mbsyncrc" > rc
(umask 077; printf 'haslo-proby' > haslo)
timeout 30 mbsync -c rc -a 2>&1 | head -1 || true
mkdir -p poczta
timeout 30 mbsync -c rc -a 2>&1 | head -1 || true
# oczekiwane: Maildir error: cannot open store
# oczekiwane: Cannot connect to 127.0.0.1 (127.0.0.1:28994): Connection refused
```

Katalog z `Path` musi istnieć — `Create Near` zakłada tylko skrzynki w środku. Komunikaty
diagnozują warstwę: `cannot open store` — ścieżka lokalna; `Connection refused`, `No working
address found` — sieć lub port; `LOGIN failed`, `AUTHENTICATE failed` — login lub hasło;
`certificate verify failed` — certyfikat (pobierz go `mbsync-get-cert HOST` i wskaż
`CertificateFile`). Konfiguracja sama w sobie jest wtedy poprawna.

### Kopia skrzynki klienta

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego serwera IMAP, loginu i hasła klienta
sed -e "s#KATALOG#$PWD#g" -e "s#HOST#imap.klient.pl#" -e "s#LOGIN#biuro@klient.pl#" "$SKILL_DIR/assets/imap-kopia.mbsyncrc" > mbsyncrc
mkdir -p poczta && mbsync -c mbsyncrc -l -a && mbsync -c mbsyncrc -a
```

Wzór z `assets/` ma `Sync Pull` (tylko z serwera do kopii) i `Expunge None` (nic nie kasuje),
`Patterns *` (wszystkie foldery) i `SubFolders Verbatim` (podfoldery jak na serwerze). Hasło czyta
`PassCmd` z pliku 0600 — nigdy `Pass` w konfiguracji. Pobraną kopię zaindeksuj `notmuch`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot open config file '…/.config/isyncrc'` | brak `-c` | `mbsync -c plik` |
| `cannot open store` | brak katalogu z `Path` | utwórz katalog nadrzędny |
| wiadomości zniknęły z serwera | synchronizacja w obie strony z `Expunge Both` | do kopii `Sync Pull` i `Expunge None` |
| `Maildir notice: sleeping due to recent directory modification` | katalog zmieniony przed chwilą | informacja; mbsync czeka sekundę |
| polskie nazwy folderów zmienione | kodowanie IMAP UTF-7 | `SubFolders Verbatim`; nazwy w Maildirze zostają zakodowane — tak ma być |
| hasło w historii | `Pass` w pliku albo w poleceniu | `PassCmd "cat plik"` z prawami 600 |
| `Assertion 'DFlags & FAKEDUMBSTORE' failed`, zrzut pamięci | `--dry-run` z nowymi wiadomościami w magazynie Maildir (błąd 1.5.1) | zamiast próby: `-l` i synchronizacja do pustego katalogu kopii |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/imap-kopia.mbsyncrc` | wzór bezpiecznej kopii skrzynki IMAP do Maildir w projekcie; podmień `KATALOG`, `HOST`, `LOGIN` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mbsync` · danaco-id-0302 · plik `SKILL.md`
