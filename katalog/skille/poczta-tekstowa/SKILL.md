---
name: poczta-tekstowa
description: "Trzy narzędzia tekstowej obsługi poczty: `mbsync` (isync 1.5.1 — synchronizacja IMAP do lokalnego Maildira), `msmtp` (1.8.32 — wysyłka SMTP z linii poleceń, zgodny z sendmail), `notmuch` (0.40 — indeksowanie i pełnotekstowe przeszukiwanie Maildira: tagi, wątki, JSON). W piaskownicy agenta Nexusa (sieć tylko przez pośrednik na portach 80/443) mbsync/msmtp NAJPEWNIEJ NIE POŁĄCZĄ się z prawdziwym serwerem IMAP/SMTP (inne porty) — ten skill dokumentuje to uczciwie na podstawie testów i skupia się na tym, co realnie działa: przygotowanie/walidacja konfiguracji mbsync i msmtp, oraz W PEŁNI DZIAŁAJĄCE, w 100% lokalne indeksowanie i przeszukiwanie Maildira przez notmuch. Sięgaj po ten skill przy zadaniach „przeszukaj skrzynkę pocztową klienta\", „wyciągnij wątek z Maildira\", „przygotuj konfigurację synchronizacji IMAP/wysyłki SMTP\", „otaguj/posegreguj pocztę tekstowo\"."
license: >
  isync/mbsync — GPL-2.0-or-later. msmtp — GPL-3.0-or-later. notmuch — GPL-3.0-or-later (biblioteka
  `libnotmuch` — LGPL-3.0-or-later). Wszystkie trzy to silny copyleft — istotne przy dystrybucji
  zmodyfikowanych binarek, bez znaczenia dla zwykłego uruchamiania gotowych pakietów przez agenta.
---

# poczta-tekstowa — mbsync + msmtp + notmuch (pobieranie, wysyłka, przeszukiwanie)

## 1. Do czego służy i kiedy sięgać

Trzy programy razem dają kompletny, tekstowy przepływ obsługi poczty bez klienta graficznego:
`mbsync` ściąga wiadomości z serwera IMAP do lokalnego katalogu Maildir, `notmuch` indeksuje ten
katalog i pozwala go przeszukiwać/tagować błyskawicznie (baza Xapian pod spodem), `msmtp` wysyła
gotowe wiadomości przez SMTP. To klasyczny zestaw „mutt bez mutta" — każdy element da się użyć
osobno.

**Mocne strony:**
- `notmuch` indeksuje dziesiątki tysięcy wiadomości w sekundy i przeszukuje je pełnotekstowo
  (temat, treść, nadawca, nagłówki) z odpowiedzią w milisekundach — znacznie szybciej niż przeszukiwanie
  plików `.eml` przez `grep`.
- `mbsync` jest bardzo dokładny w utrzymywaniu spójności stanu (flagi przeczytania, usunięcia) między
  serwerem a lokalną kopią — bezpieczniejszy do powtarzalnej synchronizacji niż proste pobieranie POP3.
- `msmtp` jest lekki i skryptowalny — dobry zamiennik pełnego MTA (`postfix`/`exim`) gdy trzeba tylko
  WYSYŁAĆ pocztę z automatyzacji, nie przyjmować jej.
- Wszystkie trzy czytają hasła z zewnętrznego polecenia (`PassCmd`/`passwordeval`), więc hasło nigdy
  nie musi leżeć w czystym tekście w pliku konfiguracyjnym.

**Kiedy NIE używać (i uczciwe ograniczenie tej konkretnej piaskownicy — patrz sekcja 3):**
- Rzeczywista synchronizacja z serwerem IMAP/SMTP klienta z poziomu agenta Nexusa → **prawdopodobnie
  niewykonalne w piaskownicy** (porty IMAP/SMTP poza zasięgiem pośrednika 80/443) — agent przygotowuje
  konfigurację i uczciwie informuje, że wykonanie wymaga środowiska z pełniejszym dostępem sieciowym
  (np. komputera klienta albo Operatora).
- Jednorazowe wysłanie pojedynczej wiadomości przez API dostawcy (SendGrid, Mailgun, SES) → to zwykłe
  wywołanie HTTPS, mieści się w polityce portu 443 przez pośrednika — używaj `curl`/`httpx` (rejestr
  serwera) zamiast `msmtp`, jeśli dostawca ma REST API.
