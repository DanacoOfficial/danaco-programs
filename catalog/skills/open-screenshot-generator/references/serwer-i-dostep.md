---
skill: open-screenshot-generator
danaco-id: danaco-id-0943
program: open-screenshot-generator
plik: references/serwer-i-dostep.md
temat: "Serwer edytora: wybór portu, uruchomienie w tle, dostęp człowieka przez tunel SSH, zatrzymanie i diagnostyka zajętego portu"
---

# Serwer edytora: port, dostęp, zatrzymanie

## Kiedy czytać ten plik

Czytaj ten plik, gdy uruchamiasz `open-screenshot-generator` na wybranym porcie, gdy człowiek ma otworzyć edytor
z innego komputera niż serwer, gdy serwer ma działać dłużej niż jedno polecenie agenta, gdy port jest
zajęty albo gdy po zadaniu trzeba mieć pewność, że żaden proces nie został.

## Co dokładnie robi polecenie

`open-screenshot-generator [port]` serwuje pliki statyczne edytora spod ścieżki
`/danaco-nexus/danaco-programs/web/open-screenshot-generator/program/strona/`. Wpis rejestru podaje trzy fakty,
na których opiera się reszta tego pliku:

- port jest pierwszym argumentem, a domyślny to 9002;
- serwer nasłuchuje wyłącznie na adresie 127.0.0.1, czyli nie jest widoczny z sieci;
- zatrzymuje go Ctrl+C, czyli zwykły sygnał przerwania procesu.

Praktycznie potwierdzone wywołanie z rejestru: `open-screenshot-generator 20820` zwróciło kod HTTP 200 dla strony
głównej, a serwerem był `caddy` w trybie `file-server`. Z tego wynika, że to zwykły serwer plików
statycznych: nie ma bazy danych, nie ma stanu po stronie serwera i nie ma kont. Cały stan projektu
znajduje się w przeglądarce człowieka (patrz `references/praca-z-czlowiekiem.md`).

## Wybór portu

Domyślny port 9002 jest wygodny dla człowieka, ale w zadaniach agenta bywa zajęty przez poprzednią
sesję. Reguły wyboru:

1. Gdy człowiek ma wejść do edytora i zależy mu na stałym adresie, użyj 9002, jeśli jest wolny,
   i wpisz go w raporcie.
2. Gdy serwer jest tylko do kontroli (kod 200, podgląd), wybierz losowy wolny port z wysokiego
   zakresu, tak jak robi to skrypt `$SKILL_DIR/scripts/uruchom-serwer.sh` (zakres 20000–39999). Dzięki temu równoległe
   zadania nie wchodzą sobie w drogę.
3. Nie używaj portów poniżej 1024 i portów, na których działają usługi serwera. Sprawdź listę
   nasłuchujących gniazd, zanim wybierzesz port ręcznie (sekcja o diagnostyce niżej).

Sprawdzenie, czy port jest wolny, bez żadnego dodatkowego programu, robi sama powłoka bash:

```bash
port_wolny() { ! (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
port_wolny 9002 && echo wolny || echo zajety
```

Funkcja próbuje otworzyć połączenie TCP do wskazanego portu na pętli zwrotnej. Powodzenie połączenia
znaczy, że ktoś już tam nasłuchuje. Ta metoda nie wymaga uprawnień administratora.

## Uruchomienie w tle

Serwer pracuje do przerwania, więc w zadaniu agenta musi działać w tle. Skrypt
`$SKILL_DIR/scripts/uruchom-serwer.sh` robi to w ten sposób:

1. wybiera port (podany jako argument albo losowy wolny);
2. uruchamia `setsid open-screenshot-generator "$port"` w tle z wyjściem skierowanym do `/dev/null`;
3. co pół sekundy, najwyżej przez 20 sekund, odpytuje `http://127.0.0.1:<port>/`;
4. po pierwszej odpowiedzi wypisuje dwa wiersze `SERWER_PORT=` i `SERWER_PID=`;
5. gdy odpowiedzi nie ma, zatrzymuje proces i kończy się kodem 1.

Dlaczego `setsid`: proces w osobnej sesji ma własną grupę procesów, więc zatrzymanie grupy
(`kill -TERM -- -<pid>`) zabija także procesy potomne, gdyby polecenie uruchamiało serwer przez
dodatkowy proces. Dlaczego wyjście do `/dev/null`: skrypt wywołany w podstawieniu `$(...)` czeka na
zamknięcie wszystkich końców potoku, a serwer, który trzymałby go otwartego, zawiesiłby wywołujące
polecenie.

Użycie w skrypcie agenta:

```bash
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
echo "edytor: http://127.0.0.1:$SERWER_PORT/ (proces $SERWER_PID)"
```

Gdy chcesz konkretny port, podaj go jako argument: `bash "$SKILL_DIR/scripts/uruchom-serwer.sh" 9002`.
Jeśli port jest zajęty, skrypt kończy się kodem 1 i komunikatem o zajętym porcie, zamiast po cichu
odpytać obcy serwer.

## Dostęp człowieka z innego komputera

Skoro serwer słucha tylko na 127.0.0.1, człowiek z własnego komputera nie otworzy adresu serwera
wprost. Rozwiązaniem jest tunel SSH, który przekierowuje lokalny port komputera człowieka na port
pętli zwrotnej serwera:

```bash przepis-bez-uruchomienia
# powód: tunel otwiera człowiek z własnego komputera, na serwerze nie ma co sprawdzić
ssh -N -L 9002:127.0.0.1:9002 danaco-official@danaco-nexus
```

