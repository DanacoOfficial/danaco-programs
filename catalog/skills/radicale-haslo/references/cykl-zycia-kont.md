---
skill: radicale-haslo
danaco-id: danaco-id-0331
program: radicale-haslo
plik: references/cykl-zycia-kont.md
temat: "Cykl życia kont Radicale: zakładanie, zmiana hasła, wygaszanie, audyt pliku kont, generowanie i przekazywanie haseł"
---

# Cykl życia kont Radicale

## Kiedy czytać ten plik

Czytaj go, gdy zakładasz konta dla całego zespołu, zmieniasz hasła, wygaszasz konto po odejściu osoby, sprawdzasz plik
kont przed oddaniem usługi klientowi albo musisz przekazać hasła użytkownikom bez ujawniania ich w historii i logach.
Procedury korzystają ze skryptów paczki: `dodaj-konta.sh`, `losowe-haslo.sh`, `usun-konto.sh` i `audyt-kont.sh`.

## Spis treści

1. Zakładanie kont
2. Generowanie haseł
3. Zmiana hasła
4. Wygaszanie konta
5. Audyt pliku kont
6. Przekazywanie haseł
7. Co zapisać w raporcie

## 1. Zakładanie kont

- Pojedyncze konto: `printf '%s\n' "$HASLO" | radicale-haslo LOGIN users`, wynik `dodano konto LOGIN w users`.
- Wiele kont: `bash scripts/dodaj-konta.sh loginy.txt KATALOG` generuje hasła losowo, zapisuje je w `hasla/LOGIN` z
  prawami 0600 i zakłada konta w `KATALOG/users`. Dozwolone znaki loginu: litery, cyfry, kropka, podkreślenie i
  myślnik; inny znak kończy pracę kodem 2, zanim cokolwiek zostanie zapisane dla tego loginu.
- Login to także nazwa przestrzeni w Radicale (`/LOGIN/`), więc wybieraj loginy krótkie, bez spacji i bez znaków
  wymagających kodowania w adresie.

## 2. Generowanie haseł

`bash scripts/losowe-haslo.sh [DLUGOSC]` wypisuje hasło z liter i cyfr, domyślnie 24 znaki, najmniej 12. Hasło pochodzi z
`/dev/urandom`. Kieruj je do pliku z prawami 0600 (`umask 077`) albo przez potok do `radicale-haslo`. Nie wpisuj hasła w
argumentach i nie zapisuj w logach.

## 3. Zmiana hasła

1. Zapisz nowe hasło w pliku 0600 albo zmiennej z menedżera sekretów.
2. `radicale-haslo LOGIN users < plik`. Komunikat: `zmieniono konto LOGIN w users`.
3. Uruchom `bash scripts/audyt-kont.sh users`: nadal jedno konto na login, brak duplikatów.
4. Jeśli serwer działa z `--auth-cache-logins True`, zrestartuj go, żeby zapomniał stare udane logowanie.
5. Przekaż nowe hasło osobnym kanałem.

## 4. Wygaszanie konta

`radicale-haslo` nie usuwa kont. Do usunięcia wiersza służy `bash scripts/usun-konto.sh users LOGIN`. Skrypt zapisuje nową
treść w pliku tymczasowym z prawami 0600 w tym samym katalogu i zastępuje oryginał jednym przeniesieniem, więc plik nigdy
nie jest niekompletny. Kod wyjścia 3 oznacza, że konta nie ma.

Usunięcie konta z pliku zamyka logowanie, ale nie usuwa danych: kalendarze i kontakty użytkownika zostają w katalogu
magazynu Radicale (`dane/collection-root/LOGIN/`). Co z nimi zrobić (przekazać, zachować, usunąć), ustala właściciel
usługi; usunięcie danych jest operacją nieodwracalną i wymaga jego polecenia.

## 5. Audyt pliku kont

`bash scripts/audyt-kont.sh users` wypisuje `kont=N niepoprawnych=M duplikatow=D prawa=P` i kończy się kodem 0 tylko
wtedy, gdy każdy wiersz ma postać `login:` i skrót bcrypt, loginy się nie powtarzają, a prawa pliku to 600. Skrypt
wypisuje wyłącznie liczby, nigdy skróty ani hasła. Uruchamiaj go po każdej zmianie pliku i przed oddaniem usługi.

## 6. Przekazywanie haseł

- Hasło użytkownika przekazuj kanałem innym niż adres serwera i login (menedżer haseł, `keepassxc-cli`).
- Pliki `hasla/LOGIN` po przekazaniu usuń; nie zostawiaj ich w projekcie ani w repozytorium.
- Nie wysyłaj haseł wiadomościami razem z adresem usługi.
- Poproś użytkownika o zmianę hasła, jeśli ma taką możliwość w polityce klienta (zmianę wykonuje wtedy osoba
  zarządzająca kontami).

## 7. Co zapisać w raporcie

Zapisz: listę loginów założonych, zmienionych i usuniętych, datę i wynik audytu (`kont`, `niepoprawnych`, `duplikatow`,
`prawa`) oraz sposób przekazania haseł. Nie zapisuj haseł ani skrótów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radicale-haslo` · danaco-id-0331 · plik `references/cykl-zycia-kont.md`
