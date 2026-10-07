---
name: radicale
description: "Serwer kalendarzy i kontaktów CalDAV/CardDAV (Radicale 3.8) do postawienia tymczasowo dla projektu klienta — wspólny kalendarz zespołu, książka adresowa, test integracji aplikacji obsługującej CalDAV/CardDAV (Thunderbird, Apple Calendar/Contacts, aplikacje mobilne). Obejmuje `radicale` (serwer) i `radicale-haslo` (zarządzanie kontami htpasswd z bcrypt). Sięgaj po ten skill przy: „potrzebny wspólny kalendarz/książka adresowa dla projektu klienta\", „przetestuj integrację CalDAV/CardDAV mojej aplikacji\", „ile kosztuje postawienie prostego serwera kalendarza bez pełnego groupware\"."
license: Radicale — GNU GPLv3, wolne komercyjnie.
---

# Radicale 3.8.1 — serwer CalDAV/CardDAV

## 1. Co to jest i kiedy sięgać

Lekki serwer **CalDAV** (RFC 4791) i **CardDAV** (RFC 6352): kalendarze i książki adresowe dla
Thunderbirda, Apple Calendar/Contacts, DAVx⁵ (Android), bibliotek klienckich. Dane to zwykłe pliki
`.ics`/`.vcf` w katalogu — bez bazy, łatwe do kopii i migracji.

**Kiedy nie:** pełny groupware (poczta, zadania zespołu, CRM) → inne narzędzie; tysiące aktywnych
użytkowników → serwer z bazą danych; synchronizacja z Google/Microsoft 365 jako zamiennik —
to zamknięte API (mostek to osobny projekt). Klient CLI do kalendarza i kontaktów, import CSV,
kontrola plików `.ics`/`.vcf` — skill `kalendarz-i-kontakty-caldav`.

## 2. Konta i uruchomienie (sprawdzone 01.10.2026)

```bash
K=$TMPDIR/radicale; mkdir -p $K && cd $K; umask 077
radicale-haslo jan users < plik_z_haslem_jana      # „dodano konto jan w users”; plik 0600, bcrypt $2b$12$
radicale-haslo jan users < nowe_haslo              # „zmieniono konto jan w users” (bez duplikatu)
radicale --server-hosts 127.0.0.1:PORT \
  --auth-type htpasswd --auth-htpasswd-filename users --auth-htpasswd-encryption bcrypt \
  --auth-cache-logins True \
  --storage-filesystem-folder ./dane \
  --rights-type from_file --rights-file rights > radicale.log 2>&1 &
echo $! > radicale.pid
```
- Hasło zawsze ze stdin (`radicale-haslo LOGIN PLIK < plik`), nigdy w argumentach (widoczne w `ps`).
- Zawsze `--auth-type htpasswd` i `127.0.0.1` — tryb bez uwierzytelniania tylko na sekundę testu.
- **`--auth-cache-logins True` — ważne dla wydajności.** Bcrypt sprawdza hasło przy **każdym**
  żądaniu: 100 × `PUT` zdarzenia trwało **16,3 s** (≈160 ms/żądanie), z pamięcią udanych logowań
  **0,85 s** (19× szybciej). Klient synchronizujący setki pozycji bez tej opcji „muli”.
- Błędne hasło odpowiada 401 po ~1,4 s — to celowe opóźnienie przeciw zgadywaniu haseł
  (`auth.delay`), nie problem wydajności.
- Zatrzymanie: `kill $(cat radicale.pid)` → w logu `Stopping Radicale`; sprawdź
  `ss -ltn | /usr/bin/grep PORT`.

## 3. Uprawnienia — wiedza, której brakuje przy pierwszym wdrożeniu

### Model
Plik reguł (`--rights-type from_file`) to sekcje sprawdzane **po kolei, pierwsza pasująca wygrywa**;
każda ma `user:` (regex loginu), `collection:` (regex ścieżki bez ukośników na brzegach; `{user}`
= login) i `permissions:`:
- **`R`/`W`** — odczyt/zapis kolekcji **nadrzędnych** (przestrzeń użytkownika `jan`, katalog `zespol`):
  listowanie, tworzenie w nich podkolekcji;
