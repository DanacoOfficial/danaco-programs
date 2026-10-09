---
name: radicale
description: "Radicale 3.8.1, lekki serwer kalendarzy i kontaktów CalDAV/CardDAV do postawienia tymczasowo w katalogu projektu klienta na 127.0.0.1: wspólny kalendarz zespołu, książka adresowa, test integracji aplikacji obsługujących CalDAV i CardDAV (Thunderbird, Apple Calendar i Contacts, DAVx5, biblioteki klienckie). Dane to zwykłe pliki ics i vcf, konta w pliku htpasswd z bcrypt zakłada radicale-haslo. Sięgaj po ten skill, gdy zlecenie brzmi: potrzebny wspólny kalendarz lub książka adresowa dla projektu klienta, przetestuj integrację CalDAV lub CardDAV aplikacji, ustaw uprawnienia kalendarza zespołu. Pełny groupware z pocztą jest poza zakresem."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Radicale: GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie radicale, instancja per projekt na 127.0.0.1 i porcie powyżej 20000; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0330
  program: radicale
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.8.1"
---

# radicale — serwer CalDAV i CardDAV

## 1. Do czego służy i kiedy go użyć

`radicale` 3.8.1 to lekki serwer **CalDAV** (RFC 4791) i **CardDAV** (RFC 6352): kalendarze i książki adresowe dla
Thunderbirda, Apple Calendar i Contacts, DAVx⁵ (Android) oraz bibliotek klienckich. Dane to zwykłe pliki `.ics` i
`.vcf` w katalogu, bez bazy danych, łatwe do kopii i migracji.

Użyj `radicale`, gdy:

- projekt klienta potrzebuje wspólnego kalendarza lub rezerwacji;
- zespół potrzebuje książki adresowej;
- trzeba przetestować integrację aplikacji z CalDAV albo CardDAV;
- trzeba ustawić uprawnienia: kto czyta, a kto edytuje wspólny kalendarz.

Instancja działa w katalogu projektu na `127.0.0.1` i wolnym porcie powyżej 20000, nie na stałe. Konta zakłada
`radicale-haslo` (plik htpasswd z hasłami bcrypt).

## 2. Kiedy nie i kiedy innego programu

| Sytuacja | Program |
|---|---|
| pełny groupware (poczta, zadania zespołu, CRM) | inne narzędzie, poza zakresem |
| tysiące aktywnych użytkowników | serwer z bazą danych |
| zamiennik synchronizacji z Google lub Microsoft 365 | zamknięte API, mostek to osobny projekt |
| klient wiersza poleceń, import CSV, kontrola plików `.ics` i `.vcf` | skill `kalendarz-i-kontakty-caldav` |
| konta Radicale (htpasswd z bcrypt) | `radicale-haslo` |
| synchronizacja z kalendarzem lokalnym | `vdirsyncer` |
| kalendarz w terminalu | `khal`, książka adresowa `khard` |

Nie uruchamiaj serwera na stałe ani bez `--auth-type htpasswd`.

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/radicale` |
| konta | `/danaco-nexus/danaco-programs/bin/radicale-haslo` |
| wersja | 3.8.1 |
| test działania | `radicale --version 2>/dev/null \| grep -q '^3\.'` |
| domyślny port | 5232 (może kolidować z innym projektem) |
| zapis | katalog projektu lub `$TMPDIR` |

## 4. Konta i uruchomienie

```bash
K=$TMPDIR/radicale; mkdir -p $K && cd $K; umask 077
radicale-haslo jan users < plik_z_haslem_jana
radicale --server-hosts 127.0.0.1:PORT \
  --auth-type htpasswd --auth-htpasswd-filename users --auth-htpasswd-encryption bcrypt \
  --auth-cache-logins True \
  --storage-filesystem-folder ./dane \
  --rights-type from_file --rights-file rights > radicale.log 2>&1 &
