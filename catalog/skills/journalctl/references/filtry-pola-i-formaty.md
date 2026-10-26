---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/filtry-pola-i-formaty.md
temat: "Filtry journalctl: pola dziennika, łączenie dopasowań, okna czasu, priorytety, wyszukiwanie w treści i formaty wyjścia z jq"
---

# Filtry, pola i formaty wyjścia journalctl

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy prosty filtr `-u` albo `-p` nie wystarcza: trzeba połączyć kilka pól, zawęzić
okno czasu do minut przed awarią, przeszukać treść wyrażeniem regularnym albo przekazać wynik do `jq`
w formacie JSON. Wszystkie przykłady sprawdzono na danaco-nexus (systemd 259) 09.10.2026.

## 1. Dopasowania pól

Argument w postaci `POLE=WARTOŚĆ` filtruje po polu wpisu. Reguły łączenia:

| Zapis | Znaczenie |
|---|---|
| `_SYSTEMD_UNIT=ssh.service _PID=1234` | oba warunki naraz (iloczyn) |
| `_SYSTEMD_UNIT=ssh.service _SYSTEMD_UNIT=cron.service` | jedna z dwóch wartości tego samego pola (suma) |
| `_SYSTEMD_UNIT=ssh.service + _TRANSPORT=kernel` | wpisy usługi albo wpisy jądra (suma grup) |
| `-u ssh.service` | skrót: wpisy procesów jednostki i komunikaty systemd o niej |
| `-t CRON` | skrót dla `SYSLOG_IDENTIFIER=CRON` |
| `-T danaco-skill-test-123` | wyklucza identyfikator |

Wartość pola musi pasować dokładnie (bez wzorców). Nazwy jednostek bez sufiksu `-u` uzupełnia o
`.service`, ale pole `_SYSTEMD_UNIT=` wymaga pełnej nazwy.

Lista nazw pól występujących w dzienniku: `journalctl -N`. Wartości jednego pola: `journalctl -F POLE`,
np. `sudo journalctl -F _SYSTEMD_UNIT` wypisuje wszystkie jednostki, które coś zapisały. Bez `sudo`
wynik obejmuje tylko dziennik konta.

## 2. Pola przydatne w diagnozie

| Pole | Kto nadaje | Do czego |
|---|---|---|
| `MESSAGE` | program | treść; `-g` szuka tylko tutaj |
| `PRIORITY` | program | 0–7; w JSON jako tekst |
| `SYSLOG_IDENTIFIER` | program | nazwa programu (`sshd-session`, `systemd`, `kernel`) |
| `UNIT` | systemd | jednostka, której dotyczy komunikat o starcie, awarii, zatrzymaniu |
| `_SYSTEMD_UNIT` | journald | jednostka procesu, który zapisał wpis (u sesji: `session-412.scope`) |
| `_SYSTEMD_USER_UNIT` | journald | jednostka menedżera użytkownika |
| `_PID`, `_COMM`, `_EXE`, `_CMDLINE` | journald | proces, który zapisał wpis |
| `_UID`, `_GID` | journald | konto procesu |
| `_BOOT_ID` | journald | rozruch |
| `_TRANSPORT` | journald | `kernel`, `stdout`, `syslog`, `journal`, `audit`, `driver` |
| `_HOSTNAME` | journald | serwer (ważne przy dziennikach zebranych z wielu maszyn) |
| `__REALTIME_TIMESTAMP` | journald | czas w mikrosekundach od 1970 (UTC) |
| `__CURSOR` | journald | położenie wpisu, do wznowienia odczytu (`--after-cursor`) |

Komunikat systemd o awarii usługi ma `_SYSTEMD_UNIT=init.scope`, `SYSLOG_IDENTIFIER=systemd` i
`UNIT=nazwa.service`. Dlatego skrypt `podsumuj-bledy.sh` przypisuje wpis najpierw do `UNIT`, a dopiero
potem do `_SYSTEMD_UNIT` (tylko gdy kończy się na `.service`) i do identyfikatora. Wpisy z sesji SSH mają
`_SYSTEMD_UNIT=session-N.scope`, więc skrypt pokazuje je pod nazwą programu.

## 3. Okno czasu

| Zapis | Znaczenie |
|---|---|
| `--since "2026-10-09 06:00"` | od podanej chwili (strefa serwera, tu UTC) |
| `--since "2026-10-09 06:00:00" --until "2026-10-09 06:10:00"` | dokładne okno |
| `--since "-1h"`, `--since "-15min"` | względnie od teraz |
| `--since today`, `--since yesterday`, `--until now` | słowa angielskie; polskie (`wczoraj`) dają `Failed to parse timestamp` |
| `-b`, `-b -1`, `-b 58f3f50b...` | rozruch zamiast czasu |
| `-n 200` | ostatnie 200 wpisów po wszystkich filtrach |

