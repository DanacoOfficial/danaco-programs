---
name: kosz-fuse
description: "Warstwa FUSE kosza serwera Danaco (`danaco-kosz-fuse`, źródło Go `/danaco-nexus/danaco-programs/agenci/narzedzia-danaco/kosz-fuse/main.go`): przepuszcza wszystkie operacje do katalogu źródłowego, a każde `unlink`/`rmdir` zamienia na przeniesienie do kosza projektu — niezależnie od tego, czy kasuje `rm`, `find -delete`, `os.remove` czy SFTP. Sięgaj po ten skill, gdy trzeba zrozumieć lub zdiagnozować kosz serwera (gdzie trafił skasowany plik, jak go przywrócić, dlaczego kasowanie zwraca „No such file” albo „Invalid cross-device link”), zaplanować wdrożenie warstwy nad katalogiem projektów (AppArmor, systemd, ten sam system plików) albo zmienić jej kod. Nie jest to polecenie do codziennego kasowania — w pracy używa się zwykłego `rm` (nakładka kosza)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# kosz-fuse (`danaco-kosz-fuse`) — kosz na poziomie systemu plików

## 1. Do czego służy i jak współpracuje z nakładką `rm`

Serwer chroni dane przed skasowaniem dwiema warstwami:

| Warstwa | Co przechwytuje | Czego NIE przechwytuje | Gdzie trafia plik |
|---|---|---|---|
| nakładka `/danaco-nexus/danaco-programs/bin/rm` | polecenie `rm` wywołane z powłoki (także `rm` w skryptach) | `find -delete`, `os.remove()`, `unlink()` w programach, SFTP, `/usr/bin/rm` | `/danaco-nexus/danaco-trash<pełna ścieżka katalogu>/<znacznik>_<nazwa>` |
| `danaco-kosz-fuse` (FUSE) | każde wywołanie systemowe `unlink`/`rmdir` w zamontowanym drzewie, bez względu na program | operacje poza punktem montażu; `rename`/nadpisanie pliku (`mv a b`, `> plik`) — to nie jest kasowanie | `<kosz>/<pierwszy człon ścieżki>/<znacznik>_<nazwa>` |

`danaco-kosz-fuse` to jednoplikowy program Go (biblioteka `hanwen/go-fuse/v2`). Węzeł dziedziczy
`fs.LoopbackNode` (odczyt, zapis, tworzenie, zmiana nazwy idą do źródła bez zmian) i nadpisuje tylko
`Unlink` i `Rmdir`: zamiast kasować, robi `os.Rename` do kosza. Nakładka `rm` sprawdza, czy nad
`/danaco-nexus/danaco-projects` stoi montaż `fuse.danaco-kosz` — jeśli tak, schodzi z drogi i woła `/bin/rm`, żeby
plik nie trafił do kosza dwa razy.

**Stan na serwerze danaco-nexus (sprawdzone 01.10.2026):** warstwa FUSE NIE jest wdrożona — katalog
`/danaco-nexus/danaco-projects` nie istnieje, nie ma jednostki systemd `danaco-kosz-fuse`, `mount` nie pokazuje
żadnego `fuse.danaco-kosz`. Kosz serwera działa dziś wyłącznie przez nakładkę `rm`. Wniosek praktyczny:
`find -delete`, `os.remove()` i `/usr/bin/rm` kasują na tym serwerze **bezpowrotnie**.

**Kiedy sięgać:**
- „Gdzie jest skasowany plik / jak go przywrócić” → sekcja 5 (przepis 6).
- „Dlaczego kasowanie zwraca dziwny błąd” → sekcja 6 (tabela objawów).
- Planowanie wdrożenia warstwy nad katalogiem projektów → sekcja 5 (przepis 7) i sekcja 4.
- Zmiana kodu (`main.go`) → przepisy 1–5 jako zestaw testów regresji.

**Kiedy NIE sięgać:** do zwykłego kasowania (używaj `rm`), do opróżniania kosza (robi to
`danaco-kosz-czysc`, sekcja 7), do zakładania katalogów kosza (`danaco-kosze`).

## 2. Uruchamianie

