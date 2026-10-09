---
name: htop
description: "htop 3.4.1: interaktywny podgląd procesów, CPU, pamięci i obciążenia z sortowaniem, filtrem i drzewem procesów (opcja t), przeznaczony wyłącznie dla człowieka w terminalu, bez trybu wsadowego. OBOWIĄZKOWO przeczytaj, gdy zlecenie dotyczy interaktywnej diagnozy obciążenia w terminalu (na przykład w tmux) albo drzewa procesów użytkownika na żywo (opcje u i t). W sesji agenta i w skryptach htop zawiesza sesję lub kończy się błędem: do odczytu procesów użyj ps albo top z opcjami b i n 1, a do oceny obciążenia /proc/loadavg, /proc/pressure i free. Ustawienia htop zapisuje w ~/.config/htop/htoprc, które na koncie z zamkniętym domem nie przetrwają."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program htop: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie, tylko w terminalu interaktywnym; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0281
  program: htop
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.4.1"
---

# htop

Skill opisuje polecenie `htop` w wersji 3.4.1, zainstalowane na serwerze danaco-nexus. Program pokazuje na żywo listę
procesów, zużycie CPU i pamięci oraz obciążenie. Jest przeznaczony wyłącznie do interaktywnej pracy człowieka w
terminalu i nie ma trybu wsadowego.

## Do czego służy

`htop` to interaktywny odpowiednik `top`: pokazuje procesy z sortowaniem, filtrem i widokiem drzewa. Przydaje się, gdy
człowiek siedzi w terminalu (na przykład w `tmux`) i chce na żywo obserwować, co obciąża serwer.

Najważniejsze cechy:

- widok procesów na żywo z paskami CPU, pamięci i obciążenia,
- sortowanie, filtrowanie i widok drzewa procesów,
- opcje wywołania `-u NAZWA` (procesy jednego użytkownika) i `-t` (drzewo),
- ustawienia zapisywane w `~/.config/htop/htoprc`,
- brak trybu wsadowego: bez terminala zawiesza się albo kończy błędem.

Pomiar z 01.10.2026: `htop --version` zwraca `htop 3.4.1`. Trybu interaktywnego nie uruchamiano zgodnie z zasadą, że
agent nie otwiera programów wymagających terminala.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| interaktywna diagnoza obciążenia w terminalu | `htop` | tylko człowiek w terminalu |
| drzewo procesów użytkownika na żywo | `htop -u NAZWA -t` | tylko w terminalu |
| odczyt procesów w skrypcie lub w sesji agenta | `ps` | `ps aux --sort=-%cpu \| head` |
| migawka obciążenia | `top -b -n 1` | tryb wsadowy |
| drzewo procesów w skrypcie | `ps --forest` | |
| ocena obciążenia przed ciężkim zadaniem | `/proc/loadavg`, `/proc/pressure/*`, `free` | patrz `references/diagnoza-obciazenia.md` |
| zatrzymanie procesu | `kill` | po PID, tylko własnego |
| kto trzyma plik lub port | `lsof`, `ss` | |
| zdarzenia i krótkie procesy | `bpftrace` | |

Zasada rozstrzygania: jeśli ktoś ma obserwować serwer na żywo w terminalu, wskaż `htop`. Jeśli odczyt ma wykonać
skrypt albo agent, użyj `ps` i `top -b -n 1`.

### Czego htop nie robi w pracy agenta