- **`r`/`w`** — odczyt/zapis **kalendarzy i książek adresowych** (kolekcje z danymi) i ich pozycji;
- pusta wartość = brak dostępu. Ścieżka główna (`collection:` puste) potrzebuje `R`, żeby klient
  mógł odkryć swoje konto.
Domyślnie (bez pliku reguł, `owner_only`) każdy widzi tylko `/LOGIN/…` — sprawdzone: Anna na
kalendarzu Jana → **403** (uwierzytelniona, ale bez prawa; 401 oznaczałoby złe hasło).

### Przepis A — wspólny kalendarz zespołu (sprawdzone 01.10.2026)
```ini
[root]
user: .+
collection:
permissions: R

[wlasna-przestrzen]
user: .+
collection: {user}
permissions: RW

[wlasne-kalendarze]
user: .+
collection: {user}/[^/]+
permissions: rw

[zespol-tworzy-jan]
user: jan
collection: zespol
permissions: RW

[zespol-czyta-kazdy]
user: .+
collection: zespol
permissions: R

[zespol-edytuja-jan-anna]
user: jan|anna
collection: zespol/projekt
permissions: rw

[zespol-ola-tylko-odczyt]
user: ola
collection: zespol/projekt
permissions: r
```
```bash
curl -u "jan:$(< haslo_jan)" -X MKCOL      http://127.0.0.1:PORT/zespol/            # 201
curl -u "jan:$(< haslo_jan)" -X MKCALENDAR http://127.0.0.1:PORT/zespol/projekt/    # 201
```
Wynik prób: Anna `PUT` zdarzenia → 201; Ola `PUT` → **403**, `GET` → 200; Anna na `/jan/` → 403.
Dawny problem „409 Conflict przy wspólnej kolekcji” to brak kolekcji nadrzędnej: najpierw
zwykły `MKCOL /zespol/` (wymaga `W` na `zespol`), dopiero potem kalendarz w środku.

Decyzje:
- Reguła `zespol/[^/]+` zamiast `zespol/projekt` pozwala każdemu z `rw` **tworzyć nowe** kalendarze
  w `zespol` (sprawdzone: Anna utworzyła `/zespol/inny/` — 201). Chcesz kontroli → nazwy jawnie.
- Kolejność sekcji: wyjątki (tylko odczyt) przed regułami ogólnymi, jeśli wzorce się nakładają.
- **Odkrywanie w klientach**: `PROPFIND` na `/anna/` zwraca tylko `/anna/` — wspólny kalendarz
  nie pojawi się sam w Thunderbirdzie/DAVx⁵; użytkownik dodaje go po pełnym adresie
  `https://…/zespol/projekt/`. Przekaż ten adres w instrukcji dla zespołu.
- Wspólne jedno konto dla całego zespołu działa bez reguł, ale traci informację, kto co zmienił,
  i wymaga zmiany hasła u wszystkich po odejściu jednej osoby — używaj tylko do krótkich testów.

Test uprawnień przed oddaniem (macierz): dla każdego konta × każdej kolekcji `GET` i `PUT` —
oczekiwane kody 200/201/403 zapisane w tabeli i porównane z wynikiem `curl -w '%{http_code}'`.

## 4. Protokół — przepisy na żywym serwerze (sprawdzone)

| Operacja | Polecenie | Wynik |
|---|---|---|
| konto działa | `curl -u U:H -X PROPFIND -H "Depth: 0" …/U/` | 207, `calendar-home-set` i `addressbook-home-set` |
| nowy kalendarz | `curl -u U:H -X MKCALENDAR …/U/kal/` (albo `MKCOL` z XML `CAL:calendar`) | 201 |
| nowa książka adresowa | `MKCOL` z XML `<CARD:addressbook/>` | 201 |
| zapis pozycji | `curl -X PUT -H 'Content-Type: text/calendar' --data-binary @plik.ics …/kal/UID.ics` | 201 nowy, 204 zmiana, **409** gdy ten sam UID jest już w innym pliku kolekcji |
| lista pozycji | `PROPFIND -H "Depth: 1" …/kal/` | 207, `getetag` każdej pozycji, `getctag`/`sync-token` kolekcji |
| zdarzenia z dnia | `REPORT` `calendar-query` z `time-range` | 101 pozycji w 0,17 s |
| odkrywanie | `GET /.well-known/caldav` | 301 → `/` |

