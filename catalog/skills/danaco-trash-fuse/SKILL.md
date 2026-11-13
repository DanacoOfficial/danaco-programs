---
name: danaco-trash-fuse
description: "Warstwa FUSE kosza serwera Danaco (danaco-trash-fuse, Go, źródło w /danaco-nexus/danaco-programs/agents/narzedzia-danaco/kosz-fuse): przechwytuje każde unlink i rmdir w zamontowanym drzewie i przenosi plik lub pusty katalog do kosza /danaco-nexus/danaco-trash zamiast usuwać go trwale, niezależnie od tego, czy kasuje rm, find -delete, os.remove, SFTP czy inny program. Sięgaj po ten skill, gdy trzeba zrozumieć lub zdiagnozować kosz serwera (gdzie trafił skasowany plik, jak go przywrócić, dlaczego kasowanie zwraca No such file or directory albo Invalid cross-device link), zaplanować wdrożenie warstwy nad katalogiem projektów (AppArmor, systemd, ten sam dysk) albo zmienić jej kod. Zwykłe kasowanie to nakładka rm, nie ten program."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-trash-fuse; montaż wymaga roota i zgodnego z AppArmor punktu; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0096
  program: danaco-trash-fuse
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "kod w /danaco-nexus/danaco-programs/agents/narzedzia-danaco/kosz-fuse"
---

# danaco-trash-fuse — kosz na poziomie systemu plików

## 1. Do czego służy i jak współpracuje z nakładką rm

`danaco-trash-fuse` to demon FUSE (jednoplikowy program Go na bibliotece `hanwen/go-fuse/v2`, binarka 4,4 MB,
źródło ok. 180 wierszy w `/danaco-nexus/danaco-programs/agents/narzedzia-danaco/kosz-fuse/main.go`). Montuje się nad katalogiem danych i przepuszcza
przez siebie wszystkie operacje systemu plików, przechwytując tylko dwie: usunięcie pliku (`unlink`) i usunięcie
pustego katalogu (`rmdir`). Zamiast kasować, przenosi element do kosza `/danaco-nexus/danaco-trash`. Węzeł dziedziczy
`fs.LoopbackNode`, więc odczyt, zapis, tworzenie i zmiana nazwy idą do źródła bez zmian.

Przewaga nad nakładką `rm`: warstwa działa na poziomie systemu plików, więc łapie kasowanie niezależnie od
narzędzia. Dotyczy to `os.remove()` w Pythonie, `find -delete`, `busybox rm` w kontenerze, klienta SFTP i
edytora, który zapisuje przez „usuń i utwórz od nowa”.

Serwer chroni dane przed skasowaniem dwiema warstwami:

| Warstwa | Co przechwytuje | Czego nie przechwytuje | Gdzie trafia plik |
|---|---|---|---|
| nakładka `/danaco-nexus/danaco-programs/bin/rm` | polecenie `rm` wywołane z powłoki (także w skryptach) | `find -delete`, `os.remove()`, `unlink()` w programach, SFTP, `/usr/bin/rm` | `/danaco-nexus/danaco-trash<pełna ścieżka katalogu>/<znacznik>_<nazwa>` |
| `danaco-trash-fuse` | każde `unlink` i `rmdir` w zamontowanym drzewie, bez względu na program | operacje poza punktem montażu; `rename` i nadpisanie pliku (`mv a b`, `> plik`) | `<kosz>/<pierwszy człon ścieżki>/<znacznik>_<nazwa>` |

Oba mechanizmy mogą działać jednocześnie bez konfliktu. Nakładka `rm` sprawdza w `/proc/self/mounts`, czy nad
`/danaco-nexus/danaco-projects` stoi montaż `fuse.danaco-kosz`. Jeśli tak, schodzi z drogi i woła `/bin/rm`, żeby plik nie
trafił do kosza dwa razy.

## 2. Stan na serwerze danaco-nexus

Według sprawdzenia z 10 października 2026 warstwa FUSE nie jest wdrożona:

