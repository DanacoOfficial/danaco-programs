---
name: journalctl
description: "journalctl (systemd 259): dziennik systemd jako narzędzie diagnozy awarii, od objawu do przyczyny. Okno czasu wokół zdarzenia (--since, --until, kursory), usługa i jej łańcuch zależności (-u, _SYSTEMD_UNIT, _PID, SYSLOG_IDENTIFIER), priorytety, jądro (-k: OOM killer, dysk, sieć), poprzednie rozruchy i przyczyna restartu (--list-boots, -b -1), wyjście JSON do liczenia błędów na usługę i godzinę (jq, duckdb), pierwszy błąd w łańcuchu, --grep z polskim tekstem, śledzenie na żywo, rozmiar i rotacja dziennika (tylko pomiar), maskowanie sekretów, raport objaw, dowód, przyczyna, naprawa, potwierdzenie. Sięgaj przy: dlaczego usługa pada, co się stało przed restartem, kto zabił proces, co psuło się od rozruchu, skąd tyle błędów w logach."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie journalctl, pełny dziennik przez sudo; danaco-kvm-gra2: /usr/bin/journalctl przez ssh danaco-kvm-gra2 (konto `danaco-official` nie należy do grup adm i systemd-journal, więc cały dziennik czyta przez sudo -n)"
metadata:
  danaco-id: danaco-id-1201
  program: journalctl
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "259"
---

# journalctl: od objawu do przyczyny

Dziennik systemd to zapis zdarzeń w czasie z polami (`_SYSTEMD_UNIT`, `_PID`, `PRIORITY`, `_BOOT_ID`), a nie
plik tekstowy. Diagnoza z niego to rozumowanie, nie wyszukiwanie: **objaw, okno czasu, sprawca, pierwszy błąd
w łańcuchu, przyczyna, naprawa, potwierdzenie**. Model, zapytany „dlaczego usługa padła", zwykle uruchamia
`journalctl -u X -n 100`, czyta ostatnie wiersze i zgaduje. Ostatnie wiersze to skutki, a przyczyna leży
wcześniej, często w innej jednostce albo w jądrze. Ta paczka uczy trzech rzeczy, których model nie robi sam:

1. **Wokół zdarzenia, nie na końcu.** Okno czasu od minut przed pierwszym objawem, bez filtra usługi, potem zawężanie.
2. **Liczyć, nie czytać.** 61 514 wpisów `err` jednego programu (`austin`) w 15 minut to szum, nie awaria usługi; ranking źródeł
   i rozkład godzinowy (`scripts/statystyka-bledow.sh`) mówią, gdzie patrzeć. Czytanie surowych wierszy tego nie pokaże.
3. **Dowód w wierszach.** Każde twierdzenie o przyczynie ma cytat z dziennika (czas, jednostka, treść, po masce
   sekretów), a naprawa ma potwierdzenie z dziennika po zmianie.

Wszystko ćwiczono 11.10.2026 na prawdziwym dzienniku danaco-nexus tylko w trybie odczytu, a awarie odtwarzano
na własnych jednostkach przejściowych (`systemd-run --user`, nazwy `danaco-proba-*`, opcja `--collect`).

## 1. Kiedy ta paczka, kiedy inny program

| Pytanie | Program |
|---|---|
| dlaczego padło, co było przed, kto zabił, ile błędów, od kiedy | **`journalctl`** (ta paczka) |
| zbiorczy stan serwera na start diagnozy | `danaco-diagnostic` |
| stan usługi teraz, czy `failed`, timery | `systemctl` |
| plik logu aplikacji, interaktywne przeglądanie, wiele formatów | `lnav` |
| bufor jądra bieżącego rozruchu, tylko jądro | `dmesg` |
| liczenie i zapytania SQL na wyniku `-o json` | `jq`, `duckdb` |
| obciążenie z przeszłości (procesor, pamięć, dysk) | `sar` |
| jądro w czasie rzeczywistym, kto alokuje pamięć, kto czeka na dysk | `perf`, `bpftrace` |