echo $! > radicale.pid
```

Zasady:

- Hasło zawsze ze standardowego wejścia (`radicale-haslo LOGIN PLIK < plik`), nigdy w argumentach, bo widać je w `ps`.
- Zawsze `--auth-type htpasswd` i `127.0.0.1`. Bez uwierzytelniania serwer przyjmie każde hasło.
- Radicale musi dostać `--auth-htpasswd-encryption bcrypt`, inaczej konta z pliku nie zalogują się.
- **`--auth-cache-logins True` ma znaczenie dla wydajności.** Bcrypt sprawdza hasło przy każdym żądaniu: 100 żądań `PUT`
  trwało 16,3 s (około 160 ms na żądanie), z pamięcią udanych logowań 0,85 s (19 razy szybciej). Klient synchronizujący
  setki pozycji bez tej opcji muli.
- Błędne hasło odpowiada 401 po około 1,4 s. To celowe opóźnienie przeciw zgadywaniu haseł, a nie problem wydajności.
- Zatrzymanie: `kill $(cat radicale.pid)`; w logu pojawia się `Stopping Radicale`. Sprawdź `ss -ltn | grep PORT`.
- Port zawsze podawaj jawnie (`127.0.0.1:PORT`, powyżej 20000) i zatrzymuj instancję po pracy.

## 5. Uprawnienia: wiedza, której brakuje przy pierwszym wdrożeniu

### 5.1. Model

Plik reguł (`--rights-type from_file`) to sekcje sprawdzane po kolei; pierwsza pasująca wygrywa. Każda sekcja ma:
`user:` (wyrażenie regularne loginu), `collection:` (wyrażenie regularne ścieżki bez ukośników na brzegach; `{user}` to
login) i `permissions:`.

| Litera | Znaczenie |
|---|---|
| `R`, `W` | odczyt i zapis kolekcji nadrzędnych (przestrzeń użytkownika `jan`, katalog `zespol`): listowanie, tworzenie podkolekcji |
| `r`, `w` | odczyt i zapis kalendarzy i książek adresowych (kolekcji z danymi) oraz ich pozycji |
| pusta wartość | brak dostępu |

Ścieżka główna (`collection:` puste) potrzebuje `R`, żeby klient mógł odkryć swoje konto. Domyślnie (bez pliku reguł,
`owner_only`) każdy widzi tylko `/LOGIN/…`: Anna na kalendarzu Jana dostała 403 (uwierzytelniona, ale bez prawa; 401
oznaczałoby złe hasło).

### 5.2. Wspólny kalendarz zespołu

Gotowy plik reguł leży w `assets/prawa-zespol.ini`: Jan tworzy katalog `zespol` i kalendarz `zespol/projekt`, Jan i
Anna edytują kalendarz, Ola tylko go czyta. Tworzenie:

```bash
curl -u "jan:$(< haslo_jan)" -X MKCOL      http://127.0.0.1:PORT/zespol/
curl -u "jan:$(< haslo_jan)" -X MKCALENDAR http://127.0.0.1:PORT/zespol/projekt/
```

Obie operacje zwracają 201. Wynik prób: Anna `PUT` zdarzenia daje 201, Ola `PUT` daje 403, Ola `GET` daje 200, Anna na
`/jan/` daje 403. Dawny problem „409 Conflict przy wspólnej kolekcji” to brak kolekcji nadrzędnej: najpierw zwykły
`MKCOL /zespol/` (wymaga `W` na `zespol`), dopiero potem kalendarz w środku.

### 5.3. Decyzje

- Reguła `zespol/[^/]+` zamiast `zespol/projekt` pozwala każdemu z `rw` tworzyć nowe kalendarze w `zespol` (Anna
  utworzyła `/zespol/inny/` i dostała 201). Jeśli chcesz kontroli, wpisz nazwy jawnie.
- Wyjątki (tylko odczyt) umieszczaj przed regułami ogólnymi, jeśli wzorce się nakładają.
- **Odkrywanie w klientach:** `PROPFIND` na `/anna/` zwraca tylko `/anna/`, więc wspólny kalendarz nie pojawi się sam w
  Thunderbirdzie ani DAVx⁵. Użytkownik dodaje go po pełnym adresie `https://…/zespol/projekt/`. Podaj ten adres w
  instrukcji dla zespołu.