- Nie działa w trybie wsadowym; w sesji bez terminala zawiesza sesję lub kończy się błędem.
- Nie zwraca wyniku do dalszego przetwarzania w potoku.
- Nie nadaje się do skryptów ani do zadań w tle.
- Nie zapisze ustawień na koncie z zamkniętym katalogiem domowym, jeśli katalog konfiguracji nie istnieje.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `htop` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/htop` |
| Wersja | 3.4.1 |
| Plik ustawień | `~/.config/htop/htoprc` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `htop --version` |

Katalog domowy konta jest zamknięty do zapisu (zasady serwera), więc zmiany widoku zapisane w `htoprc` nie przetrwają, jeśli
katalog `~/.config/htop` nie istnieje. Dla pracy agenta to kolejny powód, by używać poleceń wsadowych.

## Zasady uruchamiania

1. **`htop` tylko w terminalu interaktywnym.** W sesji agenta, potoku lub zadaniu w tle go nie uruchamiaj.
2. **Do odczytu w skryptach `ps` i `top -b -n 1`.** Dają wynik tekstowy do dalszego przetwarzania.
3. **Obciążenie oceniaj z `/proc`.** Load, PSI i `free` pokazują nasycenie lepiej niż sam wskaźnik CPU.
4. **Pomiar bieżący, nie średnia.** `ps` pokazuje średnią %CPU od startu procesu; do pytania "co jest gorące teraz" użyj drugiej
   próbki `top -bn2`.
5. **Nie zatrzymuj procesów z poziomu przeglądu.** Zatrzymanie to osobna decyzja; sygnały wysyłasz poleceniem `kill` po PID.
6. **Tylko własne procesy.** Procesy innych kont i usług serwera zgłoś w raporcie.

## Wywołanie wzorcowe dla człowieka w terminalu

```bash
htop -u admin -t
```

Opcja `-u admin` ogranicza listę do procesów konta `admin`, a `-t` włącza widok drzewa. Opcji spoza tej listy nie dopisuj z
pamięci; sprawdź je w pomocy programu (`htop --help`) w terminalu interaktywnym.

## Odpowiedniki wsadowe

| Potrzeba | Polecenie |
|---|---|
| procesy po CPU | `ps -eo pid,user,pcpu,etime,comm --sort=-pcpu \| head` |
| procesy po pamięci | `ps -eo pid,user,rss,comm --sort=-rss \| head` |
| drzewo procesów konta | `ps -o pid,ppid,stat,etime,cmd --forest -u "$USER"` |
| migawka obciążenia | `top -b -n 1` |
| kolejka do CPU | `cat /proc/loadavg` |
| nasycenie CPU, pamięci, dysku | `cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io` |
| dostępna pamięć | `free -m` |

Skrypt `scripts/migawka-procesow.sh` zbiera te informacje w jednym wywołaniu. Opis odczytu i progów:
`references/diagnoza-obciazenia.md`. Stany procesów, zombie i zapomniane procesy: `references/procesy-tryb-wsadowy.md`.

## Przepisy

Przepisy uruchamiane nie otwierają interfejsu `htop`. Sprawdzają wersję programu i pokazują wsadowe odpowiedniki jego
widoków na własnych procesach.

### Przepis 1: wersja programu

```bash przepis
htop --version 2>&1 | grep -o 'htop 3.4.1' | sort -u
# oczekiwane: htop 3.4.1
```

### Przepis 2: migawka top w trybie wsadowym

```bash przepis
top -b -n 1 | head -n 1 | grep -o '^top' | sort -u
# oczekiwane: top
```

### Przepis 3: własny proces na liście ps

```bash przepis
sleep 30 & PID=$!
ps -o comm= -p "$PID"
kill "$PID"
wait "$PID" 2>/dev/null
# oczekiwane: sleep
```

### Przepis 4: relacja rodzic i dziecko w drzewie procesów

```bash przepis
sleep 30 & PID=$!
if [ "$(ps -o ppid= -p "$PID" | tr -d ' ')" = "$$" ]; then echo rodzic-zgodny; fi
kill "$PID"
wait "$PID" 2>/dev/null
# oczekiwane: rodzic-zgodny
```

### Przepis 5: obciążenie ma pięć pól

Plik `/proc/loadavg` zawiera trzy średnie obciążenia, liczbę procesów i ostatni PID, razem pięć pól.

```bash przepis
wc -w < /proc/loadavg
# oczekiwane: 5
```

### Przepis 6: wskaźniki nasycenia PSI są dostępne

```bash przepis
test -r /proc/pressure/cpu && echo psi-dostepne
# oczekiwane: psi-dostepne
```

### Przepis 7: migawka procesów skryptem z paczki

```bash przepis
sh "$SKILL_DIR/scripts/migawka-procesow.sh" 3
# oczekiwane: == CPU (srednia od startu procesu) ==
# oczekiwane: == pamiec (RSS w KiB) ==
```

### Przepis 8: interaktywny podgląd drzewa procesów konta

```bash przepis-bez-uruchomienia
# powód: htop wymaga terminala interaktywnego i nie ma trybu wsadowego
htop -u admin -t
```

## Czytanie wyniku ps i top

| Kolumna | Znaczenie | Pułapka |
|---|---|---|
| `pid` | numer procesu | po nim zatrzymujesz proces, nigdy po nazwie |
| `user` | właściciel | sygnały wysyłasz tylko do własnych |
| `pcpu` (`ps`) | średnie %CPU od startu procesu | nie oznacza zużycia teraz |
| `%CPU` (`top`, druga próbka) | zużycie w ostatnim odstępie | pierwsza próbka jest przybliżona |
| `rss` | pamięć rezydentna w KiB | liczy pamięć współdzieloną w każdym procesie osobno |
| `etime` | czas życia procesu | długi czas wskazuje zapomniane procesy |
| `stat` | stan procesu | `D` oznacza oczekiwanie na zasób, `Z` zombie |
| `comm`, `cmd` | nazwa i pełne polecenie | `cmd` może zawierać dane wrażliwe |

Wartość `%CPU` powyżej 100 oznacza użycie więcej niż jednego rdzenia (proces wielowątkowy). Przy 32 wątkach CPU
maksymalnie można zobaczyć 3200%.

## Interpretacja PSI

Pliki `/proc/pressure/cpu`, `/proc/pressure/memory` i `/proc/pressure/io` zawierają wiersze `some` i `full` z polami
`avg10`, `avg60`, `avg300` i `total`:

| Pole | Znaczenie |
|---|---|
| `some` | odsetek czasu, w którym co najmniej jedno zadanie czekało na zasób |
| `full` | odsetek czasu, w którym wszystkie zadania czekały (nie dotyczy CPU) |
| `avg10`, `avg60` | średnie z ostatnich 10 i 60 sekund |
| `total` | skumulowany czas oczekiwania w mikrosekundach |

Do decyzji używaj `avg10` i `avg60`, bo `total` rośnie przez cały czas pracy systemu i niczego nie mówi o stanie
bieżącym. Progi decyzji: `references/diagnoza-obciazenia.md`.

## Procedura diagnozy spowolnienia serwera

1. Wykonaj `scripts/migawka-procesow.sh` i zapisz wynik.
2. Porównaj load z liczbą wątków (`nproc`). Load wyraźnie powyżej liczby wątków sugeruje kolejkę.
3. Sprawdź PSI dla CPU, pamięci i dysku. Wartość `some avg10` powyżej 25 dla CPU lub `full avg10` powyżej 0 dla pamięci
   oznacza realne oczekiwanie.
4. Wykonaj drugą próbkę `top -bn2 -d1 -o %CPU`, żeby zobaczyć, co obciąża CPU teraz.
5. Sprawdź procesy w stanie `D` (`ps -eo stat,pid,cmd | awk '$1 ~ /^D/'`), jeśli PSI dla dysku jest wysokie.
6. Sprawdź dziennik jądra pod kątem OOM i błędów dysku (`sudo journalctl -k`).
7. Opisz przyczynę i proponowane działania w raporcie, nie zatrzymując cudzych procesów.

## Ilustracja: czekanie na spadek obciążenia

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Skrypt czeka, aż obciążenie spadnie poniżej
progu, zanim rozpocznie ciężkie zadanie, z limitem czasu:

```bash
prog=16
for proba in $(seq 1 30); do
  obciazenie=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
  [ "$obciazenie" -lt "$prog" ] && break
  sleep 10