- Przeszukiwanie pojedynczego, znanego pliku `.eml` bez potrzeby indeksu → wystarczy `grep`/`pdftotext`
  (dla załączników) bez uruchamiania całego `notmuch`.

## 2. Uruchamianie na serwerze Nexusa

Polecenia w PATH: `mbsync` (pakiet `isync` 1.5.1-1ubuntu2, sprawdzone `mbsync --help` →
`isync 1.5.1 - mailbox synchronizer`), `msmtp` (pakiet `msmtp` 1.8.32-1, sprawdzone `msmtp --version`
→ `msmtp version 1.8.32`), `notmuch` (pakiet `notmuch` 0.40-1ubuntu1 + `libnotmuch5t64`, sprawdzone
`notmuch --version` → `notmuch 0.40`).

## 3. Warunki pracy agenta w `run_program` — sieć IMAP/SMTP poza zasięgiem (z sesji konta dostępna, sekcja 5a), notmuch w pełni lokalny

Z `_zrodla/srodowisko-pracy-agenta.txt`:

> Sieć tylko przez pośrednika: adresy publiczne na portach 80 i 443 (pakiety, dane, API). Sieci
> prywatne, usługi i adresy serwera oraz inne porty dostają odmowę.

**To dosłownie wyklucza standardowe porty IMAP (143/993) i SMTP (25/465/587)** — żaden z nich to nie
80 ani 443. Zweryfikowałem EMPIRYCZNIE różnicę między moją powłoką testową SSH (`admin` na ns341156)
a tym, czego można oczekiwać w piaskownicy `run_program` agenta (patrz brief, sekcja 0b):

```
$ timeout 8 bash -c 'echo > /dev/tcp/imap.gmail.com/993'; echo $?
0
$ timeout 8 msmtp --host=smtp.gmail.com --port=587 --serverinfo
SMTP server at smtp.gmail.com (...), port 587:
    smtp.gmail.com ESMTP ...
```
**Z mojej powłoki testowej porty 993 i 587 są osiągalne** (to zwykłe konto `admin`, nie piaskownica
`run_program`) — to POTWIERDZA, że same programy działają poprawnie sieciowo, gdziekolwiek mają
dostęp. Ale to NIE dowodzi, że zadziałają w piaskownicy agenta, która wg dokumentacji przepuszcza
WYŁĄCZNIE porty 80/443 przez `127.0.0.1:3128`. W praktycznej pracy agenta należy założyć: **próba
połączenia mbsync/msmtp z prawdziwym serwerem IMAP/SMTP klienta zakończy się odmową połączenia albo
przekroczeniem czasu**, dokładnie tak jak w kontrolowanym teście niżej (przepis 3), gdzie zamknięty
port dał czyste „Connection refused" — w piaskownicy różnica będzie taka, że odmowę wygeneruje sam
pośrednik/reguła zapory, nie zdalny serwer, ale WYNIK dla zadania klienta jest ten sam: **synchronizacja
się nie wykona**. Agent ma to komunikować wprost, nie próbować „obejść" ustawieniem zmiennych proxy —
mbsync/msmtp nie są programami HTTP i nie honorują `HTTP_PROXY`/`HTTPS_PROXY` (proxy działa na poziomie
protokołu HTTP CONNECT, IMAP/SMTP to inne protokoły binarne po TCP).

