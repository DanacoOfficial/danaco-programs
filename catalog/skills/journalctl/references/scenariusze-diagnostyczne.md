---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/scenariusze-diagnostyczne.md
temat: "Diagnoza krok po kroku z journalctl: błędy od rozruchu, usługa, która nie wstaje, restart serwera, jądro i dyski, logowania SSH, danaco-kvm-gra2"
---

# Scenariusze diagnostyczne z journalctl

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy prowadzisz diagnozę serwera od pytania właściciela do raportu: co się psuło,
dlaczego usługa nie działa, co poprzedziło restart, czy jądro zgłasza problemy sprzętowe, kto się
logował. Każdy scenariusz podaje kolejne polecenia i to, czego szukać w wyniku. Polecenia dotyczą
danaco-nexus (z `sudo`); na danaco-kvm-gra2 te same polecenia uruchamiasz przez SSH z `sudo -n`.

## 1. „Co się psuło od restartu?”

1. Ranking źródeł błędów:
   `sudo journalctl -q -p err -b -o json --no-pager | bash $SKILL_DIR/scripts/podsumuj-bledy.sh 15`
2. Dla każdego z trzech pierwszych źródeł ostatnie wpisy:
   `sudo journalctl -q -b -u ŹRÓDŁO -n 20 -o short-iso --no-pager` (dla jednostki) albo `-t ŹRÓDŁO`.
3. Ustal, czy błąd się powtarza (zegar, `cron`), czy był jednorazowy: policz wpisy w godzinach
   `... -o short-iso | cut -c1-13 | uniq -c`.
4. Oddziel szum od awarii: wpisy `[UFW BLOCK]` (warning jądra) i pojedyncze błędy logowania SSH z
   internetu są normalne.

Przykład z danaco-nexus 09.10.2026: `danaco-nexus-chmura-cron.service` kończył się wielokrotnie
`status=1/FAILURE` z komunikatem `Failed to connect to the database ... SQLSTATE[08006]`, czyli przyczyna
leżała w bazie danych, a nie w samej usłudze cron.

## 2. „Usługa nie wstaje”

1. Stan bieżący: `systemctl status X.service --no-pager` (bez `sudo` też działa).
2. Ostatnie próby startu: `sudo journalctl -q -u X.service -b -n 80 -o short-iso --no-pager`.
3. Szukaj w kolejności: komunikat programu tuż przed `Main process exited`; `status=` (kod wyjścia albo
   sygnał); `Failed with result 'exit-code'`, `'timeout'`, `'signal'`, `'start-limit-hit'`.
4. `Failed at step EXEC spawning ...: No such file or directory` oznacza brak pliku programu w
   `ExecStart`, nie błąd programu.
5. `start-limit-hit` znaczy, że systemd przestał ponawiać; po naprawie potrzebny `systemctl reset-failed`
   (zmiana systemu, na polecenie właściciela).
6. Zależności: `sudo journalctl -q -b -o short-iso --no-pager --since "CZAS_AWARII - 2min"` bez filtra
   jednostki pokazuje, co działo się wokół.

## 3. „Co było przed restartem albo awarią serwera?”

1. `sudo journalctl --list-boots --no-pager` — przerwy między rozruchami i godzina końca poprzedniego.
2. `sudo journalctl -q -b -1 -n 100 -o short-iso --no-pager` — końcówka poprzedniego rozruchu.
3. Zamknięcie uporządkowane kończy się `systemd-shutdown` i `Journal stopped`. Brak tych wierszy oznacza
   twarde wyłączenie: zanik zasilania, panikę jądra, reset przez dostawcę.
4. Przy twardym wyłączeniu przejrzyj jądro z ostatnich minut:
   `sudo journalctl -q -k -b -1 -p warning -o short-iso --no-pager | tail -n 50` — szukaj `Out of memory`,
   `hung_task`, `I/O error`, `Machine check`, `watchdog`.
5. Kto zlecił restart: `sudo journalctl -q -b -1 -g 'reboot|shutdown|poweroff' -o short-iso --no-pager`
   (wpisy `systemd-logind`, `sudo` z poleceniem).

## 4. „Czy jądro zgłasza błędy sprzętu albo dysku?”

```bash
sudo journalctl -q -k -b -p warning -o short-iso --no-pager | grep -v 'UFW BLOCK' | tail -n 50
sudo journalctl -q -k -b -g 'I/O error|blk_update_request|ata[0-9]+|nvme[0-9]|EXT4-fs error|XFS|Machine check|mce:' -o short-iso --no-pager
sudo journalctl -q -k -b -g 'Out of memory|oom-kill|Killed process' -o short-iso --no-pager
```

Wpisy jądra w dzienniku przetrwają restart, w przeciwieństwie do bufora `dmesg`, więc dla zdarzeń z
poprzednich rozruchów użyj `-k -b -1`. Potwierdzenie stanu dysku daje `smartctl` albo `nvme smart-log`.

## 5. „Kto logował się przez SSH?”

```bash
sudo journalctl -q -t sshd-session --since today -g 'Accepted' -o short-iso --no-pager
sudo journalctl -q -t sshd-session --since today -g 'Failed password|Invalid user' -o cat --no-pager | wc -l
```

Wiersz `Accepted publickey for danaco-official from 203.0.113.10 port 49929 ssh2: ED25519 SHA256:...` podaje konto,
adres, metodę i odcisk klucza. Na Ubuntu 26.04 komunikaty logowania pisze `sshd-session`, nie `sshd`;
filtr `-u ssh.service` też je obejmuje.

## 6. „Sprawdź oba serwery”

```bash
for s in danaco-nexus danaco-kvm-gra2; do
  echo "== $s"
  if [ "$s" = danaco-nexus ]; then sudo journalctl -q -p err -b -o cat --no-pager | wc -l
  else ssh -o BatchMode=yes "$s" 'sudo -n journalctl -q -p err -b -o cat --no-pager | wc -l'; fi
done
```

Wynik z 09.10.2026: danaco-nexus 1388 błędów od rozruchu; wynik z 13.11.2026: danaco-kvm-gra2 82 błędy od rozruchu. Różnica wynika z usług
uruchomionych na danaco-nexus, nie z wieku rozruchu; zawsze porównuj ranking źródeł, nie same liczby.

## 7. Zadania okresowe i zegary

`sudo journalctl -q -t CRON --since today -o short-iso --no-pager` pokazuje uruchomienia cron. Zadania
zegarów systemd (`*.timer`) mają dziennik pod nazwą usługi, którą zegar uruchamia:
`sudo journalctl -q -u nazwa.service --since "-1d"`. Uruchomienie ręczne `systemd-run` tworzy jednostkę
`run-...service`, widoczną w `-F _SYSTEMD_UNIT`.

## 8. Raport

Każdy scenariusz kończy się raportem: serwer, okno czasu w UTC, polecenia (z `sudo` albo bez), liczby,
cytat jednego wpisu na źródło, wniosek, następny krok. Zmiany (restart usługi, czyszczenie dziennika,
nadanie grup) raport proponuje, nie wykonuje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/scenariusze-diagnostyczne.md`
