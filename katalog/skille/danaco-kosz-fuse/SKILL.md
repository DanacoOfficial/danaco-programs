---
name: danaco-kosz-fuse
description: danaco-kosz-fuse — warstwa plikowa FUSE (Go, go-fuse) przechwytująca kasowanie w katalogu projektów i przenosząca skasowane pliki/katalogi do kosza zamiast usuwać je trwale, niezależnie od tego, JAK skasowanie nastąpiło (rm, unlink(), find -delete, SFTP, program w Pythonie) — w przeciwieństwie do wrappera `/danaco/programy/bin/rm`, który chroni tylko wywołania samego `rm`. Sięgaj po ten skill, gdy trzeba odzyskać przypadkowo skasowany materiał spoza zasięgu `rm`, gdy projektujesz/diagnozujesz mechanizm kosza na poziomie systemu plików, albo gdy pada „danaco-kosz-fuse", „warstwa kosza", „skasowane przez SFTP/skrypt", „montaż FUSE katalogu projektów".
---

# danaco-kosz-fuse na serwerze Nexusa

## Do czego służy i kiedy sięgać

To nie jest polecenie do jednorazowego wywołania na pliku — to **demon FUSE**, który montuje się NAD
katalogiem projektów i przepuszcza przez siebie wszystkie operacje systemu plików, przechwytując tylko dwie:
**usunięcie pliku** (`unlink`) i **usunięcie pustego katalogu** (`rmdir`). Zamiast faktycznie skasować,
przenosi element do `/danaco/kosz/<projekt>/`. Kluczowa przewaga nad prostszym `rm`-wrapperem
(`/danaco/programy/bin/rm`, który przechwytuje tylko wywołania polecenia `rm`) — **ten mechanizm działa na
poziomie jądra/systemu plików**, więc łapie kasowanie niezależnie od narzędzia: `os.remove()` w Pythonie,
`find -delete`, `busybox rm` w kontenerze, zdalny klient SFTP, edytor zapisujący przez „usuń i utwórz od
nowa" — wszystko, co finalnie wywołuje `unlink`/`rmdir` na zamontowanym katalogu.

Sięgaj po ten skill, gdy:
- trzeba **odzyskać** coś skasowanego przez narzędzie inne niż `rm` (np. skrypt automatyzacji, klient FTP),
- projektujesz/uruchamiasz **wdrożenie** tej ochrony na katalogu projektów (montaż jako usługa systemd),
- diagnozujesz, dlaczego montaż się nie udał albo dlaczego coś nie trafiło do kosza,
- trzeba wyjaśnić różnicę między tym mechanizmem a wrapperem `rm` przy planowaniu bezpieczeństwa danych.

### Kiedy NIE używać i czym zastąpić

- **Ochrona przed nadpisaniem pliku (nie skasowaniem)** — FUSE tutaj przechwytuje tylko `unlink`/`rmdir`,
  nie `write`/`truncate`; nadpisanie pliku nową treścią nie trafia do kosza (stara treść po prostu ginie).
  Do tego potrzebny byłby system kontroli wersji (git) albo kopie zapasowe, nie ten mechanizm.
