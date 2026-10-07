---
name: kill
description: "kill (procps-ng 4.0.4; w bashu zwykle polecenie wbudowane): wysyła sygnał do procesu po PID; domyślnie TERM, HUP przeładowuje konfigurację, INT przerywa, KILL (opcja 9) tylko w ostateczności, a opcja l wypisuje sygnały. OBOWIĄZKOWO użyj, gdy trzeba zatrzymać własny proces zawieszony w tle, uruchomiony przez siebie serwer testowy, przeładować konfigurację własnej usługi albo sprawdzić numer i nazwę sygnału. Konto admin sygnalizuje tylko własne procesy; usług produkcyjnych nie zatrzymuj, bo to decyzja Operatora. Zatrzymuj po PID z dolara wykrzyknik, nigdy przez pkill z opcją f, i zawsze najpierw TERM, a KILL dopiero po odczekaniu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program kill (procps-ng, util-linux, polecenie wbudowane powłoki): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0290
  program: kill
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# kill

Skill opisuje polecenie `kill` (procps-ng 4.0.4, plik `/usr/bin/kill`; w powłoce bash zwykle działa polecenie wbudowane o tej
samej nazwie). Polecenie wysyła sygnał do procesu o podanym numerze PID.

## Do czego służy

`kill` nie "zabija" w ścisłym sensie, tylko wysyła sygnał. Co proces z nim zrobi, zależy od sygnału i od tego, czy
proces go obsługuje. Najważniejsze zastosowania:

- zatrzymanie własnego procesu zawieszonego w tle (`kill PID`, domyślnie sygnał TERM),
- zatrzymanie serwera testowego uruchomionego w trakcie próby,
- przeładowanie konfiguracji własnej usługi (`kill -HUP PID`),
- wymuszone zakończenie procesu, który nie reaguje na TERM (`kill -KILL PID`), w ostateczności,
- sprawdzenie, czy proces istnieje (`kill -0 PID`),
- wypisanie nazw i numerów sygnałów (`kill -l`).

Pomiar: `sleep 100 & kill -TERM $!; wait $!` zwrócił kod 143 (zakończony sygnałem TERM) na kontach admin i agent.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| zatrzymanie własnego procesu po PID | `kill` | najpierw TERM |
| przeładowanie konfiguracji własnej usługi | `kill -HUP` | tylko gdy usługa obsługuje HUP |
| lista sygnałów | `kill -l` | w skryptach podawaj nazwy |
| sprawdzenie, czy proces żyje | `kill -0` | niczego nie wysyła |
| znalezienie PID i właściciela procesu | `ps`, `top` | przed wysłaniem sygnału |
| kto trzyma plik lub port | `lsof`, `ss` | przed zatrzymaniem |
| ograniczenie czasu polecenia | `timeout` | zamiast ręcznego zabijania |
| zatrzymanie usługi produkcyjnej | Operator | wykonawca zlecenia tego nie robi |
| zatrzymanie usługi systemd | `systemctl` | poza zakresem tego skilla |

Zasada rozstrzygania: `kill` wysyła sygnał do procesu, który znasz po PID i do którego masz prawo. Jeśli procesu nie
znasz, najpierw go zidentyfikuj poleceniem `ps`. Jeśli nie jest twój, nie sygnalizuj go.

### Czego kill nie robi

- Nie czeka na zakończenie procesu. Wraca od razu; trzeba poczekać (`kill -0` w pętli albo `wait`).
- Nie sprząta po procesie. Po KILL zostają pliki blokad, gniazda i niezapisane dane.
- Nie zatrzymuje procesu w stanie `D` (czeka na dysk), dopóki operacja nie zakończy się.
- Nie wolno nim zatrzymywać usług produkcyjnych ani procesów cudzych kont.
- Nie wyszukuje po nazwie; służy do tego `pkill`, którego nie używaj z opcją `-f` na wspólnym serwerze.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `kill` (wbudowane w bash) oraz `/usr/bin/kill` |
| Wersja pliku | procps-ng 4.0.4 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `/usr/bin/kill -l TERM` zwraca `15` |
| Pokrewne | `ps`, `top`, `lsof`, `timeout`, `wait` |

