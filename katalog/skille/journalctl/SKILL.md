---
name: journalctl
description: "journalctl (systemd 259): odczyt dziennika systemd na serwerach Linux: błędy od rozruchu (-p err -b), dziennik jednej usługi (-u), okno czasowe (--since, --until), komunikaty jądra (-k), wynik JSON do jq (-o json), filtry po polach (_SYSTEMD_UNIT, _PID, SYSLOG_IDENTIFIER), poprzednie rozruchy (--list-boots, -b -1) i miejsce zajęte przez dziennik (--disk-usage). Bez sudo konto widzi tylko własne wpisy (komunikat Hint o grupach adm i systemd-journal). Sięgaj po ten skill przy zleceniach: co się psuło od restartu, dlaczego usługa nie wstaje, logi usługi z ostatniej godziny, co było przed awarią i restartem serwera, ile miejsca zajmują logi, błędy na danaco-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program journalctl (systemd): LGPL-2.1-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie journalctl, pełny dziennik przez sudo; danaco-server: /usr/bin/journalctl przez ssh danaco-server (konto admin w grupach adm i systemd-journal widzi cały dziennik bez sudo)"
metadata:
  danaco-id: danaco-id-1201
  program: journalctl
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "259"
---

# journalctl — odczyt dziennika systemd

`journalctl` czyta dziennik `systemd-journald`: komunikaty usług, jądra, sesji SSH, zadań cron i programów
piszących na standardowe wyjście. Każdy wpis ma pola (`MESSAGE`, `PRIORITY`, `_SYSTEMD_UNIT`, `_PID`,
`_BOOT_ID` i inne), więc da się filtrować dokładnie: po usłudze, procesie, priorytecie, czasie i rozruchu.
To pierwsze narzędzie asystenta diagnostyki serwerów, gdy pytanie brzmi „co się stało i kiedy”.

Najważniejsza wiedza: bez `sudo` konto `admin` na danaco-nexus widzi **tylko własne wpisy** i dostaje
wskazówkę `Hint: You are currently not seeing messages from other users and the system.` Pusty wynik bez
`sudo` nie znaczy więc „brak błędów”. Pełny dziennik czyta się przez `sudo journalctl`. Na danaco-server
konto `admin` należy do grup `adm` i `systemd-journal`, więc widzi wszystko bez `sudo`.

Ten plik jest rdzeniem paczki: kiedy użyć `journalctl`, jak go wywołać, jakie są pułapki, jak sprawdzić
wynik. Szczegóły leżą w plikach tematycznych wymienionych w sekcji „Pliki paczki”.

## 1. Do czego służy `journalctl`

- Błędy od ostatniego rozruchu: `sudo journalctl -p err -b`.
- Dziennik jednej usługi: `sudo journalctl -u caddy.service --since "-1h"`.
- Komunikaty jądra z dziennika (także z poprzednich rozruchów, w przeciwieństwie do `dmesg`): `-k`.
- Co działo się przed restartem serwera: `--list-boots`, potem `-b -1 -n 200`.
- Wynik maszynowy do dalszej obróbki: `-o json` i `jq`.
- Miejsce zajmowane przez dziennik: `--disk-usage`.
- Wpisy jednego procesu albo programu: `_PID=1234`, `-t sshd-session`.

## 2. Kiedy inny program zamiast `journalctl`

| Pytanie | Program | Dlaczego |
|---|---|---|
| bufor jądra bieżącego rozruchu z dokładnymi znacznikami | `dmesg` | czyta bezpośrednio bufor jądra (też wymaga roota) |
| czy usługi trzeba zrestartować po aktualizacji | `needrestart` | dziennik tego nie pokazuje |
| stan usługi teraz (aktywna, nieudana) | `systemctl status`, `systemctl --failed` | stan, nie historia |
| logi aplikacji zapisywane do plików | `tail`, `lnav`, `grep` | tych wpisów nie ma w dzienniku |
| statystyki obciążenia z przeszłości | `sar` | dziennik nie przechowuje metryk |
| ruch sieciowy | `tcpdump`, `ss` | dziennik ma tylko komunikaty |
| historia aktualizacji pakietów | `apt history-list`, `/var/log/apt/history.log` | pełniejszy zapis niż dziennik |

