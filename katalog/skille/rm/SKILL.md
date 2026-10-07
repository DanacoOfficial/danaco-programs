---
name: rm
description: "Podstawienie systemowego rm na serwerach Danaco (/danaco/programy/bin/rm): zamiast bezpowrotnego kasowania przenosi plik lub katalog do kosza /danaco/kosz z odwzorowaniem oryginalnej ścieżki i znacznikiem czasu (natychmiast, niezależnie od rozmiaru), z wyjątkami, gdzie kasowanie jest prawdziwe: TMPDIR kont i ich tmp, /tmp, systemy pseudoplikowe, dane RODO Nexusa, sam kosz. Kosz czyści się codziennie o 00:00 UTC z wpisów starszych niż doba – okno na odzyskanie 24–48 h. Skill opisuje przywracanie (mv), duże katalogi, nazwy zaczynające się od „-” (rm -- -plik, poprawione 01.10.2026), sudo rm = nieodwracalne /usr/bin/rm, kasowanie z innego dysku (kopia, zapas 10 GB), uprawnienia do kosza. Sięgaj po ten skill zawsze, gdy agent ma usunąć plik lub katalog na serwerze Nexusa, oraz gdy trzeba odzyskać przypadkiem skasowany plik."
license: "Skrypt Danaco (wewnętrzny); korzysta z GNU coreutils (mv, rm – GPL v3)."
---

# rm — kosz serwera zamiast bezpowrotnego kasowania

## 1. Do czego to służy

`/danaco/programy/bin/rm` to skrypt powłoki podstawiający się pod standardowe `rm` (ten sam plik na
wszystkich czterech serwerach Danaco). Zamiast trwale usuwać dane, **przenosi** je do `/danaco/kosz`,
odtwarzając w nim oryginalną ścieżkę pliku i doklejając znacznik `RRRR-MM-DDTgg-mm-ss-PID-LOSOWA_` przed
nazwą — dzięki temu plik usunięty przypadkiem (przez agenta, przez błędną komendę, przez pomyłkę w
skrypcie) da się odzyskać zwykłym `mv` z powrotem na miejsce. To jedyny sposób kasowania na tym serwerze
— **nie ma** obok niego „prawdziwego” `rm` do świadomego użycia (poza jawnie wymienionymi wyjątkami, patrz
sekcja 2) — agent zawsze woła to samo polecenie `rm`, mechanizm kosza jest przezroczysty.

O tym, czy plik trafia do kosza, decyduje **położenie usuwanego pliku**, nie katalog roboczy ani konto,
z którego wydano polecenie — dwa identyczne polecenia `rm plik.txt` z różnych katalogów mogą się zachować
różnie (jedno trafi do kosza, drugie skasuje naprawdę), zależnie od tego, gdzie leży `plik.txt`.

## 2. Kiedy zachowanie jest INNE niż „zawsze do kosza” — wyjątki

Skrypt jawnie definiuje miejsca, gdzie kasowanie jest **prawdziwe** (kosz nie ma tam sensu albo by
szkodził):

- **Systemy pseudoplikowe jądra**: `/proc`, `/sys`, `/dev`, `/run` — to nie są prawdziwe pliki na dysku.
- **Pamięć ulotna**: `/tmp`, `/var/tmp` — znika przy restarcie i tak, kosz tylko zajmowałby miejsce.
- **Katalogi tymczasowe kont**: `/danaco/uzytkownik/*/tmp` i `/home/*/tmp` (oraz ich podkatalogi) —
  **potwierdzone testem** (przepis 6): to materiał jednorazowy (brudnopisy sesji, pamięci podręczne
  budowania, pliki robocze) — „kosz chroni pracę, nie artefakty”. Scratchpad agenta leży właśnie tutaj.
- **Katalog tymczasowy kont `TMPDIR`**: `/danaco/cache/konta/*/tmp` (od 29.09.2026 – tu piszą sesje Claude Code
  i wszystkie pliki tymczasowe) – kasowanie prawdziwe, sprawdzone 01.10.2026.
- **Dane wrażliwe Nexusa (RODO) i katalogi robocze**: `/danaco/nexus/aplikacja/produkcja/{uzytkownicy,dane/praca,dane/tmp,dane/run}`,
  `/danaco/poczta`, `/danaco/nexus/repozytorium/.tmp` – kasowane od razu, bez kosza.