Konto `admin` sygnalizuje tylko własne procesy. Dla cudzych procesów zwykłe konto dostaje odmowę (`Operation not
permitted`), a używanie `sudo` do sygnalizowania cudzych procesów wymaga wyraźnego polecenia właściciela.

## Zasady uruchamiania

1. **Zatrzymuj po PID z `$!`.** Zapisz numer przy uruchomieniu procesu w tle (`PID=$!`) i używaj go.
2. **Nigdy `pkill -f` ani `pgrep -f` do zatrzymywania.** Wzorzec pasuje do własnej powłoki i cudzych procesów.
3. **Najpierw TERM, potem czekanie, KILL na końcu.** KILL nie pozwala procesowi posprzątać.
4. **Sygnał nazwą.** W skryptach pisz `-TERM`, `-HUP`, `-KILL`, bo `kill -l` w powłoce i w `/usr/bin/kill` wypisuje inaczej.
5. **Sprawdź zakończenie.** `kill` wraca od razu; odczekaj pętlą z `kill -0` i zbierz kod przez `wait`.
6. **Tylko własne procesy.** Procesy innych kont i usług serwera zgłoś w raporcie, nie zatrzymuj.
7. **Po pracy posprzątaj.** Zatrzymaj wszystko, co uruchomiłeś, i potwierdź poleceniem `ps`.
8. **Opisz w raporcie.** Co zatrzymano, jakim sygnałem i jaki był kod wyjścia.

## Najważniejsze sygnały

| Sygnał | Numer | Zastosowanie |
|---|---|---|
| `TERM` | 15 | uprzejme zakończenie; domyślny |
| `HUP` | 1 | przeładowanie konfiguracji usługi, która to obsługuje |
| `INT` | 2 | odpowiednik Ctrl+C |
| `KILL` | 9 | natychmiastowe zakończenie, w ostateczności |
| `0` | 0 | sprawdzenie istnienia procesu |

Kody wyjścia procesu zakończonego sygnałem to 128 plus numer sygnału: 143 dla TERM, 137 dla KILL, 129 dla HUP,
130 dla INT. Pełny opis: `references/sygnaly-i-kody-wyjscia.md`.

## Wywołanie wzorcowe

```bash
usluga --port 16010 & PID=$!
kill -TERM "$PID"
wait "$PID" 2>/dev/null
```

Skrypt `scripts/zatrzymaj-proces.sh PID [LIMIT]` wykonuje pełne zatrzymanie: TERM, oczekiwanie do limitu i KILL, jeśli
proces nie reaguje.

## Przepisy

Przepisy uruchamiane startują własne, krótkotrwałe procesy (`sleep`) i zatrzymują tylko je. Nie dotykają żadnych
cudzych procesów.

### Przepis 1: numer sygnału TERM

```bash przepis
/usr/bin/kill -l TERM
# oczekiwane: 15
```

### Przepis 2: kod wyjścia po sygnale TERM

```bash przepis
sleep 100 & PID=$!
kill -TERM "$PID"
wait "$PID"
echo "kod=$?"
# oczekiwane: kod=143
```

### Przepis 3: kod wyjścia po sygnale KILL

```bash przepis
sleep 100 & PID=$!
kill -KILL "$PID"
wait "$PID"
echo "kod=$?"
# oczekiwane: kod=137
```

### Przepis 4: kod wyjścia po sygnale HUP

Proces `sleep` nie obsługuje HUP, więc kończy się tym sygnałem.

```bash przepis
sleep 100 & PID=$!
kill -HUP "$PID"
wait "$PID"
echo "kod=$?"
# oczekiwane: kod=129
```

### Przepis 5: sprawdzenie istnienia procesu sygnałem 0

