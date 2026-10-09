---
name: radicale-haslo
description: "radicale-haslo, pomocnik Danaco do Radicale 3.8: dopisuje albo zmienia konto w pliku htpasswd z hasłem bcrypt, czyta hasło ze standardowego wejścia (bez terminala) albo z pytania, nigdy z argumentu, a plik domyślnie ./users zakłada z prawami 600; działa bez apache2-utils. Sięgaj po ten skill, gdy zlecenie brzmi: załóż konto użytkownika kalendarza Radicale w projekcie, zmień hasło konta CalDAV lub CardDAV, przygotuj plik htpasswd z bcrypt, wygeneruj konta dla zespołu z losowymi hasłami. Konta innych usług, na przykład basic_auth w Caddy, zakładaj ich własnymi narzędziami: format pliku pasuje tylko do Radicale i htpasswd z bcrypt."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program radicale-haslo: narzędzie Danaco; współpracuje z Radicale na licencji GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie radicale-haslo; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0331
  program: radicale-haslo
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "pomocnik Danaco do Radicale 3.8"
---

# radicale-haslo — konta Radicale w pliku htpasswd z bcrypt

## 1. Do czego służy i kiedy go użyć

`radicale-haslo` to pomocnik Danaco do Radicale 3.8. Dopisuje nowe konto albo zmienia hasło istniejącego w pliku
htpasswd. Hasło zapisuje jako skrót bcrypt, więc plik jest gotowy dla opcji `--auth-htpasswd-encryption bcrypt`.
Hasło czyta ze standardowego wejścia (bez terminala) albo z pytania, nigdy z argumentu wiersza poleceń. Plik domyślnie
nazywa się `./users` i dostaje prawa 600. Program nie wymaga `apache2-utils`.

Użyj `radicale-haslo`, gdy:

- trzeba założyć konto użytkownika kalendarza Radicale w projekcie;
- trzeba zmienić hasło konta CalDAV lub CardDAV;
- potrzebny jest plik htpasswd z bcrypt, a w systemie nie ma `htpasswd`;
- trzeba założyć kilka kont z losowymi hasłami dla zespołu.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| serwer kalendarzy i kontaktów | `radicale` |
| konta innych usług, na przykład `basic_auth` w `caddy` | narzędzia tych usług |
| synchronizacja kalendarzy z kontem | `vdirsyncer` |
| menedżer haseł do bezpiecznego przekazania | `keepassxc-cli` |

