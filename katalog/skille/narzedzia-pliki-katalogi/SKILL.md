---
name: narzedzia-pliki-katalogi
description: "Bezpieczna praca z plikami i katalogami narzędziami GNU coreutils (cp, mv, install, ln, mkdir, mktemp, chmod, stat, du, df, ls, touch, truncate, basename, dirname, readlink, realpath, md5sum, sha256sum): wybór między kopiowaniem a przeniesieniem, zachowanie metadanych i dowiązań, zapis atomowy, uprawnienia i ACL na współdzielonym serwerze, manifest sum kontrolnych, liczenie zajętości bez pułapek (pliki rzadkie, dowiązania twarde). Sięgaj po ten skill przy porządkowaniu wyników zadania, kopiowaniu drzew, „dlaczego kopia zajmuje więcej/mniej”, „po skopiowaniu link wskazuje na stary katalog”, „Permission denied u innego konta”, „sprawdź, czy pliki się nie zmieniły”."
license: "GNU coreutils — GPL-3.0-or-later; użycie komercyjne bez ograniczeń."
---

# narzedzia-pliki-katalogi — bezpieczne operacje na plikach

## 1. Do czego służy i co odróżnia dobrą robotę

Polecenia są proste; błędy biorą się z nieświadomych domyślnych zachowań: kopia gubi właściciela
albo prawa, dowiązanie w kopii wskazuje na oryginał, plik czytany przez inny proces jest w połowie
zapisany, „wolne miejsce” nie zgadza się z sumą rozmiarów. Dobry wynik:

- **wierny** — kopia ma te prawa, czasy i dowiązania, jakich wymaga odbiorca (świadomie `-a` albo nie);
- **atomowy** — odbiorca widzi stary albo nowy plik, nigdy w połowie zapisany;
- **sprawdzony** — po operacji jest dowód (manifest `sha256sum -c`, `stat`, liczba plików);
- **odwracalny** — nic nie zostało nadpisane ani skasowane bez kopii (`mv -n`, `cp -n`, kosz `rm`).

**Kiedy po inne narzędzie:** drzewa z różnicami, wznowienie, zdalny host → `rsync`; wyszukiwanie po
kryteriach → `find`/`fd`; archiwum → `tar`/`7z`; szybkie sumy dużych zbiorów → `b3sum`
(skill `narzedzia-plikow-uzupelniajace`); kasowanie → `rm` (nakładka kosza, skill `kosz-fuse`).

## 2. Środowisko na danaco-nexus (sprawdzone 01.10.2026)

- `umask` konta: `0002` — nowe pliki `664`, katalogi `775` (grupa ma zapis).
- Katalogi współdzielone (`/danaco-nexus/danaco-programs/…`) mają grupę `programy-zapis`, bit setgid (`flags: -s-`)
  i domyślne ACL (`default:user:admin:rwx`, `default:user:agent:rwx`) — `getfacl -p KATALOG`. Plik
  utworzony w środku dziedziczy grupę i ACL; plik **przeniesiony** `mv` z innego miejsca zachowuje
  swoją starą grupę i prawa (to ten sam i-węzeł) — po `mv` do katalogu współdzielonego sprawdź
  `ls -l`/`getfacl`.
- Systemy plików: `/danaco` (ext4, 1,7 TB), `/` (30 GB), `/tmp` (tmpfs w pamięci). `$TMPDIR` =
  `/danaco-nexus/danaco-cache/konta/<konto>/tmp` leży na `/danaco`. Zapis do `~` jest zablokowany (katalog 0750
  root) — wyniki i próby w `$TMPDIR` albo w katalogu projektu.
- `rm` to nakładka przenosząca do `/danaco-nexus/danaco-trash` (poza `$TMPDIR` i `/tmp`, gdzie kasuje od razu).

## 3. Przepisy z decyzjami

### Przepis 1. Kopiować czy przenosić — i ile to kosztuje

```bash
mv duzy.bin cel/            # ten sam system plików: rename, natychmiast
mv duzy.bin /tmp/           # inny system plików: kopia + skasowanie źródła
```

Pomiar (300 MB): `mv` w obrębie `/danaco` — 0,00 s; `/danaco → /tmp` — 0,10 s;
`/tmp → /danaco` — 0,11 s. Przy setkach GB różnica to godziny i podwójne zajęcie miejsca w trakcie.
Czy to ten sam system plików: `findmnt -T ŚCIEŻKA -no TARGET` dla obu stron. Przerwany `mv` między
systemami plików zostawia niepełną kopię w celu i całe źródło — sprawdź przed ponowieniem.

Decyzja: oryginał ma zostać → `cp`; ma zniknąć i jesteś na jednym dysku → `mv`; drzewo duże, między
dyskami albo hostami, może się przerwać → `rsync -a` (wznowienie, `--dry-run`).

### Przepis 2. Wierna kopia drzewa: `cp -a` kontra `cp -r`

