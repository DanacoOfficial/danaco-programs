---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/przyklady-rozpracowane.md
temat: "Pięć diagnoz rozpracowanych na prawdziwym dzienniku danaco-nexus i jednostkach próbnych: zlecenie, rozumowanie, polecenia, wynik, ocena"
---

# Przykłady rozpracowane

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą drogę od zlecenia do wniosku. Dane z dziennika danaco-nexus (odczyt, 10 do 11.10.2026,
UTC); nazwy procesów i jednostek zostały, sekrety nie występowały w użytych wierszach, a wiersze przeszły przez maskę.

## Przykład 1: „Skąd tyle błędów w logach od restartu?"

**Zlecenie.** Dziennik od rozruchu 08.10 wygląda na zalany błędami.

**Rozumowanie.** Najpierw liczby, nie wiersze; potem rozkład w czasie; dopiero potem treść największego źródła.

```bash
sudo journalctl -q --no-pager -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 6
```

**Wynik.** 67 774 wpisów `err` z 63 źródeł. Program `austin` (w sesji `session-412.scope`): 61 514 (91%), wszystkie między
03:08 a 03:23 10.10. Kolejne źródła: `danaco-nexus-valkey-przedsionek.service` 3068, `user@1001.service` 710,
`danaco-nexus-chmura-cron.service` 442. Zgrupowanie po treści z liczbami zamienionymi na `N`
(`references/json-i-analiza.md`, sekcja 4) dało dla tej sesji trzy wzorce po 14 do 20 tysięcy wierszy:
`Permission error: Remote memory read access denied` i ślady `py_proc.c`.

**Ocena.** Szum jednego programu: pętla procesu odczytującego pamięć innego procesu, bez skutków w usługach. Raport
mówi to w jednym zdaniu i przechodzi do źródeł, które coś znaczą: `valkey-przedsionek` (przykład 3) i
`chmura-cron` (stała awaria cykliczna: 442 wpisy w okresie 08.10 03:29 do 09.10 16:07). Błąd typowy modelu:
ogłosić `austin` lub sesję sprawcą awarii serwera.

## Przykład 2: „Procesy chrome-headless znikają, co je zabija?"

**Zlecenie.** Testy przeglądarkowe kończą się nagle, bez błędu aplikacji.

**Rozumowanie.** Brak błędu w aplikacji i nagła śmierć sugerują sygnał z zewnątrz; sprawdź jądro w oknie.

```bash
bash $SKILL_DIR/scripts/oom-jadro.sh --since "2026-10-10 20:00" --until "2026-10-11 00:00" | cut -c1-210
sudo journalctl -q --no-pager -k --since "2026-10-10 20:00" --until "2026-10-11 00:00" -g 'Out of memory: Killed' -o short-iso | cut -c1-13 | uniq -c
```

**Wynik (cytaty skrócone).**

```
2026-10-10T21:14:17+00:00 danaco-nexus kernel: Out of memory: Killed process 1287795 (chrome-headless) total-vm:1518619940kB, anon-rss:194128kB ...
2026-10-10T21:13:07+00:00 danaco-nexus kernel: runc invoked oom-killer: gfp_mask=0x440dc0(...), order=0, oom_score_adj=-998
2026-10-10T21:13:07+00:00 danaco-nexus kernel: oom-kill:constraint=CONSTRAINT_NONE,...,cpuset=containerd.service,...,global_oom,task_memcg=/user.slice/user-1001.slice/session-412.scope,task=chrome-headless,...
```

Od 20:58 do 21:5x jądro zabiło 57 procesów, wszystkie `chrome-headless` (UID 1001, `oom_score_adj:300`), wszystkie z
`constraint=CONSTRAINT_NONE`, czyli z braku pamięci w całym serwerze: 8 w godzinie 20:00, 49 w godzinie 21:00. Wywołujący
zmieniali się (`python`, `runc`), `cpuset=` wskazywał różne usługi (`containerd.service`,
`danaco-nexus-2-qdrant-staging.service`, `danaco-nexus-przedsionek.service`).

**Ocena.** Globalny OOM: przeglądarki bezgłowe były ofiarami dobranymi przez `oom_score_adj:300`, a nie sprawcą
niedoboru; wywołujący OOM także nie. Dziennik odpowiada na pytanie „co je zabiło" (jądro, brak pamięci serwera),
ale nie na „kto zajął pamięć": to wymaga drugiego źródła (`sar -r` dla godziny 20:58 do 21:15, lista procesów
według pamięci, `perf`). Raport zatrzymuje się na dowodzie i wskazuje brakujące źródło, zamiast zgadywać.

## Przykład 3: „Usługa przedsionka Valkey nie wstaje"

**Zlecenie.** `danaco-nexus-valkey-przedsionek.service` pada.

**Rozumowanie.** Wynik jednostki (`Result`) i pierwszy upadek serii; potem komunikat o przyczynie.