Dziennik nie zawiera metryk, ruchu sieciowego ani plików logów aplikacji, które piszą do własnych plików.
Odsyłacze i granice: `references/integracje.md`.

## 2. Pierwsze trzy minuty

1. **Uprawnienia.** Na danaco-nexus pełny dziennik tylko `sudo journalctl`; bez niego pusty wynik to nie brak
   błędów (`references/uprawnienia-rozruchy-i-miejsce.md`). Na danaco-kvm-gra2 konto `danaco-official` czyta cały dziennik przez `sudo -n` (bez grup `adm` i `systemd-journal`).
2. **Ustal czas objawu** w UTC (serwery są w UTC) i rozruch (`--list-boots`).
3. **Przegląd liczbowy** zamiast czytania:

```bash
sudo journalctl -q --no-pager -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 8
```

4. **Pierwszy błąd w oknie**, nie najczęstszy:

```bash
sudo journalctl -q --no-pager --since "2026-10-10 21:00" --until "2026-10-10 21:30" -o json \
  | bash $SKILL_DIR/scripts/pierwszy-blad.sh 4 10
```

5. **Wiersze dowodowe** wokół pierwszego błędu: `scripts/okno-wokol.sh "RRRR-MM-DD GG:MM:SS" 20`.

Pełny przepływ i decyzje na każdym kroku: `references/przeplyw-pracy.md`.

## 3. Mapa narzędzi do pytań

| Chcę | Zapis |
|---|---|
| okno czasu | `--since "2026-10-10 21:00" --until "2026-10-10 21:30" --utc` albo `--since -30min` |
| wznowić odczyt od miejsca | `--show-cursor`, `--after-cursor=KURSOR`, `--cursor-file=PLIK` |
| usługa (także komunikaty systemd o niej) | `-u nazwa.service` |
| wiele usług wzorcem | `-u 'danaco-nexus-*'` (brak dopasowania: `Failed to add filter`, kod 1) |
| tylko to, co proces sam napisał | `_SYSTEMD_UNIT=nazwa.service` |
| jeden proces, jeden program | `_PID=1234`, `-t identyfikator` albo `SYSLOG_IDENTIFIER=` |
| priorytet i wyżej, zakres | `-p err`, `-p warning..err` |
| jądro | `-k` (z poprzednich rozruchów też: `-k -b -1`) |
| poprzedni rozruch | `--list-boots`, `-b -1`, `-b ID` |
| JSON do analizy | `-o json` i `jq` albo `duckdb` |
| wzorzec w treści | `-g 'wzorzec'` (polskie litery: `references/grep-i-polskie-znaki.md`) |
| na żywo z filtrem | `timeout 60 journalctl -f -n 0 -u nazwa -p warning` |
| rozmiar | `journalctl --disk-usage` (pomiar; bez `--vacuum-*`) |

## 4. Zasady pracy

1. **Tylko odczyt na produkcji.** Nie restartuj, nie zatrzymuj, nie zmieniaj usług serwera, nie czyść dziennika.
   Awarię do nauki lub dowodu odtwarzasz na własnej jednostce: `scripts/jednostka-probna.sh`.
2. **Sekrety nigdy na ekran.** Wszystko, co wklejasz do raportu lub pliku, przechodzi przez
   `scripts/maskuj-sekrety.sh`; dziennik bywa pełen haseł z wierszy poleceń i adresów URL
   (`references/sekrety-w-dzienniku.md`).
3. **Okno jawne, w UTC, w raporcie.** Bez `--since`/`-b` wynik obejmuje tygodnie i nie da się go powtórzyć.
4. **Format `-o short-iso` albo `-o json`**, nigdy domyślny z nazwą miesiąca (zależy od języka).
5. **Liczba i dowód.** „Dużo błędów" nie jest wynikiem; „61 514 wpisów programu `austin` między 03:08 a 03:23, bez skutków w usługach" jest.
6. **Skutek nie jest przyczyną.** Proces, który „invoked oom-killer", i usługa, która zgłosiła błąd jako
   ostatnia, to zwykle świadkowie; sprawcę wskazuje kolejność czasu i pole `UNIT`/`cpuset`/`constraint`.