**Druga, niezależna od sieci pułapka na TYM konkretnym serwerze (ns341156): `mbsync` ma profil
AppArmor**, który ogranicza pliki, do jakich program może w ogóle sięgnąć — niezależnie od uprawnień
Unix (`chmod`/właściciel). Odczytałem treść profilu wprost (plik do odczytu nawet bez `sudo`):
`/etc/apparmor.d/mbsync` (profil Canonical/Ubuntu, nie coś dodanego przez administrację Nexusa):
```
owner @{HOME}/.config/isyncrc r,
owner @{HOME}/.mbsyncrc r,
owner @{HOME}/Mail/**/ rw,
owner @{HOME}/Mail/**/.mbsyncstate rw,
...
owner @{HOME}/Mail/**/cur/* rw,
owner @{HOME}/Mail/**/new/* rw,
owner @{HOME}/Mail/**/tmp/* rw,
```
**Konsekwencja praktyczna:** plik konfiguracyjny mbsync MUSI leżeć dokładnie pod `~/.mbsyncrc` (nie
pod żadną inną nazwą ani ścieżką — próba z plikiem `~/mbsyncrc-test` w katalogu domowym, a nawet
zwykłym plikiem `.kdbx`-podobnym gdzie indziej, kończy się `Permission denied` mimo poprawnych praw
Unix 0600), a lokalny Maildir, do którego mbsync zapisuje, musi leżeć pod `~/Mail/...` — próba
wskazania dowolnego innego katalogu (np. katalogu roboczego zadania agenta!) kończy się błędem
„Maildir error: cannot list .../: Permission denied" ALBO „cannot open store", mimo że sam katalog
istnieje i ma poprawne prawa. To oznacza, że **w piaskownicy `run_program`, gdzie katalog roboczy
zadania NIE jest `$HOME` agenta, mbsync może w ogóle nie mieć dostępu do zapisu lokalnego Maildira w
katalogu roboczym zadania** — kolejny, niezależny od sieci powód, dla którego pełna synchronizacja
może być niewykonalna, i kolejny argument za tym, żeby agent przygotowywał GOTOWĄ konfigurację dla
środowiska docelowego klienta (gdzie `$HOME` jest normalne), zamiast próbować uruchomić pełny cykl
we własnej piaskownicy. `msmtp` i `notmuch` NIE MAJĄ tak restrykcyjnego profilu — `msmtp` z configiem
w dowolnej ścieżce (`-C <plik>`) działał bez przeszkód w testach, `notmuch` działał w pełni w katalogu
roboczym testów.

**notmuch nie ma żadnego z powyższych ograniczeń** — indeksuje i przeszukuje DOWOLNY katalog Maildir
wskazany w jego konfiguracji, w pełni lokalnie, offline, bez portów sieciowych w ogóle. To dlatego
przepisy notmuch (6 z 12 poniżej) są tą częścią skilla, którą agent może stosować bezpośrednio i w
pełni, dla dowolnego Maildira dostarczonego przez klienta jako plik/archiwum w zadaniu.

## 4. Przegląd opcji istotnych w praktyce

- `mbsync -l/--list` — listuje skrzynki/kanały bez pobierania wiadomości (walidacja configu).
- `mbsync -n/--new`, `-f/--flags`, `-g/--gone` — którą zmianę propagować (nowe/flagi/usunięcia);
  `-a/--all` — wszystkie zdefiniowane kanały na raz.
- `mbsync -c <plik>` — inny plik configu niż domyślny (patrz jednak ograniczenie AppArmor wyżej —
  praktycznie działa tylko `~/.mbsyncrc`).
- `msmtp -C <plik>`, `-a <konto>` — inny plik configu / wybór konta z wielu zdefiniowanych.
  `--serverinfo` — połączenie testowe i odczyt możliwości serwera (STARTTLS, rozmiar wiadomości) bez
  wysyłania niczego. `-t/--read-recipients` — adresaci z nagłówków `To`/`Cc` wiadomości na stdin
  (tryb zgodny z `sendmail -t`).
- `notmuch new` — indeksuje nowe/zmienione pliki w skonfigurowanym Maildirze (szybkie, przyrostowe).
- `notmuch search <zapytanie>` — wyszukiwanie wątków; składnia zapytań: `from:`, `to:`, `subject:`,
  `tag:`, `date:`, `folder:`, operatory `and`/`or`/`not`, cudzysłowy dla fraz.
  `notmuch count <zapytanie>` — sama liczba dopasowań (wiadomości albo wątków z `--output=threads`).
  `notmuch show --format=json|text|mbox <zapytanie>` — pełna treść dopasowanych wiadomości/wątków.
  `notmuch tag +tag -tag -- <zapytanie>` — dodaj/usuń tag na wszystkich dopasowanych wiadomościach.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026 na ns341156)

### mbsync (2 w pełni przetestowane — konfiguracja i próba połączenia)