```bash
sudo journalctl -q --no-pager -u danaco-nexus-valkey-przedsionek.service -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 4
sudo journalctl -q --no-pager -u danaco-nexus-valkey-przedsionek.service -g 'Failed at step|mount namespacing' -o short-iso | sed -n '1p;$p' | cut -c1-320
sudo journalctl -q --no-pager -u danaco-nexus-valkey-przedsionek.service -g 'restart counter is at' -o short-iso | sed -n '1p;$p' | cut -c1-140
```

**Wynik.**

```
2026-10-10T21:47:19+00:00 ... (valkey-server)[2696609]: danaco-nexus-valkey-przedsionek.service: Failed at step NAMESPACE spawning /danaco-nexus/danaco-services/valkey/bin/valkey-server: No such file or directory
2026-10-10T23:16:05+00:00 ... (valkey-server)[777701]: ...: Failed to set up mount namespacing: /danaco-nexus/danaco-projects/danaco-nexus-1.0/environments/staging/nexus/data/run: No such file or directory
...: Scheduled restart job, restart counter is at 999   (wśród ostatnich wpisów, około 23:16:05)
```

3068 wpisów `err` przypisanych do jednostki w oknie 21:47 do 23:16 (2016 z nich napisały jej własne procesy, 2074 przypada na
godzinę 22:00), seria restartów do licznika 999, potem `Triggering OnFailure= dependencies` i `Stopped` o 23:16:09.

**Ocena.** Przyczyna w dzienniku: start jednostki przerywany na etapie `NAMESPACE`: systemd nie mógł przygotować
przestrzeni nazw montowania, bo wskazanej ścieżki (katalog `data/run` środowiska staging) nie było. Cała pętla 999
restartów to skutek jednej brakującej ścieżki, a rosnące liczby w rankingu to ten sam wiersz powtarzany. Naprawa
należy do właściciela usługi (utworzenie ścieżki lub poprawa jednostki); potwierdzenie to brak nowych wpisów
`Failed at step` przez co najmniej kilka cykli `RestartSec`. Dziennik pokazuje, że seria zakończyła się o 23:16:09
zatrzymaniem jednostki.

## Przykład 4: „Które z trzech usług pada pierwsza?" (odtworzone na własnych jednostkach)

**Zlecenie (ćwiczenie).** Trzy jednostki `a`, `b`, `c` kończą się błędem w ciągu 4 sekund; wskaż przyczynę.

**Odtworzenie.** Skrypt `jednostka-probna.sh lancuch` albo trzy `systemd-run --user --collect` z opóźnieniami 0, 2 i 4 s.

```bash
sudo journalctl -q --no-pager -u 'danaco-proba-lancuch-*' --since "-1min" -p err -o json | bash $SKILL_DIR/scripts/pierwszy-blad.sh 3 5
```

**Wynik.** Kolejność czasu: `a` (00:17:33, `brak pliku konfiguracji /nie/ma/partia.conf`, kod 2), `b` (00:17:35,
`Połączenie z kolejką odrzucone po 3 próbach`), `c` (00:17:36, dwa razy `Połączenie z bazą przerwane`). Ranking
po liczbie wskazuje `c` (2 wpisy wobec 1), kolejność czasu wskazuje `a`.

**Ocena.** Pierwszy błąd w łańcuchu to przyczyna, a ostatni i najgłośniejszy to skutek. Jednostki próbne znikły po
próbie (`--collect`).

## Przykład 5: „Dlaczego serwer się zrestartował 8 października?"

**Zlecenie.** Luka w dzienniku i nowy czas startu usług.

**Polecenia.**

```bash
journalctl -q --no-pager --list-boots | tail -n 3
bash $SKILL_DIR/scripts/przyczyna-restartu.sh -1
```

**Wynik.** Rozruch −1 kończy się 08.10 03:19:57, rozruch 0 zaczyna 03:22:06 (przerwa 2 min 9 s). Dowody zamknięcia
czystego: `systemd-logind: System is rebooting.` o 03:18:42, `Reached target reboot.target - System Reboot.` o 03:19:57,
`systemd-journald: Journal stopped`. Poprzednio, 07.10 10:14:45, w dzienniku jest wiersz `sudo` konta `danaco-official`
z poleceniem szukającym `Automatic-Reboot` w konfiguracji (kontrola ustawień, nie restart).

**Ocena.** Zamknięcie czyste, zlecone systemowo. Dziennik nie wskazuje bezpośredniego zleceniodawcy restartu
(brak wiersza `sudo ... reboot` w oknie); kandydat to automat aktualizacji lub zlecenie z sesji; potwierdzenie
dają `/var/log/apt/history.log` i dziennik z godziny 03:00 do 03:19 (druga ścieżka dowodowa), nie zgadywanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/przyklady-rozpracowane.md`