```bash
danaco-kosz-fuse -h        # /danaco-nexus/danaco-programs/bin/danaco-kosz-fuse (binarka Go, 4,4 MB)
```

| Flaga | Działanie |
|---|---|
| `-zrodlo KATALOG` | katalog z prawdziwymi danymi; musi istnieć (sprawdzane przed montażem). Wymagana. |
| `-punkt KATALOG` | punkt montażu, w którym drzewo źródła ma być widoczne. Wymagana. Odrzucane: `/`, `/danaco`, `/danaco-nexus/danaco-user`, `/danaco-nexus/danaco-programs`, `/danaco-nexus/danaco-trash` (porównanie po `filepath.Clean`, więc `/danaco-nexus/danaco-programs/` też jest odrzucone). |
| `-kosz KATALOG` | katalog kosza (domyślnie `/danaco-nexus/danaco-trash`). Wewnątrz oczekiwane podkatalogi projektów i `poza-projektami`. |
| `-gadaj` | loguje każde przechwycone kasowanie: `kosz: ŹRÓDŁO -> CEL`. Błędy przeniesienia logowane są zawsze. |

Opcje montażu wpisane na sztywno w kodzie: `allow_other`, `default_permissions`, nazwa systemu plików
`danaco-kosz` (w `mount` widać `type fuse.danaco-kosz`), `AttrTimeout`/`EntryTimeout` 1 s. SIGINT/SIGTERM
odmontowuje czysto (`kosz: odmontowuje` w logu).

**Uprawnienia.** `allow_other` wymaga od zwykłego konta wpisu `user_allow_other` w `/etc/fuse.conf`
(na serwerze jest zakomentowany). Root tego wpisu nie potrzebuje — dlatego testy i wdrożenie robi się
przez `sudo` (konto admin ma pełne sudo).

## 3. Jak działa przeniesienie — reguły, które trzeba znać

1. **Projekt = pierwszy człon ścieżki** względem punktu montażu: `punkt/projekt-a/x/plik.txt` trafia do
   `<kosz>/projekt-a/`. Plik leżący bezpośrednio w punkcie montażu idzie do `<kosz>/poza-projektami/`.
2. **Brak katalogu projektu w koszu** → program próbuje `<kosz>/poza-projektami/`. **Programu nie
   zakłada żadnego katalogu.** Jeśli `poza-projektami` też nie istnieje, `rename` kończy się `ENOENT`
   i użytkownik widzi mylące `No such file or directory` przy kasowaniu istniejącego pliku (sprawdzone,
   przepis 3). Katalogi kosza musi przygotować `danaco-kosze` albo wdrożenie.
3. **Nazwa w koszu:** `RRRR-MM-DDTGG-MM-SS-PID-LOSOWA_nazwa`, np.
   `2026-10-01T23-22-54-3202831-88191_plik.txt` — nie nadpisuje wcześniejszych wpisów o tej samej nazwie.
4. **`rmdir` zachowuje semantykę:** katalog niepusty → `ENOTEMPTY` (nic nie jest przenoszone); pusty
   katalog trafia do kosza jak plik. Kasowanie drzewa (`rm -r`) przenosi więc pliki pojedynczo, a potem
   puste katalogi — w koszu powstaje płaska lista wpisów z różnymi znacznikami, nie kopia drzewa.
5. **Przeniesienie to `rename(2)`** — kosz MUSI leżeć na tym samym systemie plików co źródło. Inaczej
   kasowanie kończy się `EXDEV` („Invalid cross-device link”), a plik zostaje na miejscu (sprawdzone,
   przepis 4). Nic nie ginie po cichu.
6. **Właściciel i prawa zostają** (to ten sam i-węzeł) — w teście plik konta admin leżał w koszu jako
   `admin`, mimo że FUSE działał jako root.

## 4. Pułapka wdrożeniowa: AppArmor `fusermount3` ogranicza punkty montażu

go-fuse montuje przez `/usr/bin/fusermount3`, a ten na Ubuntu działa pod profilem AppArmor
`/etc/apparmor.d/fusermount3`. Profil pozwala montować FUSE **tylko** pod `@{HOME}/**`, `/mnt/**`,
`/run/user/<uid>/**`, `/media/**` i `/tmp/**`. Sprawdzone 01.10.2026: montaż jako root z punktem w
`/danaco-nexus/danaco-cache/konta/admin/tmp/...` zakończył się