- Jedno konto dla całego zespołu działa bez reguł, ale traci informację, kto co zmienił, i wymaga zmiany hasła u
  wszystkich po odejściu jednej osoby. Używaj go tylko do krótkich testów.

Test uprawnień przed oddaniem to macierz: dla każdego konta i każdej kolekcji `GET` oraz `PUT` z oczekiwanymi kodami
200, 201 albo 403 zapisanymi w tabeli i porównanymi z wynikiem `curl -w '%{http_code}'`.

### 5.4. Instrukcja dla zespołu (szablon)

Zespół dostaje krótką instrukcję. Zawiera ona:

1. adres serwera (`https://…`) i login użytkownika;
2. sposób przekazania hasła (osobnym kanałem, na przykład przez `keepassxc-cli`);
3. adres wspólnego kalendarza (`https://…/zespol/projekt/`) do dodania ręcznie w kliencie;
4. wskazówkę, że w Thunderbirdzie i DAVx⁵ kalendarz dodaje się po pełnym adresie;
5. kto ma prawo edycji, a kto tylko odczytu;
6. kontakt do osoby zarządzającej kontami.

## 6. Protokół: operacje na żywym serwerze

| Operacja | Polecenie | Wynik |
|---|---|---|
| konto działa | `curl -u U:H -X PROPFIND -H "Depth: 0" …/U/` | 207, `calendar-home-set` i `addressbook-home-set` |
| nowy kalendarz | `curl -u U:H -X MKCALENDAR …/U/kal/` (albo `MKCOL` z XML `CAL:calendar`) | 201 |
| nowa książka adresowa | `MKCOL` z XML `<CARD:addressbook/>` | 201 |
| zapis pozycji | `curl -X PUT -H 'Content-Type: text/calendar' --data-binary @plik.ics …/kal/UID.ics` | 201 nowy, 204 zmiana, 409 gdy ten sam UID jest już w innym pliku kolekcji |
| lista pozycji | `PROPFIND -H "Depth: 1" …/kal/` | 207, `getetag` pozycji, `getctag` i `sync-token` kolekcji |
| zdarzenia z dnia | `REPORT` `calendar-query` z `time-range` | 101 pozycji w 0,17 s |
| odkrywanie | `GET /.well-known/caldav` | 301 do `/` |

`PUT` wysyłaj z `--data-binary`, a nie z `--data`, żeby zachować CRLF. Treść sprawdź wcześniej skryptem
`sprawdz_vdir.py` ze skilla `kalendarz-i-kontakty-caldav`: Radicale przyjmuje także pliki niezgodne z RFC (na przykład
bez `VTIMEZONE`), które wybredny klient może potem odrzucić.

## 7. Procedura: kalendarz zespołu dla projektu klienta

1. Ustal listę kont i uprawnień: kto tworzy, kto edytuje, kto czyta.
2. W katalogu projektu załóż konta: `radicale-haslo LOGIN users < plik_z_haslem` (hasło ze standardowego wejścia).
3. Skopiuj `assets/prawa-zespol.ini` jako `rights` i dopasuj loginy w sekcjach.
4. Uruchom serwer na wolnym porcie powyżej 20000, tylko na 127.0.0.1, z `--auth-cache-logins True`.
5. Jako właściciel załóż `MKCOL /zespol/` i `MKCALENDAR /zespol/projekt/`.
6. Wykonaj macierz uprawnień (przepis 7) i porównaj kody z oczekiwanymi.
7. Zaimportuj istniejące zdarzenia (`PUT` pojedynczo), a potem uruchom `--verify-storage`.
8. Zapisz instrukcję dla zespołu z sekcji 5.4.
9. Po pracy zatrzymaj serwer i zabezpiecz katalog `dane/` oraz plik `users` (prawa 0600).
10. Trwałe wdrożenie z HTTPS to osobna decyzja właściciela (`references/dane-kopie-wdrozenie.md`).

## 8. Przepisy

