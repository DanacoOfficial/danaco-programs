---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/false-alarms.md
temat: "Fałszywe i niezwiązane alarmy z prawdziwego odczytu: jak je rozpoznać dowodem w trzech pytaniach"
---

# Fałszywe alarmy i ich rozpoznanie

## Kiedy czytać ten plik

Zanim wpiszesz alarm do raportu jako przyczynę albo awarię. Na odczycie z 11.10.2026 nexus miał 40 alarmów:
5 krytycznych, 30 ostrzeżeń, 5 informacji. Rzeczywiście dotyczyły stanu serwera trzy tematy: procesor, dysk i
swap. Reszta to szum albo skutki.

## Trzy pytania przed uznaniem alarmu

1. **Czy pole źródłowe to potwierdza?** Alarm o zadaniu: `zadania.lista[].wynik_systemd`. Alarm o dysku:
   `dyski[]` i `df`. Alarm o pamięci: `pamiec.*`.
2. **Czy dowód z drugiego programu zgadza się?** Dziennik (`journalctl -u`), `systemctl show -p Result`, `df`.
3. **Czy alarm opisuje chwilę, czy liczbę skumulowaną?** Licznik od rozruchu nie jest bieżącym stanem.

## Rozpoznane przypadki

| Alarm (id) | Co jest naprawdę | Dowód |
|---|---|---|
| `zadanie:danaco-nexus-2-releases-intake.timer:blad` | **fałszywa awaria.** Timer co 15 min sprawdza skrzynkę przyjęć; gdy pusta, `ExecCondition` kończy się niezerowym kodem i systemd pomija usługę | `wynik_systemd: "exec-condition"`, `kod_wyjscia: null`; `systemctl show danaco-nexus-2-releases-intake.service -p Result` daje `exec-condition`; `journalctl -u`: „Skipped due to 'exec-condition'” |
| `zadanie:danaco-programs-write-check.timer:blad` | prawdziwy kod 1, ale nie awaria programu: kontrola kończy się 1, gdy znajdzie naruszenia. Sprawdź treść, nie kod | `wynik_systemd: "exit-code"`, `kod_wyjscia: 1`; dziennik: „Raport: ... naruszenia: 2422” tuż przed „status=1/FAILURE” |
| `pamiec:oom:informacja` („62 procesy zamknięte”) | licznik od rozruchu (08.10), nie zdarzenie bieżące | `oom_od_rozruchu: 62`; kiedy ostatnie: `journalctl -k -g 'Out of memory'` |
| `config:inaczej:*`, `config:poza-rejestrem`, `config:binarka-spoza-code-cli`, `config:kod-*` (12 alarmów na nexusie) | zgodność sposobu uruchamiania Claude z rejestrem miejsc; nie zasoby | obszar `config`; nie ma pola wydajności do sprawdzenia |
| `strony:https:danaco-core.pl:informacja` | domena wskazuje na serwer bez witryny w Caddy; stan zamierzony do rozstrzygnięcia przez właściciela, poziom informacja | `strony.wyniki[]` dla adresu: `stan`, `powody` |
| `powiadomienie:<usluga>:informacja` | zdarzenie z ostatniej doby (usługa się zatrzymała); może już działać | `uslugi[]` dla jednostki: `stan` teraz |
| `serwery.danaco-system|web|data` z `osiagalny: false` | wyłączone zamierzenie (`wylaczony: true`, `powod`) | brak alarmów, brak danych; nie raportuj jako awarii |
| `kontrola:zajetosc-dysku:pamiec-*` (limity cache: node, npm, uv, pnpm, go-build) | przekroczenie limitu katalogu pamięci podręcznej, nie dysku; wolne miejsce zależy od `dyski[]` | wartość w tekście to rozmiar katalogu; porównaj z `dyski[]` |
| `kontrola:zajetosc-dysku:maszyny-studio-projektowe-*` („wolumen zajęty w 88%”) | wolumeny pętli maszyn wirtualnych, osobne od `/danaco` | `dyski[]` dla `/danaco/danaco-vm-*` albo `maszyny.strefy[]` |

Zasada ogólna dla alarmu zadania: `blad` w `wynik` nie rozstrzyga. Rozstrzyga `wynik_systemd`:

| `wynik_systemd` | Znaczenie |
|---|---|
| `success` | zadanie się wykonało |
| `exit-code` | program zakończył się niezerowym kodem; czytaj dziennik, bo niektóre programy zwracają kod 1 jako wynik |
| `exec-condition` | warunek startu niespełniony, usługa pominięta, to nie awaria |
| `timeout`, `signal`, `core-dump`, `oom-kill` | prawdziwa awaria |
| `null` przy `wynik: "brak"` | timer jeszcze nie zadziałał |

## Fałszywe uspokojenie

Odwrotność też zdarza się: brak alarmu nie znaczy braku problemu (swap 75% bez alarmu `swap_proc`, rozdział
`thresholds-and-alarms.md`), a `uzycie_proc` 99% procesora bez kolejki (PSI poniżej 25%) to wykorzystanie, nie przeciążenie.

## Skrypt

`scripts/rozpoznaj-falszywe.py` klasyfikuje alarmy z samych pól dokumentu na `do-dowodu`, `pominiete-nie-awaria`,
`nie-wydajnosc`, `licznik-od-rozruchu`, `informacja`, `serwer-wylaczony`. Klasa `do-dowodu` nie znaczy
„prawdziwy”: znaczy, że skrypt nie ma powodu go odrzucić i trzeba go potwierdzić. Klasy odrzucające
potwierdź jednym poleceniem z tabeli.

```bash
python3 "$SKILL_DIR/scripts/rozpoznaj-falszywe.py" "$TMPDIR/stan.json" --serwer danaco-nexus | cut -f1 | sort | uniq -c
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/false-alarms.md`