- `/danaco-nexus/danaco-projects` to zwykły katalog, bez montażu `fuse.danaco-kosz` w `/proc/self/mounts`;
- nie ma jednostki systemd montującej `danaco-trash-fuse`;
- `mount` nie pokazuje żadnego `fuse.danaco-kosz`;
- działają tylko `danaco-trash-cleanup.timer` (codzienne czyszczenie) i `danaco-trash-permissions.timer` (uzgadnianie koszy co
  15 minut).

Wniosek praktyczny: na tym serwerze `find -delete`, `os.remove()` i `/usr/bin/rm` kasują bezpowrotnie. Ochronę
zapewniają dziś nakładka `rm` i biblioteka `danaco-kosz-sftp.so` dla kasowania przez SFTP.

Binarkę przebudowano 10 października 2026 z bieżącego `main.go`: poprzednia (z 14 września) miała zaszyte dawne
ścieżki (`/danaco/programy`, `/danaco/kosz`), więc nie odmawiała montażu nad `/danaco-nexus/danaco-programs`
i domyślnie celowała w nieistniejący kosz. Stałe wdrożenie warstwy to decyzja właściciela (jednostka systemd, reguła
AppArmor, katalogi kosza).

Program jest elementem obsługi serwera, a nie narzędziem pracy agenta nad zleceniem. Agent nie montuje go na
własną rękę poza próbami opisanymi niżej.

## 3. Kiedy ten program, a kiedy inny

Kiedy sięgać:

- „gdzie jest skasowany plik i jak go przywrócić” — `references/recovery-and-trash-layout.md`;
- „dlaczego kasowanie zwraca dziwny błąd” — sekcja „Typowe objawy, przyczyna, naprawa” (tabela objawów);
- planowanie wdrożenia nad katalogiem projektów — `references/apparmor-systemd-deployment.md`;
- zmiana kodu `main.go` — przepisy od „Brak wymaganych argumentów” do „Układ kosza wymagany przed montażem” jako zestaw testów regresji (sekcja „Weryfikacja i jakość zmian w kodzie”).

| Sytuacja | Program |
|---|---|
| zwykłe kasowanie pojedynczego pliku z powłoki | `rm` (nakładka przenosi do kosza) |
| ochrona przed nadpisaniem pliku | `git` albo kopia zapasowa; warstwa kosza przechwytuje tylko `unlink` i `rmdir` |
| opróżnianie kosza | `danaco-trash-cleanup` (usługa serwera) |
| zakładanie katalogów kosza | `danaco-trash-list` (usługa serwera) |
| ochrona katalogów domowych, `/danaco-nexus/danaco-programs`, samego kosza | ten program ich nie chroni: odmawia montażu nad nimi |

## 4. Uruchamianie

```bash
danaco-trash-fuse -zrodlo KATALOG_ZRODLOWY -punkt KATALOG_WIDOCZNY [-kosz /danaco-nexus/danaco-trash] [-gadaj]
```

Polecenie leży w `/danaco-nexus/danaco-programs/bin/danaco-trash-fuse`. Test działania: `danaco-trash-fuse -h 2>&1 | grep -q -- -punkt`.

| Flaga | Znaczenie |
|---|---|
| `-zrodlo KATALOG` | wymagane: prawdziwe dane do ochrony; musi istnieć, co program sprawdza przed montażem |
| `-punkt KATALOG` | wymagane: punkt montażu, w którym drzewo źródła jest widoczne z ochroną kosza |
| `-kosz KATALOG` | dokąd trafiają skasowane elementy; domyślnie `/danaco-nexus/danaco-trash` |
| `-gadaj` | wypisuje każde przechwycone kasowanie w postaci `kosz: ŹRÓDŁO -> CEL`; błędy przeniesienia są logowane zawsze |

Odrzucane punkty montażu: `/`, `/danaco`, `/danaco-nexus/danaco-user`, `/danaco-nexus/danaco-programs`, `/danaco-nexus/danaco-trash`. Porównanie
następuje po `filepath.Clean`, więc `/danaco-nexus/danaco-programs/` też jest odrzucone. Lista jest zabezpieczeniem przed
powtórką dawnej awarii; nie usuwaj jej przy modyfikacjach programu.

Opcje montażu zapisane na sztywno w kodzie: `allow_other`, `default_permissions`, nazwa systemu plików
`danaco-kosz` (w `mount` widać `type fuse.danaco-kosz`), `AttrTimeout` i `EntryTimeout` po 1 s. Sygnały
`SIGINT` i `SIGTERM` odmontowują punkt czysto (w logu `kosz: odmontowuje`).