done
echo "obciazenie=$obciazenie po $proba probach"
```

Próg `16` odpowiada połowie 32 wątków serwera; dostosuj go do liczby wątków maszyny (`nproc`). Pętla ma limit prób, więc
nie czeka w nieskończoność.

## Gotowe polecenia dla typowych pytań

| Pytanie | Polecenie |
|---|---|
| ile wątków ma maszyna | `nproc` |
| jakie jest obciążenie | `cat /proc/loadavg` |
| które procesy zużywają CPU | `ps -eo pid,user,pcpu,etime,comm --sort=-pcpu \| head` |
| które procesy zajmują pamięć | `ps -eo pid,user,rss,comm --sort=-rss \| head` |
| ile pamięci jest dostępne | `free -m` |
| czy zadania czekają na CPU | `cat /proc/pressure/cpu` |
| czy system zwalnia przez brak pamięci | `cat /proc/pressure/memory` |
| czy dysk jest nasycony | `cat /proc/pressure/io` |
| jak długo działa maszyna | `uptime` |
| ile miejsca na dysku | `df -h --output=avail,target / /danaco "$TMPDIR"` |

## Dobór narzędzia do sytuacji

| Sytuacja | Narzędzie | Powód |
|---|---|---|
| człowiek obserwuje serwer na żywo | `htop` | interaktywny widok z sortowaniem i drzewem |
| agent lub skrypt potrzebuje listy procesów | `ps` | wynik tekstowy, bez terminala |
| agent potrzebuje migawki CPU | `top -b -n 1`, a dla bieżącego zużycia druga próbka `top -bn2` | tryb wsadowy |
| ocena, czy można uruchomić zadanie | `/proc/loadavg`, `/proc/pressure/*`, `free` | pokazują nasycenie |
| ocena trendu w czasie | narzędzie monitoringu z historią | `htop` pokazuje tylko chwilę |
| zdarzenia krótkotrwałe | `bpftrace` | `top` ich nie złapie |

Jeżeli nie ma pewności, czy sesja ma terminal, wybierz polecenia wsadowe; zawsze zadziałają.

## Dane wrażliwe

Pełne wiersze poleceń (`cmd`) procesów mogą zawierać hasła i tokeny podane jako argumenty. W raportach i dziennikach
podawaj nazwy procesów (`comm`) i numery PID, a pełne polecenia tylko wtedy, gdy są niezbędne i po sprawdzeniu, że nie
zawierają sekretów.

## Kolejność działań w skrócie

1. Ustal, czy ktoś ma obserwować serwer na żywo w terminalu (wtedy `htop`), czy odczyt ma wykonać skrypt (wtedy `ps`,
   `top -b`).
2. Zbierz migawkę `scripts/migawka-procesow.sh`.
3. Oceń obciążenie według progów, sprawdzając PSI.
4. Ustal przyczynę: procesy po CPU, po pamięci, stany `D`, dziennik jądra.
5. Opisz wnioski; zatrzymanie procesów to osobna decyzja.

## Scenariusze zleceń

### A. Serwer zwolnił, trzeba zobaczyć, co go obciąża

1. Wykonaj `scripts/migawka-procesow.sh` i przeczytaj obciążenie, procesy po CPU i po pamięci.
2. Sprawdź PSI: `cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io`.
3. Dla bieżącego CPU wykonaj `top -bn2 -d1 -o %CPU` i czytaj drugą próbkę.
4. Opisz wynik w raporcie; procesów nie zatrzymuj bez polecenia właściciela.
5. Jeśli człowiek chce obserwować na żywo, wskaż mu `htop -u NAZWA -t` w jego terminalu.

### B. Czy mogę uruchomić ciężkie zadanie

1. Oceń obciążenie według progów z `references/diagnoza-obciazenia.md`.
2. Sprawdź dostępną pamięć i wolne miejsce na dysku wyniku.
3. Przy nasyceniu ogranicz wątki i użyj `nice -n 19 ionice -c3`.

### C. Drzewo procesów konta

1. Użyj `ps -o pid,ppid,stat,etime,cmd --forest -u "$USER"`.
2. Odczytaj stany i czas życia procesów.
3. Zapomniane serwery po próbach zgłoś lub zatrzymaj, jeśli są twoje (`kill` po PID).

### D. Użytkownik pyta o `htop`

1. Wyjaśnij, że `htop` jest interaktywny i działa w terminalu człowieka.
2. Podaj wywołanie `htop -u NAZWA -t` do uruchomienia w jego terminalu.
3. Dla zadania agenta zaproponuj odpowiedniki wsadowe.

### E. Raport z obciążenia serwera

1. Zapisz wynik `scripts/migawka-procesow.sh` do pliku w katalogu projektu.
2. Dołącz progi i wnioski (kolejka do CPU, nasycenie, dostępna pamięć).
3. Zaznacz, że pomiar dotyczy chwili wykonania.

## Najczęstsze pułapki

1. **Uruchomienie `htop` w sesji agenta.** Zawiesza sesję lub kończy się błędem.
2. **`htop` w potoku lub skrypcie.** Nie daje wyniku tekstowego.
3. **Średnia %CPU z `ps`.** To średnia z całego życia procesu; użyj drugiej próbki `top`.
4. **Pamięć "wolna" zamiast "dostępnej".** Pamięć podręczna nie jest zajęta w sensie braku pamięci.
5. **Wniosek z samego load.** Oceniaj także PSI.
6. **Zapis ustawień w zamkniętym domu.** `htoprc` nie przetrwa.
7. **Zatrzymywanie procesów z przeglądu.** Wymaga osobnej decyzji i PID.
8. **Procesy cudzych kont.** Widać je, ale nie wolno ich sygnalizować.
9. **Brak pomiaru przed ciężkim zadaniem.** Oceń obciążenie, zanim uruchomisz model lub render.
10. **Mylenie RSS z zajętością.** RSS liczy pamięć współdzieloną w każdym procesie osobno.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja agenta zawisła po `htop` | brak terminala | zakończ sesję, użyj `ps` i `top -b -n 1` |
| `htop` kończy się błędem w skrypcie | brak terminala | polecenia wsadowe |
| ustawienia widoku znikają | zamknięty dom, brak katalogu konfiguracji | nie polegaj na `htoprc` |
| `ps` pokazuje wysokie %CPU, serwer luźny | średnia z życia procesu | `top -bn2 -d1` |
| pamięć "prawie pełna" | pamięć podręczna | patrz kolumna "dostępne" |
| nie widzę procesów innych kont w piaskownicy | zadanie widzi tylko własne procesy | `sudo` w sesji konta, jeśli dozwolone |
| `top` wisi w skrypcie | brak opcji `-b` | `top -b -n 1` |

## Weryfikacja wyniku

1. Sprawdź, że użyto polecenia wsadowego, a nie `htop`, w sesji bez terminala.
2. Wynik `scripts/migawka-procesow.sh` zawiera sekcje obciążenia, CPU i pamięci.
3. Wnioski o CPU oparto na drugiej próbce `top`, a nie na średniej `ps`.
4. Ocenę pamięci oparto na kolumnie "dostępne".
5. W raporcie zapisano czas pomiaru i konto, z którego go wykonano.

## Łączenie z innymi programami

1. `ps` i `top -b` zastępują `htop` w skryptach.
2. `kill` zatrzymuje własne procesy po PID.
3. `lsof` i `ss` pokazują, kto trzyma plik lub port.
4. `free`, `uptime` i `vmstat` opisują pamięć i obciążenie.
5. `journalctl -k` pokazuje błędy jądra, w tym OOM.
6. `bpftrace` pokazuje krótkie procesy i opóźnienia dysku.

## Listy kontrolne

### Przed diagnozą obciążenia

- [ ] Sesja nie ma terminala, więc użyto poleceń wsadowych.
- [ ] Wiadomo, czy pytanie dotyczy CPU, pamięci, dysku czy sieci.
- [ ] Przygotowano zapis wyniku w katalogu projektu lub `$TMPDIR`.

### Po diagnozie

- [ ] Pomiar CPU z drugiej próbki `top`.
- [ ] Pamięć oceniona z kolumny "dostępne".
- [ ] PSI sprawdzone.
- [ ] Procesy własne i cudze rozróżnione.
- [ ] Raport zawiera czas pomiaru i wnioski.

## Wzór raportu

| Pole | Treść |
|---|---|
| Czas i konto | kiedy i z jakiego konta wykonano pomiar |
| Obciążenie | load, liczba wątków, PSI |
| CPU | procesy z drugiej próbki `top` |
| Pamięć | dostępna pamięć, największe RSS |
| Wnioski | czy można uruchomić zadanie, czy serwer jest nasycony |
| Uwagi | procesy cudze, zapomniane serwery, błędy jądra |

## Rozstrzyganie niejasności w zleceniu

- „Pokaż mi htop”: htop jest dla człowieka w terminalu; podaj polecenie albo wykonaj migawkę wsadową.
- „Co zjada CPU”: druga próbka `top`, nie średnia `ps`.
- „Ile mam pamięci”: kolumna "dostępne" z `free -m`.
- „Czy mogę puścić model”: progi z `references/diagnoza-obciazenia.md`.
- „Zabij proces, który zjada CPU”: najpierw ustal właściciela; zatrzymuj tylko własne po PID (`kill`).

## Najczęstsze pytania

**Czy mogę uruchomić htop w sesji agenta?**
Nie. Zawiesza sesję albo kończy się błędem; użyj `ps` i `top -b -n 1`.

**Czy htop ma tryb wsadowy?**
Nie. Do odczytu w skryptach służą `ps` i `top -b`.

**Jak zobaczyć drzewo procesów w skrypcie?**
`ps -o pid,ppid,stat,etime,cmd --forest -u "$USER"`.

**Dlaczego ustawienia htop znikają?**
Plik `~/.config/htop/htoprc` nie przetrwa na koncie z zamkniętym katalogiem domowym.

**Czy htop pokazuje procesy innych kont?**
W sesji konta tak, ale sygnały wysyłasz tylko do własnych procesów.

**Jak długo trwa migawka wsadowa?**
`top -bn1` trwa około 0,2 s, a `ps` ułamek sekundy; dwa pomiary `top -bn2 -d1` trwają około sekundy.

**Czy mogę zapisać wynik w pliku?**
Tak, w katalogu projektu lub `$TMPDIR`; w raporcie dołącz czas pomiaru.

**Czy htop zmienia stan procesów?**
Przegląd nie zmienia niczego, ale `htop` pozwala wysyłać sygnały z poziomu interfejsu, więc człowiek w terminalu
powinien robić to świadomie i tylko dla własnych procesów.

## Słownik pojęć

- **Obciążenie (load):** średnia liczba procesów gotowych do pracy lub czekających na dysk.
- **PSI:** wskaźniki nasycenia zasobów w `/proc/pressure`.
- **RSS:** pamięć rezydentna procesu.
- **Drzewo procesów:** widok zależności rodzic i dziecko.
- **Tryb wsadowy:** praca bez terminala, z wynikiem tekstowym.
- **Zombie:** zakończony proces niezebrany przez rodzica.

## Granice zastosowania

`htop` pokazuje stan chwili i nie zapisuje historii. Do analizy trendów potrzebne są pomiary w czasie (na przykład
Grafana lub zapisywane migawki). Skill nie zastępuje decyzji o zatrzymaniu procesów: przegląd procesów informuje, kto
obciąża serwer, ale to właściciel serwera decyduje, co z tym zrobić. Jeżeli zlecenie wymaga ciągłego monitoringu,
zgłoś zamawiającemu, że potrzebne jest narzędzie monitoringu z historią.

## Pliki paczki

- `references/diagnoza-obciazenia.md`: sięgnij po nią, gdy oceniasz obciążenie serwera przed ciężkim zadaniem,
  pytasz, co zjada CPU lub pamięć, albo potrzebujesz progów decyzji i liczb referencyjnych.
- `references/procesy-tryb-wsadowy.md`: sięgnij po nią, gdy potrzebujesz odpowiedników widoków `htop` w skrypcie,
  stanów procesów, zombie lub listy zapomnianych procesów po próbach.
- `scripts/migawka-procesow.sh`: uruchom go, żeby dostać migawkę obciążenia, procesów po CPU i pamięci oraz dostępnej
  pamięci w jednym wywołaniu.

## Licencja programu

`htop` jest wydawany na licencji GPL-2.0 lub nowszej, bez ograniczeń użycia komercyjnego. Pokrewne polecenia (`ps`, `top`,
`free` z procps-ng) mają licencje GPL.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `htop` · danaco-id-0281 · plik `SKILL.md`
