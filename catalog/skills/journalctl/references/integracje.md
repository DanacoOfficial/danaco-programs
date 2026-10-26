---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/integracje.md
temat: "Współpraca journalctl z innymi programami diagnostyki: danaco-diagnostic, lnav, dmesg, systemctl, jq, duckdb, perf, bpftrace, sar"
---

# Integracje z innymi programami

## Kiedy czytać ten plik

Gdy dziennik odpowiada tylko na część pytania i trzeba wskazać program, który dopowie resztę. Ta paczka nie
dubluje opisów tamtych programów; podaje, kiedy po nie sięgnąć i jak przekazać wynik.

## Mapa

| Potrzeba | Program | Co daje ponad dziennik | Jak przekazać |
|---|---|---|---|
| zbiorczy obraz stanu serwera na początku diagnozy | `danaco-diagnostic` | procesy, dyski, pamięć, usługi w jednym przeglądzie | wynik wskazuje usługę i okno; potem `journalctl` z oknem |
| stan usługi teraz, `failed`, liczba restartów, timery | `systemctl` | `show -p Result,NRestarts,ExecMainStatus`, `--failed`, `list-timers`, `cat` (treść jednostki) | po `journalctl -u`, by porównać stan z historią; zmian usług nie wykonujesz |
| logi aplikacji w plikach, interaktywna nawigacja, wiele formatów | `lnav` | filtry, histogram, podświetlanie, łączenie plików z dziennikiem | `journalctl -o short-iso` do pliku w `$TMPDIR` albo `lnav` czyta dziennik |
| bufor jądra bieżącego rozruchu | `dmesg` | znaczniki czasu monotoniczne, poziomy; szybki odczyt | do porównania z `journalctl -k`; dziennik ma też poprzednie rozruchy |
| liczenie i wybór pól z JSON | `jq` | filtry, `@tsv`, `group_by` | `journalctl -o json \| jq` |
| zapytania SQL na dużym wyniku, rozkłady godzinowe | `duckdb` | agregacje, okna, `QUALIFY`, wiele plików | `scripts/statystyka-bledow.sh`, `read_json(..., format='newline_delimited')` |
| obciążenie procesora, pamięci i dysku z przeszłości | `sar` | metryki, których dziennik nie przechowuje | przedział czasu z dziennika wskazuje okno do `sar` |
| kto zużywa procesor i pamięć teraz, profilowanie | `perf` | próbkowanie, zdarzenia sprzętowe | po wskazaniu procesu z dziennika |
| śledzenie jądra i aplikacji na żywo (kto alokuje, kto czeka na dysk) | `bpftrace` | zdarzenia, histogramy | gdy dziennik pokazuje OOM lub opóźnienia bez wskazania sprawcy |
| porty usługi, połączenia | `ss` | stan gniazd | po błędach „Address already in use", „Connection refused" |
| kondycja dysku | `smartctl`, `nvme` | SMART | po wierszach `I/O error` w dzienniku |
| przydział miejsca na dysku | `df`, `du`, `dust`, `ncdu` | gdzie jest miejsce | po „No space left on device"; dziennik rzadko jest przyczyną |

## Granica: czego dziennik nie zastąpi

- metryki (procesor, pamięć w czasie): `sar`; dziennik zawiera tylko komunikaty;
- ruch sieciowy: `tcpdump`, `ss`; dziennik zna tylko zdarzenia (odrzucenia zapory, zmiany łącza);
- logi aplikacji zapisywane do własnych plików: `tail`, `lnav`, `grep`;
- historia pakietów: `/var/log/apt/history.log`, `apt history-list`;
- stan sprzętu (SMART, temperatury): `smartctl`, `nvme`, `sensors`; dziennik pokazuje, co zgłosiło jądro.

## Przekazanie wyniku do `lnav`

```bash
sudo journalctl -q --no-pager --since "2026-10-10 21:00" --until "2026-10-10 22:00" -o short-iso > $TMPDIR/okno.log
lnav $TMPDIR/okno.log
```

W pliku mogą być sekrety: zapisuj w `$TMPDIR` z `umask 077`, nie w `~`, i usuń po pracy. Obsługę `lnav`
opisuje jego paczka.

## Przekazanie wyniku do `duckdb`

```bash
sudo journalctl -q --no-pager -b -p err -o json --output-fields=__REALTIME_TIMESTAMP,PRIORITY,MESSAGE,_SYSTEMD_UNIT,UNIT > $TMPDIR/err.ndjson
duckdb -c "SELECT count(*) FROM read_json('$TMPDIR/err.ndjson', format='newline_delimited', ignore_errors=true, columns={__REALTIME_TIMESTAMP:'VARCHAR', PRIORITY:'VARCHAR', MESSAGE:'VARCHAR', UNIT:'VARCHAR', _SYSTEMD_UNIT:'VARCHAR'})"
```

Szczegóły rozkładów i grupowania komunikatów: `references/json-i-analiza.md`; reguły pracy z `duckdb`
(wczytywanie jawne, rozliczenie wierszy): paczka `duckdb`.

## Przekazanie do `systemctl`

Po dowodzie z dziennika sprawdź stan: `systemctl show -p ActiveState,SubState,Result,NRestarts,ExecMainStatus nazwa.service`
oraz `systemctl cat nazwa.service` (zależności, limity, `Restart=`). Zmiany usług nie należą do diagnozy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/integracje.md`