```
/usr/bin/fusermount3: mount failed: Permission denied
montaz nieudany: fusermount exited with code 256
```

a w dzienniku jądra (`sudo journalctl -k | grep fusermount3`):
`apparmor="DENIED" operation="mount" info="failed mntpnt match" profile="fusermount3" name="/danaco/…/punkt/"`.

Skutek: **montaż nad `/danaco-nexus/danaco-projects` nie zadziała ani z `sudo`, ani z `user_allow_other`**, dopóki
właściciel nie doda reguły w `/etc/apparmor.d/local/fusermount3` (profil ma `include if exists
<local/fusermount3>`), np.:

```
mount fstype=fuse.danaco-kosz options=(nosuid,nodev) options in (rw,noatime) -> /danaco/<punkt>/,
umount /danaco/<punkt>/,
```

i nie przeładuje profilu (`apparmor_parser -r /etc/apparmor.d/fusermount3`). To zmiana w `/etc` —
decyzja właściciela serwera, nie agenta. Do prób wystarcza punkt montażu w `/tmp/**` (pusty katalog,
źródło i kosz mogą leżeć gdzie indziej — ale kosz na tym samym systemie plików co źródło).

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 na danaco-nexus, przez sudo)

Układ próby: źródło i kosz w `$TMPDIR/kf` (system plików `/danaco`), punkt montażu pusty katalog
`/tmp/kf-punkt` (dozwolony przez AppArmor).

### Przepis 1. Ścieżki błędów bez montażu (test regresji po zmianie kodu)

```bash
danaco-kosz-fuse                                   # wymagane: -zrodlo oraz -punkt (kod 1)
danaco-kosz-fuse -zrodlo /tmp -punkt /danaco-nexus/danaco-programs/
# odmowa montazu nad /danaco-nexus/danaco-programs - tam leza katalogi domowe albo programy
danaco-kosz-fuse -zrodlo /nie/istnieje -punkt /tmp/x
# katalog zrodlowy niedostepny: stat /nie/istnieje: no such file or directory
```

### Przepis 2. Montaż próbny i pełny cykl kasowania

```bash
K=$TMPDIR/kf; P=/tmp/kf-punkt
mkdir -p $K/zrodlo/projekt-a/pod $K/kosz/projekt-a $K/kosz/poza-projektami $P
echo test > $K/zrodlo/projekt-a/plik.txt
sudo bash -c "timeout 300 danaco-kosz-fuse -zrodlo $K/zrodlo -punkt $P -kosz $K/kosz -gadaj > $K/log.txt 2>&1 &"
sleep 1.5; mount | grep danaco-kosz      # … on /tmp/kf-punkt type fuse.danaco-kosz (rw,nosuid,nodev,…,allow_other)
python3 -c "import os; os.remove('$P/projekt-a/plik.txt')"   # unlink z Pythona — kod 0
rmdir $P/projekt-a                        # Directory not empty (kod 1) — nic nie przeniesione
rmdir $P/projekt-a/pod                    # kod 0 — pusty katalog przeniesiony
echo n > $P/projekt-a/n.txt && mv $P/projekt-a/n.txt $P/projekt-a/n2.txt   # zapis i rename działają normalnie
find $K/kosz -printf '%P\t%u\n'
# projekt-a/2026-10-01T23-22-54-3202831-88191_plik.txt   admin
# projekt-a/2026-10-01T23-22-54-3202831-43409_pod        admin
```

Do kasowania w próbach używaj `os.remove()`/`rmdir` — właśnie te ścieżki omijają nakładkę `rm`, a warstwa
FUSE ma je złapać. Log `-gadaj` pokazuje każde przeniesienie z pełną ścieżką źródła i celu.

### Przepis 3. Brak katalogu kosza dla miejsca kasowania

```bash
# kosz bez katalogu poza-projektami, plik w korzeniu punktu montażu:
python3 -c "import os; os.remove('$P/luzny.txt')"
# FileNotFoundError: [Errno 2] No such file or directory  — mimo że plik istnieje!
# log: kosz: nie przeniesiono …/luzny.txt: rename … /kosz/poza-projektami/…: no such file or directory
```