## 3. Instalacja i ścieżki

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/journalctl` (dowiązanie do `/usr/bin/journalctl`) | `/usr/bin/journalctl` |
| wersja | systemd 259 (259.5-0ubuntu3.4) | systemd 259 (259.5-0ubuntu3.4) |
| system | Ubuntu 26.04.1 LTS, jądro 7.0.0-38-generic | Ubuntu 26.04.1 LTS, jądro 7.0.0-38-generic |
| konto admin bez sudo | tylko własne wpisy, wskazówka `Hint` | cały dziennik (grupy `adm`, `systemd-journal`) |
| miejsce dziennika | `/var/log/journal` (trwały), limit `SystemMaxUse=1G` w `/etc/systemd/journald.conf.d/50-danaco-limit.conf` | `/var/log/journal` |
| rozmiar (09.10.2026) | `sudo journalctl --disk-usage`: 1G; bez sudo widać tylko 440.6M | 402.7M |

Strefa czasowa obu serwerów to UTC. Domyślny format daty zależy od języka (`LANG=pl_PL.UTF-8` daje
`paź 09 18:24:16`), dlatego w raportach i skryptach używaj `-o short-iso`.

## 4. Uprawnienia: co działa bez sudo

| Wywołanie (konto admin, danaco-nexus) | Wynik |
|---|---|
| `journalctl -n 3` | ostatnie własne wpisy i wskazówka `Hint` na stderr |
| `journalctl -p err -b` | tylko własne błędy (np. programu `danaco-diagnostic` z sesji) |
| `journalctl -k` | `-- No entries --` (jądro jest w dzienniku systemowym) |
| `journalctl -u ssh` | `-- No entries --` |
| `journalctl --list-boots` | działa: lista rozruchów z identyfikatorami |
| `journalctl --disk-usage` | działa, ale liczy tylko pliki dostępne dla konta (440.6M zamiast 1G) |
| `sudo journalctl ...` | pełny dziennik systemu i wszystkich kont |

Kod wyjścia przy braku wpisów to 0, a z `-q` nie ma nawet napisu `-- No entries --`. Brak wyniku trzeba
więc odróżnić od braku uprawnień: sprawdź, czy wywołanie miało `sudo`, albo policz wpisy jądra
(`sudo journalctl -k -b | wc -l`), które zawsze istnieją. Szczegóły: `references/uprawnienia-rozruchy-i-miejsce.md`.

## 5. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-b`, `-b -1`, `-b <ID>` | bieżący rozruch, poprzedni, wskazany z `--list-boots` |
| `-p err`, `-p warning..err` | priorytet i wyższe (0 emerg … 7 debug), albo zakres |
| `-u JEDNOSTKA` | wpisy usługi, także komunikaty systemd o jej starcie i awarii |
| `-k` | tylko jądro (`_TRANSPORT=kernel`) |
| `-t IDENTYFIKATOR` | pole `SYSLOG_IDENTIFIER`, np. `sshd-session`, `CRON` |
| `-g WZORZEC` | wyrażenie regularne PCRE na polu `MESSAGE` |
| `--since`, `--until` | okno czasowe: `"2026-10-09 06:00"`, `"-1h"`, `today`, `yesterday` |
| `-n N`, `-r` | ostatnie N wpisów; od najnowszego |
| `-o short-iso`, `-o json`, `-o cat`, `-o verbose` | format wyjścia |
| `--output-fields=` | wybór pól w `json`, `verbose` i `export` |
| `-F POLE`, `-N` | wartości pola, lista nazw pól |
| `-q`, `--no-pager` | bez wskazówek i bez stronicowania (zawsze u agenta) |
| `--list-boots`, `--disk-usage` | lista rozruchów (z `-q` bez wiersza nagłówka), miejsce dziennika |
| `POLE=WARTOŚĆ` | dopasowanie pola, np. `_PID=1234`, `_SYSTEMD_UNIT=cron.service` |

