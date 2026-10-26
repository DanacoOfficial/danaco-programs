---
skill: joern
danaco-id: danaco-id-0066
program: joern
plik: references/serwer-rest.md
temat: "Joern jako serwer REST: uruchomienie, POST /query, GET /result, odpytywanie ze skryptu, zatrzymanie"
---

# Joern jako serwer REST

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zadawać wiele zapytań do Joern z programu albo z potoku CI bez
uruchamiania nowego procesu JVM dla każdego zapytania. Opisuje cykl zapytanie, identyfikator,
wynik oraz skrypt paczki, który go wykonuje.

## Spis treści

1. Po co serwer
2. Uruchomienie
3. Cykl zapytania
4. Skrypt zapytanie-rest.py
5. Kody HTTP i błędy
6. Zatrzymanie i porządek
7. Bezpieczeństwo

## 1. Po co serwer

Każde uruchomienie `joern` lub `joern-scan` kosztuje kilkanaście sekund startu JVM,
niezależnie od rozmiaru analizowanego kodu. Serwer REST uruchomiony raz obsługuje kolejne
zapytania bez tego narzutu. Ma sens, gdy zapytań jest wiele albo gdy wywołują je różne etapy
potoku.

## 2. Uruchomienie

```
joern --server --server-host 127.0.0.1 --server-port 14150 < /dev/null &
SERWER=$!
```

- `--server` włącza tryb REST, `--server-host` i `--server-port` ustalają adres.
- Nasłuch tylko na `127.0.0.1`; port wybierz jawnie i sprawdź, że jest wolny.
- `< /dev/null` zapobiega czekaniu na wejście interaktywne.
- Zapisz PID (`$!`), bo zatrzymujesz serwer po PID.
- Serwer potrzebuje kilkunastu sekund na start; zapytanie wysłane za wcześnie zakończy się
  błędem połączenia. Skrypt paczki powtarza próbę wyniku, ale nie zastępuje czekania na start.

## 3. Cykl zapytania

API jest asynchroniczne:

1. `POST /query` z treścią `{"query": "1+1"}` zwraca natychmiast `{"success":true,"uuid":"..."}`.
   Zwracany jest tylko identyfikator, nie wynik.
2. `GET /result/<uuid>` zwraca wynik: `{"success":true,"uuid":"...","stdout":"...val res0: Int = 2\n"}`.
   Wynik zapytania `1+1` to wiersz `val resN: Int = 2` w polu `stdout` (numer N zależy od liczby wcześniejszych wyrażeń, z kodami kolorów ANSI).
3. `GET /query` (bez POST) zwraca kod HTTP 405 (Method Not Allowed).

Przykład z `curl`:

```
curl -X POST http://127.0.0.1:14150/query -d '{"query": "1+1"}'
curl http://127.0.0.1:14150/result/<uuid>
```

## 4. Skrypt zapytanie-rest.py

```
python3 $SKILL_DIR/scripts/zapytanie-rest.py "1+1" --port 14150
```

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `zapytanie` | wymagane | zapytanie w Scali |
| `--port` | `14150` | port serwera na `127.0.0.1` |
| `--limit` | `60` | czas oczekiwania na wynik w sekundach |

Skrypt wysyła zapytanie, pobiera `uuid`, powtarza `GET /result/<uuid>` co pół sekundy do
upływu limitu i wypisuje pole `stdout`. Brak wyniku w limicie kończy się kodem 1 i komunikatem
`BŁĄD: brak wyniku w limicie czasu`.

## 5. Kody HTTP i błędy

| Sytuacja | Objaw | Co zrobić |
|---|---|---|
| serwer jeszcze nie wstał | błąd połączenia | poczekaj kilka sekund i ponów |
| `GET /query` | HTTP 405 | użyj `POST /query` |
| wynik nie jest gotowy | odpowiedź bez `stdout` | ponów `GET /result/<uuid>` |
| zapytanie błędne | komunikat błędu Scali w odpowiedzi | popraw zapytanie |
| port zajęty | serwer się nie uruchamia | wybierz inny port |

## 6. Zatrzymanie i porządek

```
kill $SERWER; wait $SERWER 2>/dev/null
ss -ltn | grep -c ':14150 '
```

Ostatnie polecenie powinno wypisać `0`. Zatrzymuj po PID. Nie używaj `pkill -f` ani `pgrep -f`
ze wzorcem z wiersza poleceń: trafiają także we własną powłokę. Serwer zakłada katalog
`workspace/` w katalogu uruchomienia, więc uruchamiaj go w katalogu projektu albo w `$TMPDIR`.

## 7. Bezpieczeństwo

Serwer wykonuje dowolny kod Scali przesłany w zapytaniu. Dlatego nasłuchuje wyłącznie na
`127.0.0.1`, jest uruchamiany na czas pracy i nie jest wystawiany do sieci. Nie przesyłaj do
niego zapytań z niezaufanego źródła.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern` · danaco-id-0066 · plik `references/serwer-rest.md`
