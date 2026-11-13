---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/trend-and-freshness.md
temat: "Trend z ostatniej godziny, opóźnienie odczytu i kiedy sięgnąć po dłuższą historię"
---

# Trend i świeżość odczytu

## Kiedy czytać ten plik

Gdy pytanie brzmi „od kiedy”, „czy rośnie”, „czy to chwilowe”, albo gdy nie wiesz, czy odczyt jest aktualny.

## Świeżość

Trzy czasy w dokumencie, wszystkie UTC:

| Pole | Co znaczy | Typowo |
|---|---|---|
| `wygenerowano` | złożenie odpowiedzi API | sekundy po `zebrano` |
| `serwery.<n>.zebrano` | koniec zbierania stanu serwera | 15-60 s wstecz od `wygenerowano` (11.10: 16 s) |
| `kontrole.zrodla[].zmierzono` | pomiar zewnętrznej kontroli | do `waznosc_s` wstecz (5400 s i 64800 s) |

Do sprawdzenia skutku zmiany odczekaj cztery minuty; krótszy czas mieści się w jednym zbieraniu. Gdy odpowiedź
musi być bieżąca, zmierz dla konkretnego wskaźnika samym programem (`df`, `cat /proc/pressure/cpu`, `sar 1 1`);
`danaco-diagnostic stan` zbiera od zera, ale wymaga roota (`subcommands-and-actions.md`).

## Trend

`trend.punkty[]` co 60 s przez ostatnią godzinę. Uruchom skrypt:

```bash
python3 "$SKILL_DIR/scripts/trend-stanu.py" "$TMPDIR/stan.json" --serwer danaco-nexus
```

Wynik z 11.10.2026 (60 punktów, 59 min): `cpu_proc` 99,8 do 99,5 (plateau), `pamiec_uzyta_proc` 39,8 do 59,7
(rośnie o 3,4 pkt na 10 min, zakres 27 do 69,7), `swap_uzyte_b` 16,4 do 12,8 GB (spada), `obciazenie` 144 do 207
(w ostatniej godzinie minimum 106), `psi_cpu` 55 do 71.

Czytanie:

| Obraz | Znaczy | Następny krok |
|---|---|---|
| plateau wysoko (CPU 99%, PSI 50-70% przez godzinę) | trwała praca ponad możliwości serwera, nie incydent | kto nią jest (`procesor.najwiecej`, `pid`+`grupa`), czy ją ograniczyć |
| rośnie liniowo | wyciek, narastająca kolejka albo coraz większy zbiór danych | zapisz tempo (np. +3,4 pkt/10 min) i policz czas do progu |
| skok w ostatnich punktach | nowe zdarzenie, nie trend | dziennik w oknie przed skokiem (`journalctl --since`) |
| piła | cykl: zadanie okresowe albo zrzut swapu | dopasuj okres do timerów (`zadania.lista[].harmonogram`) |
| spadek | problem ustępuje albo ktoś go naprawia | nie raportuj jako trwały bez sprawdzenia, czy `od` alarmu się odnawia |

Trend nie zawiera dysków. Zajętość dysku mierz dwoma odczytami w odstępie minut (`df` albo `dyski[]` z dwóch
pobrań API) i nie ekstrapoluj z dwóch punktów: 11.10 wolne miejsce na `/danaco` miało 128,9 GB (pomiar kontroli,
00:59), 100,0 GB (stan 01:40), 109,9 GB (stan 01:45); zmieniało się w obie strony, bo ktoś czyścił katalogi, a ktoś inny
zapisywał.

## Kiedy sar

Trend kończy się godzinę wstecz. Do „co było w nocy”, „o której zaczął się szczyt wczoraj”: `sar` (próbki co
10 minut przez 7 dni, UTC). `LC_ALL=C sar -q -s 22:00:00 -e 23:59:59` pokazuje `ldavg-1` i `runq-sz`.
Okno czasu rozpoczynające się dłużej niż godzinę wstecz zawsze przez `sar`, nie przez `trend`.
Sprawdzenie na żywo, czy obciążenie to procesor, a nie dysk: `LC_ALL=C sar -q 1 1`, kolumny `runq-sz` (gotowe do pracy)
i `blocked` (czekające na dysk). 11.10: `runq-sz` 240-256, `blocked` 0-1, czyli praca procesorowa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/trend-and-freshness.md`
