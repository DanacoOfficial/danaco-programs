---
name: odzysk-i-porzadkowanie-danych
description: Paczka dwóch narzędzi do porządkowania i odzyskiwania danych ze starych/bałaganiarskich źródeł — czkawka_cli (szuka duplikatów plików, pustych katalogów, największych plików) i readpst (rozpakowuje archiwa poczty Outlook PST/OST do zwykłych plików EML/mbox/vCard). Sięgaj po ten skill przy "znajdź duplikaty w tym katalogu klienta", "posprzątaj stare archiwum przed migracją", "wyciągnij pocztę/kontakty z pliku .pst" — typowe zadania porządkowe przy przejmowaniu/migracji danych klienta, nie codzienna praca nad kodem czy treścią.
---

# czkawka_cli + readpst — porządkowanie plików i odzysk poczty Outlook

## 1. Co to jest i kiedy sięgać

- **czkawka_cli 10.0.0** (Rust): duplikaty po zawartości (`dup`), podobne obrazy (`image`) i wideo
  (`video`), muzyka po tagach (`music`), puste katalogi i pliki, największe pliki (`big`), pliki
  tymczasowe, zepsute dowiązania (`symlinks`), uszkodzone pliki (`broken`), złe rozszerzenia (`ext`).
- **readpst 0.6.76** (libpst): rozpakowuje PST/OST Outlooka do EML/mbox/MH, kontakty do vCard.

Kontekst: przejęcie i migracja danych klienta — najpierw raport, decyzja klienta, dopiero potem
usuwanie. **Kiedy nie:** migracja z działającej skrzynki IMAP → `imapsync` (skill
`polaczenia-i-przesyl-danych`); tagi muzyki → `beet`; deduplikacja blokowa dysku → system plików.

## 2. Jak naprawdę działa czkawka_cli (sprawdzone 02.10.2026)

Wcześniejsza wersja skilla uznała `big`, `empty-files`, `dup -x` i `dup -r` za „zepsute”, bo
kończyły się „cichym kodem 11 bez wyjścia”. To błędna diagnoza:
- **Kod wyjścia 11 = coś znaleziono** (0 = nic). W skryptach z `set -e` dodaj `-W`
  (`--ignore-error-code-on-found`) albo sprawdzaj kod jawnie.
- **Wyniki nie trafiają na stdout** (nawet w terminalu — sprawdzone przez `script`, widać tylko
  pasek postępu). Zawsze zapisuj: `-f wynik.txt` (tekst), `-p wynik.json` (JSON czytelny),
  `-C wynik.json` (JSON zwarty).
- Kilka katalogów = **powtórzone `-d`** (`-d A -d B`); `-d A B` → `unexpected argument`.
Z tymi zasadami działa wszystko: `big`, `empty-files` (`Found 1 empty files.`), `symlinks`
(`"…/zly_link"  "/nie/ma"  Non Existent File`), `broken`, `ext`, `dup -x bin`, `dup -r`.

### Duplikaty — przepis A
```bash
czkawka_cli dup -d /dane/klient -m 1 -p dup.json -W -T 8      # -m 1: także małe pliki (domyślny próg pomija drobne)
python3 /danaco-nexus/danaco-programs/katalog/skille/odzysk-i-porzadkowanie-danych/references/plan_usuniecia.py \
  dup.json --zachowaj-w /dane/klient/Archiwum_glowne > plan.sh   # + plan.csv do akceptacji
```
Struktura `-p`: słownik `{"rozmiar_B": [[{path, modified_date, size, hash}, …], …]}`. Skrypt
`plan_usuniecia.py` niczego nie usuwa: w każdej grupie wybiera egzemplarz do zachowania (najpierw z
katalogów `--zachowaj-w`, potem najstarszy, potem najkrótsza ścieżka), pomija grupy z różnymi
skrótami, pisze `plan.sh` z `rm --` i `plan.csv` (ZACHOWAJ/USUN) oraz podsumowanie „grup: 2, do
usunięcia: 2 plików, odzysk: 0.3 MiB” (sprawdzone).

Katalog wzorcowy (`-r KATALOG`): pliki w nim nigdy nie są kandydatami do usunięcia — raport
pokazuje `Reference file - "…/a/duzy.bin"` i pod nim kopie z innych katalogów. Używaj, gdy klient
wskazał „to jest wersja obowiązująca”.

**Nie używaj `-D` (AEN, AEO, ON, OO, HARD…) na danych klienta.** czkawka usuwa pliki bezpośrednio —
z pominięciem kosza `/danaco-nexus/danaco-trash`, którym na tym serwerze jest `rm`. Usuwaj planem `plan.sh`
(przez `rm`), po akceptacji listy. `HARD` (zamiana kopii na twarde dowiązania) zmienia semantykę
plików (edycja jednego zmienia wszystkie) — tylko za zgodą i w obrębie jednego systemu plików.

### Wydajność (zmierzone na `/danaco-nexus/danaco-programs/zasoby/zdjecia`: 16 GB, 50 005 plików)
- `dup -m 1`: **0,24 s** (drugi przebieg 0,19 s), 45 grup. czkawka grupuje najpierw po rozmiarze i
  liczy skrót tylko dla kandydatów o tym samym rozmiarze (+ pamięć podręczna skrótów), więc czas
  zależy od liczby kandydatów, nie od wielkości drzewa.
