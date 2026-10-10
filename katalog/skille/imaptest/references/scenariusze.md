---
skill: imaptest
danaco-id: danaco-id-1266
program: imaptest
plik: references/scenariusze.md
temat: "Parametry obciążenia, stany sesji i odczyt wyników imaptest"
---

## Kiedy czytać ten plik

Gdy dobierasz parametry przebiegu, szukasz przyczyny braku wykonań któregoś polecenia albo budujesz test regresji serwera.

## Parametry, które zmieniają wynik

| Parametr | Skutek |
|---|---|
| `clients=N`, `users=M` | liczba równoległych połączeń i liczba skrzynek; więcej klientów na mniej skrzynek wymusza współbieżność na tej samej skrzynce |
| `secs=S` | czas przebiegu; do regresji 30 s, do szukania wyścigów 300 s |
| `mbox=plik` | źródło wiadomości do APPEND; większe wiadomości (`--linie 500`) sprawdzają strumieniowanie |
| `ssl` albo `ssl=any-cert` | ta sama sesja przez TLS |
| `mech=…` | mechanizm uwierzytelnienia zamiast LOGIN |
| `delete=…`, `expunge=…` | udział poleceń usuwania i EXPUNGE w losowych sesjach |

Pełna lista: `imaptest -h`.

## Odczyt tabeli

Pierwszy wiersz tabeli to procent sesji, w których polecenie wystąpiło; drugi procent poleceń zakończonych odpowiedzią OK; trzeci liczba wykonań.
Polecenie z zerem wykonań albo z odpowiedziami NO/BAD przy poprawnych argumentach wskazuje funkcję, której serwer nie obsługuje lub obsługuje błędnie.

## Pętla pracy nad serwerem

1. Baza: przebieg na Dovecot (`serwer-referencyjny.sh`) z tymi samymi parametrami.
2. Przebieg na własnym serwerze; różnice w kolumnach to lista rzeczy do naprawy.
3. Pojedynczą rozbieżność odtwórz ręcznie sesją IMAP i porównaj z sekcją RFC 9051 (`dokumentacja-offline`).
4. Po poprawce powtórz oba przebiegi i zapisz wynik w katalogu projektu jako bazę regresji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `imaptest` · danaco-id-1266 · plik `references/scenariusze.md`
