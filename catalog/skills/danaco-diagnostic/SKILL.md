---
name: danaco-diagnostic
description: "danaco-diagnostic: stan wszystkich serwerów Danaco jako JSON (API http://127.0.0.1:9180/api/stan, polecenie danaco-diagnostic stan, samokontrola sprawdz) i metoda diagnozy od stanu do przyczyny: odczyt procesora z PSI, pamięci i swapu, dysków, usług, zadań, kopii Veeam i trendu z ostatniej godziny, progi i alarmy z oceną wagi, rozpoznanie fałszywych alarmów (zadanie pominięte przez exec-condition, licznik od rozruchu, szum konfiguracji), porównanie serwerów, wskazanie programu do dowodu (journalctl, perf, sar, top, smartctl, ss, bpftrace, df) i raport stan, alarm, dowód, przyczyna, zalecenie. Sięgaj po ten skill zawsze na początku diagnozy serwera: co się dzieje, dlaczego zwalnia, czy są alarmy i czy prawdziwe, czy kopia się wykonała, ile miejsca, który serwer jest obciążony, od kiedy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: API 127.0.0.1:9180 (także 10.77.0.2:9180 w danaco-vrack) bez roota; polecenie danaco-diagnostic stan i sprawdz wymagają roota (sudo); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1221
  program: danaco-diagnostic
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "992e18e (kontrakt 1)"
---

# danaco-diagnostic: od stanu serwerów do przyczyny

Usługa `danaco-diagnostic` co kilkadziesiąt sekund zbiera stan pięciu serwerów Danaco, liczy alarmy według
progów i oddaje całość jako jeden dokument JSON. To początek każdej diagnozy: zanim uruchomisz `top`,
`journalctl` czy `smartctl`, sprawdź, co serwer już wie o sobie. Stan jest mapą; dowód daje dopiero program
wskazany przez alarm. Pracuj tylko w trybie odczytu: diagnoza nie zmienia progów, usług ani procesów.

Ta paczka uczy czterech rzeczy, których model sam nie robi:

1. **Czytać stan jak lekarz wyniki.** Alarm to przekroczony próg, nie diagnoza. Obciążenie 211 to 6,6 na wątek
   (32 wątki), a PSI procesora 72% mówi, że kolejka jest prawdziwa. Użycie 99% bez PSI to zdrowa praca.
2. **Rozpoznawać fałszywe alarmy dowodem.** Z 40 alarmów nexusa 11.10.2026 trzy tematy to realny stan
   (procesor, dysk, swap), jeden to fałszywa awaria zadania (`exec-condition`), dwanaście to zgodność konfiguracji
   Claude, a jeden to licznik od rozruchu.
3. **Odsyłać, nie dublować.** Stan wskazuje obszar; gotowa paczka wiodąca (`journalctl`, `perf`, `sar`, `top`...)
   daje dowód. Ta paczka nie opisuje ich obsługi.
4. **Raportować w stałym układzie:** stan, alarm, dowód, przyczyna, zalecenie. Przyczyna to łańcuch zdarzeń
   (dysk pełny, więc migawka kopii nie ma miejsca, więc alarm kopii), nie lista alarmów.

## 1. Kiedy ta paczka, kiedy inny program

| Pytanie | Program |
|---|---|
| zbiorczy stan serwerów, alarmy, progi, trend godzinny, porównanie serwerów | **`danaco-diagnostic`** (ta paczka) |
| dlaczego usługa padła, co było w dzienniku, kto zabił proces | `journalctl` |
| obciążenie z przeszłości, o której zaczął się szczyt | `sar` |
| kto zajmuje procesor teraz, szczegóły jednego procesu | `top`, `ps` |
| gdzie spędzany jest czas w procesie lub jądrze | `perf`, `bpftrace`, `runqlat-bpfcc` |
| zdrowie dysku, macierz | `smartctl`, `nvme`, `mdadm` |
| połączenia i trasa sieciowa | `ss`, `ip`, `mtr` |
| zajętość miejsca i kto ją tworzy | `df`, `du` |
| porządek katalogów, zapis programów | `danaco-directory-check`, `danaco-write-check` |

Pełna mapa obszar alarmu do programu: `references/from-alarm-to-program.md`.

## 2. Pierwsze trzy minuty