- `image` (podobieństwo percepcyjne): **267 s** na 8 wątkach, 279 obrazów w grupach podobnych —
  dekoduje każdy obraz; uruchamiaj `nice -n 19 ionice -c3`.

### Decyzje: co uznać za duplikat
- `dup` (identyczne bajty) — bezpieczne do automatycznego planu.
- `image` (podobne) — **tylko do przeglądu przez człowieka**: miniatury, przycięcia, wersje
  retuszowane to różne pliki z punktu widzenia klienta. Pokaż pary (`magick montage`), nie usuwaj
  z automatu. Zachowuj największą rozdzielczość/oryginał z EXIF.
- Pliki o tej samej nazwie, różnej treści — **nie** są duplikatami (czkawka ich nie zgrupuje; nie
  porządkuj po nazwach).
- Zanim cokolwiek usuniesz: kopia źródła (lub snapshot) i `sha256sum` próbki par z planu.

## 3. readpst — poczta Outlook

Opcje (`readpst -h`): `-o KATALOG` (wyjście), `-r` (zachowaj strukturę folderów — zalecane),
`-S` (każda wiadomość osobno), `-M`/`-e` (MH, z rozszerzeniami), `-k` (KMail), `-u` (Thunderbird:
dodatkowe pliki `.size`/`.type`), `-8` (treść w UTF-8, gdy dostępna), `-C zestaw` (kodowanie dla
elementów bez deklaracji, np. `windows-1250`), `-D` (z usuniętymi), `-b` (bez załączników
RTF-Body), `-cv`/`-cl` (kontakty jako vCard / lista adresów), `-t eajc` (typy elementów),
`-j N` (wątki), `-q` (cicho). Tylko jeden z trybów `-M -S -e -k -m -r`.

### Przepis B — migracja skrzynki
```bash
file archiwum.pst                          # rozpoznanie formatu przed pracą
mkdir -p poczta && readpst -r -8 -C windows-1250 -cv -j 4 -o poczta archiwum.pst
find poczta -type f | head; du -sh poczta
```
Na tym serwerze nie ma próbki PST — przepis złożony ze sprawdzonej składni (`readpst -h`); plik
niebędący PST kończy się `Opening PST file and indexes... Error opening File`. Na pierwszym
prawdziwym archiwum sprawdź kolejno:
1. **Kompletność**: liczba wiadomości per folder vs. liczby z Outlooka klienta (zrzut ekranu
   właściwości folderów); różnica > 1 % — powtórz z `-D` i `-L 3`, sprawdź log.
2. **Polskie znaki**: `grep -l 'Ä…\|Ĺ‚\|Ã³' -r poczta | head` — trafienia = złe kodowanie;
   ponów z innym `-C` (skrzynki z Outlooka 2003/2007 bywają w `windows-1250`).
3. **Nagłówki**: `find poczta -name '*.eml' -exec /usr/bin/grep -L '^From:' {} +` — pliki bez
   `From:` do ręcznej oceny.
4. **Załączniki**: losowe 5 wiadomości z załącznikami otwarte (Python `email`) — rozmiar
   i typ zgodny.
5. **Kontakty**: `.vcf` z `-cv` przez skrypt `sprawdz_vdir.py` (skill
   `kalendarz-i-kontakty-caldav`) — duplikaty UID i brak `N` są w eksportach PST częste.
Rozmiar: wynik bywa większy niż PST (rozpakowane załączniki, base64 w mbox) — sprawdź wolne
miejsce (`df -h`) przed startem; archiwum wielogigabajtowe rozpakowuj na partycji danych, nie w `~`.

### Formaty wyjścia — decyzja
- import do Thunderbirda: `-u` (mbox + pliki pomocnicze) albo `-r` i import folderów;
- import przez IMAP do nowej skrzynki: `-S`/`-e` (pojedyncze EML) + skrypt IMAP APPEND
  (`imapsync` przenosi między serwerami, nie z plików);
- przeszukiwanie i e-discovery: `-e` (EML z rozszerzeniem) + `rg`/indeks pełnotekstowy.

## 4. Łańcuch przejęcia archiwum klienta

1. Kopia źródła, `du -sh`, liczba plików (`find | wc -l`).
2. Raporty: `dup -p`, `empty-folders -f`, `empty-files -f`, `big -n 50 -f`, `symlinks -f`,
   `broken -f` — wszystko z `-W`.
3. `plan_usuniecia.py` → `plan.csv` do akceptacji klienta (z sumą odzyskanego miejsca).
4. Po akceptacji: `sh plan.sh` (przez `rm` → kosz), ponowny `dup` — 0 grup.
5. Poczta: przepis B z kontrolą 1–5.
6. Raport końcowy: przed/po (pliki, GB), lista decyzji, ścieżki zachowanych egzemplarzy.

Zamienniki POSIX (gdy trzeba bez czkawki): największe pliki `find D -type f -printf '%s %p\n' |
sort -rn | head`; puste `find D -type f -empty`; wspólne pliki dwóch katalogów — `sha256sum` obu i
`join`. Więcej w `references/skrypty-pomocnicze.md`.

## 5. Licencje

czkawka — MIT; libpst/readpst — GPL-2.0+ (dotyczy kodu programu, nie rozpakowanych wiadomości).