Pełny opis filtrów, pól i formatów: `references/filtry-pola-i-formaty.md`.

## 6. Szybki start dla agenta

Zawsze `--no-pager` (bez terminala pager i tak się wyłącza, ale jawnie jest pewniej) i `-q` w skryptach:

```bash
sudo journalctl -q --no-pager -p err -b -o short-iso | tail -n 50
sudo journalctl -q --no-pager -u caddy.service --since "-1h" -o short-iso
sudo journalctl -q --no-pager -k -p warning -b -o short-iso | tail -n 30
sudo journalctl --disk-usage
```

Na danaco-server to samo przez SSH, bez `sudo`:

```bash
ssh -o BatchMode=yes danaco-server 'journalctl -q --no-pager -p err -b -o short-iso | tail -n 50'
```

## 7. Przepisy sprawdzalne

Przepisy działają bez `sudo`: zapisują własne wpisy próbne poleceniem `systemd-cat` (skrypt
`scripts/wpis-probny.sh` czeka, aż wpisy będą widoczne) i czytają je z dziennika konta. Identyfikator
zawiera numer procesu, więc przebiegi się nie mieszają. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu

```bash przepis
journalctl --version | sed -n 1p
# oczekiwane: systemd 259
```

### Przepis 2: wpisy próbne i filtr priorytetu

Filtr `-p err` pokazuje błędy i wyższe priorytety, ale nie ostrzeżenia.

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" err "awaria testowa"
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" warning "ostrzezenie testowe"
journalctl -q --no-pager -t "$i" -p err -o cat
echo "wszystkich: $(journalctl -q --no-pager -t "$i" -o cat | wc -l)"
# oczekiwane: awaria testowa
# oczekiwane: wszystkich: 2
```

### Przepis 3: wynik JSON i jq

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" crit "dysk pelny"
journalctl -q --no-pager -t "$i" -o json | jq -r '"priorytet=\(.PRIORITY) tekst=\(.MESSAGE)"'
# oczekiwane: priorytet=2 tekst=dysk pelny
```

### Przepis 4: podsumowanie błędów według źródła

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" err "blad A" "blad B" "blad C"
journalctl -q --no-pager -t "$i" -o json | bash $SKILL_DIR/scripts/podsumuj-bledy.sh 5
# oczekiwane: 3  err
```

### Przepis 5: wyszukiwanie w treści (-g)

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "polaczenie odrzucone port 5432" "polaczenie przyjete port 443"
journalctl -q --no-pager -t "$i" -g 'odrzucone.*5432' -o cat
# oczekiwane: polaczenie odrzucone port 5432
```

### Przepis 6: okno czasowe i format ISO w UTC

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" notice "wpis w oknie"
journalctl -q --no-pager -t "$i" --since "-5min" --until now --utc -o short-iso
# oczekiwane: +00:00
# oczekiwane: wpis w oknie
```

### Przepis 7: filtr po polu _PID

Numer procesu wyjęty z JSON pozwala pokazać wszystkie wpisy tego procesu, niezależnie od identyfikatora.

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "wpis procesu"
pid=$(journalctl -q --no-pager -t "$i" -o json -n 1 | jq -r '._PID')
journalctl -q --no-pager "_PID=$pid" -o cat
# oczekiwane: wpis procesu
```

### Przepis 8: lista rozruchów działa bez sudo

```bash przepis
LC_ALL=C journalctl --no-pager --list-boots 2>/dev/null | sed -n 1p
echo "rozruchow widocznych dla konta: $(journalctl -q --no-pager --list-boots | wc -l)"
# oczekiwane: BOOT ID
```