## 5. Jak działa przeniesienie: reguły, które trzeba znać

1. **Projekt to pierwszy człon ścieżki** względem punktu montażu. `punkt/projekt-a/x/plik.txt` trafia do
   `<kosz>/projekt-a/`. Plik leżący bezpośrednio w punkcie montażu idzie do `<kosz>/poza-projektami/`.
2. **Brak katalogu projektu w koszu** oznacza próbę zapisu do `<kosz>/poza-projektami/`. Program nie zakłada
   żadnego katalogu. Jeśli `poza-projektami` też nie istnieje, `rename` kończy się `ENOENT`, a użytkownik widzi
   mylące `No such file or directory` przy kasowaniu istniejącego pliku. Plik wtedy nie ginie, leży w źródle.
3. **Nazwa w koszu** to `RRRR-MM-DDTGG-MM-SS-PID-LOSOWA_nazwa`; nie nadpisuje wcześniejszych wpisów o tej samej
   nazwie.
4. **`rmdir` zachowuje semantykę POSIX.** Katalog niepusty daje `ENOTEMPTY` i nic nie jest przenoszone. Pusty
   katalog trafia do kosza jak plik. Kasowanie drzewa (`rm -r`) przenosi więc pliki pojedynczo, a potem puste
   katalogi.
5. **Przeniesienie to `rename(2)`.** Kosz musi leżeć na tym samym systemie plików co źródło. Inaczej kasowanie
   kończy się `EXDEV` („Invalid cross-device link”), a plik zostaje na miejscu.
6. **Właściciel i prawa zostają**, bo to ten sam i-węzeł. W teście plik konta `danaco-official` leżał w koszu jako
   `admin`, mimo że warstwa działała jako root.
7. **`Rename` i `mv` nie są przechwytywane.** Nadpisanie pliku (`mv -f`, wzorzec „zapisz nowy plik, potem
   `os.rename()`”) nie tworzy kopii w koszu. Kosz chroni przed kasowaniem, nie przed nadpisaniem.
8. **Błąd przeniesienia nigdy nie usuwa pliku po cichu.** Każdy taki błąd jest zgłaszany jako błąd kasowania, a
   plik zostaje w źródle.

### 5.1. Przebieg kasowania krok po kroku

1. Program (`rm`, `find`, Python, klient SFTP) wywołuje `unlink` albo `rmdir` na ścieżce pod punktem montażu.
2. Jądro przekazuje wywołanie do procesu `danaco-trash-fuse` przez FUSE.
3. Węzeł `Unlink` lub `Rmdir` ustala projekt: pierwszy człon ścieżki względem punktu montażu.
4. Dla `rmdir` program sprawdza zawartość katalogu; niepusty daje `ENOTEMPTY` i koniec.
5. Program buduje nazwę wpisu: znacznik czasu, PID, wartość losowa i oryginalna nazwa.
6. Program wykonuje `os.Rename` z źródła do `<kosz>/<projekt>/` (albo do `<kosz>/poza-projektami/`).
7. Przy powodzeniu wywołanie kończy się kodem 0, a przy `-gadaj` w logu pojawia się `kosz: ŹRÓDŁO -> CEL`.
8. Przy błędzie wywołujący dostaje errno (`ENOENT`, `EXDEV`), plik zostaje w źródle, a błąd trafia do logu.

### 5.2. Scenariusze

| Co zrobiono | Skutek przy aktywnej warstwie |
|---|---|
| `rm plik` | plik w koszu projektu (nakładka `rm` oddaje sterowanie do `/bin/rm`) |
| `find . -delete` | wszystkie pliki pojedynczo w koszu projektu |
| `os.remove(sciezka)` w Pythonie | plik w koszu projektu |
| klient SFTP kasuje plik | plik w koszu projektu |
| `rm -r katalog` | pliki pojedynczo, potem puste katalogi od najgłębszego |
| `rmdir katalog_niepusty` | `ENOTEMPTY`, nic nie przeniesione |
| `mv -f nowy stary` | stary plik ginie bez kopii: `rename` nie jest przechwytywane |
| `echo x > plik` | stara treść ginie: zapis nie jest przechwytywany |
| kasowanie przy braku katalogów kosza | `ENOENT`, plik zostaje w źródle |
| kasowanie przy koszu na innym dysku | `EXDEV`, plik zostaje w źródle |

