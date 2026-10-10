---
name: free
description: "free (procps-ng 4.0.4) pokazuje pamięć RAM i swap: razem, zajętą, wolną, współdzieloną, w buforach i podręcznej oraz przede wszystkim dostępną (available); -h daje czytelne jednostki, -b bajty, -s N odświeżanie co N sekund; nagłówki zależą od LANG. Sięgaj po ten skill przy zleceniach: ile pamięci jest dostępne przed dużym zadaniem, czy serwer używa swapu, zużycie pamięci w skrypcie, czy mogę puścić model AI lub render, serwer zwolnił. Które procesy zużywają pamięć pokaże ps (ps aux --sort=-rss) albo top -b -n 1, zajętość dysku to df."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program free (procps-ng): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0270
  program: free
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# free

Skill programu `free`: stan pamięci RAM i swapu. Ten plik jest rdzeniem i mapą paczki; szczegóły tematyczne
leżą w plikach `references/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `free`

`free` (procps-ng 4.0.4) wypisuje zużycie pamięci fizycznej i swapu: ile jest razem, ile zajęte, ile w
buforach i pamięci podręcznej oraz ile faktycznie dostępne dla nowego procesu. Nagłówki są po polsku w sesji
z `LANG=pl_PL`.

Co robi `free`:

- pokazuje pamięć razem, zajętą, wolną, współdzieloną, bufory i cache oraz dostępną,
- pokazuje swap,
- zmienia jednostki (`-h`, `-b`, `-m`),
- odświeża wynik co N sekund (`-s N`),
- nadaje się do skryptów (`LC_ALL=C free -b`).

Czego `free` nie robi:

- nie wskazuje procesów zużywających pamięć (to `ps`, `top`),
- nie pokazuje zajętości dysku (to `df`, `du`),
- nie mierzy nasycenia (do tego `/proc/pressure/*`).

## 2. Kiedy użyć `free`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| ile pamięci jest dostępne przed dużym zadaniem | `free -h`, kolumna `available` |
| czy serwer używa swapu | `free -h` i `vmstat 1 5` |
| zużycie pamięci w skrypcie | `LC_ALL=C free -b` |
| który proces zużywa pamięć | `ps aux --sort=-rss \| head` albo `top -b -n 1` |
| zajętość dysku | `df`, `du` |
| nasycenie zasobów | `/proc/pressure/{cpu,memory,io}` |
| ostrzeżenia jądra o braku pamięci | `journalctl -k` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `free` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/free` |
| wersja | procps-ng 4.0.4 |
| dziedzina w rejestrze | devops |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `free -h` |
| powiązane programy | `ps`, `top`, `df` |

Gdzie działa:

- na `danaco-nexus` polecenie `free` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

W piaskownicy `run_program` agenta `free` pokazuje stan całej maszyny, mimo że procesy widać tylko własne.

## 4. Składnia

```bash
free [opcje]
free -h
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-h` | czytelne jednostki (Ki, Mi, Gi) |
| `-b` | bajty |
| `-m` | mebibajty |
| `-s N` | odświeżaj co N sekund |
| `-c N` | zakończ po N próbkach (z `-s`) |
| `-t` | wiersz `Total:` z sumą RAM i swapu |

Kolumny, jednostki i język nagłówków: `references/kolumny-i-opcje-free.md`. Decyzja o ciężkim zadaniu i
diagnoza pamięci: `references/decyzja-o-ciezkim-zadaniu-i-diagnoza.md`.

## 5. Zasady działania

1. Liczy się kolumna `available` (dostępne), nie `free` (wolne). Mała wartość `free` to nie brak pamięci:
   bufory i cache są odzyskiwane.
2. Nagłówki zależą od `LANG`: po polsku w sesji po polsku, po angielsku w `env -i`. W skryptach `LC_ALL=C`.
3. W skryptach używaj `free -b` (bajty): nie trzeba parsować jednostek.
4. Zajęty swap przy `si` i `so` równym 0 w `vmstat 1 5` to nieużywane, odłożone strony, nie problem.
5. Wykorzystanie bez nasycenia nie jest problemem; nasycenie sprawdzaj w `/proc/pressure/*`.
6. Przed ciężkim zadaniem porównaj `available` z potrzebą (co najmniej dwukrotność rozmiaru modelu).

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu.

### Przepis 1: test działania

```bash przepis
free -h > /dev/null && echo dziala
# oczekiwane: dziala
```

### Przepis 2: stabilne nagłówki w skrypcie

```bash przepis
LC_ALL=C free -b | head -1
# oczekiwane: available
```

### Przepis 3: dostępna pamięć w bajtach

```bash przepis
LC_ALL=C free -b | awk '/^Mem:/ {if ($7 > 0) print "dostepna-pamiec"}'
# oczekiwane: dostepna-pamiec
```

### Przepis 4: dostępna nie większa niż razem

```bash przepis
LC_ALL=C free -b | awk '/^Mem:/ {print ($7 <= $2) ? "available-w-total" : "blad"}'
# oczekiwane: available-w-total
```

### Przepis 5: dwie próbki co sekundę

```bash przepis
echo probki=$(LC_ALL=C timeout 10 free -s 1 -c 2 | grep -c '^Mem:')
# oczekiwane: probki=2
```

### Przepis 6: swap w wyniku

```bash przepis
LC_ALL=C free -h | grep -q '^Swap:' && echo jest-swap
# oczekiwane: jest-swap
```

### Przepis 7: nasycenie pamięci (PSI)

```bash przepis
head -1 /proc/pressure/memory
# oczekiwane: some avg10
```

### Przepis 8: wiersz z sumą

```bash przepis
echo razem-wiersz=$(LC_ALL=C free -t | grep -c '^Total:')
# oczekiwane: razem-wiersz=1
```

### Przepis 9: ofiary OOM-killera

```bash przepis-bez-uruchomienia
# powód: czytanie dziennika jądra wymaga sudo
sudo journalctl -k --since -7d | grep -i 'out of memory'
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „mało pamięci”, bo `free` ma 2 GB | pamięć podręczna liczona jako zajęta | patrz na `available` |
| skrypt nie znajduje `Mem:` | nagłówki po polsku | `LC_ALL=C` |
| porównanie liczb o różnych jednostkach | `-h` w skrypcie | `-b` |
| swap zajęty, a serwer sprawny | stare nieużywane strony | `vmstat 1 5`, `si` i `so` równe 0 |
| model nie mieści się | porównanie z `free`, nie z `available` | kolumna `available` |
| zadanie zabite bez komunikatu | OOM-killer | `journalctl -k` |
| wysoki RSS wielu procesów | pamięć współdzielona liczona w każdym | oceniaj sumę, nie wiersze |

## 8. Weryfikacja wyniku

1. `free -h` kończy się bez błędu.
2. Kolumna `available` większa od zera i nie większa od `total`.
3. W skryptach nagłówki ustawione `LC_ALL=C`.
4. Decyzja o zadaniu oparta na `available`, a nie na `free`.
5. Przy podejrzeniu swapowania: `vmstat 1 5`.
6. Przy podejrzeniu OOM: dziennik jądra.

## 9. Scenariusze zleceń

### Scenariusz A: czy mogę puścić model AI

1. `LC_ALL=C free -m | awk '/^Mem:/ {print $7}'`: dostępne MB.
2. Porównaj z co najmniej dwukrotnością rozmiaru modelu.
3. Sprawdź PSI memory (`full avg10` ma być 0) i miejsce na dysku.

### Scenariusz B: serwer zwolnił

1. `cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io`.
2. `free -h` i `vmstat 1 5`.
3. `ps aux --sort=-rss | head` i `top -b -n 1`.

### Scenariusz C: monitorowanie w czasie

1. `free -s 5` dla podglądu.
2. W skrypcie: `LC_ALL=C free -b -s 5 -c 12 >> pamiec.log`.
3. Rosnący wzorzec przy stałej liczbie procesów to wyciek.

### Scenariusz D: raport o pamięci

1. `LC_ALL=C free -m`.
2. Zapisz `total`, `used`, `buff/cache`, `available` i swap.
3. Dołącz stan PSI i uwagi o procesach.

## 10. Lista kontrolna

- [ ] patrzę na `available`, nie `free`,
- [ ] w skrypcie `LC_ALL=C` i `-b`,
- [ ] swap oceniony przez `vmstat`,
- [ ] nasycenie sprawdzone w PSI,
- [ ] decyzja o zadaniu uwzględnia pamięć, CPU i dysk.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| RAM | pamięć fizyczna |
| swap | obszar dysku używany jako pamięć |
| bufory i cache | pamięć używana na pliki, odzyskiwana przy potrzebie |
| `available` | pamięć dostępna dla nowego procesu |
| RSS | pamięć zajęta przez proces |
| PSI | miernik nasycenia zasobów w `/proc/pressure` |
| OOM-killer | mechanizm jądra zabijający procesy przy braku pamięci |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| podgląd dla człowieka | `free -h` |
| dane do skryptu | `LC_ALL=C free -b` |
| dostępne MB | `LC_ALL=C free -m \| awk '/^Mem:/ {print $7}'` |
| odświeżanie | `free -s 5` |
| N próbek | `free -s 1 -c N` |
| suma RAM i swap | `free -t` |
| procesy według pamięci | `ps aux --sort=-rss \| head` |
| nasycenie pamięci | `cat /proc/pressure/memory` |

## 13. Wzorce wywołań

Dostępna pamięć w MB do decyzji:

```bash
LC_ALL=C free -m | awk '/^Mem:/ {print "dostepne MB:", $7}'
```

Próbki do pliku:

```bash
LC_ALL=C free -m -s 5 -c 12 >> pamiec.log
```

Pamięć, CPU i dysk przed ciężkim zadaniem:

```bash
nproc; cat /proc/loadavg
cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io
LC_ALL=C free -m | awk '/^Mem:/ {print "dostepne MB:", $7}'
df -h --output=avail,target / /danaco "$TMPDIR"
```

Największe procesy według pamięci:

```bash
ps -eo pid,user,rss,comm --sort=-rss | head -6
```

Aktywny swap:

```bash
vmstat 1 5
```

## 14. Diagnoza problemów w kolejności kontroli

1. **Brak nagłówka `Mem:`.** Ustaw `LC_ALL=C`.
2. **Zadanie nie mieści się w pamięci.** Porównaj `available` z potrzebą; zmniejsz zadanie.
3. **Serwer wolny.** PSI, obciążenie i procesy w stanie `D`.
4. **Zajęty swap.** `vmstat 1 5`: czy `si` i `so` są większe od zera.
5. **Zabity proces.** Dziennik jądra i fraza „out of memory”.
6. **Rosnące zużycie.** `free -s 5` i `ps -o rss= -p PID` w odstępach.

## 15. Szablon notatki z pomiaru pamięci

1. Data, godzina i strefa pomiaru.
2. Polecenie dosłownie (z `LC_ALL=C` i jednostką).
3. Wartości `total`, `used`, `buff/cache`, `available`, swap.
4. Stan PSI memory.
5. Podejrzane procesy (RSS).
6. Decyzja: puścić zadanie, ograniczyć wątki, odłożyć.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| `available` mniejsze niż potrzeba | zmniejsz zadanie albo odłóż |
| PSI memory `full avg10` większe od 0 | nie dokładaj zadań |
| zajęty swap, `si` i `so` równe 0 | to nie problem |
| rosnące RSS jednego procesu | podejrzenie wycieku |
| zadanie ma tylko wąski margines pamięci | ogranicz wątki, `nice` i `ionice` |

## 17. Czego nie robić

- Nie oceniaj pamięci po kolumnie `free`.
- Nie parsuj jednostek z `-h` w skryptach.
- Nie zakładaj, że nagłówki są po angielsku.
- Nie czyść pamięci podręcznej „na wszelki wypadek”: jądro zwolni ją samo.
- Nie uruchamiaj ciężkiego zadania bez sprawdzenia `available` i PSI.

## 18. Pomiary

Sprawdzone 01.10.2026 na `danaco-nexus`:

| Element | Wynik |
|---|---|
| `free -h` | 125 GiB razem, około 105 GiB dostępne |
| typowy stan wieczorny | użyte 15 GB, wolne 21 GB, buf/cache 93 GB, dostępne 113 GB |
| swap | 16 GiB, zajęte 11,5 GB przy `si` i `so` równym 0 |
| nagłówki jako admin | po polsku |
| nagłówki jako agent (`env -i`) | po angielsku |

## 19. Łączenie z innymi programami

- `ps`, `top`: procesy zużywające pamięć.
- `df`, `du`: zajętość dysku.
- `vmstat`: aktywny swap.
- `journalctl -k`: komunikaty jądra o braku pamięci.
- `nice`, `ionice`, `timeout`: uruchamianie zadań z niskim priorytetem.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Ile mam wolnej pamięci” | `free -h`, kolumna `available` |
| „Czy mogę puścić model” | przepis z `references/decyzja-o-ciezkim-zadaniu-i-diagnoza.md` |
| „Czy serwer używa swapu” | `free -h` i `vmstat 1 5` |
| „Który proces zjada pamięć” | `ps aux --sort=-rss \| head` |
| „Zużycie pamięci w skrypcie” | `LC_ALL=C free -b` |

Po każdym zleceniu zapisz w raporcie: polecenie, wartości, stan nasycenia i decyzję.

## 21. Kolejność pracy od początku

1. `LC_ALL=C free -m`: kolumna `available`.
2. PSI memory, CPU i IO.
3. Procesy według RSS, jeśli potrzeba.
4. Decyzja i notatka.

## 21a. Jak czytać PSI

Pliki `/proc/pressure/cpu`, `/proc/pressure/memory` i `/proc/pressure/io` mają postać:

```text
some avg10=0.00 avg60=0.00 avg300=0.00 total=123456
full avg10=0.00 avg60=0.00 avg300=0.00 total=654321
```

| Pole | Znaczenie |
|---|---|
| `some` | udział czasu, w którym co najmniej jedno zadanie czekało na zasób |
| `full` | udział czasu, w którym wszystkie zadania czekały (dla pamięci i IO) |
| `avg10`, `avg60`, `avg300` | średnie z 10, 60 i 300 sekund, w procentach |
| `total` | sumaryczny czas oczekiwania w mikrosekundach; do decyzji nie służy |

Czytaj `avg10` i `avg60`. Wartość `full avg10` pamięci większa od 0 oznacza, że system już zwalnia przez brak
pamięci. Plik `cpu` ma tylko wiersz `some`.

## 21b. Obliczenia na wynikach `free`

| Potrzeba | Obliczenie |
|---|---|
| dostępne w GiB | `LC_ALL=C free -m \| awk '/^Mem:/ {printf "%.1f\n", $7/1024}'` |
| udział dostępnej w całości | `LC_ALL=C free -b \| awk '/^Mem:/ {printf "%.0f\n", 100*$7/$2}'` |
| zajęty swap w MiB | `LC_ALL=C free -m \| awk '/^Swap:/ {print $3}'` |
| wolne miejsce na model | `available` minus rozmiar modelu, z zapasem |

Pamiętaj, że `awk` liczy na liczbach z kolumn; kolumna 7 wiersza `Mem:` to `available`, a kolumna 2 to `total`.

## 21c. Progi do decyzji

| Sytuacja | Zalecenie |
|---|---|
| `available` co najmniej 2 razy rozmiar zadania | można uruchomić |
| `available` w granicach 1 do 2 rozmiaru zadania | ogranicz zadanie, obserwuj PSI |
| `available` poniżej rozmiaru zadania | nie uruchamiaj |
| PSI memory `full avg10` większe od 0 | nie dokładaj zadań |
| PSI io `full avg10` powyżej 5 | odłóż ciężkie I/O |
| PSI cpu `some avg10` powyżej 25 | ogranicz wątki, `nice` i `ionice` |

Progi pochodzą z procedury dla serwera `danaco-nexus` i służą jako punkt wyjścia; przy zadaniach o dużym
znaczeniu zostaw dodatkowy margines.

## 21d. Monitorowanie w pętli

Kontrola co kilka sekund przez ograniczony czas:

```bash
LC_ALL=C free -m -s 5 -c 12 > pamiec.log
tail -n 4 pamiec.log
```

Plik wynikowy zostaw w `$TMPDIR` albo w katalogu zadania. Po analizie usuń go, jeśli zlecenie nie wymaga
zachowania.

## 21e. Zakres odpowiedzialności

- `free` mówi o stanie w chwili pomiaru; decyzja o zadaniu wymaga także PSI i dysku.
- Wynik zależy od obciążenia innych użytkowników maszyny; powtórz pomiar tuż przed uruchomieniem zadania.
- Nie zwalniaj pamięci podręcznej ręcznie: to zadanie jądra.
- Nie zatrzymuj cudzych procesów bez uzgodnienia z operatorem.
- Zmiany konfiguracji pamięci i swapu należą do operatora.

## 21f. Pytania do zleceniodawcy

1. Jakie zadanie ma być uruchomione i ile pamięci potrzebuje (rozmiar modelu, danych)?
2. Czy maszyna jest współdzielona z innymi zadaniami w tym czasie?
3. Czy ważne jest tempo, czy bezpieczeństwo działania innych usług?
4. Czy pomiar ma być jednorazowy, czy ciągły przez pewien czas?
5. Gdzie zapisać wynik pomiaru i jak długo go przechowywać?

Odpowiedzi przesądzają o progu (`available`), o ograniczeniu wątków i o tym, czy użyć `free -s`.

## 21g. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| ocena po kolumnie `free` | fałszywy alarm o braku pamięci |
| ocena tylko po `available` bez PSI | przeoczone nasycenie dysku lub CPU |
| parsowanie `free -h` w skrypcie | błędy przy zmianie jednostek |
| nagłówki po polsku w skrypcie | skrypt nie znajduje wiersza `Mem:` |
| uruchomienie zadania bez marginesu | zabicie procesu przez OOM-killer |

## 22. Licencja programu

procps-ng (w tym `free`): GPL-2.0-or-later, bez ograniczeń użycia komercyjnego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kolumny-i-opcje-free.md` | gdy odczytujesz kolumny, dobierasz jednostki albo `free` ma pracować w skrypcie |
| `references/decyzja-o-ciezkim-zadaniu-i-diagnoza.md` | gdy decydujesz o uruchomieniu ciężkiego zadania albo diagnozujesz zużycie pamięci |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `free` · danaco-id-0270 · plik `SKILL.md`