- **Sam kosz**: `/danaco/kosz` — inaczej nie dałoby się go opróżnić.
- **Katalogi podręczne systemu i dzienniki**: `/var/cache`, `/var/lib/apt`, `/var/log`.
- **Kopie zapasowe**: `/srv/dane/kopie` — kosz dla kopii zapasowych nie ma sensu.
- **Kosze na innych dyskach** (`*/.danaco-kosz/*`) — z tego samego powodu co sam `/danaco/kosz`.
- **Punkty montowania** — `rm` **odmawia** usunięcia punktu montowania w całości (błąd „to punkt
  montowania”, kod wyjścia `1`) — chroni to przed katastrofalnym `mv` całego zamontowanego dysku do kosza.

Poza tymi wyjątkami — **całe drzewo systemu plików jest chronione**, łącznie z `/danaco/programy`,
katalogami projektów, katalogiem domowym — wszystko, co tam usuniesz poleceniem `rm`, wyląduje w koszu.

## 3. Uruchamianie na serwerze Nexusa

### 3.1 Polecenie

W PATH jako `/danaco/programy/bin/rm` — **to samo polecenie `rm`**, żadnej specjalnej flagi ani innej
nazwy do zapamiętania. Pełna treść skryptu (bash, ok. 100 linii) jest czytelna i przewidywalna — warto ją
znać, bo tłumaczy każdy z poniższych przepisów.

### 3.2 Katalog

Program leży pod `bin/rm` — jeden z podstawowych plików `bin/` w PATH. Powiązany, ale **osobny** program:
`danaco-kosz-fuse` (źródło w `/danaco/uslugi/kosz-fuse`) — nakładka systemu plików FUSE, która
przechwytuje kasowanie na poziomie punktu montowania zamiast przez podstawienie polecenia `rm`; gdy taka
nakładka stoi nad katalogiem projektów, `rm` **wykrywa to automatycznie** (sprawdza
`/proc/self/mounts`) i przekazuje sterowanie wprost do `/bin/rm`, bo warstwa FUSE już zajmuje się
przechwytywaniem kasowania niżej. **Na tym serwerze w trakcie testów żadna taka nakładka nie była
aktywna** dla `/danaco/projekty` (`/proc/self/mounts` bez wpisu `fuse.danaco-kosz`) — mechanizm kosza
zadziałał więc przez sam skrypt `rm`, co pokazują przepisy niżej.

### 3.3 Sam kosz: lokalizacja, zajętość i czyszczenie

```
KOSZ=/danaco/kosz
```
Stan 01.10.2026: `du -sh /danaco/kosz` → **885 MB**; `df -h /danaco` → 1,7 TB, użyte 1,3 TB (**81 %**),
wolne 314 GB. Kosz **jest czyszczony automatycznie** (decyzja właściciela 29.09.2026):

| Jednostka systemd | Kiedy | Co robi |
|---|---|---|
| `danaco-kosz-czysc.timer` → `/usr/local/sbin/danaco-kosz-czysc` | codziennie 00:00 UTC | `find /danaco/kosz -ctime +0` → kasuje wpisy leżące w koszu **ponad dobę** (wiek od wrzucenia, `ctime`), potem puste katalogi; opis jednostki („po 30 dniach”) jest nieaktualny – skrypt ma `DNI=0` |
| `danaco-kosze.timer` → `/usr/local/sbin/danaco-kosze` | co 15 min | uzgadnia kosze `.danaco-kosz` na innych dyskach z katalogami projektów (dowiązania w `/danaco/kosz`) |

Wniosek praktyczny: **okno na odzyskanie pliku to od ok. 24 do 48 godzin** (plik usunięty tuż po
północy UTC przetrwa prawie dwie doby, usunięty o 23:59 UTC – minimum dobę). Natychmiastowe opróżnienie
wpisu na polecenie właściciela: `sudo /usr/bin/rm -rf /danaco/kosz/<wpis>` (tylko admin, tylko na wyraźne
polecenie).

## 4. Przegląd zachowania istotnego w praktyce

- **Nazewnictwo w koszu**: `<KOSZ><ścieżka_katalogu_nadrzędnego>/<RRRR-MM-DDTgg-mm-ss>-<PID>-<LOSOWA>_<nazwa_pliku>`
  — pełna ścieżka źródłowa jest odtworzona jako podkatalogi kosza, więc pliki o tej samej nazwie z różnych
  miejsc **nie kolidują**, a znacznik czasu+PID+liczba losowa w nazwie samego pliku odróżnia wielokrotne
  usunięcia tego samego pliku o tej samej nazwie w tym samym miejscu.