```bash
curl -s -m 20 http://127.0.0.1:9180/api/stan > "$TMPDIR/stan.json"
test -s "$TMPDIR/stan.json" && python3 $SKILL_DIR/scripts/podsumuj-stan.py "$TMPDIR/stan.json" --bez-informacji
python3 $SKILL_DIR/scripts/rozpoznaj-falszywe.py "$TMPDIR/stan.json" --serwer danaco-nexus | cut -f1 | sort | uniq -c
python3 $SKILL_DIR/scripts/trend-stanu.py "$TMPDIR/stan.json" --serwer danaco-nexus
python3 $SKILL_DIR/scripts/porownaj-serwery.py "$TMPDIR/stan.json"
```

1. Odpowiedź ma ok. 890 KB: do pliku, nigdy na ekran.
2. Pierwsze pytanie: czy serwer jest osiągalny, a jeśli nie, czy jest wyłączony zamierzenie (`wylaczony: true`).
3. Drugie: PSI i obciążenie na wątek, pamięć dostępna i zapis wymiany, dyski ponad progiem.
4. Trzecie: który alarm wymaga dowodu, a który jest szumem; wskazany obszar bierzesz do programu z mapy.

## 3. Budowa dokumentu (skrót)

| Klucz | Zawartość |
|---|---|
| `wygenerowano`, `zrodlo`, `wersja_kontraktu`, `progi` | czas, serwer API, wersja formatu, 11 par progów |
| `serwery.<nazwa>` | `osiagalny`, `wylaczony`, `zebrano`, `procesor`, `pamiec`, `dyski`, `uslugi`, `kontenery`, `procesy`, `siec`, `sesje`, `kosz`, `kopie`, `strony`, `zadania`, `kontrole`, `aktualizacje`, `zdrowie_dyskow`, `maszyny`, `danaco_config`, `alarmy`, `trend` |
| `alarmy[]` | `id` (`obszar:klucz:poziom`), `poziom`, `obszar`, `tekst`, `od`, `cel`, `rada` |
| `trend.punkty[]` | co 60 s przez godzinę: CPU, pamięć, swap, obciążenie, PSI |

Każde pole z pułapkami i przykładami `jq`: `references/state-fields.md`.

## 4. Jak myśleć o alarmie

- **Waga to skutek, nie poziom.** Czy skutek już jest (nieudana kopia), jak długo trwa (`od`), czy drugi
  wskaźnik mówi to samo, czy da się to naprawić bez zmiany stanu (`references/thresholds-and-alarms.md`).
- **Trzy źródła alarmów:** wbudowane (świeże), `kontrola:` (zapisane osobno, bywają sprzed 40 minut) i `config:`
  (zgodność konfiguracji Claude, nie zasoby). Liczbę o dysku bierz z `dyski[]`, nie z alarmu kontroli.
- **Alarmu może zabraknąć.** Swap 75% przy progu 60 nie dał alarmu swapu; był alarm wymiany stron. Podawaj liczby
  z pól.
- **Kod albo `blad` to nie awaria.** Zadanie z `wynik_systemd: exec-condition` jest pominięte, a kod 1 programu
  kontroli znaczy „znaleziono naruszenia” (`references/false-alarms.md`).

## 5. Czego ten program nie widzi

- Treści dziennika, wątków i wywołań jądra: to `journalctl`, `perf`, `bpftrace`.
- Historii starszej niż godzina: `sar` (7 dni, próbki co 10 minut, UTC).
- Zdarzeń między zbieraniami (20-60 s) i krótkich skoków.
- Przyczyny: stan podaje próg i obszar, przyczynę ustala dowód z drugiego programu.

## 6. Przepisy

Przepisy używają odczytu API albo zapisanych dokumentów z `assets/`. Zmieniających stan podpoleceń nie ma wśród
przepisów uruchamianych; opisane są niżej i w `references/subcommands-and-actions.md`.

### Przepis 1: pomoc i podpolecenia

```bash przepis
danaco-diagnostic --help | grep -E '^\s+(stan|sprawdz)\s'
# oczekiwane: stan
# oczekiwane: sprawdz
```

### Przepis 2: stan z API i podsumowanie

```bash przepis
curl -s -m 20 http://127.0.0.1:9180/api/stan > stan.json
test -s stan.json
python3 $SKILL_DIR/scripts/podsumuj-stan.py stan.json --serwer danaco-nexus
# oczekiwane: danaco-nexus: osiągalny
# oczekiwane: alarmy
```

### Przepis 3: progi alarmowe

```bash przepis
curl -s -m 20 http://127.0.0.1:9180/api/stan | jq -c '.progi.dysk_proc, .progi.obciazenie_na_watek'
# oczekiwane: [85,95]
```