### 5.3. Pojęcia

- **FUSE**: mechanizm jądra, w którym system plików działa jako zwykły proces użytkownika.
- **Loopback**: węzeł, który przekazuje każde wywołanie do odpowiadającej ścieżki w katalogu źródłowym.
- **`unlink`**: wywołanie systemowe usuwające plik; stoi za `rm`, `os.remove()` i `find -delete`.
- **`rmdir`**: wywołanie usuwające pusty katalog.
- **`rename`**: wywołanie zmieniające nazwę lub miejsce; służy programowi do przeniesienia do kosza.
- **`ENOTEMPTY`**: błąd „Directory not empty” przy `rmdir` na niepustym katalogu.
- **`ENOENT`**: błąd „No such file or directory”; tu najczęściej oznacza brak katalogu kosza.
- **`EXDEV`**: błąd „Invalid cross-device link”; źródło i kosz leżą na różnych urządzeniach.
- **Punkt montażu**: katalog, w którym widać drzewo źródła z ochroną kosza.

## 6. Uprawnienia i AppArmor w skrócie

Montaż wymaga uprawnień roota, bo `AllowOther` jest zapisane w kodzie. Zwykłe konto dostaje
`option allow_other only allowed if 'user_allow_other' is set in /etc/fuse.conf`. To zamierzone zachowanie
jądra, nie błąd programu. Konto `danaco-official` ma pełne `sudo`, więc próby robi się przez `sudo`.

Drugim ograniczeniem jest profil AppArmor `fusermount3`: dopuszcza punkty tylko pod `@{HOME}/**`, `/mnt/**`,
`/media/**`, `/run/user/<uid>/**` i `/tmp/**`. Montaż w innym miejscu kończy się
`fusermount3: mount failed: Permission denied` nawet z `sudo`. Do prób używaj pustego punktu w `/tmp`.
Szczegóły i plan wdrożenia: `references/apparmor-systemd-deployment.md`. Zmiany w `/etc`, AppArmor i systemd
wykonuje się wyłącznie na polecenie właściciela.

### 6.1. Plan wdrożenia nad katalogiem projektów

Do zatwierdzenia przez właściciela:

1. Katalog danych i punkt montażu na tym samym dysku co kosz, na przykład `/danaco/projekty-dane` (źródło) i
   `/danaco-nexus/danaco-projects` (punkt). Sprawdź `stat -c %d` źródła i `/danaco-nexus/danaco-trash`: numery muszą być równe.
2. Reguła AppArmor w `/etc/apparmor.d/local/fusermount3` i przeładowanie profilu.
3. Katalogi kosza: `/danaco-nexus/danaco-trash/<projekt>` dla każdego projektu i `/danaco-nexus/danaco-trash/poza-projektami`
   (rozszerzenie usługi `danaco-trash-list`).
4. Jednostka systemd uruchamiana jako root, z
   `ExecStart=/danaco-nexus/danaco-programs/bin/danaco-trash-fuse -zrodlo /danaco/projekty-dane -punkt /danaco-nexus/danaco-projects`,
   `KillSignal=SIGTERM`, `Restart=on-failure` i `RequiresMountsFor=/danaco`.
5. Test akceptacyjny na żywym punkcie: kasowanie przez `os.remove`, `find -delete` i `rmdir` niepustego
   katalogu, a potem `rm plik`. Nakładka `rm` musi oddać sterowanie do `/bin/rm`, żeby w koszu powstał jeden
   wpis, nie dwa.

### 6.2. Kandydaci na poprawki kodu

Do decyzji właściciela, nie do samodzielnego wdrożenia:

- zakładanie brakującego katalogu kosza zamiast zwracania `ENOENT`, który wygląda jak brak istniejącego pliku;
- odmowa startu na już zamontowanym punkcie: dziś drugie uruchomienie nakłada drugi montaż na pierwszy;
- osobne polecenie przywracania z kosza (dziś przywrócenie to zwykłe `mv`).

