---
name: vdirsyncer
description: "vdirsyncer 0.20.0: dwustronna synchronizacja kalendarzy i kontaktów między serwerem CalDAV/CardDAV (Radicale, Nextcloud, Fastmail) a katalogiem plików .ics i .vcf, z którego korzystają khal i khard, albo między dwoma katalogami. Pary w pliku konfiguracji (-c), discover przed pierwszym sync, rozstrzyganie konfliktów, hasło pobierane poleceniem z pliku. Używaj zawsze, gdy trzeba zsynchronizować kalendarz lub kontakty z serwerem, wysłać zaimportowane zdarzenia na serwer klienta, zrobić lokalną kopię kalendarza CalDAV albo zdiagnozować błąd synchronizacji (konflikt, collections parameter missing, powtórzony UID). Kalendarz w konsoli obsługuje khal, kontakty khard, serwer radicale."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0360
  program: vdirsyncer
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.20.0"
---

# vdirsyncer

vdirsyncer porównuje dwie strony pary (katalog lokalny, serwer CalDAV/CardDAV albo drugi katalog)
ze stanem z poprzedniej synchronizacji i przenosi zmiany w obie strony — także usunięcia. To nie
jest kopia zapasowa: plik skasowany po jednej stronie znika po drugiej przy następnym `sync`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vdirsyncer` → nakładka `bin/vdirsyncer` (pakiety Ubuntu w `poczta/kalendarze-cli/program`) |
| wersja | `vdirsyncer, version 0.20.0` |
| konfiguracja | `vdirsyncer -c plik.conf` albo `VDIRSYNCER_CONFIG`; bez nich szuka `~/.config/vdirsyncer` (brak) |
| podpolecenia | `discover`, `sync`, `metasync`, `repair`, `showconfig` |
| serwer do prób | `radicale` na 127.0.0.1 (skrypt paczki) |

Kiedy co innego: dodawanie i lista zdarzeń — `khal`; kontakty — `khard`; serwer kalendarzy dla
klienta — `radicale`; jednorazowy odczyt albo zmiana jednego zdarzenia na serwerze bez kopii
lokalnej — skrypt z biblioteką `caldav` (`python-komunikacja`); kopia zapasowa — archiwum
katalogu (`tar`, `restic`).

## Przepisy

### Para dwóch katalogów: discover i sync

```bash przepis
mkdir -p a b
printf '[general]\nstatus_path = "%s/stan/"\n[pair kal]\na = "kal_a"\nb = "kal_b"\ncollections = null\n[storage kal_a]\ntype = "filesystem"\npath = "%s/a/"\nfileext = ".ics"\n[storage kal_b]\ntype = "filesystem"\npath = "%s/b/"\nfileext = ".ics"\n' "$PWD" "$PWD" "$PWD" > v.conf
printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Danaco//PL\r\nBEGIN:VEVENT\r\nUID:spotkanie-001@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART;TZID=Europe/Warsaw:20261110T090000\r\nDTEND;TZID=Europe/Warsaw:20261110T100000\r\nSUMMARY:Spotkanie\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' > a/spotkanie-001.ics
vdirsyncer -c v.conf discover kal
vdirsyncer -c v.conf sync kal
ls b | wc -l
vdirsyncer -c v.conf sync kal 2>&1 | grep -c Copying || true
# oczekiwane: Saved for kal: collections = null
# oczekiwane: Copying (uploading) item spotkanie-001@danaco to kal_b
# oczekiwane: 1
# oczekiwane: 0
```

Drugi `sync` nic nie kopiuje — to kontrola, że strony są zgodne. Plik po drugiej stronie dostaje
nazwę UUID: pozycje identyfikuj po UID, nie po nazwie pliku.

### Konflikt i jego rozstrzygnięcie

```bash przepis
mkdir -p a b
printf '[general]\nstatus_path = "%s/stan/"\n[pair kal]\na = "kal_a"\nb = "kal_b"\ncollections = null\n[storage kal_a]\ntype = "filesystem"\npath = "%s/a/"\nfileext = ".ics"\n[storage kal_b]\ntype = "filesystem"\npath = "%s/b/"\nfileext = ".ics"\n' "$PWD" "$PWD" "$PWD" > v.conf
printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Danaco//PL\r\nBEGIN:VEVENT\r\nUID:k-001@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART;VALUE=DATE:20261201\r\nSUMMARY:Termin\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' > a/k-001.ics
vdirsyncer -c v.conf discover kal > /dev/null && vdirsyncer -c v.conf sync kal > /dev/null
sed -i 's/SUMMARY:Termin/SUMMARY:Termin A/' a/*.ics; sed -i 's/SUMMARY:Termin/SUMMARY:Termin B/' b/*.ics
vdirsyncer -c v.conf sync kal 2>&1 | grep -o 'One item changed on both sides' || true
printf 'conflict_resolution = "a wins"\n' > dopisek && sed -i '/^collections = null$/r dopisek' v.conf
vdirsyncer -c v.conf sync kal > /dev/null 2>&1
grep -h SUMMARY b/*.ics | tr -d '\r'
# oczekiwane: One item changed on both sides
# oczekiwane: SUMMARY:Termin A
```

Bez `conflict_resolution` konflikt kończy się kodem 1 i niczego nie zmienia. `"a wins"` albo
`"b wins"` ustaw, gdy jedna strona jest źródłem prawdy (np. system klienta); w przeciwnym razie
zostaw błąd i rozstrzygnij ręcznie.

### Wysłanie zdarzeń na serwer CalDAV

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/radicale-proba.sh" start 28242
curl -s -o /dev/null -w 'mkcalendar=%{http_code}\n' -u "jan:$(cat haslo)" -X MKCALENDAR http://127.0.0.1:28242/jan/praca/
mkdir -p vdir && sed -e "s#KATALOG#$PWD#g" -e "s#PORT#28242#" "$SKILL_DIR/assets/vdirsyncer.conf" > v.conf
printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Danaco//PL\r\nBEGIN:VEVENT\r\nUID:odbior-001@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART;TZID=Europe/Warsaw:20261112T140000\r\nDTEND;TZID=Europe/Warsaw:20261112T150000\r\nSUMMARY:Odbiór\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' > vdir/odbior-001.ics
vdirsyncer -c v.conf discover kalendarz > /dev/null
vdirsyncer -c v.conf sync kalendarz
echo "na serwerze: $(curl -s -u "jan:$(cat haslo)" http://127.0.0.1:28242/jan/praca/ | grep -c BEGIN:VEVENT)"
bash "$SKILL_DIR/scripts/radicale-proba.sh" stop
# oczekiwane: mkcalendar=201
# oczekiwane: Copying (uploading) item odbior-001@danaco to serwer
# oczekiwane: na serwerze: 1
```

`password.fetch = ["command", "cat", "…/haslo"]` czyta hasło z pliku 0600 — nie wpisuj go w
konfiguracji. Dla kontaktów storage ma `type = "carddav"` i `fileext = ".vcf"`. Przed pierwszą
synchronizacją z serwerem klienta sprawdź pliki skryptem kontroli z paczki `khal` albo `khard`
(powtórzony UID zatrzymuje `sync`).

### Usunięcie propaguje się na drugą stronę

```bash przepis
mkdir -p a b
printf '[general]\nstatus_path = "%s/stan/"\n[pair kal]\na = "kal_a"\nb = "kal_b"\ncollections = null\n[storage kal_a]\ntype = "filesystem"\npath = "%s/a/"\nfileext = ".ics"\n[storage kal_b]\ntype = "filesystem"\npath = "%s/b/"\nfileext = ".ics"\n' "$PWD" "$PWD" "$PWD" > v.conf
for n in 1 2; do printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Danaco//PL\r\nBEGIN:VEVENT\r\nUID:u-00%s@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART;VALUE=DATE:2026120%s\r\nSUMMARY:Urlop %s\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' $n $n $n > a/u-00$n.ics; done
vdirsyncer -c v.conf discover kal > /dev/null 2>&1 && vdirsyncer -c v.conf sync kal > /dev/null 2>&1
mkdir -p usuniete && mv "$(grep -l 'UID:u-001' b/*.ics)" usuniete/
vdirsyncer -c v.conf sync kal 2>&1 | grep -o 'Deleting item u-001@danaco from kal_a'
ls a
# oczekiwane: Deleting item u-001@danaco from kal_a
# oczekiwane: u-002.ics
```

Pomyłka po jednej stronie pary kasuje dane po obu. Jedyny bezpiecznik: gdy jedna strona jest
całkiem pusta, `sync` kończy się błędem `Storage … was completely emptied` i niczego nie kasuje
(`--force-delete` wymusza usunięcie wszystkiego). Przed pracą na danych klienta zrób archiwum
katalogu; para vdirsyncer go nie zastępuje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error during reading config …/.config/vdirsyncer/config` | brak `-c` | `vdirsyncer -c plik.conf` albo `VDIRSYNCER_CONFIG` |
| `collections parameter missing` | brak `collections` w `[pair]` | `collections = null` (jedna kolekcja) albo `["from a", "from b"]` |
| błąd o kolekcjach przy `sync` | brak `discover` | `vdirsyncer discover PARA` po każdej zmianie konfiguracji |
| `One item changed on both sides` | konflikt | `conflict_resolution` albo ręczne rozstrzygnięcie |
| błąd z dwiema nazwami plików | ten sam UID w dwóch plikach | usuń duplikat (skrypt kontroli z `khal`/`khard`) |
| pełna synchronizacja od nowa | usunięty katalog `status_path` | trzymaj stan w katalogu projektu |
| zniknęły zdarzenia lokalnie | usunięte po drugiej stronie | przywróć z archiwum, nie z pary |
| hasło w pliku konfiguracji | `password = "…"` | `password.fetch` z plikiem 0600 |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/vdirsyncer.conf` | wzór pary katalog ↔ serwer CalDAV z hasłem z pliku i `conflict_resolution`; podmień `KATALOG` i `PORT` |
| `scripts/radicale-proba.sh` | serwer CalDAV na próbę (konto `jan`, hasło losowe w `./haslo`) do testu konfiguracji przed serwerem klienta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vdirsyncer` · danaco-id-0360 · plik `SKILL.md`
