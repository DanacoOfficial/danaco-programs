---
name: khard
description: "khard 0.20.1: książka adresowa vCard w wierszu poleceń na katalogu vdir — lista i wyszukiwanie kontaktów, e-maile i telefony w formacie do potoku (--parsable), podgląd wizytówki, dodawanie kontaktu z pliku YAML bez edytora, usuwanie, nazwy plików; skrypty paczki importują CSV do vCard z niezmiennym UID i sprawdzają wizytówki przed synchronizacją. Używaj zawsze, gdy trzeba znaleźć kontakt, wypisać adresy e-mail lub telefony z książki, zaimportować listę klientów z CSV, dodać albo usunąć kontakt albo sprawdzić duplikaty i braki pól. Synchronizację z CardDAV wykonuje vdirsyncer, kalendarz khal."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0289
  program: khard
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.20.1"
---

# khard

khard czyta katalog vdir — jedną wizytówkę `.vcf` na kontakt — i pokazuje go jako książkę
adresową. Polecenia `new` bez pliku, `edit` i `merge` otwierają edytor, który w sesji agenta
zawiesza pracę, dlatego konfiguracja z paczki ustawia edytory na `/bin/false`, a kontakty
dodajesz z pliku YAML (`new -i`) albo zapisujesz jako pliki `.vcf`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `khard` → nakładka `bin/khard` (pakiety Ubuntu w `poczta/kalendarze-cli/program`) |
| wersja | `Khard version 0.20.1` |
| konfiguracja | `khard -c khard.conf` albo `KHARD_CONFIG`; bez nich szuka `~/.config/khard` (brak) |
| kontrola i import | `/usr/bin/python3 "$SKILL_DIR/scripts/…"` (biblioteka vobject z instalacji khard) |

Kiedy co innego: synchronizacja z serwerem CardDAV — `vdirsyncer`; kalendarz — `khal`; serwer
kontaktów dla klienta — `radicale`; kontakty z pliku PST Outlooka — `readpst`, potem ten skill.

## Przepisy

### Import listy klientów z CSV i wyszukiwanie

```bash przepis
# opcja-spoza-pomocy: --parsable — pomoc podpolecenia (khard list --help, khard email --help, khard new --help, khard remove --help)
sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khard.conf" > khard.conf
printf 'imie,nazwisko,email,telefon,firma\nAnna,Żółkiewska,anna@przyklad.pl,+48600100200,Sklep Łąka\nJan,Kowalski,jan.kowalski@przyklad.pl,+48600300400,Danaco\n' > klienci.csv
/usr/bin/python3 "$SKILL_DIR/scripts/import-csv.py" klienci.csv kontakty
/usr/bin/python3 "$SKILL_DIR/scripts/import-csv.py" klienci.csv kontakty > /dev/null
ls kontakty | wc -l
khard -c khard.conf list --parsable Żółk
# oczekiwane: zapisano wizytówek: 2
# oczekiwane: 2
# oczekiwane: Anna Żółkiewska	kontakty
```

Ponowny import nadpisuje te same pliki, bo UID wynika z adresu e-mail (`klient-<skrót>`). Losowy
UID przy każdym imporcie tworzy duplikaty, a vdirsyncer wysyła je na serwer. khard nie ma
polecenia importu: wizytówka w katalogu książki to już kontakt.

### E-maile i telefony do potoku

```bash przepis
# opcja-spoza-pomocy: --parsable — pomoc podpolecenia (khard list --help, khard email --help, khard new --help, khard remove --help)
# opcja-spoza-pomocy: --remove-first-line — pomoc podpolecenia (khard list --help, khard email --help, khard new --help, khard remove --help)
sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khard.conf" > khard.conf
printf 'imie,nazwisko,email,telefon\nJan,Kowalski,jan.kowalski@przyklad.pl,+48600300400\n' > k.csv
/usr/bin/python3 "$SKILL_DIR/scripts/import-csv.py" k.csv kontakty > /dev/null
khard -c khard.conf email --parsable --remove-first-line
khard -c khard.conf phone --parsable Kowalski
# oczekiwane: jan.kowalski@przyklad.pl	Jan Kowalski	WORK
# oczekiwane: +48600300400	Jan Kowalski	CELL
```