Przepisy uruchamiane wczytują skrypt `$SKILL_DIR/scripts/radicale-testowy.sh`. Zakłada on konta `jan`, `anna` i `ola` z
hasłem `haslo123` (zmienna `RADICALE_HASLO`), uruchamia `radicale` na wolnym porcie powyżej 20000, ustawia zmienną
`URL`, wyłącza pośrednika dla `127.0.0.1` i zatrzymuje serwer przy wyjściu. Zmienna `RADICALE_PRAWA=zespol` włącza
reguły z `assets/prawa-zespol.ini`. Zdarzenia generuje `scripts/zdarzenie-ics.sh`.

**Przepis 1. Wersja programu**

```bash przepis
radicale --version | head -n 1
# oczekiwane: 3.8.1
```

**Przepis 2. Konto działa: PROPFIND zwraca 207**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
curl -sS -u "jan:$RADICALE_HASLO" -X PROPFIND -H "Depth: 0" -o /dev/null -w "propfind=%{http_code}\n" "$URL/jan/"
# oczekiwane: propfind=207
```

**Przepis 3. Błędne hasło i brak hasła dają 401**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
curl -sS -u "jan:zle-haslo" -o /dev/null -w "zle-haslo=%{http_code}\n" "$URL/jan/"
curl -sS -o /dev/null -w "bez-hasla=%{http_code}\n" "$URL/jan/"
# oczekiwane: zle-haslo=401
# oczekiwane: bez-hasla=401
```

Odpowiedź na błędne hasło trwa około 1,4 s: to celowe opóźnienie przeciw zgadywaniu haseł.

**Przepis 4. Kalendarz i zdarzenie: 201, potem 204**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics test-1@danaco Spotkanie
curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null -w "mkcalendar=%{http_code}\n" "$URL/jan/kal/"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT -H 'Content-Type: text/calendar' --data-binary @zdarzenie.ics -o /dev/null -w "nowe=%{http_code}\n" "$URL/jan/kal/test-1.ics"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT -H 'Content-Type: text/calendar' --data-binary @zdarzenie.ics -o /dev/null -w "zmiana=%{http_code}\n" "$URL/jan/kal/test-1.ics"
curl -sS -u "jan:$RADICALE_HASLO" "$URL/jan/kal/test-1.ics" | grep SUMMARY
# oczekiwane: mkcalendar=201
# oczekiwane: nowe=201
# oczekiwane: zmiana=204
# oczekiwane: SUMMARY:Spotkanie
# opcja-spoza-pomocy: --data-binary — opcja curl z dotychczasowego skilla radicale
```

**Przepis 5. Ten sam UID w innym pliku daje 409**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics test-1@danaco Spotkanie
curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null "$URL/jan/kal/"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null -w "pierwszy=%{http_code}\n" "$URL/jan/kal/a.ics"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null -w "drugi=%{http_code}\n" "$URL/jan/kal/b.ics"
# oczekiwane: pierwszy=201
# oczekiwane: drugi=409
# opcja-spoza-pomocy: --data-binary — opcja curl z dotychczasowego skilla radicale
```

