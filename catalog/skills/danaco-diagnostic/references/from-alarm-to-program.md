---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/from-alarm-to-program.md
temat: "Mapa od obszaru alarmu do programu, który da dowód: pierwsze polecenie, co sprawdza i do czego nie służy"
---

# Od alarmu do programu

## Kiedy czytać ten plik

Gdy masz alarm lub podejrzany wskaźnik i pytasz, czym go potwierdzić. Ten program wskazuje miejsce; dowód
daje program poniżej. Szczegóły każdego programu są w jego paczce (`opis` albo skill w katalogu skille).
Polecenia poniżej tylko czytają i wolno je uruchamiać w diagnozie.

## Mapa

| Obszar alarmu lub wskaźnik | Program (paczka) | Pierwsze polecenie | Co potwierdza |
|---|---|---|---|
| `procesor`, PSI procesora, obciążenie | `top` | `top -b -n 1 -o %CPU \| head -20` | kto zajmuje procesor w tej chwili |
| jw., wątki i opóźnienia planisty | `perf`, `runqlat-bpfcc` | `perf stat -a -- sleep 5`; `runqlat-bpfcc 5 1` | czy kolejka do procesora jest długa i gdzie spędzany jest czas |
| jw., przeszłość | `sar` | `LC_ALL=C sar -q -s HH:MM:SS -e HH:MM:SS` | `runq-sz`, `ldavg`, kiedy zaczął się szczyt |
| `procesy`, jeden PID | `ps`, `lsof` | `ps -o pid,ppid,etime,stat,args -p PID` | wiek, rodzic, stan, otwarte pliki |
| `pamiec`, swap, wymiana | `free`, `ps`, `sar` | `free -m`; `ps -eo pid,rss,args --sort=-rss \| head`; `LC_ALL=C sar -W 1 3` | kto trzyma pamięć, czy wymiana trwa |
| `pamiec:oom`, zamknięty proces | `journalctl` | `sudo journalctl -k -g 'oom-kill\|Out of memory' -o short-iso` | który cgroup, który proces, `constraint=` |
| `numastat`, rozkład pamięci na węzłach | `numastat` | `numastat -m` | wyczerpany węzeł przy wolnych innych |
| `dysk`, `kontrola:zajetosc-dysku` | `df`, `du`, `danaco-zajetosc` | `df -h /danaco-nexus`; `du -xh --max-depth=1 KATALOG \| sort -h \| tail` | ile miejsca naprawdę i gdzie |
| jw., kto zapisuje teraz | `iotop-c`, `sar` | `sudo iotop -b -n 1 -o`; `LC_ALL=C sar -d -p 1 3` | proces piszący, `await`, `aqu-sz` |
| `zdrowie_dyskow`, macierz md | `mdadm`, `smartctl`, `nvme` | `cat /proc/mdstat`; `sudo smartctl -H /dev/nvme0n1`; `sudo nvme smart-log /dev/nvme0` | stan nośnika, błędy, zużycie |
| opóźnienia dysku (PSI `io_full10`) | `biolatency-bpfcc`, `sar` | `biolatency-bpfcc 5 1` | rozkład czasu obsługi żądań |
| `zadanie`, `uslugi` w awarii | `journalctl`, `systemctl` | `sudo journalctl -u JEDNOSTKA --since "-1h" -o cat`; `systemctl show JEDNOSTKA -p Result,ExecMainStatus` | przyczyna zakończenia, czy to `exec-condition` |
| `kontenery` | `docker` | `docker ps -a --format '{{.Names}} {{.Status}}'`; `docker logs --tail 50 NAZWA` | stan, restarty, ostatnie komunikaty |
| `siec`, sąsiad, tunel | `ss`, `ip`, `mtr`, `nstat` | `ss -s`; `ip -s link show enp6s0`; `mtr -rwc 5 10.77.0.1` | połączenia, błędy interfejsu, opóźnienie trasy |
| `strony`, certyfikat, kod odpowiedzi | `ss`, `journalctl` | `curl -sI -m 10 https://DOMENA \| head -1`; `sudo journalctl -u caddy --since "-1h"` | czy strona odpowiada i co mówi serwer WWW |
| `kopie` | `journalctl`, `df` | `df -h /danaco-nexus` oraz `jq '.serwery["danaco-nexus"].kopie.sesje[0]' stan.json` | czy błąd kopii wynika z miejsca |
| `kosz` | `df`, `du` | `du -sh /danaco-nexus/danaco-trash` | czy kosz zjada dysk; `rm` przenosi do kosza, więc wolne miejsce wraca dopiero po opróżnieniu |
| zapis do katalogu programów, porządek | `danaco-write-check`, `danaco-directory-check` | czytaj raport, nie uruchamiaj naprawy | naruszenia zapisu i porządku katalogów |
| temperatury, dławienie | `sensors` | `sensors \| head -30` | temperatury procesora i dysków |
| wywołania jądra, ślad | `bpftrace`, `strace` | `sudo bpftrace -e 'tracepoint:sched:sched_switch { @[comm] = count(); } interval:s:5 { exit(); }'` | kto się przełącza i jak często; tylko po wyczerpaniu prostszych narzędzi |

## Zasada wyboru

1. Ten sam obszar, krótsze narzędzie wygrywa: `ps`, `df`, `free` przed `perf` i `bpftrace`.
2. Gdy pytanie dotyczy przeszłości, `sar` i `journalctl`; teraźniejszość to `top`, `ss`, `iotop`.
3. Narzędzie śledzące (`bpftrace`, `perf record`, `strace`) obciąża serwer; na procesorze przeciążonym PSI 70%
   zmierz najpierw tanio. `strace` pojedynczego PID spowalnia go kilkakrotnie.
4. Nie schodź w narzędzie bez nazwanej hipotezy: „procesor zjadają dwa procesy `sd-cpp` z usługi
   `danaco-vm-broker`” to hipoteza, `perf` ma ją sprawdzić, nie szukać hipotezy za ciebie.

## Dwa serwery

Programy z `top` do `sar` działają po nazwie na danaco-nexus. Na danaco-kvm-gra2 użyj `ssh -o BatchMode=yes
danaco-kvm-gra2 'POLECENIE'` (konto `danaco-official`). Jedynym serwerem w API jest danaco-nexus.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/from-alarm-to-program.md`
