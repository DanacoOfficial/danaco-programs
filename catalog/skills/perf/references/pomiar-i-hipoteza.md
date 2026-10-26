---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/pomiar-i-hipoteza.md
temat: "perf stat: liczniki, IPC, chybienia, wykorzystanie procesora, rozrzut i hipoteza: procesor, pamięć czy czekanie"
---

# Pomiar i hipoteza: `perf stat`

## Kiedy czytać ten plik

Zanim uruchomisz `perf record`. Pomiar mówi, **jakiego** profilu potrzebujesz; bez niego profil CPU
programu, który głównie czeka, oddaje wynik poprawny i bezużyteczny.

## Co mierzyć i co to znaczy

| Licznik | Znaczenie | Jak czytać |
|---|---|---|
| `duration_time` | czas zegarowy | zależy od obciążenia serwera; na tym serwerze bywa zawyżony kilkukrotnie |
| `task-clock` | czas, gdy program faktycznie liczył | stabilny (błąd 1–4%); główna miara zysku |
| `cycles`, `instructions` | cykle i instrukcje | instrukcje mają błąd poniżej 1%; to najpewniejszy dowód zmiany pracy |
| IPC = instrukcje / cykle | ile instrukcji na cykl | niskie: procesor czeka na pamięć; wysokie: ciasna pętla |
| `cache-misses` | chybienia ostatniego poziomu | licz na 1000 instrukcji, nie bezwzględnie |
| `context-switches` | przełączenia | dużo przy małym `task-clock`: czekanie lub blokady |
| wykorzystanie = task-clock / duration_time | jaką część czasu program liczył | poniżej 0,3: czekanie |

`scripts/pomiar.py` liczy to jednym poleceniem (`sudo perf stat -r N`) i podaje hipotezę:

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
python3 "$SKILL_DIR/scripts/pomiar.py" -r 5 --json przed.json -- ./program argumenty
```

## Trzy pomiary, z których wynikają progi (próby tej paczki, 11.10.2026)

| Program próbny | wykorzystanie | IPC | chybień / 1000 instr. | wniosek |
|---|---|---|---|---|
| C, suma macierzy po kolumnach | 0,73 | 0,33 | 116 | pamięć |
| Python, `x in lista` w pętli | 0,56 (serwer przeciążony) | 3,3 | 0,1 | procesor: za dużo instrukcji |
| Python, 40 razy `sleep(0,05)` | 0,02 | 1,35 | 7 | czekanie |

Progi robocze skryptu: wykorzystanie < 0,3 czekanie; IPC < 0,8 i chybienia > 10 pamięć; IPC ≥ 1,5
procesor. To hipoteza do sprawdzenia profilem, nie werdykt.

## Rozrzut: jedno uruchomienie nic nie znaczy

Zawsze `-r 5` albo więcej. Perf podaje po `+-` błąd średniej. Na tym serwerze przy obciążeniu 100+
(inne zadania) błąd czasu zegarowego sięgał 10–28%, a `task-clock` i `instructions` trzymały 1–4%.
Dlatego dowód zysku opierasz na czasie procesora, cyklach i instrukcjach; czas zegarowy jest
uzupełnieniem (wyjątek: zysk z usunięcia czekania widać **tylko** w czasie zegarowym).

## Pułapki pomiaru

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `perf stat -x,` daje liczby z przecinkiem dziesiętnym | ustawienia regionalne konta | `LC_ALL=C` (skrypt robi to sam) |
| licznik „liczono 74% czasu” | zbyt wiele zdarzeń sprzętowych naraz, multipleksowanie | najwyżej 4 zdarzenia sprzętowe, grupa `{cycles,instructions}` |
| `No supported events found` | `perf_event_paranoid=4` | `sudo perf …` |
| `<not supported>` przy zdarzeniu | zdarzenia nie ma w tej wirtualizacji | pomiń; zostaje `task-clock` i zdarzenia programowe |
| wynik dwóch uruchomień różni się 2x | obciążenie serwera | `uptime`, więcej powtórzeń, porównuj liczniki, nie czas |
| `sudo python3` to inny interpreter niż Twój | `secure_path` sudo | pełna ścieżka `$(command -v python3)` |

## Pomiar systemu w trybie odczytu

`sudo perf stat -a -e task-clock,context-switches -- sleep 3` pokazuje, ile procesorów zajmuje cały
serwer (próba: 99 236 ms task-clock w 3,97 s, czyli około 25 rdzeni zajętych). Nie więcej niż 10 s.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/pomiar-i-hipoteza.md`