**1. Przygotowanie configu pod jedyną dozwoloną ścieżkę (`~/.mbsyncrc`) z hasłem przez `PassCmd`
(nigdy w czystym tekście):**
```
cat > ~/.mbsyncrc << 'EOF'
IMAPAccount klient
Host imap.przyklad-klienta.pl
User skrzynka@przyklad-klienta.pl
PassCmd "cat /sciezka/do/pliku-z-haslem"
SSLType IMAPS

IMAPStore klient-zdalne
Account klient

MaildirStore klient-lokalne
Path ~/Mail/klient/
Inbox ~/Mail/klient/

Channel klient-kanal
Far :klient-zdalne:
Near :klient-lokalne:
Patterns *
Create Both
SyncState *
EOF
chmod 600 ~/.mbsyncrc
mkdir -p ~/Mail/klient/{cur,new,tmp}
mbsync -a -l
```
Wynik próby (z portem celowo zamkniętym na potrzeby testu bezpieczeństwa): po poprawieniu ścieżki
configu na `~/.mbsyncrc` i Maildira na `~/Mail/testowe/` z podkatalogami `cur/new/tmp` błąd
uprawnień/AppArmor znika całkowicie — zostaje tylko `Cannot connect to 127.0.0.1 (127.0.0.1:9993):
Connection refused`, czyli config jest w 100% poprawny, jedyną przeszkodą jest sieć.

**2. Rzeczywista próba synchronizacji jednego kanału (identyczny wynik — config OK, blokuje sieć):**
```
mbsync klient-kanal
```
Wynik: `Cannot connect to <host> (<host>:<port>): Connection refused` / `No working address found` —
DOKŁADNIE ten komunikat oznacza „konfiguracja poprawna, port niedostępny" i jest tym, czego należy
się spodziewać w piaskownicy agenta przy prawdziwym serwerze IMAP klienta. Jeśli komunikat jest inny
(błąd parsowania configu, błąd SSL, błąd uwierzytelnienia) — to osobny problem do zdiagnozowania, NIE
ograniczenie sieciowe.

### msmtp (2 w pełni przetestowane — config w dowolnej ścieżce działa, test serwera)

**3. Walidacja configu z dowolnej ścieżki (bez ograniczenia AppArmor jak przy mbsync) i próba
połączenia z zamkniętym portem lokalnym (bezpieczny test, bez dotykania prawdziwego serwera):**
```
cat > /tmp/msmtprc-test << 'EOF'
defaults
auth on
tls on
account testowe
host 127.0.0.1
port 9587
from biuro@przyklad.pl
user testowy@przyklad.pl
passwordeval "echo haslo-testowe-nieprawdziwe"
account default : testowe
EOF
chmod 600 /tmp/msmtprc-test
msmtp -C /tmp/msmtprc-test --serverinfo -a testowe
```
Wynik: `msmtp: cannot connect to 127.0.0.1, port 9587: Połączenie odrzucone`, kod wyjścia 75 — config
parsuje się bez zarzutu (żadnego błędu składni), jedyny problem to (celowo) zamknięty port. Kod 75
(`EX_TEMPFAIL` w konwencji sysexits.h) to standardowy kod „chwilowa niedostępność" używany przez msmtp
dla błędów połączenia — dobry sygnał do rozróżnienia w skrypcie automatyzacji od błędu trwałego
(zła konfiguracja, zły adres).

**4. Test faktycznego serwera publicznego (WYŁĄCZNIE diagnostyczny `--serverinfo`, bez wysyłania
żadnej wiadomości) — pokazuje że msmtp poprawnie negocjuje TLS/STARTTLS i odczytuje możliwości
serwera, gdy port jest osiągalny (w mojej powłoce testowej — NIE zakładaj tego samego w piaskownicy
agenta, patrz sekcja 3):**
```
msmtp --host=smtp.gmail.com --port=587 --serverinfo
```
Wynik (w powłoce testowej SSH): pełna lista możliwości serwera (`STARTTLS`, `SIZE`, `PIPELINING`,
`SMTPUTF8` itd.) — POTWIERDZA poprawność działania samego `msmtp`, ale to test PROTOKOŁU, nie dowód
działania w piaskownicy agenta (inny port niż 80/443).

### notmuch (8 w pełni przetestowanych — działa w 100% lokalnie, bez żadnych ograniczeń sieci/AppArmor)