`--since` i `-b` łączą się iloczynem. Okno „pięć minut przed awarią”: weź czas pierwszego błędu z
`-o short-iso`, odejmij pięć minut i odczytaj wszystko bez filtra priorytetu, bo przyczyna często jest
zapisana jako `info` albo `warning`.

## 4. Priorytety

`-p err` pokazuje 0–3, `-p warning` 0–4. Zakres zapisuje się dwiema kropkami: `-p warning..err` daje
tylko 3 i 4 (kolejność granic nie ma znaczenia; sprawdzone: `-p err..warning` dało ten sam wynik).
Nieznana nazwa albo liczba spoza 0–7 kończy się błędem `Unknown log level`.

## 5. Wyszukiwanie w treści

`-g WZORZEC` stosuje wyrażenie regularne PCRE2 do pola `MESSAGE`. Gdy wzorzec ma tylko małe litery,
dopasowanie nie rozróżnia wielkości liter; `--case-sensitive=yes` to wymusza. Alternatywę zapisuje się
`'a|b'` w pojedynczym cudzysłowie. `-g` działa po pozostałych filtrach, więc najpierw zawęź `-b`, `-u`,
`--since`, a dopiero potem szukaj w treści — na dużym dzienniku to różnica sekund. Uwaga: gdy `-g` nic
nie znajdzie, `journalctl` kończy się kodem 1 (sam brak wpisów po filtrach pól daje kod 0), więc w
skrypcie z `set -e` dopisz `|| true`.

## 6. Formaty wyjścia

| `-o` | Wygląd | Kiedy |
|---|---|---|
| `short` (domyślny) | `paź 09 18:24:16 host program[pid]: treść` | czytanie przez człowieka; zależy od języka |
| `short-iso` | `2026-10-09T18:24:36+00:00 host program[pid]: treść` | raporty, porównania |
| `short-iso-precise` | jak wyżej z mikrosekundami | kolejność zdarzeń w tej samej sekundzie |
| `short-monotonic` | sekundy od rozruchu | porównanie z `dmesg` |
| `cat` | sama treść | liczenie, `grep`, porównania tekstu |
| `with-unit` | `Fri 2026-10-09 18:31:01 UTC host jednostka[pid]: treść` | przegląd wielu usług naraz |
| `verbose` | wszystkie pola wpisu | ustalanie, po jakim polu filtrować |
| `json` | jeden obiekt JSON na wiersz | `jq`, skrypty, `podsumuj-bledy.sh` |
| `json-pretty` | JSON wielowierszowy | czytanie jednego wpisu |
| `export` | format binarno-tekstowy do przenoszenia | `systemd-journal-remote` |

`--output-fields=MESSAGE,PRIORITY` ogranicza pola w `json`, `verbose` i `export`; pola `__CURSOR`,
`__REALTIME_TIMESTAMP`, `_BOOT_ID` i kilka innych dochodzą zawsze. `--utc` wymusza czas UTC w formatach
krótkich (tu i tak strefa to UTC). `-o json` zwraca wartości jako napisy, także `PRIORITY` i `_PID`;
w `jq` porównuj `(.PRIORITY | tonumber) <= 3`.

## 7. Przykłady z jq

```bash
sudo journalctl -q -b -p err -o json --no-pager | jq -r '[.__REALTIME_TIMESTAMP, .SYSLOG_IDENTIFIER, .MESSAGE] | @tsv' | tail -n 20
sudo journalctl -q -u ssh.service --since today -o json --no-pager | jq -r 'select(.MESSAGE | test("^Accepted")) | .MESSAGE'
sudo journalctl -q -k -b -o json --no-pager | jq -r 'select((.PRIORITY | tonumber) <= 4) | .MESSAGE' | sort | uniq -c | sort -rn | head
```

`__REALTIME_TIMESTAMP` zamienisz na datę w `jq`: `(.__REALTIME_TIMESTAMP | tonumber / 1000000 | todate)`.

## 8. Wydajność

- Filtr po polu (`_SYSTEMD_UNIT=`, `-u`, `-t`) korzysta z indeksu dziennika i jest szybki.
- `-g` i `grep` na wyjściu czytają wszystkie wpisy po filtrach — zawęź czas.
- `-n` bez innych filtrów jest szybki, bo czyta od końca.
- `-F` i `--list-boots` korzystają z nagłówków i indeksów plików; przy 1G dziennika `sudo journalctl -F _SYSTEMD_UNIT` trwał 0,3 s.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/filtry-pola-i-formaty.md`