Po założeniu `$K/kosz/poza-projektami` to samo kasowanie przechodzi (kod 0, wpis w koszu). Wniosek:
przed montażem kosz musi mieć katalog każdego projektu albo przynajmniej `poza-projektami`.

### Przepis 4. Kosz na innym systemie plików (EXDEV)

```bash
# ten sam montaż, ale -kosz /tmp/kf-kosz (tmpfs), źródło na /danaco:
python3 -c "import os; os.remove('$P/projekt-a/exdev.txt')"
# OSError: [Errno 18] Invalid cross-device link — plik zostaje w źródle
```

Kontrola przed wdrożeniem: `stat -c %d ŹRÓDŁO KOSZ` — oba numery urządzenia muszą być równe
(albo `df --output=target ŹRÓDŁO KOSZ` — ten sam punkt montowania).

### Przepis 5. Zatrzymanie i sprzątanie po próbie

```bash
sudo kill -TERM <PID danaco-kosz-fuse>    # PID z: ps -eo pid,cmd | grep '[d]anaco-kosz-fuse -zrodlo'
mount | grep -c kf-punkt                  # 0 = odmontowane; log: „kosz: odmontowuje”
sudo fusermount3 -u /tmp/kf-punkt         # gdy coś zostało zamontowane
rmdir /tmp/kf-punkt
```

**Pułapka sprawdzona:** program nie sprawdza, czy punkt jest już zamontowany — drugie uruchomienie na
tym samym punkcie nakłada drugi montaż na pierwszy. Zatrzymanie dolnej instancji wtedy nie odmontowuje
punktu. Zawsze sprawdzaj `mount | grep danaco-kosz` przed startem i po zatrzymaniu. `pkill -x
danaco-kosz-fuse` nie zadziała (nazwa procesu dłuższa niż 15 znaków) — zatrzymuj po PID.

### Przepis 6. Odnalezienie i przywrócenie skasowanego pliku

```bash
# nakładka rm: kosz odwzorowuje pełną ścieżkę katalogu
ls -lt /danaco-nexus/danaco-trash/danaco/nexus/projekt/src/ | head        # wpisy <znacznik>_<nazwa>
find /danaco-nexus/danaco-trash -name '*_raport.pdf' -printf '%TY-%Tm-%Td %TH:%TM  %p\n' | sort
# warstwa FUSE: kosz per projekt (pierwszy człon ścieżki)
find /danaco-nexus/danaco-trash/projekt-a -name '*_plik.txt'
# przywrócenie: mv bez znacznika, NIE nadpisując istniejącego pliku
mv -n "/danaco-nexus/danaco-trash/…/2026-10-01T23-22-54-3202831-88191_plik.txt" /sciezka/docelowa/plik.txt
```

Decyzje: kilka wersji tego samego pliku → najnowszy znacznik czasu to ostatnio skasowana wersja; katalog
skasowany przez `rm -r` przez nakładkę leży w koszu w całości (jeden `mv`), a przez warstwę FUSE —
w częściach (pliki i puste katalogi osobno, przepis 2), więc drzewo trzeba odtworzyć z nazw. Kosz
opróżnia się codziennie (sekcja 7) — przywracaj od razu.

### Przepis 7. Plan wdrożenia nad katalogiem projektów (do zatwierdzenia przez właściciela)

1. Katalog danych i punkt montażu na tym samym dysku co kosz: np. `/danaco/projekty-dane` (źródło) i
   `/danaco-nexus/danaco-projects` (punkt). `stat -c %d` źródła i `/danaco-nexus/danaco-trash` — równe.
2. Reguła AppArmor w `/etc/apparmor.d/local/fusermount3` (sekcja 4) i przeładowanie profilu.
3. Katalogi kosza: `/danaco-nexus/danaco-trash/<projekt>` dla każdego projektu i `/danaco-nexus/danaco-trash/poza-projektami`
   (rozszerzenie `danaco-kosze`).
4. Jednostka systemd uruchamiana jako root, z `ExecStart=/danaco-nexus/danaco-programs/bin/danaco-kosz-fuse
   -zrodlo /danaco/projekty-dane -punkt /danaco-nexus/danaco-projects`, `KillSignal=SIGTERM`, `Restart=on-failure`,
   `RequiresMountsFor=/danaco`.