Przygotowanie: mały przykładowy Maildir z 3 wiadomościami .eml napisanymi ręcznie (format RFC 822) w
`Maildir/{cur,new,tmp}` — dwie powiązane w wątek (`In-Reply-To`/`References`), jedna osobna.

**5. Konfiguracja notmuch przez plik configu wskazany zmienną `NOTMUCH_CONFIG` (nieinteraktywnie,
bez `notmuch setup` w trybie pytań):**
```
export NOTMUCH_CONFIG=$PWD/notmuch-config
cat > notmuch-config << 'EOF'
[database]
path=/pelna/sciezka/do/Maildir
[user]
name=Biuro Testowe
primary_email=biuro@przyklad.pl
[new]
tags=inbox;unread;
[maildir]
synchronize_flags=true
EOF
```

**6. Indeksowanie (`notmuch new`) — przyrostowe, bardzo szybkie:**
```
notmuch new
```
Wynik: `Found 3 total files (that's not much mail). Processed 3 total files in almost no time. Added
3 new messages to the database.` Czas: 0,028 s (`real 0m0,028s`) dla 3 wiadomości — dla większych
Maildirów rośnie w przybliżeniu liniowo z liczbą NOWYCH plików (tylko one są przetwarzane przy
kolejnych uruchomieniach, nie cały Maildir od nowa).

**7. Liczba wszystkich zaindeksowanych wiadomości:**
```
notmuch count '*'
```
Wynik: `3`.

**8. Wyszukiwanie wątków po temacie:**
```
notmuch search subject:faktura
```
Wynik: `thread:0000000000000001 September 01 [2/2] Jan Kowalski, Anna Nowak; Faktura za wrzesien
(inbox unread)` — `[2/2]` oznacza 2 z 2 wiadomości wątku dopasowane, program poprawnie rozpoznał wątek
z nagłówków `In-Reply-To`/`References` mimo że oba maile pochodzą z różnych domen nadawców.

**9. Wyszukiwanie po nadawcy:**
```
notmuch search from:anna.nowak@klient.pl
```
Wynik: ten sam wątek, ale z adnotacją `[1/2]` (tylko 1 z 2 wiadomości wątku pasuje do tego zapytania,
druga pozostaje widoczna jako kontekst wątku).

**10. Pełna treść wiadomości w formacie JSON (do dalszego przetwarzania programowego):**
```
notmuch show --format=json subject:faktura
```
Wynik: zagnieżdżona struktura JSON z polami `id`, `tags`, `headers` (`Subject`, `From`, `To`, `Date`),
`body` z treścią — gotowe do sparsowania przez `jq` albo bibliotekę Pythona bez ręcznego parsowania
nagłówków RFC 822.

**11. Tagowanie wielu wiadomości jednym poleceniem wg zapytania:**
```
notmuch tag +faktury +wazne -- subject:faktura
notmuch search tag:faktury
```
Wynik: wątek natychmiast pojawia się w wynikach `tag:faktury`, a jego opis w `search` pokazuje
zaktualizowaną listę tagów `(faktury inbox unread wazne)`.

**12. Usunięcie tagu na podzbiorze wiadomości wątku (per wiadomość, nie per wątek) i policzenie wg
tagu:**
```
notmuch tag -unread -- from:jan.kowalski@przyklad.pl
notmuch search tag:unread
notmuch count tag:faktury
```
Wynik: tag `unread` znika TYLKO z wiadomości Jana Kowalskiego — wiadomość Anny Nowak w tym samym
wątku nadal ma `unread` (tagi są per-wiadomość, `search` pokazuje wątek jako "unread" dopóki
CHOCIAŻ JEDNA wiadomość w nim ma ten tag) — ważna, praktyczna różnica względem myślenia o tagach na
poziomie całego wątku. `count tag:faktury` → `2` (obie wiadomości wątku mają tag `faktury`, bo `tag`
z przepisu 11 zadziałał na całe dopasowanie zapytania po temacie, czyli na obie wiadomości wątku).

Razem 12 przetestowanych kroków (2 mbsync + 2 msmtp + 8 notmuch), pełny log w
`proby/wynik-poczta.txt` i przykładowy Maildir w `proby/Maildir-przyklad/`.

## 5a. Sesja konta (admin, agent): sieć pocztowa dostępna — przepisy sprawdzone 01.10.2026