- **`-f`/`--force`**: wycisza błąd o nieistniejącym pliku (kod wyjścia `0` zamiast `1`) — dokładnie jak w
  standardowym `rm`, zachowanie w pełni kompatybilne.
- **`-r`/`-rf` i inne flagi**: przekazywane bez zmian jako argumenty — skrypt sam **nie kopiuje** danych
  rekurencyjnie plik po pliku, tylko przenosi (`mv`) cały wskazany katalog/plik jako jedną operację
  atomową (szybko, niezależnie od rozmiaru — to przemianowanie w obrębie tego samego systemu plików, nie
  kopiowanie bajtów).
- **Linki symboliczne**: usuwany jest **sam link**, nie jego cel (`-L` sprawdzane obok `-e` przy
  wykrywaniu istnienia argumentu, więc nawet **zerwany** link — wskazujący na nieistniejący plik — jest
  poprawnie obsłużony i trafia do kosza, nie kończy się błędem „nie ma pliku”).
- **Kasowanie z innego dysku niż `/danaco/kosz`**: plik trafia do kosza **na swoim dysku**
  (`<punkt_montowania>/.danaco-kosz`), jeśli taki istnieje — przenosi się przez zwykłe przemianowanie, nie
  kopiowanie danych na dysk systemowy. Dysk bez własnego kosza oddaje pliki do `/danaco/kosz` **kopią**
  — ale tylko wtedy, gdy w koszu zostanie zapas co najmniej `ZAPAS_MB` (10 240 MB, czyli 10 GB) wolnego
  miejsca po doliczeniu rozmiaru kasowanego pliku; inaczej `rm` **odmawia** operacji z jasnym komunikatem
  o brakującym miejscu, zamiast zapełnić dysk systemowy do zera.