## 7. Przepisy

Przepisy uruchamiane nie montują niczego i nie używają `sudo`. Sprawdzają ścieżki błędów programu, układ kosza
i przywracanie na symulowanym koszu. Skrypty pomocnicze leżą w `$SKILL_DIR/scripts`.

**Przepis 1. Brak wymaganych argumentów**

```bash przepis
danaco-trash-fuse > wynik.txt 2>&1 || echo "kod=$?"
head -n 1 wynik.txt
# oczekiwane: kod=1
# oczekiwane: wymagane: -zrodlo oraz -punkt
```

Program kończy działanie natychmiast, z kodem 1 i bez próby montażu. Nie ma sensownych wartości domyślnych dla
źródła ani punktu.

**Przepis 2. Wbudowana lista zakazanych punktów montażu**

```bash przepis
for punkt in / /danaco /danaco-nexus/danaco-user /danaco-nexus/danaco-programs /danaco-nexus/danaco-trash; do
  danaco-trash-fuse -zrodlo /tmp -punkt "$punkt" > wynik.txt 2>&1 || true
  grep -o "odmowa montazu nad [^ ]*" wynik.txt
done
# oczekiwane: odmowa montazu nad /danaco-nexus/danaco-programs
# oczekiwane: odmowa montazu nad /danaco-nexus/danaco-trash
```

Odmowa następuje przed jakąkolwiek próbą montażu, niezależnie od uprawnień. Lista jest zakodowana na sztywno
i jest reakcją na realną wcześniejszą awarię serwera.

**Przepis 3. Końcowy ukośnik nie omija zakazu**

```bash przepis
danaco-trash-fuse -zrodlo /tmp -punkt /danaco-nexus/danaco-programs/ > wynik.txt 2>&1 || true
grep -o "odmowa montazu nad [^ ]*" wynik.txt
# oczekiwane: odmowa montazu nad /danaco-nexus/danaco-programs
```

**Przepis 4. Niedostępny katalog źródłowy**

```bash przepis
danaco-trash-fuse -zrodlo /nie/ma/takiego -punkt /tmp/cokolwiek > wynik.txt 2>&1 || true
head -n 1 wynik.txt
# oczekiwane: katalog zrodlowy niedostepny
```

Program sprawdza istnienie `-zrodlo` przed próbą montażu, więc błąd jest czytelny i wskazuje dokładną przyczynę,
a nie generyczny komunikat FUSE.

**Przepis 5. Flagi na liście pomocy**

```bash przepis
danaco-trash-fuse -h > pomoc.txt 2>&1 || true
grep -q -- -punkt pomoc.txt && echo pomoc-ok
for flaga in -zrodlo -punkt -kosz -gadaj; do
  grep -q -- "$flaga" pomoc.txt && echo "flaga $flaga"
done
# oczekiwane: pomoc-ok
# oczekiwane: flaga -gadaj
```

Pierwsze polecenie jest testem działania z rejestru programu.

**Przepis 6. Układ kosza wymagany przed montażem**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-uklad-kosza.sh .
test -d kosz/projekt-a && test -d kosz/poza-projektami && echo uklad-ok
# oczekiwane: ten-sam-dysk
# oczekiwane: uklad-ok
```

Skrypt zakłada próbne źródło i kosz z katalogiem projektu i `poza-projektami`, a następnie porównuje numery
urządzeń (`stat -c %d`). Takie same numery są warunkiem poprawnego `rename`, bez błędu `EXDEV`.

**Przepis 7. Przywracanie najnowszej wersji skasowanego pliku**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-uklad-kosza.sh .
echo wersja1 > kosz/projekt-a/2026-10-01T10-00-00-111-1_plik.txt
echo wersja2 > kosz/projekt-a/2026-10-02T10-00-00-222-2_plik.txt
bash $SKILL_DIR/scripts/przywroc-z-kosza.sh kosz plik.txt odzyskany.txt
cat odzyskany.txt
# oczekiwane: wersja2
```

Przepis symuluje wpisy w koszu o nazwach w formacie warstwy (`ZNACZNIK_nazwa`). Skrypt wybiera wpis z najnowszym
znacznikiem i nie nadpisuje istniejącego celu.