```bash przepis
sleep 30 & PID=$!
kill -0 "$PID" && echo zyje
kill "$PID"
wait "$PID" 2>/dev/null
kill -0 "$PID" 2>/dev/null || echo nie-zyje
# oczekiwane: zyje
# oczekiwane: nie-zyje
```

### Przepis 6: komunikat dla nieistniejącego procesu

```bash przepis
sleep 0.1 & PID=$!
wait "$PID"
kill -0 "$PID" 2>&1 | grep -o 'No such process' | sort -u
# oczekiwane: No such process
```

### Przepis 7: zatrzymanie skryptem po sygnale TERM

```bash przepis
sleep 100 & PID=$!
sh "$SKILL_DIR/scripts/zatrzymaj-proces.sh" "$PID" 5
wait "$PID" 2>/dev/null
# oczekiwane: zatrzymany-TERM
```

### Przepis 8: proces ignorujący TERM wymaga KILL

Powłoka z pułapką na TERM nie kończy się po pierwszym sygnale; skrypt po limicie wysyła KILL.

```bash przepis
bash -c 'trap "" TERM; while :; do sleep 1; done' & PID=$!
sleep 0.5
sh "$SKILL_DIR/scripts/zatrzymaj-proces.sh" "$PID" 1
wait "$PID" 2>/dev/null
# oczekiwane: zatrzymany-KILL
```

### Przepis 9: kod wyjścia polecenia timeout

```bash przepis
timeout 1 sleep 5
echo "kod=$?"
# oczekiwane: kod=124
```

### Przepis 10: przeładowanie konfiguracji usługi

```bash przepis-bez-uruchomienia
# powód: wymaga działającej własnej usługi z plikiem PID w katalogu projektu, która obsługuje sygnał HUP
kill -HUP "$(cat usluga.pid)"
```

### Przepis 11: zatrzymanie usługi z plikiem PID

```bash przepis-bez-uruchomienia
# powód: wymaga działającej własnej usługi z plikiem PID w katalogu projektu
sh "$SKILL_DIR/scripts/zatrzymaj-proces.sh" "$(cat usluga.pid)" 10
```

## Scenariusze zleceń

### A. Zatrzymaj serwer testowy po próbie

1. Przy starcie serwera zapisz `PID=$!`.
2. Wykonaj próbę.
3. Zatrzymaj serwer `scripts/zatrzymaj-proces.sh "$PID"`.
4. Sprawdź `ps -p "$PID"`; brak wiersza oznacza zatrzymanie.
5. Zapisz w raporcie sygnał i kod wyjścia.

### B. Proces zawisł w tle

1. Znajdź go poleceniem `ps -o pid,etime,cmd -u "$USER"`; długi `etime` wskazuje zapomniany proces.
2. Sprawdź, że to twój proces i że go uruchomiłeś.
3. Wyślij TERM, odczekaj, w razie braku reakcji KILL.
4. Jeśli proces ma stan `D`, szukaj przyczyny (dysk, NFS, FUSE); sygnał nie pomoże.

### C. Przeładowanie konfiguracji własnej usługi

1. Sprawdź w dokumentacji usługi, że obsługuje HUP.
2. Wyślij `kill -HUP PID`.
3. Sprawdź dziennik i działanie usługi.

### D. Port jest zajęty

1. `ss -ltnp 'sport = :PORT'` pokazuje proces słuchający na porcie.
2. Jeśli to twój proces, zatrzymaj go po PID.
3. Jeśli cudzy lub usługi serwera, zgłoś w raporcie i wybierz inny port.

### E. Czy proces jeszcze żyje

1. `kill -0 PID` zwraca 0, gdy proces istnieje.
2. Zombie (stan `Z`) też przechodzi test; stan sprawdź `ps -o stat= -p PID`.
3. Zombie zbiera rodzic; zatrzymaj rodzica lub poczekaj.

## Diagnoza przed wysłaniem sygnału

Zanim wyślesz sygnał, ustal, czym jest proces i do kogo należy:

| Pytanie | Polecenie |
|---|---|
| kto jest właścicielem i jak długo działa | `ps -o pid,user,etime,cmd -p PID` |
| w jakim jest stanie | `ps -o pid,stat,wchan:30 -p PID` |
| drzewo procesów konta | `ps -o pid,ppid,stat,etime,cmd --forest -u "$USER"` |
| kto trzyma port | `ss -ltnp 'sport = :PORT'` |
| kto trzyma plik | `lsof -nP /sciezka/plik` |
| czy proces to zombie | `ps -eo stat,pid,ppid,cmd` z filtrem po `Z` |

Stany procesów: `R` działa, `S` śpi, `D` czeka nieprzerywalnie na wejście-wyjście, `Z` zombie, `T` zatrzymany. Po
odczycie stanu wybierz działanie: dla `S` i `R` wyślij TERM, dla `D` szukaj przyczyny zasobu, dla `Z` zajmij się
rodzicem, dla `T` wznów sygnałem `CONT` lub zakończ.

## Ilustracja: serwer próbny w skrypcie

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje cykl: start w tle, oczekiwanie na
gotowość z limitem, praca, zatrzymanie po PID.

```bash
serwer-probny --port 16010 > serwer.log 2>&1 & PID=$!
for i in $(seq 50); do curl -sf http://127.0.0.1:16010/ > /dev/null && break; sleep 0.2; done
curl -s http://127.0.0.1:16010/ > wynik.txt
sh "$SKILL_DIR/scripts/zatrzymaj-proces.sh" "$PID" 5
wait "$PID" 2>/dev/null
```

Nazwę `serwer-probny` i port zastąp własnym serwerem z puli zadania. Pętla zamiast stałego `sleep` skraca czas i
działa na wolniejszych maszynach.

## Dobór sygnału do sytuacji

| Sytuacja | Sygnał | Dlaczego |
|---|---|---|
| zwykłe zatrzymanie własnego procesu | `TERM` | proces może posprzątać |
| serwer testowy po próbie | `TERM`, potem `KILL` po limicie | skrypt `zatrzymaj-proces.sh` |
| usługa z obsługą przeładowania konfiguracji | `HUP` | bez restartu |
| program interaktywny na pierwszym planie | `INT` | jak Ctrl+C |
| proces ignorujący TERM | `KILL` po odczekaniu | ostateczność |
| sprawdzenie istnienia procesu | `0` | niczego nie wysyła |
| wstrzymany proces do wznowienia | `CONT` | po sygnale zatrzymania |

Nie używaj sygnałów, których skutków nie znasz, na procesach, których nie rozumiesz. Gdy nie masz pewności, sprawdź
dokumentację programu (sekcja SIGNALS w podręczniku).

## Wskazówki dla skryptów

- Zapisuj PID bezpośrednio po uruchomieniu procesu w tle, nie szukaj go później po nazwie.
- Sygnał podawaj nazwą (`-TERM`), a nie numerem.
- Nie ukrywaj błędów `kill`; odmowa lub brak procesu mają trafić do raportu.
- Po zatrzymaniu wywołaj `wait`, żeby zebrać kod i nie zostawić zombie.
- Pętle oczekiwania zawsze z limitem, żeby skrypt nie wisiał.
- Pułapki `trap` w skryptach uruchamiających procesy w tle ustaw tak, żeby zatrzymywały tylko własne PID.
- Nie używaj `kill -9` jako domyślnego sygnału w żadnym skrypcie.

## Kolejność działań w skrócie

1. Zapisz PID przy uruchomieniu procesu w tle.
2. Wykonaj pracę, przy problemie sprawdź stan procesu.
3. Wyślij TERM i odczekaj w pętli z limitem.
4. Jeśli proces nie reaguje, wyślij KILL.
5. Zbierz kod przez `wait` i sprawdź zwolnienie portu.
6. Zapisz sygnał i kod w raporcie.

## Najczęstsze pułapki