Format pliku pasuje tylko do Radicale i do narzędzi htpasswd z bcrypt.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/radicale-haslo` |
| test działania | `radicale-haslo --help >/dev/null 2>&1` |
| składnia | `radicale-haslo LOGIN [PLIK]`, hasło ze standardowego wejścia |
| plik domyślny | `./users` w bieżącym katalogu, prawa 600 |
| współpraca | Radicale 3.8 z `--auth-htpasswd-encryption bcrypt` |

Komunikaty programu: `dodano konto LOGIN w PLIK` przy nowym koncie i `zmieniono konto LOGIN w PLIK` przy zmianie
hasła. Zmiana hasła nie tworzy duplikatu wiersza.

## 4. Użycie

```bash
printf '%s\n' "$HASLO_JANA" | radicale-haslo jan users
radicale-haslo jan users < plik_z_nowym_haslem
```

Zasady:

1. **Hasło przez standardowe wejście.** W argumencie trafiłoby do historii powłoki i listy procesów.
2. **Plik jawnie.** Bez drugiego argumentu program pisze do `./users` w bieżącym katalogu; uruchamiaj go w katalogu
   projektu albo podaj ścieżkę.
3. **`umask 077`** przed zakładaniem plików z hasłami w skryptach.
4. **Radicale z bcrypt.** Serwer musi dostać `--auth-htpasswd-encryption bcrypt`, inaczej konta z tego pliku nie
   zalogują się.
5. **Hasła z menedżera sekretów lub pliku 0600**, nie z literału wpisanego w terminalu.

Szczegóły formatu, praw i przekazywania haseł: `references/format-i-bezpieczenstwo.md`.

## 5. Procedura: konta dla zespołu w projekcie

1. W katalogu projektu ustaw `umask 077`.
2. Przygotuj listę loginów w pliku, jeden w wierszu.
3. Uruchom `bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt .`. Skrypt generuje hasła, zapisuje je w `hasla/LOGIN`
   z prawami 0600 i zakłada konta w `./users`.
4. Przekaż użytkownikom hasła osobnym kanałem (na przykład przez `keepassxc-cli`); pliki `hasla/` usuń po przekazaniu.
5. Uruchom `radicale` z `--auth-type htpasswd`, plikiem `users` i `--auth-htpasswd-encryption bcrypt` (skill
   `radicale`).
6. Sprawdź logowanie: `PROPFIND` na `/LOGIN/` z poprawnym hasłem zwraca 207, z błędnym 401.
7. Zapisz w raporcie listę loginów, ale nie haseł.

## 6. Procedura: zmiana hasła

1. Zapisz nowe hasło w pliku z prawami 0600 albo w zmiennej z menedżera sekretów.
2. Uruchom `radicale-haslo LOGIN users < plik_z_nowym_haslem`. Komunikat `zmieniono konto LOGIN w users` potwierdza
   zmianę.
3. Sprawdź, że w pliku jest nadal jeden wiersz tego konta.
4. Poinformuj użytkownika o nowym haśle osobnym kanałem.
5. Jeśli Radicale działa z pamięcią logowań (`--auth-cache-logins True`), pamięć może przez pewien czas pamiętać stare
   udane logowanie; po zmianie hasła zrestartuj serwer.

## 7. Przepisy

Przepisy uruchamiane tworzą pliki kont w pustym katalogu. Jeden z nich uruchamia Radicale (skrypt
`$SKILL_DIR/scripts/radicale-testowy.sh`), żeby sprawdzić, że konta faktycznie się logują.

**Przepis 1. Test działania programu**

```bash przepis
radicale-haslo --help >/dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Nowe konto: komunikat, prawa pliku i bcrypt**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users
stat -c %a users
grep -c '^jan:\$2b\$12\$' users
# oczekiwane: dodano konto jan w users
# oczekiwane: 600
# oczekiwane: 1
```

Plik ma prawa 600, a hasło jest zapisane jako skrót bcrypt (`$2b$12$`).

**Przepis 3. Zmiana hasła nie tworzy duplikatu**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users
printf '%s\n' 'nowehaslo456' | radicale-haslo jan users
wc -l < users
# oczekiwane: zmieniono konto jan w users
# oczekiwane: 1
```

**Przepis 4. Kilka kont w jednym pliku**

```bash przepis
umask 077
for konto in jan anna ola; do printf '%s\n' 'haslo123' | radicale-haslo "$konto" users > /dev/null; done
wc -l < users
cut -d: -f1 users | sort | tr '\n' ' '
# oczekiwane: 3
# oczekiwane: anna jan ola
```

**Przepis 5. Hasła nie ma w pliku**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users > /dev/null
grep -q 'haslo123' users || echo hasla-nie-ma-w-pliku
# oczekiwane: hasla-nie-ma-w-pliku
```

W pliku jest tylko skrót, z którego nie odzyskasz hasła.

**Przepis 6. To samo hasło daje różne skróty (sól)**

```bash przepis
umask 077
for konto in jan anna; do printf '%s\n' 'haslo123' | radicale-haslo "$konto" users > /dev/null; done
cut -d: -f2 users | sort -u | wc -l
# oczekiwane: 2
```

Bcrypt dodaje losową sól, więc dwa konta z identycznym hasłem mają różne skróty.

**Przepis 7. Plik domyślny w bieżącym katalogu**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo ola > /dev/null
test -f users && stat -c %a users
# oczekiwane: 600
```

Bez drugiego argumentu program pisze do `./users`, więc uruchamiaj go w katalogu projektu.

**Przepis 8. Konta z listy z losowymi hasłami**

```bash przepis
printf '%s\n' jan anna ola > loginy.txt
bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt projekt
wc -l < projekt/users
stat -c %a projekt/hasla/jan
# oczekiwane: dodano 3 kont
# oczekiwane: 3
# oczekiwane: 600
```

Hasła trafiają do `hasla/LOGIN` z prawami 600 i nie pojawiają się w wyniku polecenia.

**Przepis 9. Niedozwolony login jest odrzucany**

```bash przepis
printf '%s\n' 'jan' 'zly login;rm' > loginy.txt
bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt projekt 2>&1; echo kod=$?
# oczekiwane: niedozwolony login: zly login;rm
# oczekiwane: kod=2
```

**Przepis 10. Konto z pliku loguje się do Radicale**