`--parsable` daje pola rozdzielone tabulatorem; przy `email` opcja `--remove-first-line` usuwa wiersz
`searching for …`. Tabeli z `list` nie parsuj — szerokości kolumn zależą od danych.

### Kontakt z pliku YAML, podgląd i usunięcie bez pytań

```bash przepis
# opcja-spoza-pomocy: --force — pomoc podpolecenia (khard list --help, khard email --help, khard new --help, khard remove --help)
sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khard.conf" > khard.conf && mkdir -p kontakty
printf 'Formatted name: Ewa Nowak\nFirst name: Ewa\nLast name: Nowak\nOrganisation: Biuro Rachunkowe\nEmail:\n    work: ewa@przyklad.pl\nPhone:\n    cell: "+48600500600"\n' > ewa.yaml
khard -c khard.conf new -a kontakty -i ewa.yaml > /dev/null
khard -c khard.conf show Nowak | grep -E '^Name|cell'
basename "$(khard -c khard.conf filename Nowak)" | grep -c '\.vcf$'
khard -c khard.conf remove --force Nowak
# oczekiwane: Name: Ewa Nowak
# oczekiwane: cell: +48600500600
# oczekiwane: 1
# oczekiwane: Contact Ewa Nowak deleted successfully
```

Szablon wszystkich pól YAML: `khard template`. Bez `--force` `remove` pyta o potwierdzenie.

### Kontrola wizytówek przed synchronizacją

```bash przepis
mkdir -p kontakty
printf 'BEGIN:VCARD\r\nVERSION:3.0\r\nUID:k-1\r\nFN:Jan Kowalski\r\nEMAIL:jan@przyklad.pl\r\nTEL:123456\r\nEND:VCARD\r\n' > kontakty/a.vcf
printf 'BEGIN:VCARD\r\nVERSION:3.0\r\nUID:k-2\r\nFN:J. Kowalski\r\nN:Kowalski;J.;;;\r\nEMAIL:jan@przyklad.pl\r\nEND:VCARD\r\n' > kontakty/b.vcf
/usr/bin/python3 "$SKILL_DIR/scripts/sprawdz-vdir.py" kontakty || echo "kod=$?"
# oczekiwane: vCard 3.0 bez N (pole wymagane)
# oczekiwane: nie w formacie E.164
# oczekiwane: e-mail jan@przyklad.pl w 2 wizytówkach
# oczekiwane: kod=1
```

Pole `N` (`Nazwisko;Imię;;;`) jest w vCard 3.0 wymagane — eksport do Outlooka bez niego gubi
nazwisko. Telefony zapisuj w E.164 (`+48…`). Ten sam e-mail w kilku wizytówkach to zwykle ta sama
osoba: połącz dane w jednej wizytówce i usuń drugą (`remove --force`), bo `merge` otwiera edytor.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Config file not found: …/.config/khard/khard.conf` | brak `-c` | `khard -c khard.conf` albo `KHARD_CONFIG` |
| sesja wisi | `new` bez `-i`, `edit`, `merge`, `remove` bez `--force` | plik YAML, `--force`, ręczne scalenie |
| duplikaty po każdym imporcie | losowy UID | UID z e-maila albo identyfikatora klienta |
| kontakt z PST bez nazwiska w Outlooku | brak pola `N` | `sprawdz-vdir.py`, uzupełnij `N` |
| `Wrapping unversioned vCard object` | YAML bez wersji | informacja; khard zapisuje vCard 3.0 |
| błąd odczytu jednej wizytówki blokuje listę | uszkodzony plik `.vcf` | `--skip-unparsable`, potem napraw plik |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/khard.conf` | konfiguracja książki projektu bez edytorów; podmień `KATALOG` |
| `scripts/import-csv.py` | import CSV (imie, nazwisko, email, telefon, firma) do vCard 3.0 z niezmiennym UID |
| `scripts/sprawdz-vdir.py` | kontrola wizytówek i zdarzeń: pola wymagane, E.164, duplikaty UID i e-maili |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `khard` · danaco-id-0289 · plik `SKILL.md`