### Przepis 9: miejsce dziennika widoczne dla konta

```bash przepis
LC_ALL=C journalctl -q --disk-usage
# oczekiwane: take up
```

### Przepis 10: wybrane pola i najnowszy wpis

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "pierwszy" "drugi"
journalctl -q --no-pager -t "$i" -r -n 1 -o json --output-fields=MESSAGE,PRIORITY | jq -r .MESSAGE
# oczekiwane: drugi
```

### Przepis 11: wartości pola (-F)

```bash przepis
i=danaco-skill-test-$$
bash $SKILL_DIR/scripts/wpis-probny.sh "$i" info "wpis do listy pol"
journalctl -F SYSLOG_IDENTIFIER | grep -cx "$i"
# oczekiwane: 1
```

### Przepis 12: brak wpisów to kod 0, nie błąd

```bash przepis
journalctl -q --no-pager -t "brak-takiego-identyfikatora-$$" -o cat
echo "kod=$? wierszy=$(journalctl -q --no-pager -t "brak-takiego-identyfikatora-$$" | wc -l)"
# oczekiwane: kod=0 wierszy=0
```

### Przepisy wymagające roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); bez niego konto widzi tylko własne wpisy
sudo journalctl -q --no-pager -p err -b -o short-iso | tail -n 50
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo journalctl -q --no-pager -u ssh.service --since "-1h" -o short-iso
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); komunikaty jądra są w dzienniku systemowym
sudo journalctl -q --no-pager -k -b -1 -p warning -o short-iso | tail -n 40
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) i skryptu paczki
sudo journalctl -q --no-pager -p err -b -o json | bash $SKILL_DIR/scripts/podsumuj-bledy.sh 15
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server
ssh -o BatchMode=yes danaco-server 'journalctl -q --no-pager -p err -b -o short-iso | tail -n 50'
```

## 8. Wzorce użycia

| Chcę | Zapis |
|---|---|
| błędy od rozruchu | `sudo journalctl -q -p err -b -o short-iso --no-pager` |
| błędy poprzedniego rozruchu | `sudo journalctl -q -p err -b -1 -o short-iso --no-pager` |
| ostatnie 100 wpisów usługi | `sudo journalctl -q -u nginx.service -n 100 --no-pager` |
| usługa w oknie czasu | `sudo journalctl -q -u cron.service --since "2026-10-09 06:00" --until "2026-10-09 07:00"` |
| jądro, ostrzeżenia i wyżej | `sudo journalctl -q -k -p warning -b --no-pager` |
| treść pasująca do wzorca | `sudo journalctl -q -b -g 'Out of memory\|oom-kill' --no-pager` |
| wpisy procesu | `sudo journalctl -q _PID=1234 --no-pager` |
| wpisy programu | `sudo journalctl -q -t sshd-session --since today --no-pager` |
| JSON do jq | `sudo journalctl -q -u ssh.service -n 20 -o json --no-pager \| jq -r .MESSAGE` |
| ranking źródeł błędów | `sudo journalctl -q -p err -b -o json --no-pager \| bash $SKILL_DIR/scripts/podsumuj-bledy.sh` |
| lista rozruchów | `journalctl --list-boots --no-pager` |
| miejsce dziennika | `sudo journalctl --disk-usage` |
| jednostki występujące w dzienniku | `sudo journalctl -F _SYSTEMD_UNIT` |

## 9. Pułapki

1. **Pusty wynik bez sudo.** Konto widzi tylko własne wpisy; `-k`, `-u ssh` i błędy usług wracają puste z
   kodem 0. Diagnozę serwera zawsze przez `sudo` (danaco-nexus) albo z konta w grupie `adm` (danaco-server).