- **Punkt montowania**: próba `rm` na samym punkcie montowania kończy się błędem „to punkt montowania”
  (kod `1`) — celowe zabezpieczenie przed katastrofalnym przeniesieniem całego zamontowanego dysku.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/rm/proby/`.

### Przepis 1 — usunięcie pojedynczego pliku

```bash
echo "test1" > plik1.txt
rm plik1.txt
```
Wynik: kod wyjścia `0`, `plik1.txt` znika z katalogu roboczego, pojawia się jako
`/danaco/kosz/<pełna_ścieżka_katalogu>/2026-09-28T08-39-57-812984-27442_plik1.txt`. Sprawdzenie:
`find /danaco/kosz<ścieżka> -iname "*plik1.txt"` odnajduje plik z zachowaną treścią.

### Przepis 2 — usunięcie katalogu rekurencyjnie

```bash
mkdir -p katalog_testowy/podkatalog
rm -rf katalog_testowy
```
Wynik: kod `0`, cały katalog (z podkatalogiem) trafia do kosza jako jeden wpis
`…_katalog_testowy/` — struktura wewnętrzna zachowana bez zmian, bo to przeniesienie (`mv`), nie
kopiowanie plik po pliku.

### Przepis 3 — nieistniejący plik bez `-f` (błąd) i z `-f` (cisza)

```bash
rm plik_nieistniejacy.txt        # → "rm: nie mozna usunac '…': Nie ma takiego pliku ani katalogu", kod 1
rm -f plik_nieistniejacy.txt     # → brak komunikatu, kod 0
```
Zachowanie identyczne jak standardowe GNU `rm` — bezpiecznie podstawiać to polecenie wszędzie tam, gdzie
skrypty/agent oczekują standardowego `rm`.

### Przepis 4 — usunięcie wielu plików jednym poleceniem

```bash
touch a.txt b.txt c.txt
rm a.txt b.txt c.txt
```
Wynik: trzy osobne wpisy w koszu, każdy z własnym znacznikiem czasu (różniącym się na poziomie PID/liczby
losowej, bo wszystkie trzy usunięcia dzieją się w tej samej sekundzie tego samego procesu) — każdy plik
odzyskiwalny niezależnie.

### Przepis 5 — przywrócenie pliku z kosza

```bash
SCIEZKA=$(find /danaco/kosz/<pełna_ścieżka_katalogu_źródłowego> -maxdepth 1 -name "*_a.txt")
mv "$SCIEZKA" ./a.txt
```
Wynik: plik wraca na miejsce z oryginalną treścią. **Nie ma dedykowanego polecenia „przywróć”** — to
zwykły `mv` z kosza z powrotem, bo kosz to zwykły katalog na tym samym systemie plików (poza przypadkiem
kopii międzydyskowej, gdzie i tak wystarczy `cp`/`mv`). Sprawdzenie: `ls -la a.txt` potwierdza rozmiar i
zawartość zgodną ze sprzed usunięcia.

### Przepis 6 — wyjątek: katalog tymczasowy konta (prawdziwe kasowanie)

```bash
mkdir -p /danaco/uzytkownik/admin/tmp/test-rm-proba
echo "y" > /danaco/uzytkownik/admin/tmp/test-rm-proba/plik.txt
rm -rf /danaco/uzytkownik/admin/tmp/test-rm-proba
```
Wynik: katalog **znika bezpowrotnie** — `find /danaco/kosz -iname "*test-rm-proba*"` nie znajduje nic.
Potwierdza regułę: scratchpad/`tmp` konta to jedyne miejsce w przestrzeni użytkownika, gdzie `rm`
zachowuje się jak zwykłe, nieodwracalne kasowanie systemowe — **nie licz na kosz** dla plików tworzonych
i kasowanych w katalogu `tmp` konta.

### Przepis 7 — usunięcie linku symbolicznego (cel przetrwa)

```bash
echo "cel" > cel.txt
ln -s cel.txt link.txt
rm link.txt
```
Wynik: `link.txt` trafia do kosza jako link (nie jako skopiowana zawartość celu), `cel.txt` **zostaje
nietknięty** w katalogu roboczym. Działa też na **zerwanym** linku (wskazującym na nieistniejący plik) —
`rm` rozpoznaje go po `-L` (test istnienia samego linku), nie tylko po `-e` (istnienie celu), więc
zerwany link nie kończy się błędem „nie ma pliku”.

### Przepis 8 — pliki o nazwach zaczynających się od „-” (sprawdzone i naprawione 01.10.2026)

```bash
echo a > ./-dziwna.txt
rm -- -dziwna.txt          # od 01.10.2026: kod 0, plik w koszu
rm ./-dziwna.txt           # zawsze działało – ścieżka nie zaczyna się od „-”
```
Przed poprawką `rm -- -dziwna.txt` kończyło się `rm: brak argumentow` (kod 1): skrypt traktował każdy
argument z „-” jako opcję, także po `--`, a samo `--` przekazywał dalej do `/bin/rm` jako nazwę pliku
w gałęzi wyjątków. Poprawiona nakładka rozpoznaje `--` jako koniec opcji (kopia poprzedniej wersji w
katalogu weryfikacji). Ten sam skrypt jest na pozostałych serwerach Danaco – tam poprawkę przenosi
właściciel.

### Przepis 9 — duży katalog: czas i przywrócenie

```bash
mkdir -p duzy && for i in $(seq 1 2000); do echo $i > duzy/p$i.txt; done; head -c 500M /dev/zero > duzy/blob.bin
time rm -r duzy                               # 0,026 s – 2000 plików + 500 MB
T=$(ls -d /danaco/kosz$PWD/*_duzy | tail -1)  # …/2026-10-01T21-59-27-2967245-21924_duzy (508 MB, 2001 wpisów)
mv "$T" ./duzy                                # przywrócenie – 2001 plików wraca na miejsce
```
Czas nie zależy od rozmiaru (przemianowanie w obrębie dysku `/danaco`). Przy przywracaniu sprawdź, czy
w miejscu docelowym nie powstał w międzyczasie nowy plik o tej samej nazwie (`mv` by go nadpisał –
użyj `mv -n` albo innej nazwy).

### Przepis 10 — `sudo rm` to NIE nakładka

```bash
sudo sh -c 'command -v rm; echo $PATH'
# /usr/bin/rm
# /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin
```
`sudo` używa bezpiecznej ścieżki bez `/danaco/programy/bin`, więc **`sudo rm` kasuje od razu i
nieodwracalnie** (systemowe `/usr/bin/rm`). Do usuwania plików należących do roota z kopią w koszu:
`sudo /danaco/programy/bin/rm plik` (nakładka jako root – sprawdzone: plik roota trafił do kosza jako
`…_rootowy.txt`, właściciel root zachowany). Agent bez wyraźnego polecenia właściciela nie
używa `sudo rm`.

### Przepis 11 — czego nakładka nie obsługuje: `-i` i `-I`

```bash
echo x > p.txt && echo y | rm -i p.txt; echo $?     # 0 – plik w koszu bez pytania
```
Opcje pytające (`-i`, `-I`, `--interactive`) są przyjmowane, ale **ignorowane** poza katalogami wyjątków
(tam działa `/bin/rm` z tymi opcjami). Nie polegaj na pytaniu o potwierdzenie – w skryptach sprawdzaj
listę plików przed `rm` (`ls`, `find … -print`), a kosz traktuj jako zabezpieczenie.

### Przepis 12 — kto widzi kosz i kasowanie z innego dysku

```bash
getfacl -p /danaco/kosz | grep -v '^#'     # user:agent:rwx, group (admin):rwx, other:---  (+ te same domyślne ACL)
ls -la /danaco/kosz                        # drwxrws--T root admin … danaco/  usr/
```
Kosz należy do `root:admin` z ACL dla konta `agent` – konta `admin` i `agent` widzą i przywracają
swoje pliki (sprawdzone: plik usunięty jako `agent` trafił do `/danaco/kosz/danaco/cache/konta/agent/…`
i był widoczny dla tego konta); inne konta (np. usługi Nexusa) nie mają do niego dostępu – ich
pomyłki odzyskuje admin. Bit `T` (sticky) chroni przed usuwaniem cudzych wpisów.

Serwer ma dwa dyski danych w praktyce: `/` (`/dev/md3`, także `/usr`, `/etc`) i `/danaco` (`/dev/md5`, tu
`/danaco/kosz`). Plik usunięty z `/` (np. przez `sudo /danaco/programy/bin/rm /usr/local/…`) jest
**kopiowany** do `/danaco/kosz/usr/…` (katalog `usr/` w koszu to ślad takich operacji), bo `/` nie ma
własnego `.danaco-kosz`; nakładka odmówi, gdy po kopii na `/danaco` zostałoby mniej niż 10 GB
(`ZAPAS_MB=10240`). Czas takiego `rm` rośnie z rozmiarem (kopiowanie bajtów), w przeciwieństwie do
przepisu 9. `/boot` i `/boot/efi` to osobne małe dyski – nie usuwa się tam nic bez właściciela.

## 6. Jakość, wydajność, limity, pułapki

- **Wydajność**: usunięcie to `mv` w obrębie tego samego systemu plików — **natychmiastowe**, niezależnie
  od rozmiaru kasowanych danych (przemianowanie i-węzła, nie kopiowanie bajtów) — bez mierzalnego kosztu
  czasowego w naszych próbach (poniżej rozdzielczości `time` dla pojedynczych plików).
  Wyjątek: kasowanie z **innego dysku** bez własnego `.danaco-kosz` — wtedy to prawdziwa kopia danych,
  czas rośnie z rozmiarem pliku.
- **Pułapka nr 1 — kosz to siatka na 1–2 doby, nie archiwum**: codzienne czyszczenie (sekcja 3.3) usuwa
  wpisy starsze niż doba. Pomyłkę trzeba zauważyć szybko; ważne dane chroni kopia zapasowa i git, nie kosz.
  Duże kasowania (wideo, modele) zajmują miejsce na dysku `/danaco` do najbliższego czyszczenia –
  przy 81 % zajętości sprawdź `df -h /danaco` przed usunięciem setek GB.
- **Pułapka nr 2 — `tmp` konta nie ma siatki bezpieczeństwa**: skoro to jedyny wyjątek w przestrzeni
  użytkownika, **nie przechowuj tam niczego, czego nie da się łatwo odtworzyć** — traktuj `tmp`
  wyłącznie jako materiał roboczy/jednorazowy, zgodnie z jego przeznaczeniem.
- **Pułapka nr 3 — kopia międzydyskowa może się nie udać przy małym zapasie**: jeśli kasowany plik leży
  na dysku bez własnego `.danaco-kosz`, a na `/danaco/kosz` zostałoby po doliczeniu pliku mniej niż
  10 GB wolnego miejsca, `rm` **odmawia** operacji (kod `1`, czytelny komunikat) — to bezpieczny błąd, nie
  zawieszenie ani cichy fail, ale trzeba go obsłużyć w skryptach automatyzacji (sprawdzać kod wyjścia).
- **Pułapka nr 4 — położenie decyduje, nie zamiar**: dwa pozornie identyczne polecenia z różnych
  katalogów roboczych mogą się zachować różnie (kosz vs prawdziwe kasowanie) — przy pisaniu skryptów
  operujących na ścieżkach zmiennych (np. z argumentu) warto jawnie sprawdzić, czy ścieżka nie trafia w
  jeden z wyjątków z sekcji 2, zanim założy się nieodwracalność albo odwracalność operacji.
- **Nie dotyczy tego programu, ale sąsiaduje**: `danaco-kosz-fuse` realizuje ten sam cel na poziomie
  systemu plików (przezroczyście dla dowolnego polecenia kasującego, nie tylko `rm`) — jeśli w przyszłym
  układzie katalog projektów zostanie zamontowany przez tę nakładkę, skrypt `rm` **sam wykryje** ten fakt
  i grzecznie odda sterowanie, bez podwójnego przenoszenia do kosza.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Skrypty z listą plików**: `find … -print0 | xargs -0 rm --` – separator `--` chroni przed nazwami
  zaczynającymi się od „-” (od poprawki 01.10.2026 obsługiwany także przez nakładkę).
- **Git**: `git rm` usuwa plik z indeksu i katalogu bez kosza (historia gita jest kopią); `git clean -fd`
  kasuje nieśledzone pliki **bez kosza** – przed nim `git clean -nd` (podgląd).
- **Weryfikacja usunięcia**: kod wyjścia `0` + `ls <ścieżka>` (błąd „no such file”) potwierdza zniknięcie
  z pierwotnego miejsca; `find /danaco/kosz<odpowiadająca_ścieżka> -maxdepth 1` potwierdza obecność w
  koszu (poza wyjątkami z sekcji 2, gdzie **nie** należy się jej spodziewać).
- **Przed masowym usuwaniem** (np. czyszczenie katalogu roboczego po zadaniu, sprzątanie dużych wyników
  próbnych) — sprawdź `du -sh` usuwanego katalogu i `df -h /danaco/kosz`, żeby uniknąć zapełnienia kosza
  przy dużych plikach binarnych (wideo, modele, archiwa) — sama operacja się powiedzie (albo jasno
  odmówi), ale świadome sprawdzenie z góry oszczędza niespodzianek na współdzielonym serwerze.
- **Z pracą nad plikami próbnymi tego zlecenia** (`skille/<id>/proby/`): zasada „usuń duże wyniki, zostaw
  kilka KB” z tego zlecenia w praktyce oznacza zwykłe `rm` na dużych plikach pośrednich — trafiają do
  kosza, nie znikają bezpowrotnie, więc w razie pomyłki (skasowanie czegoś, co miało zostać) da się
  odzyskać przez przepis 5 – w ciągu ok. 24–48 godzin (codzienne czyszczenie kosza o 00:00 UTC).

## Checklista

- [ ] Przed usunięciem: czy ścieżka trafia w wyjątek (sekcja 2)? Jeśli tak – kasowanie jest nieodwracalne.
- [ ] Duże kasowanie: `du -sh` usuwanego i `df -h /danaco` (kosz trzyma dane do 48 godzin).
- [ ] Nazwy z „-”: `rm -- -plik` albo `rm ./-plik`; listy plików ze zmiennych zawsze z `--`.
- [ ] Nigdy `sudo rm` bez polecenia właściciela; pliki roota z koszem: `sudo /danaco/programy/bin/rm`.
- [ ] Pomyłka: od razu `ls -d /danaco/kosz<katalog>/*_<nazwa>` i `mv` z powrotem (przepis 5, 9).

## Ścieżka nauki

1. Sekcje 1–2 i przepisy 1–4 – jak działa kosz i gdzie go nie ma.
2. Przepisy 5, 9 – przywracanie, duże katalogi.
3. Przepisy 6, 8, 10–12 – wyjątki, nazwy z „-”, `sudo`, opcje pytające, uprawnienia i inne dyski.
4. Sekcja 3.3 – czyszczenie kosza i okno na odzyskanie.

Zasada: kosz chroni przed pomyłką z ostatniej doby – nie zastępuje kopii zapasowej ani gita.

## 8. Licencja

To własny skrypt powłoki Danaco (`narzedzia-danaco`, nowy katalog `danaco/narzedzia`) — bez zewnętrznej
licencji do zaznaczenia, bez zależności poza standardowymi narzędziami POSIX (`mv`, `stat`, `df`, `du`,
`mountpoint`, `realpath`), które sam wywołuje wewnętrznie.

Wywoływane programy (`mv`, `rm`, `stat`, `du`, `df`, `realpath` z GNU coreutils, `mountpoint` z util-linux)
są na licencji GPL v3 / GPL v2 – nakładka ich nie rozpowszechnia, tylko wywołuje.