7. **Naprawa kończy się potwierdzeniem w dzienniku** (brak nowych wpisów w oknie po zmianie), nie słowem „gotowe".

## 5. Przepisy sprawdzalne

Przepisy działają bez `sudo` na własnych wpisach i własnych jednostkach przejściowych użytkownika; nic nie
dotyka usług serwera. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu

```bash przepis
journalctl --version | sed -n 1p
# oczekiwane: systemd 259
```

### Przepis 2: awaria z kodem wyjścia na jednostce próbnej

Jednostka próbna kończy się kodem 2 i zostawia w dzienniku wiersz o przyczynie oraz wiersz o wyniku.

```bash przepis
bash $SKILL_DIR/scripts/jednostka-probna.sh exit
# oczekiwane: brak pliku konfiguracji
# oczekiwane: status=2/INVALIDARGUMENT
# oczekiwane: Failed with result 'exit-code'
```

### Przepis 3: zabicie przez OOM killera po przekroczeniu limitu pamięci

Wynik `oom-kill` w jednostce pochodzi z jądra, nie z aplikacji; tak wygląda w dzienniku.

```bash przepis
bash $SKILL_DIR/scripts/jednostka-probna.sh oom
# oczekiwane: The kernel OOM killer killed some processes in this unit
# oczekiwane: Failed with result 'oom-kill'
```

### Przepis 4: pętla restartów kończy się „Start request repeated too quickly"

```bash przepis
# limit: 60
bash $SKILL_DIR/scripts/jednostka-probna.sh restart
# oczekiwane: Scheduled restart job, restart counter is at 3
# oczekiwane: Start request repeated too quickly
```

### Przepis 5: pierwszy błąd w łańcuchu zdarzeń

Trzy źródła zgłaszają błąd w odstępach; ranking według liczby wskazałby ostatnie, kolejność czasu wskazuje
pierwsze (`baza`), a pozostałe to skutki.

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i-baza" err "brak pliku konfiguracji" > /dev/null
sleep 1
bash $SKILL_DIR/scripts/wpis-probny.sh "$i-kolejka" err "kolejka niedostępna" "kolejka niedostępna ponownie" > /dev/null
sleep 1
bash $SKILL_DIR/scripts/wpis-probny.sh "$i-klient" err "klient bez połączenia" "klient bez połączenia" "klient bez połączenia" > /dev/null
journalctl -q --no-pager -t "$i-baza" -t "$i-kolejka" -t "$i-klient" -o json | bash $SKILL_DIR/scripts/pierwszy-blad.sh 3 5
# oczekiwane: baza,brak pliku konfiguracji
```

### Przepis 6: ranking źródeł i rozkład godzinowy w duckdb

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" err "blad A" "blad B" "blad C" > /dev/null
journalctl -q --no-pager -t "$i" -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 3
# oczekiwane: danaco-skill-test
# oczekiwane: razem
```

### Przepis 7: kursor, czyli czytanie tylko tego, co nowe

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "stary 1" "stary 2" > /dev/null
kursor=$(journalctl -q --no-pager -t "$i" -n 1 -o json | jq -r .__CURSOR)
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "nowy 1" > /dev/null
journalctl -q --no-pager -t "$i" --after-cursor="$kursor" -o cat
# oczekiwane: nowy 1
```

### Przepis 8: polskie litery w --grep

Wzorzec z małych liter ignoruje wielkość tylko dla znaków ASCII; polskie litery wielkie trzeba podać jawnie.

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" err "Połączenie z bazą przerwane" > /dev/null
echo "jawnie: $(journalctl -q --no-pager -t "$i" -g 'po(ł|Ł)(ą|Ą)czenie z baz' -o cat | wc -l)"
echo "wielkie litery: $(journalctl -q --no-pager -t "$i" -g 'POŁĄCZENIE' -o cat | wc -l)"
# oczekiwane: jawnie: 1
# oczekiwane: wielkie litery: 0
```

### Przepis 9: maskowanie sekretów przed raportem