Znaczenie elementów:

| Element | Znaczenie |
|---|---|
| `-N` | nie uruchamiaj polecenia na serwerze, tylko trzymaj tunel |
| `-L 9002:127.0.0.1:9002` | port 9002 komputera człowieka kieruj na 127.0.0.1:9002 serwera |
| `danaco-official@danaco-nexus` | konto i nazwa serwera, na którym działa edytor |

Po otwarciu tunelu człowiek wchodzi w przeglądarce na `http://127.0.0.1:9002/`. Zwróć uwagę na dwie
rzeczy, które decydują o tym, czy zobaczy swoją wcześniejszą pracę:

- lokalny port tunelu (pierwsza liczba) może być inny niż port serwera, ale wtedy adres w
  przeglądarce jest inny, a przeglądarka traktuje go jako odrębne miejsce z odrębnymi danymi;
- nazwa hosta w adresie ma znaczenie: `http://localhost:9002/` i `http://127.0.0.1:9002/` to dwa różne
  adresy dla przeglądarki.

Dlatego zawsze podawaj człowiekowi dokładny adres do wpisania i trzymaj się go przy kolejnych
sesjach. Człowiek, który raz zapisał projekt pod jednym adresem, po wejściu pod innym zobaczy pusty
edytor i uzna, że praca zniknęła.

Agent nie otwiera tunelu za człowieka i nie sprawdza go z serwera, bo tunel powstaje po stronie
komputera człowieka. Agent odpowiada za to, żeby serwer działał na ustalonym porcie i żeby człowiek
dostał kompletną komendę.

## Jak długo trzymać serwer

Serwer ma działać tak długo, jak człowiek pracuje w edytorze. Skutki:

- jeśli zadanie agenta kończy się przed końcem pracy człowieka, serwera nie zatrzymuj, a w raporcie
  podaj port, numer procesu i polecenie zatrzymania;
- jeśli serwer był tylko kontrolą działania (kod 200, podgląd), zatrzymaj go na końcu zadania;
- serwer nie ma limitu czasu ani logowania, więc o jego zatrzymaniu decyduje ten, kto go uruchomił.

Zatrzymanie edytora przy otwartej karcie człowieka nie kasuje jego projektu, bo projekt leży w
przeglądarce, ale karta przestaje się odświeżać i pobierać zasoby z serwera, więc dalsza praca w tej
samej karcie może się nie udać do czasu ponownego uruchomienia serwera na tym samym porcie.

## Zatrzymanie i potwierdzenie

Skrypt `$SKILL_DIR/scripts/zatrzymaj-serwer.sh <pid> <port>` robi trzy rzeczy:

1. wysyła TERM do grupy procesów (a gdy to się nie uda, do samego procesu);
2. przez 10 sekund sprawdza próbą HTTP, czy port przestał odpowiadać;
3. jeśli port nadal odpowiada, wyszukuje proces nasłuchujący na porcie poleceniem `ss -ltnpH` i
   wysyła mu TERM.

Na końcu wypisuje `port-zwolniony` albo kończy się kodem 1 i komunikatem o zajętym porcie. Taki
wzorzec (zatrzymaj, odczekaj, sprawdź połączeniem) stosuj dla każdego tymczasowego serwera, nie tylko
dla tego programu: sam kod wyjścia polecenia `kill` mówi tylko, że sygnał wysłano, nie że proces
zniknął.

Ręczne potwierdzenie bez skryptu:

```bash
curl -sS -m 3 -o /dev/null "http://127.0.0.1:9002/"
echo "kod curl: $?"
```

Kod 7 oznacza odrzucone połączenie, czyli port jest wolny. Kod 0 oznacza, że ktoś nadal odpowiada.

## Diagnostyka zajętego portu

Gdy serwer nie startuje na wskazanym porcie albo skrypt zgłasza zajęty port:

1. Sprawdź, kto nasłuchuje: `ss -ltnp "sport = :9002"`. Bez uprawnień administratora widać tylko
   procesy własnego konta; pusta kolumna procesu znaczy, że port zajmuje inne konto.
2. Jeśli to poprzednia sesja `open-screenshot-generator` tego samego konta, zatrzymaj ją przez numer procesu z
   kolumny `users:`, ale tylko wtedy, gdy to na pewno Twój proces z tego zadania. Cudzego serwera
   nie zatrzymuj: wybierz inny port.
3. Jeśli port zajmuje obca usługa, nie próbuj jej odzyskać. Użyj innego portu i podaj go w
   raporcie.
4. Gdy serwer wystartował, a strona się nie ładuje, sprawdź kod HTTP i treść odpowiedzi
   (`curl -sSI http://127.0.0.1:<port>/`), zanim zaczniesz podejrzewać program.

Programy katalogu mają status „działa” w rejestrze i nie diagnozuje się ich z własnej inicjatywy.
Zajęty port to problem środowiska zadania, nie usterka edytora.

## Czego ten serwer nie robi

- nie wymaga logowania ani nie ma kont, więc każdy, kto ma dostęp do portu pętli zwrotnej serwera,
  widzi edytor; granicą dostępu jest konto na serwerze i tunel SSH;
- nie zapisuje projektów na serwerze, więc kopii pracy człowieka po stronie serwera nie ma;
- nie przyjmuje poleceń od agenta poza ładowaniem strony; nie ma interfejsu wiersza poleceń do
  dodawania zrzutów ani eksportu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `open-screenshot-generator` · danaco-id-0943 · plik `references/serwer-i-dostep.md`
