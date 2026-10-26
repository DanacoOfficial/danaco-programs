---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/administracja.md
temat: "Administracja Odoo z wiersza poleceń: kopie z filestore, kopia testowa z neutralizacją, moduły, skrypty ORM, tłumaczenia"
---

# Administracja

## Kiedy czytać ten plik

Przy kopiach zapasowych, przenoszeniu bazy, tworzeniu środowiska testowego z produkcji, instalacji i aktualizacji modułów oraz skryptach ORM.

## Kopia z plikami

```bash
odoo db -c odoo.conf dump BAZA kopia.zip
odoo db -c odoo.conf load -n NOWA_BAZA kopia.zip
```

Zmierzone: zrzut 1,5 s, archiwum 2,6 MB (baza z polską księgowością) zawiera `dump.sql`, `manifest.json` i `filestore/`. `manifest.json` wymienia wersję Odoo, wersję PostgreSQL i wersje wszystkich modułów (u nas 56), więc sprawdzisz nim zgodność przed odtworzeniem w innej instalacji. `db load -n` neutralizuje bazę przy odtwarzaniu (6 s) i ustawia `database.is_neutralized = true` w `ir_config_parameter`. Sam `pg_dump` pomija załączniki z `data_dir`, dlatego pełną kopię robi `odoo db dump`.

## Środowisko testowe z produkcji

```bash
odoo db -c odoo.conf duplicate BAZA BAZA_KOPIA
odoo neutralize -c odoo.conf -d BAZA_KOPIA
```

Duplikat z filestore trwa 4 s, neutralizacja 1 s. Neutralizacja wyłącza serwery poczty wychodzącej razem z hasłami, zadania cykliczne i webhooki; każdy moduł może dołożyć własny skrypt `data/neutralize.sql`. Moduł `l10n_pl_edi` dokłada swój: usuwa certyfikat i tokeny KSeF i ustawia `l10n_pl_edi_ksef.mode` na `test` (zmierzone). Kopia produkcji bez tego kroku może wysłać klientom pocztę albo faktury. Sprzątanie: `odoo db -c odoo.conf drop BAZA_KOPIA` usuwa bazę razem z katalogiem filestore (poniżej sekundy).

## Moduły

```bash
odoo module install -c odoo.conf -d BAZA sale_management
odoo module upgrade -c odoo.conf -d BAZA --outdated all
psql -h 127.0.0.1 -p PORT -U odoo_projekt -d BAZA -Atc "select count(*) from ir_module_module where state='installed'"
```

`sale_management` dokłada ok. 21 modułów (21 s). `upgrade --outdated all` aktualizuje tylko moduły z nowszą wersją w manifeście. Podkomenda `module` wymaga `-c` z danymi połączenia i podanej bazy `-d`. Instalowany moduł pociąga zależności z manifestów, więc przed obietnicą terminu sprawdź graf (`references/moduly-i-wybor.md`).

## Skrypty ORM: odoo shell

`odoo shell -c odoo.conf -d BAZA --no-http < skrypt.py` wykonuje skrypt z gotowym `env`. Zmiany zapisuje dopiero `env.cr.commit()`. Używaj do jednorazowych operacji (klucze API, faktury, poprawki danych); powtarzalną logikę zamień na moduł.

## Tłumaczenia

```bash
odoo i18n export -c odoo.conf -d BAZA -l pl_PL -o - danaco_rabaty > rabaty-pl.po
odoo i18n export -c odoo.conf -d BAZA -l pot -o - danaco_rabaty > rabaty.pot
odoo i18n loadlang -c odoo.conf -d BAZA -l de_DE
```

Zmierzone dla modułu z `utworz-modul.py`: 16 wpisów `msgid`, w tym komunikat z `self.env._()` oznaczony `#. odoo-python`. Bez `-o` pliki trafiają do katalogu `i18n` każdego modułu; przy ładowaniu języka `pl_PL` Odoo czyta `i18n/pl.po`. Teksty pisane w kodzie po polsku są językiem źródłowym, więc `msgstr` zostają puste.

## Czego pilnować w kopii danych

Pełna instalacja przechowuje dane pracowników (`hr`), kontrahentów i finanse (`account`) oraz historię zakupów (`sale`). Każda kopia i zrzut zawiera pełny zakres danych osobowych, więc przechowuj ją z prawami 600 w katalogu projektu i nie przenoś poza zasoby klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/administracja.md`