1. **`pkill -f` z tekstem z własnego polecenia.** Dopasowuje własną powłokę i zabija sesję.
2. **KILL jako pierwszy sygnał.** Proces nie sprząta; baza po KILL odtwarza dane przy starcie.
3. **Brak oczekiwania po `kill`.** Polecenie wraca od razu, a port może być jeszcze zajęty.
4. **Nazwa sygnału z `kill -l` w skrypcie.** Format różni się między wbudowanym kill a `/usr/bin/kill`; podawaj nazwę.
5. **Proces w stanie `D`.** Nie reaguje na żaden sygnał.
6. **Zombie.** Nie da się go zabić; zbiera go rodzic.
7. **Cudze procesy.** Zwykłe konto dostaje odmowę, a użycie `sudo` wymaga polecenia właściciela.
8. **Usługi produkcyjne.** Ich zatrzymanie to decyzja Operatora.
9. **Zapomniane serwery po próbach.** Zostają w tle, jeśli PID nie został zapisany.
10. **Oczekiwanie kodu 0 od zatrzymanego procesu.** Po TERM kod to 143.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Operation not permitted` | cudzy proces | nie sygnalizuj; zgłoś w raporcie |
| `No such process` | proces już zakończony lub błędny PID | sprawdź PID, `ps` |
| proces żyje po TERM | ignoruje TERM albo sprząta | odczekaj, potem KILL |
| port nadal zajęty po `kill` | proces jeszcze się kończy lub inny PID | pętla z `kill -0`, `ss -ltnp` |
| sesja zniknęła po `pkill -f` | wzorzec pasował do własnej powłoki | zatrzymuj po PID |
| `kill -l` wypisuje inaczej | wbudowane kill a `/usr/bin/kill` | podawaj nazwę sygnału |
| skrypt kończy się kodem 143 | proces zatrzymany TERM | traktuj 143 jako poprawne zatrzymanie |
| baza odtwarza dane po restarcie | użyto KILL | w przyszłości TERM i odczekanie |

## Weryfikacja wyniku

1. `ps -p PID` nie zwraca wiersza albo stan to `Z` (zombie czekający na rodzica).
2. Kod z `wait PID` zgodny z sygnałem (143 dla TERM, 137 dla KILL).
3. Port zwolniony: `ss -ltnp 'sport = :PORT'` bez wiersza.
4. Brak zapomnianych procesów: `ps -o pid,etime,cmd -u "$USER"`.
5. W raporcie: PID, sygnał, kod wyjścia, czas oczekiwania.

## Łączenie z innymi programami

1. `ps` i `top` identyfikują proces przed sygnałem.
2. `lsof` i `ss` pokazują, kto trzyma plik lub port.
3. `timeout` ogranicza czas poleceń zamiast ręcznego zabijania.
4. `wait` zbiera kod wyjścia procesu w tle.
5. `journalctl` pokazuje, czy jądro nie zabiło procesu z powodu braku pamięci.

## Listy kontrolne

### Przed wysłaniem sygnału

- [ ] PID znany (z `$!` lub z `ps`).
- [ ] Proces jest mój i został uruchomiony przeze mnie.
- [ ] To nie usługa produkcyjna ani proces innego konta.
- [ ] Wybrano sygnał nazwą (zwykle TERM).
- [ ] Ustalono, jak sprawdzę zakończenie (`kill -0`, `wait`).

### Po zatrzymaniu

- [ ] Proces nie istnieje (`ps -p PID`).
- [ ] Zebrany kod wyjścia (`wait`).
- [ ] Port i pliki zwolnione.
- [ ] Brak zapomnianych procesów po próbie.
- [ ] Raport zawiera sygnał i kod wyjścia.

## Wzór raportu

| Pole | Treść |
|---|---|
| Proces | PID, polecenie, właściciel |
| Powód | po co zatrzymano |
| Sygnał | TERM, HUP lub KILL z uzasadnieniem |
| Wynik | kod wyjścia, czas oczekiwania |
| Weryfikacja | wynik `ps` i stan portu |
| Uwagi | procesy cudze lub usług zgłoszone bez zatrzymywania |

## Rozstrzyganie niejasności w zleceniu

- „Zabij proces”: ustal, czy jest własny, i zacznij od TERM.
- „Zrestartuj usługę”: usługi produkcyjne należą do Operatora; własną instancję zatrzymaj i uruchom ponownie po PID.
- „Zabij wszystko, co wisi”: wypisz listę procesów i zatrzymaj tylko własne uruchomione w tym zleceniu.
- „Odblokuj port”: znajdź właściciela portu; zatrzymaj tylko własny proces.
- „Przeładuj konfigurację”: HUP, jeśli usługa go obsługuje; inaczej uruchom ponownie.

## Najczęstsze pytania

**Czy kill naprawdę zabija proces?**
Wysyła sygnał. TERM i KILL zwykle kończą proces, ale proces może obsłużyć TERM i zakończyć się później.

**Dlaczego kill wrócił, a proces jeszcze działa?**
Polecenie nie czeka. Odczekaj pętlą z `kill -0` albo użyj `wait`.

**Czy kill -9 jest bezpieczny?**
Jest ostateczny: proces nie sprząta. Najpierw TERM.

**Czy mogę zatrzymać proces innego konta?**
Nie bez wyraźnego polecenia właściciela serwera.

**Dlaczego kod to 143?**
Proces zakończył się sygnałem TERM (128 plus 15).

**Czy mogę zatrzymać wiele procesów jednym poleceniem?**
Tak, podając kilka numerów PID, ale tylko własnych i zapisanych przy uruchomieniu. Wyszukiwanie po wzorcu nazwy na
wspólnym serwerze jest zakazane, bo trafia w cudze procesy.

**Co zrobić z procesem, którego nie rozpoznaję?**
Nie zatrzymuj go. Zapisz jego PID, właściciela i wiersz poleceń w raporcie, żeby zdecydował o nim właściciel.

**Czy kill działa na grupę procesów?**
Tak, z ujemnym numerem grupy, ale wymaga to pewności co do składu grupy; w zleceniach zatrzymuj pojedyncze PID.

## Słownik pojęć

- **PID:** numer procesu.
- **Sygnał:** komunikat wysyłany do procesu przez jądro lub inny proces.
- **TERM:** prośba o zakończenie, którą proces może obsłużyć.
- **KILL:** natychmiastowe zakończenie bez możliwości obsługi.
- **HUP:** sygnał używany do przeładowania konfiguracji.
- **Zombie:** zakończony proces, którego rodzic nie zebrał kodu wyjścia.
- **Stan D:** nieprzerywalne oczekiwanie na operację wejścia-wyjścia.

## Granice zastosowania

`kill` wysyła sygnały, ale nie decyduje, czy proces wolno zatrzymać. Odpowiedzialność za to, że zatrzymywany proces
jest własny i uruchomiony w ramach zlecenia, leży po stronie wykonawcy. Jeżeli zlecenie wskazuje proces usługi
produkcyjnej, procesu innego konta albo nieznany, zgłoś zamawiającemu, że decyzja należy do Operatora, i nie wykonuj
operacji.

## Pliki paczki

- `references/sygnaly-i-kody-wyjscia.md`: sięgnij po nią, gdy wybierasz sygnał, interpretujesz kod wyjścia (143, 137,
  124) albo różnice między wbudowanym `kill` a `/usr/bin/kill`.
- `references/zatrzymywanie-na-wspolnym-serwerze.md`: sięgnij po nią, gdy po próbie zostają procesy w tle, proces
  nie kończy się po `kill`, kusi `pkill -f` albo trzeba przeładować konfigurację HUP.
- `scripts/zatrzymaj-proces.sh`: uruchom go z PID własnego procesu, żeby wykonać TERM, odczekać i w razie potrzeby
  wysłać KILL.

## Licencja programu

Polecenie `kill` pochodzi z pakietów procps-ng i util-linux oraz jest wbudowane w powłokę bash; licencje są
typu GPL (GPL-2.0 lub nowsza), bez ograniczeń użycia komercyjnego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kill` · danaco-id-0290 · plik `SKILL.md`