Ograniczenie z sekcji 3 dotyczy piaskownicy `run_program`. Z sesji konta na danaco-nexus porty
SMTP/IMAP są osiągalne wprost, a na tym samym serwerze działa własny serwer poczty (Stalwart,
`mail.danaco-nexus.pl`).

**Przepis A. Co oferuje serwer SMTP — przed konfiguracją konta**

```bash
msmtp --host=mail.danaco-nexus.pl --port=587 --tls=on --tls-starttls=on --serverinfo
```

Wynik: `Stalwart ESMTP`, TLS 1.3 (ECDSA P-256, AES-256-GCM), certyfikat Let's Encrypt ważny do
27.12.2026, `SIZE 52428800` (limit wiadomości 50 MiB — większe załączniki odbije), `SMTPUTF8`,
`STARTTLS`, `AUTH PLAIN OAUTHBEARER LOGIN XOAUTH2`. Z tego wynika konfiguracja: port 587 +
`tls_starttls on` (465 = `tls_starttls off`), uwierzytelnianie `auth on` (PLAIN po TLS).

**Przepis B. Wysyłka testowa bez ryzyka — msmtp do lokalnego Mailpit**

```bash
mailpit --database ./mp.db --listen 127.0.0.1:16041 --smtp 127.0.0.1:16040 &
printf 'account proba\nhost 127.0.0.1\nport 16040\nfrom nadawca@danaco.test\ntls off\nauth off\naccount default : proba\n' > msmtprc
chmod 600 msmtprc                       # msmtp odrzuca plik konfiguracji czytelny dla innych
printf 'To: odbiorca@danaco.test\nFrom: nadawca@danaco.test\nSubject: =?UTF-8?B?%s?=\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 8bit\n\nTreść: zażółć gęślą jaźń\n' \
  "$(printf 'Próba zażółć' | base64)" | msmtp -C msmtprc -t          # kod 0
curl -s http://127.0.0.1:16041/api/v1/messages | jq -r '.messages[0].Subject'     # Próba zażółć
```

Kryteria poprawnej wiadomości: temat z polskimi znakami kodowany MIME (`=?UTF-8?B?…?=`) — bez
tego część klientów pokaże „krzaki”; `Content-Type` z `charset=UTF-8`; `-t` bierze odbiorców z
nagłówków (bez `-t` trzeba ich podać w wierszu). Dopiero gdy wiadomość w Mailpit wygląda dobrze
(temat, nadawca, odbiorcy, treść), przełącz konto na prawdziwy serwer — wysyłki nie da się cofnąć.
Hasło do prawdziwego konta: `passwordeval "cat ŚCIEŻKA_PLIKU_600"` w msmtprc, nigdy jawnie.
Zatrzymanie Mailpit po PID z `ss -ltnp 'sport = :16041'`.

## 6. Jakość, wydajność, pułapki

- **Pułapka nr 1 (najważniejsza): profil AppArmor `mbsync`.** Config MUSI być pod `~/.mbsyncrc`
  (albo `~/.config/isyncrc`), lokalny Maildir MUSI być pod `~/Mail/**`. Żadna inna ścieżka nie
  zadziała, niezależnie od uprawnień Unix — objawia się mylącym „Permission denied"/„cannot open
  store", które wygląda jak problem uprawnień plikowych, a jest twardym ograniczeniem profilu
  bezpieczeństwa systemu. W piaskownicy agenta, gdzie katalog roboczy zadania NIE jest `$HOME`, to
  może uniemożliwić zapis lokalnego Maildira w ogóle — przygotuj wtedy config i jasno napisz klientowi,
  że docelowe uruchomienie wymaga zwykłego konta użytkownika z normalnym `$HOME` (komputer klienta,
  serwer pocztowy), nie piaskownicy zadania.
- **Pułapka nr 2: proxy nie pomoże.** `HTTP_PROXY`/`HTTPS_PROXY` nie mają żadnego wpływu na
  IMAP/SMTP — to protokoły inne niż HTTP, pośrednik na porcie 3128 ich nie obsługuje. Nie trać czasu
  na próby ustawienia zmiennych proxy dla mbsync/msmtp.