```bash przepis
printf '%s\n' 'curl https://jan:Tajne123@host/api --password mojehaslo' 'Authorization: Bearer abcDEF1234567890xyz' \
  | bash $SKILL_DIR/scripts/maskuj-sekrety.sh
# oczekiwane: jan:***@host
# oczekiwane: Bearer ***
```

### Przepis 10: okno czasu i śledzenie na żywo z limitem

```bash przepis
i=danaco-skill-test-$$
( sleep 1; bash $SKILL_DIR/scripts/wpis-probny.sh "$i" warning "zdarzenie na żywo" > /dev/null ) &
timeout 5 journalctl -q --no-pager -f -n 0 -t "$i" -p warning -o cat || echo "kod=$?"
wait
journalctl -q --no-pager -t "$i" --since "-1min" --until now -o cat
# oczekiwane: zdarzenie na żywo
# oczekiwane: kod=124
```

### Przepisy wymagające roota lub drugiego serwera

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); pełny dziennik, komunikaty jądra o OOM bez śladu stosu
sudo journalctl -q --no-pager -k -b -g 'invoked oom-killer|Out of memory: Killed|oom-kill:constraint' -o short-iso | cut -c1-200
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); przyczyna restartu serwera z poprzedniego rozruchu
bash $SKILL_DIR/scripts/przyczyna-restartu.sh -1
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); błędy od rozruchu policzone według źródła i godziny
sudo journalctl -q --no-pager -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 10
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-kvm-gra2
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n journalctl -q --no-pager -p err -b -o short-iso | tail -n 30'
```

## 6. Granice bezpieczeństwa

Zmieniają system i wykonuje je wyłącznie właściciel: `journalctl --vacuum-size|--vacuum-time|--vacuum-files`,
`--rotate`, `--flush`, `--sync`, zmiany w `journald.conf`, restart `systemd-journald`, restart i zatrzymanie
usług serwera. Agent opisuje te polecenia i mierzy (`--disk-usage`, rozmiary plików, tempo przyrostu), ale ich
nie uruchamia (`references/rozmiar-i-rotacja.md`). Własne jednostki próbne tworzysz tylko `systemd-run --user`
albo `sudo systemd-run --unit=danaco-proba-...` i usuwasz po próbie; skrypt `jednostka-probna.sh` robi to sam.

## 7. Czego model zwykle nie robi (skrót)

| Błąd | Skutek |
|---|---|
| czyta koniec dziennika usługi zamiast okna wokół pierwszego objawu | opisuje skutek jako przyczynę |
| sortuje po liczbie wpisów i bierze pierwszy wiersz za sprawcę | wskazuje szum, nie awarię |
| `-p err` i wniosek „ostrzeżeń nie było" | gubi `warning`, w tym ostrzeżenia jądra o dysku |
| wkleja sekrety z wiersza poleceń do raportu | wyciek |
| pisze `--since wczoraj` | `Failed to parse timestamp`; potrzebne `yesterday` |
| szuka `POŁĄCZENIE` przez `-g` | 0 trafień; wielkie polskie litery się nie składają |
| bez `sudo` wnioskuje o braku błędów | pusty wynik to brak uprawnień |
| „naprawione" bez sprawdzenia dziennika po zmianie | brak potwierdzenia |

Wzory złe i dobre: `references/bledy-typowe-agenta.md`. Progi i lista kontrolna: `references/kryteria-jakosci.md`.

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | na początku każdej diagnozy: kolejność kroków, decyzje, kiedy zawęzić a kiedy poszerzyć |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | przed oddaniem raportu: progi liczbowe i lista kontrolna |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | zanim napiszesz polecenie: złe i dobre wzory z dziennika |
| [references/okno-czasu-i-kursory.md](references/okno-czasu-i-kursory.md) | gdy dobierasz okno wokół zdarzenia, czytasz przyrostowo albo porównujesz godziny |
| [references/usluga-i-zaleznosci.md](references/usluga-i-zaleznosci.md) | gdy usługa pada: wyniki `exit-code`, `signal`, `timeout`, `oom-kill`, `start-limit-hit`, łańcuch zależności |
| [references/jadro-oom-dysk-siec.md](references/jadro-oom-dysk-siec.md) | gdy trzeba rozpoznać OOM killer, błędy dysku, sieci, sterowników w komunikatach jądra |
| [references/przyczyna-restartu.md](references/przyczyna-restartu.md) | gdy serwer się zrestartował: czyste zamknięcie czy awaria, kto zlecił |
| [references/json-i-analiza.md](references/json-i-analiza.md) | gdy liczysz błędy na usługę i godzinę albo szukasz pierwszego błędu w `jq` i `duckdb` |
| [references/grep-i-polskie-znaki.md](references/grep-i-polskie-znaki.md) | gdy szukasz tekstu z polskimi literami lub wzorca regularnego |
| [references/sledzenie-na-zywo.md](references/sledzenie-na-zywo.md) | gdy obserwujesz dziennik w czasie awarii z filtrem i limitem czasu |
| [references/rozmiar-i-rotacja.md](references/rozmiar-i-rotacja.md) | gdy pytanie dotyczy rozmiaru, tempa przyrostu, limitów i rotacji dziennika |
| [references/sekrety-w-dzienniku.md](references/sekrety-w-dzienniku.md) | zawsze przed wklejeniem wyniku do raportu: co maskować i jak |
| [references/raport-diagnozy.md](references/raport-diagnozy.md) | gdy piszesz raport: objaw, dowód, przyczyna, naprawa, potwierdzenie |
| [references/przyklady-rozpracowane.md](references/przyklady-rozpracowane.md) | gdy chcesz zobaczyć całą diagnozę od zlecenia do raportu na prawdziwych danych |
| [references/diagnoza.md](references/diagnoza.md) | gdy narzędzie zwraca pusty wynik, błąd albo mylący wynik |
| [references/integracje.md](references/integracje.md) | gdy diagnoza wymaga innego programu: `danaco-diagnostic`, `lnav`, `dmesg`, `systemctl`, `jq`, `duckdb`, `perf`, `bpftrace` |
| [references/filtry-pola-i-formaty.md](references/filtry-pola-i-formaty.md) | gdy budujesz filtr po polach albo wybierasz format wyjścia |
| [references/uprawnienia-rozruchy-i-miejsce.md](references/uprawnienia-rozruchy-i-miejsce.md) | gdy wynik jest pusty, pojawia się `Hint` albo trzeba policzyć rozruchy i miejsce |
| [references/scenariusze-diagnostyczne.md](references/scenariusze-diagnostyczne.md) | gdy zlecenie jest krótkie („co się psuło od restartu") i potrzebujesz gotowej ścieżki |
| [assets/szablon-raportu-diagnozy.md](assets/szablon-raportu-diagnozy.md) | gdy zaczynasz raport z diagnozy |
| [scripts/statystyka-bledow.sh](scripts/statystyka-bledow.sh) | ranking źródeł i rozkład godzinowy z `-o json` |
| [scripts/pierwszy-blad.sh](scripts/pierwszy-blad.sh) | najwcześniejszy błąd z każdego źródła w kolejności czasu |
| [scripts/okno-wokol.sh](scripts/okno-wokol.sh) | wiersze dowodowe wokół zdarzenia, z maską sekretów |
| [scripts/oom-jadro.sh](scripts/oom-jadro.sh) | istotne wiersze OOM killera bez śladu stosu |
| [scripts/przyczyna-restartu.sh](scripts/przyczyna-restartu.sh) | dowody przyczyny restartu z poprzedniego rozruchu |
| [scripts/jednostka-probna.sh](scripts/jednostka-probna.sh) | odtworzenie awarii (exit, oom, timeout, restart, lancuch) na własnej jednostce |
| [scripts/maskuj-sekrety.sh](scripts/maskuj-sekrety.sh) | zamazanie sekretów w tekście z dziennika |
| [scripts/podsumuj-bledy.sh](scripts/podsumuj-bledy.sh) | szybki ranking źródeł i priorytetów bez duckdb |
| [scripts/wpis-probny.sh](scripts/wpis-probny.sh) | własne wpisy próbne do sprawdzenia filtra bez `sudo` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `SKILL.md`