```bash
cp -a zrodlo/ kopia/      # prawa, właściciel (jeśli możesz), czasy, dowiązania, ACL i xattr
cp -r zrodlo/ kopia/      # treść; prawa z umask, czasy bieżące
```

Sprawdzone: oba warianty zachowują dowiązania symboliczne jako dowiązania (GNU `cp -r` = `-R`, bez
`-L` nie podąża za linkami). Różnią się metadanymi: `cp -r` daje czas kopiowania, więc narzędzia
porównujące czasy (`make`, `rsync` bez `-c`) uznają wszystko za nowe. Wybieraj `-a` do kopii
zapasowych i przenosin; `-r` gdy kopia ma być „świeża” i należeć do Ciebie.

### Przepis 3. Dowiązania w kopiowanym drzewie — względne kontra bezwzględne

```bash
ln -s sub/f.txt a/link_wzgl                 # względne: działa po przeniesieniu całego drzewa
ln -s "$PWD/a/sub/f.txt" a/link_bezwzgl      # bezwzględne: zawsze wskazuje oryginał
cp -a a b; readlink b/link_wzgl b/link_bezwzgl
# sub/f.txt
# /danaco-nexus/danaco-cache/konta/admin/tmp/grupa-6/pk/a/sub/f.txt   ← kopia nadal czyta z ORYGINAŁU
```

Pułapka sprawdzona: kopia z bezwzględnym linkiem „działa”, dopóki istnieje oryginał — po jego
usunięciu albo na innym hoście link jest martwy, a do tego czasu zmiany w kopii lądują w oryginale.
Odwrotna pułapka: drzewo z **względnym** linkiem wychodzącym poza siebie (`node_modules ->
../srodowisko/node_modules`) po skopiowaniu w inne miejsce wskazuje w próżnię. Przed kopiowaniem:
`find drzewo -type l -printf '%p -> %l\n'`; po: `find kopia -xtype l` (martwe linki).
`readlink -f` rozwiązuje cały łańcuch; `realpath -s` normalizuje ścieżkę bez rozwijania linków.

### Przepis 4. Zapis atomowy pliku czytanego przez inny proces

```bash
tmp=$(mktemp "konfig.txt.XXXXXX")         # w TYM SAMYM katalogu = ten sam system plików
printf 'nowa treść\n' > "$tmp" && chmod 644 "$tmp" && mv -f "$tmp" konfig.txt
```

`mv` w obrębie systemu plików to `rename(2)` — czytelnik widzi stary albo nowy plik. Bezpośrednie
`> konfig.txt` najpierw obcina plik do zera: proces czytający w tej chwili (serwer WWW, inny agent)
dostaje pusty albo urwany plik. `mktemp` w `/tmp` + `mv` do `/danaco` NIE jest atomowe (kopia między
systemami plików). Plik tymczasowy z `mktemp` ma prawa `600` — ustaw docelowe przed `mv`.

### Przepis 5. Nie nadpisuj po cichu

```bash
cp -n zrodlo.txt cel.txt          # pomiń, jeśli cel istnieje (ostrzeżenie: lepiej --update=none)
cp --update=none zrodlo.txt cel.txt
mv -n nowy.txt cel.txt            # przenieś tylko, jeśli cel nie istnieje
cp --backup=numbered nowy.txt cel.txt   # stary cel → cel.txt.~1~
```

Wynik zadania wznawianego po przerwaniu: `--update=none` nie ruszy plików już gotowych. Do
przywracania z kosza zawsze `mv -n`.

### Przepis 6. Uprawnienia: kto ma czytać i pisać

```bash
stat -c '%A %a %U:%G %n' plik
chmod 600 sekret.env              # tylko właściciel — klucze, hasła, tokeny
chmod -R g+rwX katalog            # X = wykonywanie tylko katalogom i plikom już wykonywalnym
chmod g+s katalog                 # setgid: nowe pliki dziedziczą grupę katalogu
getfacl -p plik; setfacl -m u:agent:rX plik    # dostęp dla jednego konta bez zmiany grupy
install -D -m 640 zrodlo.txt glebokie/a/b/1.txt   # tworzy katalogi pośrednie i ustawia prawa jednym ruchem
```

`chmod -R 775` to błąd: nadaje bit wykonywania wszystkim plikom (dane, obrazy). `g+rwX` robi to, co
zwykle chodzi. Prawa pliku nie wystarczą, gdy katalog nadrzędny nie daje `x` (przejścia): „Permission
denied” u innego konta → sprawdź prawa każdego katalogu na ścieżce (`namei -l ŚCIEŻKA`).
Bez `-D` `install` nie założy katalogów pośrednich.

### Przepis 7. Manifest sum kontrolnych — dowód, że nic się nie zmieniło

```bash
cd wyniki && find . -type f -print0 | sort -z | xargs -0 sha256sum -- > ../SUMY.sha256
sha256sum -c --quiet ../SUMY.sha256; echo "kod=$?"   # wypisuje tylko niezgodne
```