2. **Wskazówka `Hint` na stderr.** Przy przekierowaniu `2>&1` miesza się z wynikiem; dodaj `-q`.
3. **`-p err` to „err i wyżej”.** Ostrzeżeń nie zobaczysz; zakres podaje się `-p warning..err`.
4. **Format daty zależy od języka.** `paź 09` po polsku, `Oct 09` po angielsku; w raportach `-o short-iso`.
5. **`-u` dopasowuje jednostkę, nie program.** Komunikaty procesu uruchomionego ręcznie poza usługą
   nie należą do jednostki; użyj `-t` albo `_COMM=`.
6. **`-g` szuka tylko w `MESSAGE`** i domyślnie bez rozróżniania wielkości liter, gdy wzorzec ma tylko
   małe litery. Gdy nic nie pasuje, kod wyjścia to 1 (inaczej niż przy pustym wyniku filtrów pól).
7. **`--since` po polsku nie działa.** `--since wczoraj` kończy się `Failed to parse timestamp`; używaj
   `yesterday`, `today`, `-1h` albo daty `"RRRR-MM-DD GG:MM"`.
8. **Bez `--no-pager` w terminalu** `journalctl` otwiera `less` i czeka; w sesji agenta zawsze `--no-pager`.
9. **`-f` nie kończy się sam.** Śledzenie tylko z `timeout`: `timeout 30 sudo journalctl -f -u x`.
10. **`-b -7` dla nieistniejącego rozruchu** daje `No journal boot entry found` i kod 1.
11. **Rotacja kasuje stare wpisy.** 09.10.2026 dziennik danaco-nexus sięgał pierwszego rozruchu
    (28.09.2026) i zajmował 1G, czyli cały limit `SystemMaxUse=1G`; nowe wpisy wypierają najstarsze.
    Najstarszy dostępny wpis pokazuje pierwszy wiersz `sudo journalctl --list-boots`.
12. **`--vacuum-*` usuwa pliki dziennika.** To zmiana systemu: tylko na polecenie właściciela.

## 10. Odczyt priorytetów

| Liczba | Nazwa | Typowe przykłady na serwerze |
|---|---|---|
| 0 | emerg | panika jądra, system nieużywalny |
| 1 | alert | natychmiastowa interwencja |
| 2 | crit | awaria sprzętu, krytyczny błąd usługi |
| 3 | err | `Failed to start ...`, błąd programu, nieudany start usługi |
| 4 | warning | `[UFW BLOCK]` (jądro), ostrzeżenia usług |
| 5 | notice | zdarzenia ważne, ale normalne |
| 6 | info | logowania SSH, start i stop usług |
| 7 | debug | szczegóły dla programistów |

Na danaco-nexus 09.10.2026 `sudo journalctl -p err -b` dał 1388 wierszy; najczęstsze źródła według
`podsumuj-bledy.sh`: `danaco-diagnostic`, `danaco-nexus-chmura-cron.service`,
`danaco-nexus-chmura-cron-przedsionek.service`. Taka lista od razu wskazuje, od czego zacząć.

## 11. Pola, po których filtrujesz najczęściej

| Pole | Znaczenie | Przykład |
|---|---|---|
| `_SYSTEMD_UNIT` | jednostka procesu, który napisał wpis | `_SYSTEMD_UNIT=ssh.service` |
| `UNIT` | jednostka, której dotyczy komunikat systemd (start, awaria) | w wynikach `-u` |
| `SYSLOG_IDENTIFIER` | nazwa programu (`-t`) | `CRON`, `sshd-session`, `kernel` |
| `_PID`, `_COMM`, `_EXE` | proces, nazwa polecenia, ścieżka programu | `_COMM=python3` |
| `_UID` | konto procesu | `_UID=1001` |
| `PRIORITY` | priorytet 0–7 | w JSON jako tekst `"3"` |
| `_BOOT_ID` | rozruch | z `--list-boots` |
| `_TRANSPORT` | źródło: `kernel`, `stdout`, `syslog`, `journal` | `_TRANSPORT=kernel` |

Dwa różne pola łączy się iloczynem (oba muszą pasować), to samo pole podane dwa razy — sumą. Znak `+`
między grupami daje alternatywę grup. Przykłady i formaty: `references/filtry-pola-i-formaty.md`.