**Przepis 8. Przywracanie nie nadpisuje istniejącego pliku**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-uklad-kosza.sh .
echo dawne > kosz/projekt-a/2026-10-01T10-00-00-111-1_plik.txt
echo biezace > cel.txt
bash $SKILL_DIR/scripts/przywroc-z-kosza.sh kosz plik.txt cel.txt 2>&1 || echo cel-chroniony
cat cel.txt
# oczekiwane: cel-chroniony
# oczekiwane: biezace
```

**Przepis 9. Montaż próbny pod /tmp i pełny cykl kasowania**

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i montażu FUSE jako root (AppArmor dopuszcza punkt tylko pod /tmp)
K=$TMPDIR/kf; P=/tmp/kf-punkt
mkdir -p $K/zrodlo/projekt-a/pod $K/kosz/projekt-a $K/kosz/poza-projektami $P
echo test > $K/zrodlo/projekt-a/plik.txt
sudo bash -c "timeout 300 danaco-trash-fuse -zrodlo $K/zrodlo -punkt $P -kosz $K/kosz -gadaj > $K/log.txt 2>&1 &"
sleep 1.5; mount | grep danaco-kosz
python3 -c "import os; os.remove('$P/projekt-a/plik.txt')"
rmdir $P/projekt-a
rmdir $P/projekt-a/pod
echo n > $P/projekt-a/n.txt && mv $P/projekt-a/n.txt $P/projekt-a/n2.txt
find $K/kosz -printf '%P\t%u\n'
```

Wynik sprawdzony 1 października 2026: `mount` pokazuje typ `fuse.danaco-kosz` z opcją `allow_other`; `os.remove`
przenosi plik do `kosz/projekt-a`; `rmdir` na katalogu niepustym zwraca `Directory not empty`; `rmdir` na pustym
przenosi go do kosza; zapis i `mv` działają normalnie, bez wpisu w koszu. Do kasowania w próbach używaj
`os.remove()` i `rmdir`, bo właśnie te ścieżki omijają nakładkę `rm`, a warstwa ma je złapać.

**Przepis 10. Brak katalogu poza-projektami w koszu**

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i aktywnego montażu FUSE z przepisu „Montaż próbny pod /tmp i pełny cykl kasowania”, ale z koszem bez katalogu poza-projektami
python3 -c "import os; os.remove('$P/luzny.txt')"
```

Zaobserwowano `FileNotFoundError: [Errno 2] No such file or directory`, mimo że plik istnieje. W logu `-gadaj`:
`kosz: nie przeniesiono …/luzny.txt: rename … /kosz/poza-projektami/…: no such file or directory`. Po założeniu
`kosz/poza-projektami` to samo kasowanie przechodzi.

**Przepis 11. Kosz na innym systemie plików**

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i montażu FUSE z koszem na tmpfs (-kosz /tmp/kf-kosz) przy źródle na /danaco
python3 -c "import os; os.remove('$P/projekt-a/exdev.txt')"
```

Zaobserwowano `OSError: [Errno 18] Invalid cross-device link`; plik zostaje w źródle. Kontrola przed wdrożeniem:
`stat -c %d ŹRÓDŁO KOSZ` albo `df --output=target ŹRÓDŁO KOSZ`.