Sprawdzone: po zmianie jednego pliku `1.txt: FAILED`, `WARNING: 1 computed checksum did NOT
match`, kod 1; plik `z spacją.txt` obsłużony poprawnie (nazwy ze znakami specjalnymi zapisywane z
ucieczką). Ścieżki w manifeście względne — weryfikuj z tego samego katalogu. `md5sum` wystarcza na
przypadkowe uszkodzenia, nie na celową podmianę; do przekazania klientowi `sha256sum`.

### Przepis 8. Zajętość: `du`, `df` i dlaczego się nie zgadzają

```bash
du -sh katalog; du -sh --apparent-size katalog       # bloki na dysku / rozmiar logiczny
du -h --max-depth=1 katalog | sort -rh | head         # co jest największe
df -h --output=avail,pcent,target ŚCIEŻKA
```

Sprawdzone pułapki:
- **plik rzadki:** `truncate -s 1G rzadki.bin` → `ls` 1,0G, `du` 0, `du --apparent-size` 1,0G.
  `cp` zachowuje rzadkość (kopia: `du` 0), `cp --sparse=never` zapisuje pełny 1 GB.
  Obrazy maszyn wirtualnych i bazy bywają rzadkie — kopiuj `cp`/`rsync -S`, nie przez potok.
- **dowiązania twarde:** plik 300 MB z drugim dowiązaniem — `du -sh` 301M (liczony raz),
  `du -sh --count-links` 601M. `stat -c %h` pokazuje liczbę dowiązań.
- `df` zajęte > suma `du` → skasowane, ale otwarte pliki (skill `narzedzia-system-procesy`,
  przepis 4) albo katalog, do którego nie masz prawa odczytu (`du` pomija go z błędem na stderr).

### Przepis 9. Nazwy z pułapkami

```bash
touch -- -n.txt; ls -- -n.txt; rm -- -n.txt       # nazwa zaczynająca się od „-”
basename -- "$plik" .pdf; dirname -- "$plik"      # zawsze w cudzysłowie i z --
for f in ./*.txt; do …; done                       # ./ chroni przed nazwami od „-”
```

System plików rozróżnia wielkość liter (`Raport.PDF` ≠ `raport.pdf`), Windows nie — pliki od klienta
z dwiema nazwami różniącymi się wielkością liter po rozpakowaniu na Windows nadpiszą się. Polskie
znaki działają (UTF-8); nazwy z `:` , `?`, `"` są poprawne tu, ale niepoprawne w Windows — przed
wysyłką klientowi `find . -name '*[:?"<>|]*'`.

### Przepis 10. Pliki i katalogi tymczasowe

```bash
d=$(mktemp -d "$TMPDIR/zadanie.XXXXXX"); trap 'rm -rf -- "$d"' EXIT
```

Zawsze `mktemp` (unikalna nazwa, prawa 700/600) w `$TMPDIR`, nigdy stała nazwa w `/tmp` — kilka
sesji i kont pracuje równolegle. `$TMPDIR` jest czyszczony z plików nieużywanych od 2 dni; wyniki,
które mają zostać, przenieś do projektu.

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kopia „działa”, a zmiany lądują w oryginale | bezwzględne dowiązanie w drzewie | przepis 3, `find -type l` |
| po kopii aplikacja nie znajduje modułów | względny link wychodzący poza drzewo | odtwórz link (`ln -sfn`) w kopii |
| inny proces czyta pusty plik | zapis przez `>` w miejscu | zapis atomowy (przepis 4) |
| `Permission denied` u innego konta | brak `x` na katalogu nadrzędnym albo zła grupa po `mv` | `namei -l`, `chmod g+rwX`, `setfacl` |
| kopia zajmuje 1 GB, oryginał 0 | utracona rzadkość | `cp` bez `--sparse=never`, `rsync -S` |
| `du` mniejsze niż `df` | otwarte skasowane pliki, katalogi bez prawa odczytu | `lsof +L1`, `du` z `sudo` |
| `mv` trwa minutami | przeniesienie między systemami plików | `findmnt -T`, rsync z wznowieniem |
| `install: cannot create regular file` | brak katalogów pośrednich | `install -D` |
| `cp -n` ostrzega o nieprzenośności | nowsze coreutils | `--update=none` |

## 5. Weryfikacja i łączenie

Po każdej operacji na wielu plikach: liczba plików (`find src -type f | wc -l` = to samo w celu),
rozmiar (`du -s --apparent-size`), manifest (przepis 7), martwe linki (`find -xtype l`), prawa
(`stat`). Powiązane skille: `rsync`, `find`, `tar`, `7z`, `narzedzia-plikow-uzupelniajace` (b3sum,
zmiana nazw wsadowo), `narzedzia-system-procesy` (diagnoza miejsca), `kosz-fuse` (przywracanie).

## 6. Licencja

GNU coreutils (`GPL-3.0-or-later`); `getfacl`/`setfacl` — pakiet acl (GPL/LGPL); `namei` — util-linux.