- **Pułapka nr 3: hasło w configu.** Zawsze `PassCmd`/`passwordeval` wskazujące na zewnętrzne
  polecenie odczytujące hasło (plik, keepassxc-cli, zmienna środowiskowa) — NIGDY hasło wprost w pliku
  configu, nawet tymczasowo, nawet w katalogu roboczym zadania, który i tak wraca jako wynik zadania.
- **Pułapka nr 4 przy notmuch: tagi są per-wiadomość, nie per-wątek.** `search`/`count` na `tag:X`
  pokazuje WĄTEK, jeśli choć jedna wiadomość w nim ma tag `X` — przy zapytaniach precyzyjnych
  (np. „ile wiadomości NIEPRZECZYTANYCH", nie „ile wątków z choć jedną nieprzeczytaną") używaj
  `notmuch count --output=messages tag:unread` zamiast domyślnego liczenia wątków.
- **Wydajność notmuch:** indeksowanie przyrostowe (`notmuch new`) skaluje się z liczbą NOWYCH plików,
  nie całego Maildira — dla codziennej synchronizacji z tysiącami istniejących wiadomości kolejne
  uruchomienia pozostają szybkie (sekundy, nie minuty), o ile mbsync/inny mechanizm dostarczający pocztę
  nie zmienia masowo istniejących plików (co unieważniałoby ich w indeksie Xapian).
- **Kod wyjścia msmtp 75** (`EX_TEMPFAIL`) przy błędzie połączenia — dobry sygnał w skrypcie
  automatyzacji do odróżnienia „spróbuj później" od kodów oznaczających trwały błąd konfiguracji.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`keepassxc-cli`** (osobny skill w tym samym katalogu roboczym) — źródło hasła dla `PassCmd`/
  `passwordeval` zamiast pliku w czystym tekście: `PassCmd "keepassxc-cli show -s -a Password
  baza.kdbx 'Konto pocztowe'"` (wymaga wtedy dodatkowo hasła głównej bazy dostarczonego bezpiecznie —
  w praktyce częściej używa się prostego pliku z prawami 600 poza bazą KDBX, dla automatyzacji bez
  interakcji).
- **`jq`** (rejestr serwera) — dalsze przetwarzanie wyniku `notmuch show --format=json`, np.
  wyciągnięcie samych adresów nadawców z całego wątku: `notmuch show --format=json tag:faktury | jq
  '.. | .headers.From? // empty'`.
  **`mlr`** — zestawienie tabelaryczne z wielu wątków po eksporcie do CSV pośredniego.
- **Weryfikacja wyniku:** po `notmuch new` zawsze porównaj `notmuch count '*'` z oczekiwaną liczbą
  plików w Maildirze (`find Maildir -type f -path '*/cur/*' -o -path '*/new/*' | wc -l`) — rozbieżność
  wskazuje na pliki z błędnym formatem (nie RFC 822) pominięte przy indeksowaniu. Po `mbsync` sprawdzaj
  kod wyjścia i literalną treść komunikatu błędu (patrz przepisy 1-2) zanim uznasz zadanie za
  wykonane/niewykonane — komunikat „Connection refused" to CO INNEGO niż błąd uwierzytelnienia czy
  błąd składni configu, i wymaga innej odpowiedzi dla klienta.
- **`exiftool`** — jeśli wiadomość ma załączniki, `notmuch show --format=json` daje też metadane
  załączników (nazwa, typ MIME) do dalszej ekstrakcji przez `notmuch show --part=N` i analizy przez
  odpowiednie narzędzie z rejestru (np. `exiftool` dla obrazów, `pdftotext` dla PDF).

## 8. Licencja

`isync`/`mbsync` — **GPL-2.0-or-later**. `msmtp` — **GPL-3.0-or-later** (potwierdzone w komunikacie
`msmtp --version`: „This is free software. You may redistribute copies of it under the terms of the
GNU General Public License"). `notmuch` i biblioteka `libnotmuch` — **GPL-3.0-or-later** (narzędzie),
**LGPL-3.0-or-later** (biblioteka). Wszystkie trzy to silny copyleft — ma znaczenie przy dystrybucji
zmodyfikowanych binarek, bez wpływu na zwykłe uruchamianie gotowych pakietów przez agenta ani na
status prawny danych (wiadomości e-mail), które te programy przetwarzają.