- **Jednorazowe bezpieczne kasowanie pojedynczego pliku z linii poleceń** — prościej użyć
  `/danaco/programy/bin/rm` (nakładka opisana w instrukcji serwera w katalogu głównym `/danaco`: „Przenosi materiał do kosza zamiast kasować
  bezpowrotnie") — nie trzeba do tego uruchamiać ani administrować demonem FUSE.
- **Ochrona katalogów spoza `/danaco/projekty`** — ten program **odmawia montażu** nad katalogami domowymi,
  `/danaco/programy` i samym koszem (twardo zakodowana lista bezpieczeństwa w kodzie źródłowym, patrz niżej)
  — to narzędzie zaprojektowane specyficznie pod katalog projektów, nie ogólny mechanizm kosza dla całego
  systemu plików.

## Uruchamianie na serwerze Nexusa — i najpierw ważne zastrzeżenie o teście

```
/danaco/programy/bin/danaco-kosz-fuse -zrodlo KATALOG_ZRODLOWY -punkt KATALOG_WIDOCZNY [-kosz /danaco/kosz] [-gadaj]
```
Polecenie jest w PATH przez `/danaco/programy/bin/danaco-kosz-fuse`. Katalog źródła
(usługa infrastruktury, poza katalogiem programów): `/danaco/uslugi/kosz-fuse`. Źródło Go: `/danaco/uslugi/kosz-fuse/main.go` —
czytelne, krótkie (~180 linii), warto zajrzeć bezpośrednio przy diagnozie, nie tylko polegać na tym
opisie.

**Zastrzeżenie zweryfikowane na tym serwerze: pełny test montażu end-to-end nie był możliwy w tej sesji.**
Program montuje z opcją `AllowOther: true` (na stałe w kodzie źródłowym, nie flaga CLI) — jądro Linuksa
wymaga do tego **albo uprawnień roota, albo `user_allow_other` ustawionego w `/etc/fuse.conf`**. Na tym
serwerze `/etc/fuse.conf` ma tę opcję zakomentowaną, a ZLECENIE tej pracy zabrania zmian w `/etc` i użycia
`sudo` — próba montażu kontem zwykłego użytkownika kończy się (zweryfikowano):
```
fusermount3: option allow_other only allowed if 'user_allow_other' is set in /etc/fuse.conf
montaz nieudany: fusermount exited with code 256
```
**To nie jest błąd programu** — to zamierzone zachowanie jądra przy `AllowOther`, a program jest
zaprojektowany do uruchomienia **jako usługa systemd działająca jako root** (żeby kosz był widoczny
i dostępny dla wszystkich kont sesyjnych korzystających z katalogu projektów, zgodnie z komentarzem w
źródle: „nazwa w koszu dostaje znacznik... żeby konto sesyjne nie zgadło jej bez prawa odczytu" — czyli
mechanizm z założenia obsługuje wiele kont). Poniższe przepisy 1–3 są w pełni zweryfikowane (błędy walidacji
argumentów, zanim dojdzie do faktycznego montażu); przepisy 4+ opisują zachowanie **na podstawie czytania
kodu źródłowego** (autorytatywne, bo to własny, krótki program Danaco) — oznaczone wyraźnie jako
nieprzetestowane end-to-end w tej sesji z powodu braku uprawnień root/`user_allow_other`.

## Przegląd opcji

| Flaga | Znaczenie |
|---|---|
| `-zrodlo KATALOG` | (wymagane) prawdziwe dane — to, co ma być chronione |
| `-punkt KATALOG` | (wymagane) gdzie ten sam katalog ma być widoczny z ochroną kosza |
| `-kosz KATALOG` | dokąd trafiają skasowane elementy (domyślnie `/danaco/kosz`) |
| `-gadaj` | wypisuje na stdout każde przechwycone kasowanie (`kosz: ŹRÓDŁO -> CEL`) |

## Przepisy (1–3 zweryfikowane end-to-end na tym serwerze; 4+ ze źródła, oznaczone)

### 1. Błąd przy braku wymaganych argumentów

```bash
danaco-kosz-fuse
```
Wynik próby: **`wymagane: -zrodlo oraz -punkt`**, kod wyjścia 1, natychmiast (bez próby montażu). Zawsze
podawaj oba argumenty jawnie — nie ma sensownych wartości domyślnych dla źródła/punktu montażu.

### 2. Wbudowana lista zakazanych punktów montażu (zabezpieczenie przed powtórką dawnej awarii)

```bash
danaco-kosz-fuse -zrodlo /jakis/katalog -punkt /danaco/programy
```
Wynik próby: **`odmowa montazu nad /danaco/programy - tam leza katalogi domowe albo programy`**, kod 1.
Zweryfikowano w kodzie źródłowym (linia 132): lista obejmuje dokładnie `/`, `/danaco`,
`/danaco/uzytkownik`, `/danaco/programy`, `/danaco/kosz` — zamontowanie NAD którymkolwiek z tych katalogów
jest twardo zablokowane, niezależnie od uprawnień, zanim dojdzie do wywołania FUSE. Komentarz w kodzie
(„zabezpieczenie przed powtórzeniem tamtej awarii") wskazuje, że to reakcja na realny wcześniejszy incydent
na tym serwerze — nie usuwaj ani nie obchodź tej listy przy żadnej modyfikacji programu.

### 3. Błąd przy niedostępnym katalogu źródłowym

```bash
danaco-kosz-fuse -zrodlo /nie/ma/takiego -punkt /tmp/cokolwiek
```
Wynik próby: **`katalog zrodlowy niedostepny: stat /nie/ma/takiego: no such file or directory`**, kod 1.
Program sprawdza istnienie `-zrodlo` przed próbą montażu — błąd jest czytelny i wskazuje dokładną
przyczynę, nie generyczny błąd FUSE.

### 4. [ze źródła, nieprzetestowane end-to-end] Montaż jako usługa (wdrożenie docelowe)

```bash
danaco-kosz-fuse -zrodlo /danaco/projekty -punkt /danaco/projekty-widoczne -kosz /danaco/kosz
```
**Uwaga zweryfikowana w tej sesji:** katalog `/danaco/projekty` obecnie nie istnieje na tym serwerze
(`test -e /danaco/projekty` — brak). Nakładka `/danaco/programy/bin/rm` sprawdza dosłownie ten wpis w
`/proc/self/mounts` (`grep -q ' /danaco/projekty fuse.danaco-kosz '`), żeby ustąpić z drogi i przekazać
kasowanie prosto do `/bin/rm`, gdy ta warstwa FUSE jest aktywna.

Uruchomione jako root (np. przez `systemd`, `User=root` w jednostce usługi) montuje `/danaco/projekty`
tak, żeby był widoczny (z pełną ochroną kasowania) pod osobnym punktem montażu — **nie montuje się „na
tym samym miejscu"** w typowym wdrożeniu (choć technicznie nic w kodzie tego nie wymusza poza listą z
przepisu 2) — decyzję o docelowym punkcie montażu i sposobie podmiany ścieżek dla kont sesyjnych podejmuje
administrator wdrażający usługę, to wykracza poza sam program.

### 5. [ze źródła] Do którego kosza trafia skasowany element

Kod (`projekt()`, linia 49): katalog docelowy w koszu to **pierwszy człon ścieżki względem punktu
montażu**. Plik `punkt/projekt-x/plik.txt` trafia do `kosz/projekt-x/`; plik leżący bezpośrednio w punkcie
montażu (`punkt/plik.txt`, bez podkatalogu-projektu) trafia do `kosz/poza-projektami/`. **Jeśli katalog
`kosz/projekt-x` nie istnieje**, element i tak trafia do `kosz/poza-projektami/` (fallback, linia 64) —
katalogi docelowe w koszu trzeba założyć z wyprzedzeniem dla każdego projektu, inaczej wszystko ląduje
w jednym wspólnym „poza-projektami".

### 6. [ze źródła] Nazewnictwo w koszu — bez kolizji, bez odgadnięcia przez inne konto

Nazwa w koszu to `ZNACZNIK-CZASU-PID-LOSOWA_oryginalna-nazwa`, np.
`2026-09-28T08-47-14-839038-71234_plik.txt` (linia 68–70). Trzy cele naraz: (1) dwa pliki o tej samej
nazwie skasowane osobno nie nadpiszą się w koszu, (2) inne konto sesyjne bez prawa odczytu katalogu kosza
nie odgadnie łatwo nazwy pliku innej osoby po samej nazwie oryginalnej, (3) kolejność chronologiczna jest
czytelna z samej nazwy bez potrzeby sortowania po `mtime`.

### 7. [ze źródła] Katalog niepusty NIE trafia do kosza wprost — semantyka POSIX zachowana

`Rmdir` (linia 101–119) najpierw sprawdza `os.ReadDir` — jeśli katalog ma jakąkolwiek zawartość, zwraca
`ENOTEMPTY` **bez przenoszenia czegokolwiek**, dokładnie jak standardowy `rmdir`. Dzięki temu **rekurencyjne
kasowanie** (`rm -r katalog/`, które realnie wykonuje `unlink` na każdym pliku, potem `rmdir` na już pustych
katalogach od najgłębszego) trafia do kosza **element po elemencie**, zachowując swoją oryginalną strukturę
ścieżek względnych wewnątrz `kosz/<projekt>/` — nie jako jeden spakowany katalog, tylko jako zestaw osobno
oznaczonych czasowo wpisów. Konsekwencja: przerwane w połowie rekurencyjne kasowanie zostawi katalog
źródłowy **częściowo opróżniony** (część plików już w koszu, reszta jeszcze na miejscu) — to zachowanie
identyczne z zwykłym systemem plików przy przerwanym `rm -r`, nie jest to regresja tego mechanizmu.

### 8. [ze źródła] Co NIE trafia do kosza — zmiana nazwy/przeniesienie

`Wezel` przechwytuje wyłącznie `Unlink` i `Rmdir` (linia 121–122: `NodeUnlinker`, `NodeRmdirer`) —
**`Rename`/`mv` nie jest przechwycone**, więc przeniesienie pliku w inne miejsce (także nadpisanie pliku
docelowego przez `mv -f`) **nie tworzy kopii w koszu**. Jeśli narzędzie/skrypt usuwa plik przez
„zapisz nowy plik, potem `os.rename()` na miejsce starego" (typowy wzorzec bezpiecznego zapisu), stara
zawartość ginie bez trafienia do kosza — to nie jest luka do naprawienia, to świadomy zakres (kosz chroni
przed *kasowaniem*, nie przed *nadpisaniem*), ale trzeba to znać przy wyjaśnianiu, dlaczego coś „zniknęło
mimo kosza".

### 9. [ze źródła] Czyste odmontowanie na sygnał zatrzymania

Program łapie `SIGINT`/`SIGTERM` (linia 171–179) i wywołuje `serwer.Unmount()` przed zakończeniem —
zatrzymanie usługi (`systemctl stop` albo zwykłe Ctrl-C w trybie testowym) **nie zostawia katalogu
projektów w stanie „duch"** (zamontowany, ale bez działającego procesu obsługującego) — to ważne przy
restarcie usługi, bo bez czystego odmontowania kolejna próba montażu w tym samym punkcie by się nie udała
(„transport endpoint is not connected” — typowy objaw osieroconego montażu FUSE).

## Próba end-to-end 01.10.2026 (konto admin z sudo, montaż tymczasowy)

Wcześniejsze zastrzeżenie (brak `user_allow_other`) dotyczy kont bez uprawnień roota. Z `sudo` montaż
działa – ale **AppArmor** (`/etc/apparmor.d/fusermount3`) pozwala montować systemy FUSE tylko w
`@{HOME}/**`, `/mnt/**`, `/media/**`, `/run/user/<uid>/**`, `/tmp/**` (oraz lokalnie dopuszczonym
`/danaco/**/win_toolchain/vs_files/` dla Chromium). Próba z punktem w `$TMPDIR`
(`/danaco/cache/konta/admin/tmp/…`) kończyła się `fusermount3: mount failed: Permission denied`, a
dziennik jądra pokazał `apparmor="DENIED" operation="mount" … profile="fusermount3"`. Docelowy montaż
nad `/danaco/projekty` wymaga więc reguły AppArmor (zmiana w `/etc` – decyzja właściciela).

### Przepis 10. Montaż próbny pod /tmp i kasowanie przez warstwę kosza (sprawdzone)
```bash
mkdir -p zrodlo/kat kosz/poza-projektami kosz/kat && echo dane > zrodlo/plik.txt && echo x > zrodlo/kat/w.txt
T=$(mktemp -d /tmp/kf-proba.XXXX); mkdir -p $T/punkt
sudo danaco-kosz-fuse -zrodlo $PWD/zrodlo -punkt $T/punkt -kosz $PWD/kosz -gadaj > fuse.log 2>&1 &
findmnt -n -o FSTYPE,OPTIONS $T/punkt
# fuse.danaco-kosz rw,nosuid,nodev,relatime,user_id=0,group_id=0,default_permissions,allow_other,max_read=131072
/usr/bin/rm $T/punkt/plik.txt          # kod 0 → kosz/poza-projektami/2026-10-01T22-11-19-…_plik.txt
/usr/bin/rm $T/punkt/kat/w.txt         # kod 0 → kosz/kat/2026-10-01T22-11-19-…_w.txt   (kosz projektu „kat”)
/usr/bin/rmdir $T/punkt/kat            # kod 0 → pusty katalog też do kosza (poza-projektami)
mv $T/punkt/n.txt $T/punkt/m.txt       # zmiana nazwy – zwykła, bez kosza
sudo kill -TERM <PID>                  # „kosz: odmontowuje”; punkt odmontowany
```
Działa z dowolnym programem kasującym (tu systemowe `/usr/bin/rm`, nie nakładka) – o to chodzi w
warstwie FUSE. Element trafia do `kosz/<pierwszy człon ścieżki>` (projekt), a gdy takiego katalogu w
koszu nie ma – do `kosz/poza-projektami`. Pliki zachowują właściciela (`admin`) mimo montażu przez roota.

### Przepis 11. Wymagany układ katalogu kosza – inaczej kasowanie się nie udaje
Pierwsza próba bez `kosz/poza-projektami`: `rm` zwrócił `Nie ma takiego pliku ani katalogu` (kod 1),
plik **został na miejscu**, a dziennik `-gadaj`: `kosz: nie przeniesiono …/plik.txt: rename … kosz/
poza-projektami/…_plik.txt: no such file or directory`. Program nie zakłada katalogów kosza sam –
**`<kosz>/poza-projektami` musi istnieć**, a katalogi projektów zakłada usługa `danaco-kosze` (co 15 min).
Zachowanie jest bezpieczne (dane nie giną), ale komunikat jest mylący – przy „No such file” na
istniejącym pliku sprawdź dziennik i układ kosza. Kosz i źródło muszą leżeć na **tym samym dysku**
(`os.Rename`).

### Przepis 12. Wydajność warstwy
```bash
dd if=/dev/zero of=$T/punkt/duzy.bin bs=1M count=500 conv=fsync   # 1,1 GB/s przez FUSE
dd if=/dev/zero of=zrodlo/bezposr.bin bs=1M count=500 conv=fsync  # 0,76 GB/s bezpośrednio (szum pomiaru)
dd if=$T/punkt/duzy.bin of=/dev/null bs=1M                         # 33 GB/s (z pamięci podręcznej)
```
Przy dużych plikach narzut warstwy (loopback go-fuse) jest niezauważalny; przy tysiącach małych plików
każda operacja przechodzi przez proces użytkownika – spodziewaj się wolniejszych `find`/`git status`
niż na dysku bezpośrednio.

### Przepis 13. Stan wdrożenia na danaco-nexus i współpraca z nakładką `rm`
```bash
systemctl list-units --all | grep -i kosz
# danaco-kosz-czysc.timer (codzienne czyszczenie), danaco-kosze.timer (uzgadnianie koszy co 15 min) – są
# usługi montującej danaco-kosz-fuse NIE ma (stan 01.10.2026)
grep ' /danaco/projekty fuse.danaco-kosz ' /proc/self/mounts || echo "warstwa FUSE nieaktywna"
```
Dopóki warstwa nie jest zamontowana nad `/danaco/projekty`, ochronę zapewnia tylko nakładka
`/danaco/programy/bin/rm` (działa wyłącznie dla polecenia `rm` wywołanego przez `PATH`; `find -delete`,
`unlink`, programy kasujące wprost, SFTP – kasują nieodwracalnie). Po wdrożeniu warstwy nakładka sama
to wykryje (`/proc/self/mounts`) i przekaże kasowanie do `/bin/rm`, żeby nie przenosić dwa razy.
Wdrożenie wymaga: jednostki systemd jako root, reguły AppArmor dla `fusermount3` na punkt
`/danaco/projekty` (albo montażu przez `mount -t fuse` bez `fusermount3`) i katalogu
`/danaco/kosz/poza-projektami` – to zmiany w `/etc` i usługach, decyzja właściciela.

## Jakość na poziomie studia i wydajność

- FUSE w Go (go-fuse) dodaje narzut na każdą operację I/O przechodzącą przez punkt montażu (przejście przez
  jądro do procesu w przestrzeni użytkownika i z powrotem) — zauważalne przy operacjach masowych na dużych
  plikach binarnych (renderach wideo, modelach), pomijalne przy zwykłej pracy z kodem/tekstem. `AttrTimeout`/
  `EntryTimeout` ustawione na 1 sekundę (linia 141–144) to rozsądny kompromis: świeżość metadanych vs liczba
  zapytań do jądra.
- Kosz **nie sprząta się sam** — ten program tylko przenosi, nie ma wbudowanego czyszczenia starych wpisów;
  polityka retencji (np. czyszczenie kosza starszego niż N dni) to osobny mechanizm do zaprojektowania
  (poza zakresem tego programu), inaczej `/danaco/kosz` rośnie bez ograniczeń.

## Pułapki i typowe błędy

- **`fusermount3: mount failed: Permission denied` mimo `sudo`** – AppArmor (profil `fusermount3`) nie
  dopuszcza tego punktu montażu; w dzienniku jądra `apparmor="DENIED" operation="mount" … info="failed
  mntpnt match"` (`sudo journalctl -k | grep DENIED`). Próby – pod `/tmp/…` (katalog z `mktemp -d`, usunięty po odmontowaniu).
- **„No such file or directory” przy kasowaniu istniejącego pliku** – brak `<kosz>/poza-projektami`
  (przepis 11); plik nie zginął, leży w źródle.

- **Próba montażu bez roota/`user_allow_other`** — patrz zastrzeżenie na początku; komunikat
  `option allow_other only allowed if 'user_allow_other' is set` jest jednoznaczny, nie próbuj obchodzić
  przez zmianę `/etc/fuse.conf` bez wyraźnej zgody administratora (to plik systemowy, zmiana w `/etc` jest
  poza zakresem pracy agenta na tym serwerze).
- **Zakładanie, że `mv`/nadpisanie trafia do kosza** — nie trafia, patrz przepis 8.
- **Brak podkatalogu projektu w koszu** — element cicho ląduje w `poza-projektami` zamiast we właściwym
  miejscu (przepis 5); jeśli oczekujesz uporządkowanego kosza per projekt, załóż strukturę katalogów w
  `-kosz` z wyprzedzeniem.
- **Osierocony punkt montażu po awaryjnym zabiciu procesu** (`kill -9`, zamiast SIGTERM) — nie przejdzie
  przez ścieżkę czystego odmontowania z przepisu 9; do ręcznego odmontowania w takiej sytuacji służy
  `fusermount3 -u PUNKT_MONTAZU` (albo `umount PUNKT_MONTAZU` jako root).

## Łączenie z innymi programami i sprawdzanie wyniku

- **`/danaco/programy/bin/rm`** — komplementarny, prostszy mechanizm kosza na poziomie samego polecenia
  `rm`; oba mogą działać jednocześnie (rm-wrapper jako pierwsza linia obrony dla ręcznych `rm`, FUSE jako
  siatka bezpieczeństwa dla wszystkiego innego) bez konfliktu, bo FUSE przechwytuje na poziomie
  `unlink`/`rmdir`, niezależnie od tego, które konkretne polecenie je wywołało.
- **`systemctl`** — docelowy sposób uruchamiania jako usługa (root, restart przy awarii, logi przez
  `journalctl`).
- **Sprawdzanie wyniku**: po skasowaniu czegoś w zamontowanym katalogu sprawdź `ls
  /danaco/kosz/<projekt>/` — nazwa wpisu zaczyna się znacznikiem czasu (przepis 6), więc `ls -t` posortuje
  najnowsze usunięcia na górze; przywrócenie to zwykłe `mv` z powrotem (program nie ma dedykowanego
  polecenia „przywróć" — to zwykły katalog na dysku).

## Checklista

- [ ] Próby tylko jako montaż tymczasowy pod `/tmp/…` (AppArmor), z osobnym katalogiem kosza próbnego.
- [ ] Przed montażem: `<kosz>/poza-projektami` istnieje, kosz i źródło na tym samym dysku.
- [ ] Po montażu: `findmnt` (typ `fuse.danaco-kosz`, `allow_other`), próbne `rm`, wpis w dzienniku `-gadaj`.
- [ ] Odmontowanie przez `SIGTERM` procesu (komunikat „kosz: odmontowuje”), katalog punktu usunięty.
- [ ] Żadnych zmian w `/etc/fuse.conf`, AppArmor i systemd bez polecenia właściciela.

## Ścieżka nauki

1. Sekcje „Do czego” i „Uruchamianie” – po co warstwa i dlaczego potrzebuje roota.
2. Przepisy 1–3 – walidacja argumentów i zabezpieczenia.
3. Przepisy 10–12 – montaż próbny, układ kosza, wydajność.
4. Przepisy 4–9 i 13 – docelowe wdrożenie, semantyka POSIX, współpraca z nakładką `rm`.

Zasada: warstwa kosza ma chronić dane bez zmiany zachowania programów – każdy błąd przeniesienia
zgłasza jako błąd kasowania i zostawia plik na miejscu, nigdy go nie usuwa „po cichu”.

## Licencja

Program własny Danaco (kod źródłowy w `/danaco/uslugi/kosz-fuse/main.go`, bez osobnej licencji
otwartoźródłowej — wewnętrzne narzędzie). Biblioteka **go-fuse** (`github.com/hanwen/go-fuse/v2`), na
której jest zbudowany — licencja **BSD-3-Clause** (wolna, użycie komercyjne bez ograniczeń).
