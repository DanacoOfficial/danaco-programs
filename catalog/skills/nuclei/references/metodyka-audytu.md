---
skill: nuclei
danaco-id: danaco-id-0076
program: nuclei
plik: references/metodyka-audytu.md
temat: "Metodyka audytu z nuclei: zakres i zgoda, aplikacje SPA i miękkie 404, tempo skanu, ocena trafień, raport"
---

# Metodyka audytu z nuclei

## Kiedy czytać ten plik

Czytaj go przed skanem witryny klienta, gdy wynik zawiera podejrzanie dużo trafień, gdy trzeba ustalić
tempo i zakres skanu albo gdy przygotowujesz raport z audytu. Składnię szablonów opisuje
`references/szablony-i-matchery.md`, a opcje wiersza poleceń `references/opcje-i-konfiguracja.md`.

## Zakres i zgoda

`nuclei` wysyła prawdziwe żądania do działającej usługi. Skanuj wyłącznie własne zasoby albo zasoby
klienta w ramach uzgodnionego zlecenia, za pisemną zgodą właściciela. Skan cudzych hostów bez
upoważnienia jest niedozwolony w większości jurysdykcji niezależnie od intencji.

Zakres ustal na piśmie przed skanem:

1. lista hostów (plik podany opcją `-l zakres.txt`),
2. okno czasowe skanu, poza godzinami szczytu,
3. kontakt na wypadek problemu po stronie klienta,
4. dopuszczalne tempo (patrz niżej).

Cel spoza zakresu zatrzymuje skan; nie rozszerzaj listy hostów na własną rękę.

## Fałszywe trafienia na aplikacjach SPA i miękkich 404

Wiele współczesnych stron (React, Vue, sklepy, Next.js) zwraca kod 200 i tę samą stronę HTML dla każdej
ścieżki. Szablon, który dopasowuje sam kod statusu, jest wtedy bezwartościowy. Pomiar na celu `spa`
(`scripts/cel-probny.py`): kod 200 i HTML wszędzie, prawdziwy sekret tylko pod `/.env-prawdziwy`.

| Szablon | Matchery | Trafienia | Prawdziwe |
|---|---|---|---|
| `assets/naiwny-status.yaml` | `status: [200]` na `/.env`, `/backup.sql`, `/.git/config` | 3 | 0 |
| `assets/env-odsloniety.yaml` | status 200 i regex treści `(?m)^(APP_KEY\|DB_PASSWORD\|SECRET_KEY)=` i `negative` na `text/html` w nagłówku, `matchers-condition: and` | 1 | 1 |

Zasady dobrego szablonu:

1. Dopasowuj treść charakterystyczną dla znaleziska (składnię pliku `.env`, nagłówek `[core]` w
   `.git/config`, `CREATE TABLE` w zrzucie SQL), a nie sam status.
2. Dodaj matcher negatywny na typową odpowiedź-wypełniacz, na przykład HTML strony głównej.
3. Przed skanem sprawdź cel ręcznie: `curl -s -o /dev/null -w '%{http_code}' https://cel/losowa-sciezka-xyz`.
   Kod 200 oznacza miękkie 404 i konieczność matcherów treści.
4. Testuj każdy nowy szablon na celu pozytywnym i negatywnym.

## Tempo i obciążenie celu

Domyślne tempo to 150 żądań na sekundę. Pomiar: 90 żądań (30 celów po 3 ścieżki) bez limitu trwało 3,3 s,
a z limitem `-rl 10` 8,5 s, czyli około 10,6 żądania na sekundę, więc limit działa.

Zalecenia dla produkcji klienta:

| Parametr | Wartość | Po co |
|---|---|---|
| `-rl` | 10 do 50 | limit żądań na sekundę, żeby nie przeciążyć celu |
| `-c` | 5 | liczba współbieżnych szablonów |
| `-timeout` | 10 | limit czasu pojedynczego żądania w sekundach |
| `-severity` | zawężone | tylko potrzebne poziomy, np. `high,critical` |

Skan uzgodnij z klientem i uruchamiaj poza godzinami szczytu. Opcja `-v` wypisuje „Started metrics server
at localhost:9092”; port spoza puli zadania nie jest dozwolony, więc przy `-v` ustaw `-mp PORT_Z_PULI`.

## Ocena trafień

1. Każde trafienie zweryfikuj ręcznie (`curl` na adres z pola `matched-at`) przed wpisaniem do raportu.
2. Waga z szablonu to punkt wyjścia. Ostateczną ustala kontekst: odsłonięty `.env` z kluczem produkcyjnym
   jest krytyczny niezależnie od `severity` w szablonie.
3. Kod wyjścia `nuclei` wynosi 0 bez względu na liczbę trafień, więc wynik czytaj z `-jsonl` albo z liczby
   linii trafień, a nie z kodu.
4. Brak trafień nie jest dowodem braku podatności. Znaczy tylko, że użyte szablony ich nie znalazły.

## Raport

Raport z audytu zawiera dla każdego znaleziska:

| Pole | Treść |
|---|---|
| Znalezisko | nazwa i identyfikator szablonu |
| Dowód | żądanie i fragment odpowiedzi, bez pełnych sekretów |
| Wpływ | co może zrobić atakujący |
| Zalecenie | konkretna zmiana konfiguracji |
| Termin | data ponownego testu |

Sekrety znalezione w odpowiedziach maskuj w raporcie (pierwsze znaki i długość). Pełna wartość nie powinna
trafić do dokumentu, który ktoś prześle dalej.

## Integracja z potokiem wdrożeniowym

Własny zestaw szablonów można uruchamiać na środowisku staging przed wypchnięciem na produkcję jako kontrolę
jakości. Ponieważ kod wyjścia nie koduje liczby trafień, kontrola musi czytać wynik `-jsonl` i sama podjąć
decyzję, na przykład zatrzymać wdrożenie przy dowolnym trafieniu o wadze `high` lub `critical`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nuclei` · danaco-id-0076 · plik `references/metodyka-audytu.md`