**Przepis 12. Zatrzymanie i sprzątanie po próbie**

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i uruchomionego procesu z przepisu „Montaż próbny pod /tmp i pełny cykl kasowania”
sudo kill -TERM <PID danaco-trash-fuse>
mount | grep -c kf-punkt
sudo fusermount3 -u /tmp/kf-punkt
rmdir /tmp/kf-punkt
```

PID znajdziesz poleceniem `ps -eo pid,cmd | grep '[d]anaco-kosz-fuse -zrodlo'`. `pkill -x danaco-trash-fuse` nie
zadziała, bo nazwa procesu jest dłuższa niż 15 znaków. Wynik `0` z `grep -c` oznacza, że punkt jest odmontowany.

## 8. Wydajność

Pomiar z 1 października 2026 (zapis 500 MB, `conv=fsync`): przez warstwę 1,1 GB/s, bezpośrednio 0,76 GB/s (różnica
to szum pomiaru), odczyt z pamięci podręcznej 33 GB/s. Przy dużych plikach narzut warstwy (loopback `go-fuse`) jest
niezauważalny. Przy tysiącach małych plików każda operacja przechodzi przez proces użytkownika, więc `find` i
`git status` są wolniejsze niż na dysku bezpośrednio. `AttrTimeout` i `EntryTimeout` po 1 s to kompromis między
świeżością metadanych a liczbą zapytań do jądra.

## 9. Typowe objawy, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `fusermount3: mount failed: Permission denied`, w `journalctl -k` `apparmor="DENIED"` | punkt montażu poza ścieżkami profilu AppArmor | punkt pod `/tmp` do prób; produkcja przez regułę w `local/fusermount3` |
| `option allow_other only allowed if 'user_allow_other' is set` | montaż z konta bez roota | uruchom przez `sudo` albo (decyzja właściciela) `user_allow_other` |
| kasowanie istniejącego pliku: `No such file or directory` | brak `<kosz>/<projekt>` i `<kosz>/poza-projektami` | załóż katalogi kosza (przepis „Brak katalogu poza-projektami w koszu”) |
| `Invalid cross-device link` (errno 18) | kosz na innym systemie plików niż źródło | kosz na tym samym dysku (przepis „Kosz na innym systemie plików”) |
| `Directory not empty` przy `rmdir` | zamierzone: niepusty katalog się nie kasuje | skasuj zawartość albo `rm -r` |
| po zatrzymaniu punkt nadal zamontowany | dwa montaże na jednym punkcie | `mount \| grep danaco-kosz`, `sudo fusermount3 -u PUNKT` |
| `Transport endpoint is not connected` | proces padł bez odmontowania (np. `kill -9`) | `sudo fusermount3 -u PUNKT`, uruchom ponownie |
| plik skasowany przez `find -delete` zniknął bez śladu | warstwa nie jest wdrożona | kasuj przez `rm`; odzysk tylko z kopii zapasowej |
| „zniknęło mimo kosza” po `mv -f` | `rename` nie jest przechwytywane | kopia zapasowa albo `git` |

Program nie sprawdza, czy punkt jest już zamontowany: drugie uruchomienie na tym samym punkcie nakłada drugi
montaż na pierwszy, a zatrzymanie dolnej instancji nie odmontowuje punktu. Przed startem i po zatrzymaniu
sprawdzaj `mount | grep danaco-kosz`.

## 10. Czego warstwa nie robi

- Nie chroni przed nadpisaniem i obcięciem pliku (`write`, `truncate`): stara treść ginie.
- Nie czyści kosza: bez retencji `/danaco-nexus/danaco-trash` rośnie. Czyszczenie robi `danaco-trash-cleanup`.
- Nie zakłada katalogów kosza.
- Nie ma polecenia „przywróć”: przywrócenie to zwykłe `mv` (skrypt `scripts/przywroc-z-kosza.sh`).
- Nie montuje się nad katalogami domowymi, `/danaco-nexus/danaco-programs` i samym koszem.
- Nie obsługuje kosza na innym dysku niż źródło.

### 10.1. Pytania, które padają najczęściej

**Czy odzyskam plik skasowany przez `find -delete`?**
Tylko jeśli warstwa FUSE była wtedy zamontowana. Na serwerze według stanu z 1 października 2026 nie jest, więc
plik zniknął bezpowrotnie; zostaje kopia zapasowa.

**Dlaczego w koszu są dwa wpisy o tej samej nazwie?**
Plik o tej nazwie skasowano dwa razy. Wpisy różnią się znacznikiem czasu, PID i wartością losową, więc się nie
nadpisują. Najnowszy to ten z późniejszym znacznikiem.

**Czy `rm` przez nakładkę i warstwa FUSE zrobią dwa wpisy?**
Nie. Przy aktywnej warstwie nakładka wykrywa montaż w `/proc/self/mounts` i oddaje kasowanie do `/bin/rm`.

**Jak szybko sprawdzić, czy warstwa działa?**
`mount | grep danaco-kosz` pokazuje montaż typu `fuse.danaco-kosz` z opcją `allow_other`. Można też przeszukać
`/proc/self/mounts`.

**Co się dzieje przy zatrzymaniu usługi?**
`SIGTERM` odmontowuje punkt czysto. Po `kill -9` zostaje martwy punkt (`Transport endpoint is not connected`),
który usuwa `fusermount3 -u PUNKT`.

**Jak długo wpis leży w koszu?**
Dobę: `danaco-trash-cleanup` kasuje wpisy starsze niż doba. Przywracaj od razu po zauważeniu błędu.

**Czy kosz zachowuje właściciela pliku?**
Tak. Przeniesienie to `rename`, więc i-węzeł, właściciel i prawa są te same.

**Czy mogę zamontować warstwę nad swoim katalogiem domowym?**
Nie. Program odmawia montażu nad `/`, `/danaco`, `/danaco-nexus/danaco-user`, `/danaco-nexus/danaco-programs` i `/danaco-nexus/danaco-trash`.

## 11. Weryfikacja i jakość zmian w kodzie

Każda zmiana `main.go` przechodzi zestaw:

1. ścieżki błędów (przepisy od „Brak wymaganych argumentów” do „Niedostępny katalog źródłowy”), uruchamiane bez montażu;
2. unlink z Pythona, `rmdir` niepusty (ENOTEMPTY) i pusty (do kosza), zapis i rename bez zmian (przepis „Montaż próbny pod /tmp i pełny cykl kasowania”);
3. brak katalogu kosza (przepis „Brak katalogu poza-projektami w koszu”);
4. kosz na innym dysku (przepis „Kosz na innym systemie plików”);
5. czyste odmontowanie po `SIGTERM` (przepis „Zatrzymanie i sprzątanie po próbie”).

Kryteria akceptacji: żaden plik nie znika bez wpisu w koszu, każdy błąd przeniesienia zostawia plik w źródle i
trafia do logu, po `SIGTERM` polecenie `mount` nie pokazuje punktu.

## 12. Lista kontrolna przed próbą montażu

- Punkt montażu leży pod `/tmp` i jest pustym katalogiem utworzonym przez `mktemp -d`.
- Kosz próbny ma katalog projektu i `poza-projektami`, a źródło i kosz są na tym samym dysku.
- Po montażu: `findmnt` pokazuje typ `fuse.danaco-kosz` z `allow_other`, próbne kasowanie przechodzi, a log `-gadaj`
  zawiera wpis.
- Odmontowanie przez `SIGTERM` procesu (komunikat `kosz: odmontowuje`), katalog punktu usunięty po próbie.
- Żadnych zmian w `/etc/fuse.conf`, AppArmor i systemd bez polecenia właściciela.

## 13. Łączenie z innymi programami

- `rm` (nakładka): pierwsza linia obrony dla ręcznych kasowań; warstwa FUSE jest siatką bezpieczeństwa dla
  wszystkiego innego.
- `systemctl`: docelowy sposób uruchomienia jako usługa (root, restart przy awarii, logi przez `journalctl`).
- `fusermount3`, `mount`, `findmnt`: stan i odmontowanie punktu.
- `journalctl -k`: odmowy AppArmor.
- `find`: wyjaśnia, dlaczego `find -delete` omija nakładkę `rm`.

## 14. Pliki paczki

- `references/apparmor-systemd-deployment.md` — sięgnij przy planowaniu stałego wdrożenia, przy `Permission denied` mimo `sudo`, przy komunikacie o `user_allow_other` i gdy trzeba znać cykl życia kosza po stronie usług.
- `references/recovery-and-trash-layout.md` — sięgnij, gdy trzeba znaleźć i przywrócić skasowany plik, odtworzyć drzewo skasowane rekurencyjnie albo wyjaśnić różnicę między koszem nakładki `rm` a koszem warstwy FUSE.
- `scripts/przygotuj-uklad-kosza.sh` — zakłada próbne źródło i kosz oraz sprawdza, czy leżą na tym samym urządzeniu; użyj go w przepisach i przed wdrożeniem.
- `scripts/przywroc-z-kosza.sh` — przywraca najnowszy wpis z kosza bez nadpisywania istniejącego pliku; użyj go zamiast ręcznego `mv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-trash-fuse` · danaco-id-0096 · plik `SKILL.md`