5. Test akceptacyjny: przepisy 2–4 na żywym punkcie (kasowanie `os.remove`, `find -delete`, `rmdir`
   niepustego), potem `rm plik` — nakładka musi oddać sterowanie do `/bin/rm` (jeden wpis w koszu, nie dwa).

## 6. Typowe objawy → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `fusermount3: mount failed: Permission denied`, w `journalctl -k` `apparmor="DENIED" … failed mntpnt match` | punkt montażu poza ścieżkami profilu AppArmor | punkt w `/tmp/**` do prób; produkcja — reguła w `local/fusermount3` (sekcja 4) |
| `option allow_other only allowed if 'user_allow_other' is set` | montaż z konta bez roota | uruchom przez `sudo` albo (decyzja właściciela) `user_allow_other` w `/etc/fuse.conf` |
| kasowanie istniejącego pliku: `No such file or directory` | brak `<kosz>/<projekt>` i `<kosz>/poza-projektami` | załóż katalogi kosza (przepis 3) |
| `Invalid cross-device link` (errno 18) | kosz na innym systemie plików niż źródło | kosz na tym samym dysku (przepis 4) |
| `Directory not empty` przy `rmdir` | zamierzone: niepusty katalog się nie kasuje | skasuj zawartość albo `rm -r` |
| po zatrzymaniu punkt nadal zamontowany | dwa montaże na jednym punkcie | `mount | grep danaco-kosz`, `sudo fusermount3 -u PUNKT` |
| plik skasowany przez `find -delete` zniknął bez śladu | warstwa FUSE nie jest wdrożona na tym serwerze (stan 01.10.2026) | kasuj przez `rm`; odzysk tylko z kopii zapasowej |
| `Transport endpoint is not connected` przy dostępie do punktu | proces FUSE padł bez odmontowania | `sudo fusermount3 -u PUNKT`, uruchom ponownie |

## 7. Cykl życia kosza (poza samym programem)

- `danaco-kosze.timer` (co 15 min) uruchamia `/usr/local/sbin/danaco-kosze`: zakłada `/danaco-nexus/danaco-trash`
  z prawami `root:admin 3770` (setgid grupy, sticky — nikt nie skasuje cudzego wpisu).
- `danaco-kosz-czysc.timer` (codziennie) uruchamia `/usr/local/sbin/danaco-kosz-czysc`: kasuje wpisy
  leżące w koszu **ponad dobę** (`find -ctime +0`, decyzja właściciela z 29.09.2026); opis jednostki:
  „Oproznianie kosza z wpisow starszych niz doba”.
- Natychmiastowe opróżnienie wpisu — tylko na polecenie właściciela, poza zakresem agenta.
- Nakładka `rm` nie przenosi do kosza plików z `/tmp`, `/var/tmp`, `$TMPDIR` kont
  (`/danaco-nexus/danaco-cache/konta/*/tmp`) i kilku katalogów roboczych Nexusa — tam `rm` kasuje od razu.

## 8. Weryfikacja i jakość zmian w kodzie

Każda zmiana `main.go` przechodzi zestaw: przepis 1 (trzy ścieżki błędów), przepis 2 (unlink z
Pythona, `rmdir` niepusty → ENOTEMPTY, pusty → kosz, zapis i rename bez zmian), przepis 3 (brak
katalogu kosza), przepis 4 (EXDEV), przepis 5 (czyste odmontowanie po SIGTERM). Kryteria: żaden plik
nie znika bez wpisu w koszu, każdy błąd przeniesienia zostawia plik w źródle i trafia do logu,
po SIGTERM `mount` nie pokazuje punktu. Kandydaci na poprawki kodu (do decyzji właściciela):
zakładanie brakującego katalogu kosza zamiast `ENOENT`, odmowa startu na już zamontowanym punkcie.

Łączenie z innymi programami: `fusermount3`, `mount`/`findmnt` (stan montażu), `journalctl -k`
(odmowy AppArmor), `systemctl` (jednostki kosza), skill `find` (dlaczego `find -delete` omija nakładkę).