```bash przepis
. "$SKILL_DIR/scripts/radicale-testowy.sh"
curl -sS -u "jan:$RADICALE_HASLO" -X PROPFIND -H "Depth: 0" -o /dev/null -w "poprawne-haslo=%{http_code}\n" "$URL/jan/"
curl -sS -u "jan:inne-haslo" -o /dev/null -w "zle-haslo=%{http_code}\n" "$URL/jan/"
# oczekiwane: poprawne-haslo=207
# oczekiwane: zle-haslo=401
```

Radicale uruchomiono z `--auth-htpasswd-encryption bcrypt`; bez tej opcji konta z pliku by się nie zalogowały.

**Przepis 11. Audyt poprawnego pliku kont**

```bash przepis
umask 077
for konto in jan anna; do printf '%s\n' 'haslo123' | radicale-haslo "$konto" users > /dev/null; done
bash $SKILL_DIR/scripts/audyt-kont.sh users; echo kod=$?
# oczekiwane: kont=2 niepoprawnych=0 duplikatow=0 prawa=600
# oczekiwane: kod=0
```

Skrypt wypisuje wyłącznie liczby, nigdy skróty ani hasła.

**Przepis 12. Audyt wykrywa wiersz niezgodny z formatem**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users > /dev/null
printf '%s\n' 'ola:haslo-jawnym-tekstem' >> users
bash $SKILL_DIR/scripts/audyt-kont.sh users; echo kod=$?
# oczekiwane: kont=2 niepoprawnych=1
# oczekiwane: kod=1
```

Hasło zapisane jawnym tekstem zamiast skrótu bcrypt jest wykrywane jako wiersz niepoprawny.

**Przepis 13. Audyt wykrywa zbyt szerokie prawa pliku**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users > /dev/null
chmod 644 users
bash $SKILL_DIR/scripts/audyt-kont.sh users; echo kod=$?
# oczekiwane: prawa=644
# oczekiwane: kod=1
```

**Przepis 14. Usunięcie konta z pliku**

```bash przepis
umask 077
for konto in jan anna ola; do printf '%s\n' 'haslo123' | radicale-haslo "$konto" users > /dev/null; done
bash $SKILL_DIR/scripts/usun-konto.sh users anna
cut -d: -f1 users | sort | tr '\n' ' '
stat -c %a users
# oczekiwane: usunieto anna
# oczekiwane: jan ola
# oczekiwane: 600
```

Program `radicale-haslo` nie usuwa kont, więc robi to skrypt. Usunięcie konta z pliku nie usuwa danych użytkownika z
magazynu Radicale.