### Przepis 4: podsumowanie dokumentu wzorcowego

```bash przepis
python3 $SKILL_DIR/scripts/podsumuj-stan.py $SKILL_DIR/assets/stan-przyklad.json
# oczekiwane: danaco-nexus: osiągalny, CPU 93.5%, obciążenie 72.7 na 32 wątki
# oczekiwane: [krytyczny] procesor: Procesor jest przeciążony
# oczekiwane: danaco-system: nieosiągalny (Serwer danaco-system jest wyłączony.)
```

### Przepis 5: fałszywe alarmy z odczytu 11.10.2026

```bash przepis
python3 $SKILL_DIR/scripts/rozpoznaj-falszywe.py $SKILL_DIR/assets/stan-odczyt-2026-10-11.json | cut -f1,3
# oczekiwane: pominiete-nie-awaria	zadanie:danaco-nexus-2-releases-intake.timer:blad:ostrzezenie
# oczekiwane: licznik-od-rozruchu	pamiec:oom:informacja
# oczekiwane: serwer-wylaczony	danaco-system
```

### Przepis 6: porównanie serwerów z oceną progów

```bash przepis
python3 $SKILL_DIR/scripts/porownaj-serwery.py $SKILL_DIR/assets/stan-odczyt-2026-10-11.json
# oczekiwane: obciążenie na wątek
# oczekiwane: 6.60!!
# oczekiwane: danaco-web: wyłączony albo nieosiągalny
```

### Przepis 7: trend z ostatnich punktów

```bash przepis
python3 $SKILL_DIR/scripts/trend-stanu.py $SKILL_DIR/assets/stan-odczyt-2026-10-11.json --serwer danaco-nexus
# oczekiwane: psi_cpu
# oczekiwane: pamiec_uzyta_proc
```

### Przepis 8: dowód z drugiego programu, kolejka procesora

```bash przepis
LC_ALL=C sar -q 1 1 | grep -E 'runq-sz|Average:'
# oczekiwane: runq-sz
# oczekiwane: Average:
```

### Przepis 9: jednorazowe zebranie stanu (root)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); konto `danaco-official` nie czyta pliku ustawień usługi, a przepisy uruchamiane nie mogą używać sudo
sudo danaco-diagnostic stan > biezacy.json
test -s biezacy.json && jq -r '"\(.serwer) osiagalny=\(.osiagalny)"' biezacy.json
```

### Przepis 10: samokontrola instalacji (root)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) do odczytu ustawień usługi
sudo danaco-diagnostic sprawdz | head -12
```

## 7. Pułapki

1. Wypisanie całego JSON zapełnia kontekst; zawsze plik i filtr.
2. `danaco-diagnostic stan` i `sprawdz` jako `danaco-official` zawodzą (brak dostępu do `ustawienia.json`), a przekierowanie
   zostawia pusty plik. Domyślna droga to API; `sudo` tylko dla odczytu świeższego niż 20-60 s (ok. 25 s).
3. Stan z API ma opóźnienie `wygenerowano` minus `zebrano` (11.10: 16 s); skutek zmiany sprawdzaj po 4 minutach.
4. `od` alarmu bywa bez końcówki `Z`; obie formy to UTC.
5. Alarm `kontrola:` jest zapisany osobno i bywa starszy; wiek w `kontrole.zrodla[].zmierzono`.
6. `krytyczny: true` w procesie to usługa chroniona, nie poziom awarii; jej procesów nie zatrzymujesz.
7. `oom_od_rozruchu` jest sumą od rozruchu; ostatnie zdarzenie ustal w dzienniku jądra.
8. Serwery wyłączone (jak wpisy w dokumentach przykładowych `assets/`) mają `osiagalny: false` i
   `wylaczony: true`: stan zamierzony, brak danych, nie alarm.
9. Podpolecenia `wykonaj-podpisane`, `pliki`, `poczta`, `aktualizuj`, `usluga`, `strona`, `asystent` zmieniają stan
   serwera lub uruchamiają procesy; poza diagnozą, tylko na polecenie właściciela.
10. Zatrzymanie procesu tylko po PID; nigdy `pkill` ani `killall` po nazwie.

