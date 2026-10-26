---
skill: radicale-haslo
danaco-id: danaco-id-0331
program: radicale-haslo
plik: references/format-i-bezpieczenstwo.md
temat: "Plik htpasswd z bcrypt tworzony przez radicale-haslo: format, prawa, przekazywanie haseł, powiązanie z Radicale"
---

# Format pliku kont i bezpieczeństwo haseł

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zrozumieć, co `radicale-haslo` zapisuje w pliku kont, dlaczego hasło wolno przekazać wyłącznie
przez standardowe wejście, jak zabezpieczyć plik i hasła w projekcie klienta, albo gdy konto z pliku nie loguje się do
Radicale. Wartości pochodzą z prób na serwerze z 1 października 2026 (Radicale 3.8).

## Spis treści

1. Co zapisuje program
2. Hasło tylko ze standardowego wejścia
3. Prawa pliku i katalogu
4. Hasła w projekcie klienta
5. Zgodność z Radicale
6. Czego plik nie obsługuje

## 1. Co zapisuje program

`radicale-haslo` dopisuje albo zmienia konto w pliku htpasswd. Każde konto to jeden wiersz w postaci
`login:skrót`, gdzie skrót to hasło zahaszowane algorytmem bcrypt (prefiks `$2b$12$`). Program:

- dopisuje nowe konto i wypisuje `dodano konto LOGIN w PLIK`;
- zmienia istniejące konto bez tworzenia duplikatu i wypisuje `zmieniono konto LOGIN w PLIK`;
- zakłada plik z prawami 0600, jeśli go nie ma (domyślnie `./users`);
- nie wymaga `apache2-utils`, bo bcrypt jest zrealizowany w samym programie.

Skrót bcrypt zawiera losową sól, więc to samo hasło daje różne skróty dla różnych kont. Z samego pliku nie odzyskasz
hasła.

## 2. Hasło tylko ze standardowego wejścia

Program czyta hasło ze standardowego wejścia (bez terminala) albo z pytania, nigdy z argumentu wiersza poleceń.
Powód: argumenty widać w liście procesów (`ps`) i trafiają do historii powłoki, a standardowe wejście nie.

| Sposób | Ocena |
|---|---|
| `printf '%s\n' "$HASLO_JANA" \| radicale-haslo jan users` | poprawnie: hasło ze zmiennej, bez śladu w wierszu poleceń |
| `radicale-haslo jan users < plik_z_haslem` | poprawnie: hasło z pliku o prawach 0600 |
| pytanie interaktywne | poprawnie, ale tylko w terminalu |
| hasło jako argument | niedozwolone: program go nie przyjmuje |

Do `printf` używaj formatu `'%s\n'`, a nie `echo` bez sprawdzenia, bo `echo` w niektórych powłokach interpretuje
znaki specjalne. Zmienna z hasłem ma pochodzić z menedżera sekretów lub pliku 0600, a nie z literału wpisanego w
terminalu.

## 3. Prawa pliku i katalogu

- Plik kont ma prawa 0600 (czyta i zapisuje tylko właściciel). Program ustawia je sam przy zakładaniu pliku.
- W skryptach ustaw `umask 077` przed utworzeniem plików z hasłami i katalogów na nie.
- Plik kont nie trafia do repozytorium ani do kopii zapasowej bez szyfrowania.
- Bez drugiego argumentu program pisze do `./users` w bieżącym katalogu. Uruchamiaj go w katalogu projektu albo podaj
  ścieżkę jawnie, żeby nie założyć pliku w niewłaściwym miejscu.

## 4. Hasła w projekcie klienta

- Hasła generuj losowo (`head -c 18 /dev/urandom | base64`) i przechowuj w plikach 0600 poza repozytorium albo w
  menedżerze haseł (`keepassxc-cli`).
- Użytkownikowi przekaż hasło osobnym kanałem niż adres serwera.
- Nie wypisuj haseł do logów, raportów ani wyniku polecenia.
- Po odejściu osoby z zespołu zmień jej hasło albo usuń konto (rozdział 6 opisuje usuwanie ręczne).
- Skrypt `scripts/dodaj-konta.sh` zakłada konta z losowymi hasłami zapisanymi w `hasla/LOGIN` z prawami 0600.

## 5. Zgodność z Radicale

Radicale musi dostać `--auth-type htpasswd`, `--auth-htpasswd-filename PLIK` i `--auth-htpasswd-encryption bcrypt`.
Bez ostatniej opcji konta z pliku nie zalogują się, bo serwer spodziewałby się innego sposobu szyfrowania. Test
logowania: `PROPFIND` na `/LOGIN/` z poprawnym hasłem zwraca 207, z błędnym 401.

Format pliku pasuje wyłącznie do Radicale i do narzędzi htpasswd z bcrypt. Konta innych usług (na przykład
`basic_auth` w `caddy`) zakładaj ich własnymi narzędziami.

## 6. Czego plik nie obsługuje

- Program nie usuwa kont. Usunięcie to ręczna edycja pliku: wiersz konta usuwa się, a plik zapisuje z prawami 0600.
- Nie ma w nim ról ani uprawnień. Uprawnienia do kolekcji ustala plik reguł Radicale (skill `radicale`).
- Nie sprawdza siły hasła; politykę haseł wprowadza się wcześniej, przy generowaniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radicale-haslo` · danaco-id-0331 · plik `references/format-i-bezpieczenstwo.md`