**Przepis 6. Domyślnie nikt nie widzi cudzych kolekcji**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null "$URL/jan/kal/"
curl -sS -u "anna:$RADICALE_HASLO" -o /dev/null -w "anna-na-kalendarzu-jana=%{http_code}\n" "$URL/jan/kal/"
# oczekiwane: anna-na-kalendarzu-jana=403
```

Kod 403 znaczy: uwierzytelniona, ale bez prawa. Kod 401 oznaczałby złe hasło.

**Przepis 7. Wspólny kalendarz zespołu z regułami**

```bash przepis
RADICALE_PRAWA=zespol . "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics wspolne-1@danaco Planowanie
echo mkcol=$(curl -sS -u "jan:$RADICALE_HASLO" -X MKCOL -o /dev/null -w "%{http_code}" "$URL/zespol/")
echo mkcalendar=$(curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null -w "%{http_code}" "$URL/zespol/projekt/")
echo anna-put=$(curl -sS -u "anna:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null -w "%{http_code}" "$URL/zespol/projekt/w1.ics")
echo ola-put=$(curl -sS -u "ola:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null -w "%{http_code}" "$URL/zespol/projekt/w2.ics")
echo ola-get=$(curl -sS -u "ola:$RADICALE_HASLO" -o /dev/null -w "%{http_code}" "$URL/zespol/projekt/w1.ics")
echo anna-na-jan=$(curl -sS -u "anna:$RADICALE_HASLO" -o /dev/null -w "%{http_code}" "$URL/jan/")
# oczekiwane: mkcol=201
# oczekiwane: mkcalendar=201
# oczekiwane: anna-put=201
# oczekiwane: ola-put=403
# oczekiwane: ola-get=200
# oczekiwane: anna-na-jan=403
# opcja-spoza-pomocy: --data-binary — opcja curl z dotychczasowego skilla radicale
```

To macierz uprawnień z sekcji 5.2: edytują Jan i Anna, Ola tylko czyta, a cudze przestrzenie są zamknięte.

**Przepis 8. Zapytanie o zdarzenia z zakresu czasu**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics test-1@danaco Spotkanie 20261105T090000Z
curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null "$URL/jan/kal/"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null "$URL/jan/kal/test-1.ics"
bash $SKILL_DIR/scripts/zapytanie-zakres.sh "$URL/jan/kal/" jan "$RADICALE_HASLO" 20261105T000000Z 20261106T000000Z
bash $SKILL_DIR/scripts/zapytanie-zakres.sh "$URL/jan/kal/" jan "$RADICALE_HASLO" 20261201T000000Z 20261202T000000Z
# oczekiwane: 1
# oczekiwane: 0
# opcja-spoza-pomocy: --data-binary — opcja curl z dotychczasowego skilla radicale
```

Pierwszy przedział zawiera zdarzenie z 5 listopada, drugi nie zawiera żadnego.

**Przepis 9. Książka adresowa i kontakt vCard**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/ksiazka-adresowa.sh "$URL" jan "$RADICALE_HASLO"
# oczekiwane: mkcol=201
# oczekiwane: put=201
# oczekiwane: FN:Jan Kowalski
```

**Przepis 10. Odkrywanie przez .well-known**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
curl -sS -o /dev/null -w "well-known=%{http_code}\n" "$URL/.well-known/caldav"
# oczekiwane: well-known=301
```

**Przepis 11. Kontrola spójności magazynu**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics test-1@danaco Spotkanie
curl -sS -u "jan:$RADICALE_HASLO" -X MKCALENDAR -o /dev/null "$URL/jan/kal/"
curl -sS -u "jan:$RADICALE_HASLO" -X PUT --data-binary @zdarzenie.ics -o /dev/null "$URL/jan/kal/test-1.ics"
radicale --storage-filesystem-folder ./radicale-test/dane --verify-storage 2>&1; echo kod=$?
# oczekiwane: Verified
# oczekiwane: kod=0
# opcja-spoza-pomocy: --data-binary — opcja curl z dotychczasowego skilla radicale
```

Uruchamiaj `--verify-storage` po imporcie i po przywróceniu kopii.

**Przepis 12. Zdarzenie z CRLF i godzina końca**

```bash przepis
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics uid-9@danaco Warsztat 20261107T140000Z
grep -c "$(printf '\r')" zdarzenie.ics
grep -a DTEND zdarzenie.ics | tr -d '\r'
# oczekiwane: 11
# oczekiwane: DTEND:20261107T150000Z
```

Plik ma jedenaście wierszy zakończonych CRLF. Dlatego `PUT` wymaga `--data-binary`, a nie `--data`.

**Przepis 13. Skrypt odrzuca błędną datę**

```bash przepis
bash $SKILL_DIR/scripts/zdarzenie-ics.sh zdarzenie.ics uid-1@danaco Test 2026-11-05 2>&1; echo kod=$?
# oczekiwane: POCZATEK_UTC musi miec postac
# oczekiwane: kod=2
```

**Przepis 14. Instancja trwała za caddy z HTTPS**

```bash przepis-bez-uruchomienia
# powód: wymaga uprawnień administracyjnych (jednostka systemd), domeny i certyfikatu; to decyzja właściciela serwera
radicale --server-hosts 127.0.0.1:PORT --auth-type htpasswd --auth-htpasswd-filename users --auth-htpasswd-encryption bcrypt
```

CalDAV z hasłem bez TLS to hasło jawnym tekstem w sieci, więc trwała instancja stoi za `caddy` z HTTPS.

**Przepis 15. Synchronizacja z kalendarzem lokalnym**

```bash przepis-bez-uruchomienia
# powód: wymaga konfiguracji vdirsyncer i działającego serwera z kontem klienta (skill kalendarz-i-kontakty-caldav)
vdirsyncer sync
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer przyjmuje każde hasło | uruchomiony bez `--auth-type htpasswd` | zawsze uwierzytelnianie htpasswd |
| konto z pliku nie loguje się | brak `--auth-htpasswd-encryption bcrypt` | dodaj opcję |
| kolizja z innym projektem | domyślny port 5232 | `--server-hosts 127.0.0.1:PORT` powyżej 20000 |
| synchronizacja setek pozycji trwa minuty | bcrypt przy każdym żądaniu | `--auth-cache-logins True` |
| 409 przy tworzeniu wspólnego kalendarza | brak kolekcji nadrzędnej | najpierw `MKCOL /zespol/` |
| 409 przy zapisie pozycji | ten sam UID w innym pliku kolekcji | jedna pozycja na UID |
| 403 zamiast 401 | konto poprawne, brak prawa | popraw reguły (`R`, `W`, `r`, `w`) |
| wspólny kalendarz nie pojawia się w kliencie | `PROPFIND` zwraca tylko przestrzeń użytkownika | dodaj kalendarz po pełnym adresie |
| klient odrzuca zdarzenie | plik niezgodny z RFC | sprawdź skryptem ze skilla `kalendarz-i-kontakty-caldav` |
| CRLF zniszczone w `PUT` | `--data` zamiast `--data-binary` | `--data-binary` |
| hasło widoczne w `ps` | hasło w argumentach | hasło ze standardowego wejścia |

### 9.0. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „wspólny kalendarz dla zespołu” | reguły z `assets/prawa-zespol.ini`, `MKCOL` i `MKCALENDAR` (sekcja 7) |
| „książka adresowa zespołu” | `scripts/ksiazka-adresowa.sh` |
| „przetestuj integrację CalDAV mojej aplikacji” | serwer testowy z `scripts/radicale-testowy.sh` i konta `jan`, `anna`, `ola` |
| „zaimportuj zdarzenia” | `PUT` pojedynczo z `--data-binary`, potem `--verify-storage` |
| „kto może edytować kalendarz” | macierz uprawnień (przepis 7) |
| „zmień hasło użytkownika” | `radicale-haslo LOGIN users < nowe_haslo` |
| „ile zdarzeń w dniu” | `scripts/zapytanie-zakres.sh` |
| „kalendarz dla zespołu na stałe” | decyzja właściciela: jednostka systemd i `caddy` z HTTPS |

### 9.0.1. Parametry serwera

| Parametr | Znaczenie |
|---|---|
| `--server-hosts 127.0.0.1:PORT` | adres i port nasłuchu; zawsze jawnie |
| `--auth-type htpasswd` | uwierzytelnianie plikiem kont |
| `--auth-htpasswd-filename PLIK` | plik kont z `radicale-haslo` |
| `--auth-htpasswd-encryption bcrypt` | szyfrowanie haseł w pliku kont |
| `--auth-cache-logins True` | pamięć udanych logowań (19 razy szybciej przy setkach żądań) |
| `--storage-filesystem-folder KATALOG` | katalog danych |
| `--rights-type from_file` | uprawnienia z pliku reguł |
| `--rights-file PLIK` | plik reguł |
| `--verify-storage` | kontrola spójności magazynu zamiast uruchomienia serwera |

### 9.1. Czego nie robić

- Nie uruchamiaj `radicale` na stałe ani bez uwierzytelniania htpasswd.
- Nie wpisuj haseł w argumentach poleceń ani w historii powłoki.
- Nie słuchaj na adresie innym niż `127.0.0.1` bez HTTPS i decyzji właściciela serwera.
- Nie używaj jednego konta dla całego zespołu poza krótkim testem.
- Nie wysyłaj `PUT` z `--data`, bo zniszczysz CRLF.
- Nie kopiuj katalogu `dane/` z działającego serwera bez blokady albo zatrzymania.
- Nie zostawiaj uruchomionej instancji po zakończeniu zadania.

### 9.2. Pytania, które padają najczęściej

**Dlaczego klient nie widzi wspólnego kalendarza?**
Odkrywanie zwraca tylko przestrzeń użytkownika. Dodaj kalendarz po pełnym adresie.

**Jak zmienić hasło konta?**
Ponownym `radicale-haslo LOGIN users < nowe_haslo`; konto zostanie zmienione bez duplikatu.

**Czy mogę użyć serwera z telefonem?**
Tak, przez DAVx⁵ albo Apple Contacts, ale telefon wymaga HTTPS i dostępnego adresu, czyli trwałego wdrożenia za `caddy`.

**Gdzie są dane?**
W `dane/collection-root/<kolekcja>/` jako zwykłe pliki `.ics` i `.vcf`.

**Co oznacza 409 przy `PUT`?**
Ten sam UID jest już w innym pliku tej kolekcji.

## 10. Weryfikacja przed oddaniem

1. Odpowiedź 401 bez hasła i z błędnym hasłem (przepis 3).
2. Macierz uprawnień z sekcji 5: kody 200, 201 albo 403 zgodne z tabelą (przepis 7).
3. `REPORT` zwraca oczekiwaną liczbę pozycji (przepis 8).
4. `--verify-storage` kończy się kodem 0 (przepis 11).
5. Synchronizacja klientem w obie strony (`vdirsyncer`).
6. Instancja nasłuchuje tylko na `127.0.0.1` na wolnym porcie; po pracy zatrzymana.
7. Plik kont ma prawa 0600, a hasła nie ma w historii powłoki ani w logach.

Dane, kopie, limity i wdrożenie u klienta: `references/dane-kopie-wdrozenie.md`.

## 11. Łączenie z innymi programami

- `radicale-haslo`: konta htpasswd z bcrypt.
- `vdirsyncer`: synchronizacja kalendarzy i kontaktów.
- `khal`, `khard`: klient kalendarza i książki adresowej w terminalu.
- `python-komunikacja`: obsługa wiadomości i zdarzeń w skryptach.
- `caddy`: HTTPS przed trwałą instancją.
- `keepassxc-cli`: bezpieczny kanał przekazania haseł użytkownikom.

## 12. Licencja programu

Radicale: GNU GPLv3. Uruchamianie usługi dla klienta (także płatnej) nie nakłada dodatkowych obowiązków; copyleft
dotyczy rozpowszechniania zmienionego kodu. Dane kalendarza i kontaktów pozostają własnością klienta.

## 13. Pliki paczki

- `references/dane-kopie-wdrozenie.md` — sięgnij przy kopii i przywracaniu danych, kontroli spójności, limitach, wdrożeniu u klienta za `caddy` oraz bramkach przed oddaniem.
- `assets/prawa-zespol.ini` — gotowy plik reguł dla wspólnego kalendarza zespołu; użyj go jako punktu wyjścia.
- `scripts/radicale-testowy.sh` — wczytywany jednym poleceniem; zakłada konta, uruchamia serwer w tle i ustawia `URL`; używany w przepisach.
- `scripts/zdarzenie-ics.sh` — generuje poprawne zdarzenie iCalendar z CRLF; użyj go przed `PUT`.
- `scripts/zapytanie-zakres.sh` — wysyła `REPORT` z przedziałem czasu i zwraca liczbę pozycji; użyj do kontroli importu.
- `scripts/ksiazka-adresowa.sh` — zakłada książkę adresową i kontakt vCard; użyj do testu CardDAV.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radicale` · danaco-id-0330 · plik `SKILL.md`