## 12. Weryfikacja wyniku

1. Wywołanie miało `sudo` (danaco-nexus) albo konto w grupie `adm` (danaco-server); bez tego wynik dotyczy
   tylko konta.
2. Okno czasu jest jawne (`-b`, `--since`, `--until`) i podane w raporcie w UTC.
3. Format `-o short-iso` albo `-o json`, nie domyślny z nazwą miesiąca.
4. Liczba wpisów i najczęstsze źródła policzone (`wc -l`, `podsumuj-bledy.sh`), nie oszacowane z ekranu.
5. Przy usłudze sprawdzono także komunikaty systemd o niej (`-u` je obejmuje) i stan bieżący
   (`systemctl status`).
6. Przy restarcie serwera porównano bieżący i poprzedni rozruch (`-b`, `-b -1`).

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Co się psuło od restartu?” | `sudo journalctl -q -p err -b -o json \| podsumuj-bledy.sh`, potem szczegóły najczęstszych źródeł |
| „Usługa nie wstaje” | `sudo journalctl -q -u X.service -b -n 100 -o short-iso`; szukaj `Failed`, `exit-code`, `status=` |
| „Co było przed awarią serwera?” | `journalctl --list-boots`, potem `sudo journalctl -q -b -1 -n 200 -o short-iso` |
| „Czy jądro zgłaszało błędy dysku?” | `sudo journalctl -q -k -p warning -b -g 'I/O error\|ata[0-9]\|nvme'` |
| „Kto logował się przez SSH?” | `sudo journalctl -q -t sshd-session -g Accepted --since today -o short-iso` |
| „Ile miejsca zajmują logi?” | `sudo journalctl --disk-usage` i limit z `/etc/systemd/journald.conf.d/` |
| „Sprawdź też drugi serwer” | te same polecenia przez `ssh -o BatchMode=yes danaco-server '...'` bez `sudo` |

Pełne scenariusze krok po kroku: `references/scenariusze-diagnostyczne.md`.

## 14. Polecenia zmieniające dziennik (tylko ilustracja)

Poniższe polecenia zmieniają system. Asystent diagnostyki ich nie uruchamia z własnej inicjatywy; podaje
je właścicielowi z wyjaśnieniem, co usuną.

```bash
sudo journalctl --vacuum-time=14d
sudo journalctl --vacuum-size=500M
sudo journalctl --rotate
```

`--vacuum-*` kasuje zarchiwizowane pliki dziennika trwale (z pominięciem kosza serwera). Zamiast
ręcznego czyszczenia lepszy jest limit w `journald.conf.d`, który na danaco-nexus już działa.

## 15. Raport z użycia

Raport dla właściciela zawiera: serwer, polecenie (z `sudo` albo bez), okno czasu w UTC, liczbę wpisów,
trzy do pięciu najczęstszych źródeł z liczbami, przykładowy pełny wpis dla każdego źródła, wniosek
(przyczyna albo hipoteza) i następny krok (np. `systemctl status`, restart na polecenie właściciela).
Jeśli wynik pochodzi z konta bez uprawnień, raport mówi to wprost.

## 16. Czego nie robić

- Nie wnioskuj o braku błędów z pustego wyniku bez `sudo`.
- Nie uruchamiaj `journalctl -f` bez `timeout`.
- Nie wklejaj do kontekstu tysięcy wierszy; zawęź `-n`, `-p`, `-u`, `--since` albo policz.
- Nie czyść dziennika (`--vacuum-*`) bez polecenia właściciela.
- Nie zmieniaj `journald.conf` ani grup kont w ramach diagnozy.
- Nie parsuj domyślnego formatu z nazwą miesiąca; używaj `-o json` albo `-o short-iso`.

## 17. Kolejność działań przy diagnozie

