---
skill: kill
danaco-id: danaco-id-0290
program: kill
plik: references/zatrzymywanie-na-wspolnym-serwerze.md
temat: "Bezpieczne zatrzymywanie procesów po PID, pułapki pkill -f, stan D, plik PID, timeout, zombie i procesy zapomniane po próbach"
---

# Zatrzymywanie procesów na wspólnym serwerze

## Kiedy czytać ten plik

Czytaj go, gdy po próbie zostaje serwer testowy w tle, gdy proces nie kończy się po `kill`, gdy kusi cię `pkill -f`, gdy
trzeba przeładować konfigurację usługi sygnałem HUP albo gdy porządkujesz procesy po pracy. Opis sygnałów i kodów
wyjścia jest w `references/sygnaly-i-kody-wyjscia.md`.

## Zasada naczelna: zatrzymuj po PID

Proces, który uruchomiłeś w tle, ma numer w zmiennej `$!`. Zapisz go od razu i zatrzymuj po nim:

```bash
serwer --port 16010 & PID=$!
kill "$PID"
for i in $(seq 50); do kill -0 "$PID" 2>/dev/null || break; sleep 0.1; done
kill -0 "$PID" 2>/dev/null && { echo "nie reaguje na TERM, wysyłam KILL"; kill -9 "$PID"; }
wait "$PID" 2>/dev/null
```

Skrypt `scripts/zatrzymaj-proces.sh PID [LIMIT]` wykonuje te kroki: TERM, oczekiwanie, KILL po przekroczeniu limitu.
Polecenie `wait` zbiera kod wyjścia i nie zostawia zombie.

## Dlaczego nie pkill -f

`pkill -f wzorzec` dopasowuje do pełnego wiersza poleceń każdego procesu użytkownika, także własnej powłoki, której
wiersz zawiera ten sam tekst, i cudzych procesów o podobnej nazwie. Na wspólnym serwerze oznacza to zabicie sesji
albo cudzej instancji usługi. `pkill -x` nie dopasuje nazw dłuższych niż 15 znaków. Zasady:

1. Zapisuj PID przy starcie (`$!`) i zatrzymuj po nim.
2. Usługę z plikiem PID zatrzymuj poleceniem `kill "$(cat plik.pid)"`.
3. Jeśli musisz znaleźć proces po nazwie, wypisz go najpierw poleceniem `ps` i sprawdź właściciela oraz wiersz
   poleceń, a dopiero potem użyj PID.

## Procesy, które nie kończą się po KILL

Proces w stanie `D` (czeka nieprzerywalnie na dysk, NFS lub FUSE) nie reaguje na żaden sygnał, dopóki operacja
wejścia-wyjścia się nie zakończy. Stan i funkcję jądra, na której proces czeka, pokazuje:

```bash
ps -o pid,stat,wchan:30 -p PID
```

Takiego procesu nie da się "zabić mocniej"; trzeba usunąć przyczynę (odmontować zasób, naprawić dysk) lub czekać.

## Zombie

Stan `Z` oznacza proces zakończony, którego rodzic nie zrobił `wait`. Zombie nie zajmuje pamięci i przeszkadza
dopiero wtedy, gdy jest ich tysiące. Zabić trzeba rodzica (lub poczekać na jego zakończenie). Listę zombie wypisuje:

```bash
ps -eo stat,pid,ppid,cmd | awk '$1 ~ /^Z/'
```

## Przeładowanie konfiguracji sygnałem HUP

Wiele usług przeładowuje konfigurację po sygnale `HUP`: `kill -HUP PID`. Zasady:

1. Sprawdź w dokumentacji usługi, że obsługuje HUP; proces bez obsługi kończy się po tym sygnale.
2. Przeładowuj tylko własną usługę (instancja per projekt). Usług produkcyjnych serwera nie ruszasz.
3. Po przeładowaniu sprawdź dziennik i działanie usługi.

## Ograniczanie czasu poleceń

Zamiast ręcznego zabijania użyj `timeout`:

```bash
timeout 3 sleep 10; echo $?        # 124 oznacza przekroczenie czasu
timeout -k 5 300 program ...       # po 300 s TERM, po kolejnych 5 s KILL
```

W skrypcie czekającym na gotowość serwera zamiast stałego `sleep` odpytuj w pętli z limitem:
`for i in $(seq 50); do curl -sf http://127.0.0.1:16010/ && break; sleep 0.2; done`.

## Zapomniane procesy po próbach

Serwery testowe pozostawione po zakończonych próbach znajdziesz po długim czasie życia:

```bash
ps -o pid,etime,cmd -u "$USER" | grep -E 'postgres|node|python -m http'
```

Długi `etime` wskazuje procesy zapomniane. Zatrzymaj tylko własne, które sam uruchomiłeś. Procesy innych kont i usług
serwera zgłoś w raporcie, nie zatrzymuj.

## Zasady dla zleceń

1. Nie zatrzymuj procesów usług produkcyjnych serwera; to decyzja Operatora.
2. Nie zatrzymuj procesów innych kont ani zadań w tle bez wyraźnego polecenia właściciela.
3. Po pracy zatrzymaj wszystkie serwery i procesy, które sam uruchomiłeś, i potwierdź to poleceniem `ps`.
4. Zapisz w raporcie, co zatrzymano, jakim sygnałem i jaki był kod wyjścia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kill` · danaco-id-0290 · plik `references/zatrzymywanie-na-wspolnym-serwerze.md`