## 8. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Co się dzieje z serwerem?” | `podsumuj-stan.py`, potem `rozpoznaj-falszywe.py`, potem program z mapy dla alarmu `do-dowodu` |
| „Dlaczego zwalnia?” | PSI i obciążenie na wątek, `procesor.najwiecej`, `trend-stanu.py`, `sar -q 1 1` (przykład 1) |
| „Czy kopia się wykonała?” | `jq '.serwery["danaco-nexus"].kopie.sesje[] \| select(.rodzaj=="Backup")' stan.json`, potem `df` (przykład 2) |
| „Ile miejsca?” | `jq -r '.serwery[].dyski[]? \| "\(.punkt) \(.uzycie_proc)%"' stan.json`, potem `df` i `du` |
| „Czy zadania działają?” | `zadania.lista[]` z `wynik_systemd`, potem `journalctl -u` (przykład 3) |
| „Od kiedy tak jest?” | `od` alarmu, `trend-stanu.py`, poza godziną `sar` |
| „Który serwer jest obciążony?” | `porownaj-serwery.py` |
| „Czy brakuje pamięci?” | `pamiec.dostepne_b`, `wymiana_wy_na_s`, `oom_od_rozruchu` i dziennik jądra (przykład 4) |

## 9. Kontrola wyniku przed oddaniem

1. Czas odczytu podany; wniosek o dysku z `dyski[]` albo `df`.
2. Obciążenie podane na wątek, z PSI.
3. Każdy alarm krytyczny i ostrzeżenie ma etykietę: przyczyna z dowodem, fałszywy z uzasadnieniem, niezwiązany.
4. Dowód z drugiego programu, nie tylko z tego samego JSON.
5. Żadnych zmian stanu w diagnozie; zalecenia z wykonawcą.
6. Raport w układzie z `references/diagnosis-report.md`.

## 10. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/workflow.md](references/workflow.md) | gdy zaczynasz diagnozę i chcesz znać kolejność kroków i decyzje na każdym etapie |
| [references/state-fields.md](references/state-fields.md) | gdy filtrujesz JSON i nie masz pewności, co znaczy pole albo skąd bierze się sprzeczność liczb |
| [references/thresholds-and-alarms.md](references/thresholds-and-alarms.md) | gdy oceniasz wagę alarmu, wartości progów albo różnicę między alarmem wbudowanym a kontrolą |
| [references/false-alarms.md](references/false-alarms.md) | zanim wpiszesz alarm do raportu jako awarię albo przyczynę |
| [references/trend-and-freshness.md](references/trend-and-freshness.md) | gdy pytanie brzmi od kiedy, czy rośnie, czy odczyt jest aktualny |
| [references/server-comparison.md](references/server-comparison.md) | gdy porównujesz serwery albo oceniasz, czy wartość jest normalna dla danej roli |
| [references/from-alarm-to-program.md](references/from-alarm-to-program.md) | gdy masz alarm i szukasz programu, który da dowód |
| [references/worked-examples.md](references/worked-examples.md) | gdy chcesz zobaczyć całą drogę od odczytu do raportu na prawdziwych danych |
| [references/common-agent-mistakes.md](references/common-agent-mistakes.md) | przed pierwszym poleceniem diagnozy i gdy wynik wygląda zbyt prosto |
| [references/subcommands-and-actions.md](references/subcommands-and-actions.md) | gdy `stan` nie działa na koncie, albo w JSON widzisz akcje i pytasz, czy je wykonać |
| [references/diagnosis-report.md](references/diagnosis-report.md) | przed napisaniem wyniku dla właściciela |
| [scripts/podsumuj-stan.py](scripts/podsumuj-stan.py) | gdy chcesz z dokumentu stanu krótkie podsumowanie serwerów, PSI, pamięci, dysków i alarmów z wiekiem |
| [scripts/rozpoznaj-falszywe.py](scripts/rozpoznaj-falszywe.py) | gdy chcesz posortować alarmy na wymagające dowodu i szum |
| [scripts/trend-stanu.py](scripts/trend-stanu.py) | gdy chcesz opis trendu godzinnego z nachyleniem i werdyktem |
| [scripts/porownaj-serwery.py](scripts/porownaj-serwery.py) | gdy chcesz tabelę serwerów z oceną wskaźników względem progów |
| [assets/stan-przyklad.json](assets/stan-przyklad.json) | gdy potrzebujesz małego dokumentu do sprawdzenia filtra albo skryptu |
| [assets/stan-odczyt-2026-10-11.json](assets/stan-odczyt-2026-10-11.json) | gdy potrzebujesz odczytu z przeciążonym procesorem, pełnym dyskiem i fałszywym alarmem zadania do ćwiczeń i porównań |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `SKILL.md`