**Przepis 15. Usunięcie nieistniejącego konta**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users > /dev/null
bash $SKILL_DIR/scripts/usun-konto.sh users nie-ma 2>&1; echo kod=$?
# oczekiwane: konto nie istnieje: nie-ma
# oczekiwane: kod=3
```

**Przepis 16. Losowe hasło o zadanej długości**

```bash przepis
bash $SKILL_DIR/scripts/losowe-haslo.sh 32 | awk '{ print length($0) }'
bash $SKILL_DIR/scripts/losowe-haslo.sh 8 2>&1; echo kod=$?
# oczekiwane: 32
# oczekiwane: co najmniej 12
# oczekiwane: kod=2
```

Hasło ma co najmniej 12 znaków i składa się z liter i cyfr.

**Przepis 17. Hasło wygenerowane i zapisane od razu jako konto**

```bash przepis
umask 077
bash $SKILL_DIR/scripts/losowe-haslo.sh 24 | radicale-haslo jan users
grep -c '^jan:' users
# oczekiwane: dodano konto jan w users
# oczekiwane: 1
```

Hasło trafia z generatora wprost do programu przez potok i nie pojawia się na ekranie ani w historii.

**Przepis 18. Ponowne uruchomienie skryptu zmienia hasła, nie dubluje kont**

```bash przepis
printf '%s\n' jan anna > loginy.txt
bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt projekt
bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt projekt
wc -l < projekt/users
# oczekiwane: dodano 2 kont
# oczekiwane: 2
```

Drugie uruchomienie generuje nowe hasła i zmienia konta, więc plik nadal ma dwa wiersze.

**Przepis 19. Puste wiersze listy loginów są pomijane**

```bash przepis
printf '%s\n' jan '' anna '' > loginy.txt
bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt projekt
# oczekiwane: dodano 2 kont
```

**Przepis 20. Audyt wykrywa zdublowany login**

```bash przepis
umask 077
printf '%s\n' 'haslo123' | radicale-haslo jan users > /dev/null
head -n 1 users >> users
bash $SKILL_DIR/scripts/audyt-kont.sh users; echo kod=$?
# oczekiwane: duplikatow=1
# oczekiwane: kod=1
```

Duplikat powstaje przy ręcznej edycji pliku. Program zmienia hasło istniejącego konta bez dublowania wiersza.

**Przepis 21. Hasło z pytania w terminalu**

```bash przepis-bez-uruchomienia
# powód: wymaga terminala interaktywnego, w którym program zadaje pytanie o hasło
radicale-haslo jan users
```

**Przepis 22. Zmiana hasła na działającej instancji**

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji Radicale z pamięcią logowań i restartu serwera po zmianie
radicale-haslo jan users < nowe_haslo
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| konto z pliku nie loguje się do Radicale | brak `--auth-htpasswd-encryption bcrypt` | dodaj opcję do polecenia `radicale` |
| hasło widoczne w historii lub `ps` | hasło w argumencie albo `echo` z literałem | `printf '%s\n' "$HASLO" \|` albo `< plik` |
| plik `users` założony w złym katalogu | brak drugiego argumentu | podaj ścieżkę albo uruchom w katalogu projektu |
| plik dostępny dla innych | brak `umask 077` w skrypcie | `umask 077`; program ustawia 600 dla nowego pliku |
| stare hasło nadal działa | pamięć logowań serwera | zrestartuj Radicale po zmianie hasła |
| konto innej usługi nie działa z tym plikiem | format tylko dla Radicale i htpasswd bcrypt | użyj narzędzi tej usługi |
| duplikat wiersza konta | ręczna edycja pliku | zmieniaj hasła tym programem |
| hasła w repozytorium | pliki `hasla/` zostawione w projekcie | usuń po przekazaniu, nie dodawaj do kontroli wersji |

## 9. Weryfikacja wyniku

1. Komunikat programu: `dodano konto…` albo `zmieniono konto…`.
2. Prawa pliku: `stat -c %a users` daje 600.
3. Format wiersza: `login:$2b$12$…`; jeden wiersz na konto.
4. Logowanie: `PROPFIND` z poprawnym hasłem zwraca 207, z błędnym 401.
5. Hasło nie występuje w pliku, historii powłoki ani logach.
6. Pliki z hasłami do przekazania mają prawa 0600 i zostaną usunięte po przekazaniu.

### 9.1. Przebieg od początku do końca: nowy projekt z kalendarzem

1. Katalog projektu i `umask 077`: `mkdir kalendarz && cd kalendarz && umask 077`.
2. Lista loginów w pliku `loginy.txt`, jeden w wierszu.
3. Konta: `bash $SKILL_DIR/scripts/dodaj-konta.sh loginy.txt .` zakłada `users` i pliki `hasla/LOGIN`.
4. Audyt: `bash $SKILL_DIR/scripts/audyt-kont.sh users` powinien dać kod 0.
5. Serwer: `radicale --server-hosts 127.0.0.1:PORT --auth-type htpasswd --auth-htpasswd-filename users --auth-htpasswd-encryption bcrypt --storage-filesystem-folder ./dane` w tle, na porcie powyżej 20000.
6. Test logowania: `PROPFIND` na `/LOGIN/` z hasłem z `hasla/LOGIN` zwraca 207.
7. Przekazanie haseł użytkownikom i usunięcie katalogu `hasla/`.
8. Po pracy zatrzymaj serwer; trwałe wdrożenie z HTTPS to decyzja właściciela serwera (skill `radicale`).

### 9.2. Kody odpowiedzi przy logowaniu

| Kod | Znaczenie | Co zrobić |
|---|---|---|
| 207 | konto zalogowane, kolekcja odpowiada | nic, logowanie działa |
| 401 | zły login, złe hasło albo brak konta w pliku | sprawdź plik kont i opcję `--auth-htpasswd-encryption bcrypt` |
| 403 | konto poprawne, ale brak prawa do kolekcji | sprawdź reguły uprawnień Radicale |
| 000 | serwer nie odpowiada | sprawdź port, proces i `radicale.log` |

### 9.3. Różnice względem htpasswd z apache2-utils

| Cecha | `radicale-haslo` | `htpasswd` z apache2-utils |
|---|---|---|
| zależność | brak, pakiet niepotrzebny | wymaga pakietu `apache2-utils` |
| algorytm | bcrypt | bcrypt przy odpowiedniej opcji |
| hasło | ze standardowego wejścia albo z pytania, nigdy z argumentu | także z argumentu (niebezpieczne) |
| prawa nowego pliku | 600 | zależnie od `umask` |
| zmiana hasła | bez duplikatu, komunikat `zmieniono konto` | zależnie od opcji |

## 10. Pytania, które padają najczęściej

**Czy mogę przekazać hasło w argumencie?**
Nie. Program go nie przyjmuje, bo argument trafiłby do historii i listy procesów. Użyj standardowego wejścia.

**Jak usunąć konto?**
Program nie usuwa kont. Usuń wiersz konta z pliku (zapis z prawami 600) albo zbuduj plik od nowa.

**Czy plik może zawierać konta, które nie są z Radicale?**
Format jest zgodny z htpasswd z bcrypt, ale konta innych usług zakładaj ich narzędziami.

**Skąd wziąć silne hasło?**
Wygeneruj je losowo (`head -c 18 /dev/urandom | base64`) i zapisz w pliku 0600 lub w menedżerze haseł.

**Dlaczego użytkownik nie może się zalogować?**
Sprawdź kolejno: login i hasło, plik `users` wskazany w Radicale, opcję `--auth-htpasswd-encryption bcrypt` i restart
serwera po zmianie.

### 10.1. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „załóż konto dla Jana” | `printf '%s\n' "$HASLO" \| radicale-haslo jan users` |
| „załóż konta dla zespołu” | `bash scripts/dodaj-konta.sh loginy.txt KATALOG` |
| „zmień hasło Jana” | `radicale-haslo jan users < nowe_haslo` |
| „usuń konto Anny” | `bash scripts/usun-konto.sh users anna` |
| „sprawdź plik kont” | `bash scripts/audyt-kont.sh users` |
| „wygeneruj hasło” | `bash scripts/losowe-haslo.sh 24` |
| „czy konto się loguje” | `PROPFIND` na `/LOGIN/`: 207 albo 401 |
| „konta dla innej usługi” | narzędzia tej usługi, nie `radicale-haslo` |

### 10.2. Czego nie robić

- Nie przekazuj hasła w argumencie ani nie wpisuj go jawnie w terminalu współdzielonym.
- Nie zostawiaj plików `hasla/` w projekcie ani w repozytorium po przekazaniu haseł.
- Nie zapisuj haseł w raportach, logach ani wynikach poleceń.
- Nie edytuj pliku kont ręcznie, jeśli możesz użyć programu lub skryptów paczki: ręczna edycja grozi duplikatami.
- Nie używaj pliku kont Radicale dla innych usług.
- Nie rób kopii pliku kont poza uzgodnionym miejscem: zawiera skróty haseł.
- Nie uruchamiaj `radicale` bez `--auth-htpasswd-encryption bcrypt`, jeśli konta założono tym programem.

## 11. Łączenie z innymi programami

- `radicale`: serwer, który używa tego pliku kont.
- `vdirsyncer`: synchronizacja z kontem tworzonym tym programem.
- `keepassxc-cli`: przekazanie haseł użytkownikom bezpiecznym kanałem.
- `caddy`: HTTPS przed trwałą instancją Radicale.

## 12. Licencja programu

`radicale-haslo` jest narzędziem Danaco współpracującym z Radicale (GNU GPLv3). Plik kont i hasła pozostają własnością
projektu klienta. Skróty bcrypt nie podlegają licencji programu.

## 13. Pliki paczki

- `references/format-i-bezpieczenstwo.md` — sięgnij, gdy trzeba zrozumieć format pliku kont, zasady przekazywania haseł, prawa plików i zgodność z Radicale.
- `references/cykl-zycia-kont.md` — sięgnij przy zakładaniu kont dla zespołu, zmianie hasła, wygaszaniu konta, audycie pliku kont i przekazywaniu haseł użytkownikom.
- `scripts/dodaj-konta.sh` — zakłada konta z listy loginów z losowymi hasłami zapisanymi w plikach 0600.
- `scripts/losowe-haslo.sh` — wypisuje losowe hasło o zadanej długości; użyj go zamiast wymyślania haseł ręcznie.
- `scripts/usun-konto.sh` — usuwa wiersz konta z pliku kont, bo `radicale-haslo` nie usuwa kont.
- `scripts/audyt-kont.sh` — liczy konta, wiersze niepoprawne, duplikaty i sprawdza prawa pliku; używaj po każdej zmianie.
- `scripts/radicale-testowy.sh` — wczytywany jednym poleceniem; uruchamia Radicale z kontami i sprawdza logowanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radicale-haslo` · danaco-id-0331 · plik `SKILL.md`