1. Ustal serwer i okno czasu (od rozruchu, ostatnia godzina, przed awarią).
2. Sprawdź uprawnienia: `sudo` na danaco-nexus, konto `admin` na danaco-server.
3. Zacznij od przeglądu: `-p err -b -o json | podsumuj-bledy.sh`.
4. Zawęź do źródła: `-u`, `-t`, `_PID=`.
5. Zobacz kontekst przed błędem: `--since` kilka minut wcześniej, bez filtra priorytetu.
6. Porównaj z rozruchem poprzednim, jeśli był restart.
7. Zapisz wynik w raporcie z poleceniami, które go dały.

## 18. Pytania i odpowiedzi

**Dlaczego bez `sudo` widzę błędy programu `danaco-diagnostic`, a nie widzę usług?** Program działał na
koncie `admin`, więc jego wpisy trafiły do dziennika tego konta. Usługi systemowe piszą do dziennika
systemowego, który bez `sudo` jest niedostępny.

**Czy `journalctl -k` zastępuje `dmesg`?** Prawie: pokazuje te same komunikaty jądra, a do tego z
poprzednich rozruchów (`-k -b -1`). Bufor jądra czytany przez `dmesg` jest mały i nadpisywany, na
danaco-nexus wypierają go wpisy `[UFW BLOCK]`, więc stare komunikaty zostają tylko w dzienniku.

**Jak sprawdzić, czy usługa padła, czy została zatrzymana?** `sudo journalctl -q -u X.service -n 50`:
awaria to wiersze `Main process exited, code=exited, status=1/FAILURE` i `Failed with result`, a
zatrzymanie — `Stopping` i `Stopped` bez błędu.

**Czy wpisy próbne z przepisów zostają w dzienniku?** Tak, do rotacji. Mają identyfikator
`danaco-skill-test-<pid>` i priorytet podany w przepisie, więc łatwo je odfiltrować (`-T danaco-skill-test-...`
wyklucza identyfikator).

**Czy konto w przyszłości może czytać cały dziennik bez `sudo`?** Tak, po dodaniu do grupy `adm` albo
`systemd-journal` (tak jest na danaco-server). To decyzja właściciela; asystent jej nie wprowadza.

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| dziennik (journal) | binarne pliki `systemd-journald` w `/var/log/journal` |
| rozruch (boot) | okres od startu do zamknięcia systemu, identyfikowany `_BOOT_ID` |
| jednostka (unit) | usługa, gniazdo, zegar albo zakres sesji systemd, np. `ssh.service` |
| priorytet | poziom wpisu 0–7, jak w syslog |
| pole | para `NAZWA=wartość` we wpisie; pola z `_` na początku nadaje journald |
| kursor | położenie wpisu w dzienniku (`__CURSOR`), do wznawiania odczytu |

## 20. Licencja programu

- `journalctl` należy do systemd; według `/usr/share/doc/systemd/copyright` licencja `Files: *` to
  LGPL-2.1+ (LGPL-2.1-or-later).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/filtry-pola-i-formaty.md](references/filtry-pola-i-formaty.md) | gdy budujesz filtr po polach, oknie czasu albo potrzebujesz formatu JSON i `jq` |
| [references/uprawnienia-rozruchy-i-miejsce.md](references/uprawnienia-rozruchy-i-miejsce.md) | gdy wynik jest pusty, pojawia się `Hint`, szukasz poprzedniego rozruchu albo sprawdzasz miejsce dziennika |
| [references/scenariusze-diagnostyczne.md](references/scenariusze-diagnostyczne.md) | gdy prowadzisz diagnozę krok po kroku: usługa, restart, jądro, SSH, danaco-server |
| [scripts/wpis-probny.sh](scripts/wpis-probny.sh) | gdy potrzebujesz własnych wpisów próbnych do sprawdzenia filtra bez `sudo` |
| [scripts/podsumuj-bledy.sh](scripts/podsumuj-bledy.sh) | gdy chcesz ranking źródeł błędów z wyjścia `journalctl -o json` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `SKILL.md`