Zapytanie zakresowe (wzorzec do testów integracji):
```bash
curl -s -u "jan:$(< haslo_jan)" -X REPORT -H 'Depth: 1' -H 'Content-Type: application/xml' --data \
'<C:calendar-query xmlns:D="DAV:" xmlns:C="urn:ietf:params:xml:ns:caldav"><D:prop><D:getetag/></D:prop>
<C:filter><C:comp-filter name="VCALENDAR"><C:comp-filter name="VEVENT">
<C:time-range start="20261105T000000Z" end="20261106T000000Z"/></C:comp-filter></C:comp-filter></C:filter>
</C:calendar-query>' http://127.0.0.1:PORT/zespol/projekt/ | /usr/bin/grep -o '<response>' | wc -l
```
`PUT` z `--data-binary` (nie `--data`), żeby zachować CRLF; treść sprawdź wcześniej skryptem
`sprawdz_vdir.py` ze skilla `kalendarz-i-kontakty-caldav` — Radicale przyjmuje też pliki niezgodne
z RFC (np. bez `VTIMEZONE`), a wybredny klient może je potem odrzucić.

## 5. Dane, kopie, limity

- Układ: `dane/collection-root/<kolekcja>/<pozycja>.ics`, metadane `.Radicale.props`, pamięć
  podręczna `.Radicale.cache/` (pochodna, odtwarzalna), blokada `.Radicale.lock`.
- Kontrola spójności: `radicale --storage-filesystem-folder ./dane --verify-storage` → `Verified
  collect 'zespol/projekt' (items: 201)`, kod 0. Uruchamiaj po imporcie i po przywróceniu kopii.
- Kopia: archiwum katalogu `dane/` (bez `.Radicale.cache`) przy zatrzymanym serwerze albo z
  blokadą; przywrócenie = rozpakowanie + `--verify-storage`.
- Domyślne limity: `max_content_length` 100 MB, `max_resource_size` 10 MB,
  `max_vevent_rrule_occurrence` 10 000.
- Czasy: zwykłe żądanie 0,2–0,25 s bez pamięci logowań; z nią kilka ms + praca magazynu.

## 6. Wdrożenie u klienta (poza pojedynczym zadaniem)

Instancja trwała: jednostka systemd z własnym użytkownikiem, `--server-hosts 127.0.0.1:PORT`,
przed nią `caddy` z HTTPS (CalDAV z hasłem bez TLS = hasło jawnym tekstem w sieci). Gdy Radicale ma
działać pod podścieżką (`https://firma.pl/dav/`), proxy musi przekazać nagłówek `X-Script-Name: /dav`
(wg dokumentacji Radicale; niesprawdzone na tym serwerze). Hasła użytkownikom — `keepassxc-cli`
albo innym bezpiecznym kanałem; w instrukcji dla zespołu: adres serwera, adres wspólnych
kalendarzy (sekcja 3), konfiguracja DAVx⁵/Thunderbirda.

Bramki przed oddaniem: (1) 401 bez hasła i z błędnym hasłem; (2) macierz uprawnień z sekcji 3;
(3) `REPORT` zwraca oczekiwaną liczbę pozycji; (4) `--verify-storage` kod 0; (5) synchronizacja
klientem (`vdirsyncer`, skill `kalendarz-i-kontakty-caldav`, przepis C) w obie strony.

## 7. Licencja

Radicale — GNU GPLv3: uruchamianie usługi dla klienta (także płatnej) bez dodatkowych obowiązków;
copyleft dotyczy rozpowszechniania zmienionego kodu.
