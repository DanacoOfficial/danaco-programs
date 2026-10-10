---
name: autossh
description: "autossh 1.4g pilnuje procesu ssh z przekierowaniem portów (-L, -R, -D) i uruchamia go ponownie po zerwaniu połączenia: stały tunel do bazy, panelu albo usługi klienta. Z -M 0 martwe połączenie wykrywa ssh (ServerAliveInterval, ServerAliveCountMax), ExitOnForwardFailure pilnuje, że port naprawdę jest przekierowany, AUTOSSH_GATETIME decyduje, czy błąd startu kończy program. Używaj zawsze, gdy tunel SSH ma przetrwać zerwania, gdy pada „stały tunel”, „przekierowanie portu do serwera klienta”, „tunel się rozłącza”, „autossh jako usługa systemd”. Jednorazowy tunel na czas zadania to ssh -L, stała sieć między maszynami tailscale."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0248
  program: autossh
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.4g"
---

# autossh

autossh uruchamia `ssh` z podanymi argumentami i czeka. Gdy `ssh` zakończy się błędem albo
sygnałem, uruchamia go ponownie; gdy `ssh` zakończy się czysto (kod 0), autossh też się kończy.
Sam niczego nie przekierowuje — robi to `ssh -L`, `-R` albo `-D`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `autossh` → `narzedzia-systemowe/autossh/program`, wersja 1.4g |
| polecenia pakietu | `autossh-argv0`, `rscreen`, `rtmux`, `ruscreen` (sesja screen lub tmux na zdalnym hoście przez autossh) |
| klucze | `~/.ssh` konta; klucze prób trzymaj w katalogu zadania, nigdy nie dopisuj ich do `~/.ssh` |
| porty | przy próbach tylko `127.0.0.1` i porty z puli zadania; po pracy `ss -ltn` bez śladu tunelu |

Kiedy co innego: tunel na czas jednego zadania — `ssh -L … -N` z `timeout`; stała sieć prywatna
między maszynami — `tailscale`; kopiowanie plików — `rsync`, `scp`; przekazanie pliku osobie —
`croc`.

| Zmienna lub opcja | Znaczenie |
|---|---|
| `-M 0` | bez portów monitorujących autossh; zerwanie wykrywa ssh |
| `-o ServerAliveInterval=30 -o ServerAliveCountMax=3` | ssh kończy martwe połączenie po ~90 s, autossh je odnawia |
| `-o ExitOnForwardFailure=yes` | ssh kończy się, gdy port nie dał się przekierować (inaczej „działa” bez tunelu) |
| `-o BatchMode=yes` | żadnych pytań o hasło ani klucz hosta — inaczej restart w kółko |
| `AUTOSSH_GATETIME=0` | błąd w pierwszych sekundach też powoduje restart (domyślnie 30 s: błąd startu kończy autossh) |
| `AUTOSSH_LOGFILE`, `AUTOSSH_PIDFILE` | dziennik restartów, plik PID |
| `AUTOSSH_POLL`, `AUTOSSH_MAXSTART` | odstęp sprawdzania, limit restartów |

## Przepisy

### Wersja

```bash przepis
autossh -V
# oczekiwane: autossh 1.4g
```

### Tunel, zerwanie i odnowienie

```bash przepis
# limit: 120
bash "$SKILL_DIR/scripts/proba-tunelu.sh" 2>/dev/null
# oczekiwane: tunel: usługa za tunelem
# oczekiwane: po zerwaniu: usługa za tunelem
# oczekiwane: autossh zatrzymany
# oczekiwane: ssh exited on signal 9, restarting ssh
```

Skrypt stawia prywatny `sshd` na `127.0.0.1` (klucze w bieżącym katalogu), usługę HTTP, tunel
`-L` przez autossh, zabija proces `ssh` sygnałem 9 i sprawdza, że tunel wrócił w ciągu sekundy.
Sprawdzone też 02.10.2026: zerwanie po stronie serwera daje „ssh exited with error status 255;
restarting ssh”, a `kill` (SIGTERM) samego `ssh` — „ssh exited with status 0; autossh exiting”.
Zatrzymanie tunelu: `kill` procesu autossh (zamyka też `ssh`).

### Nieudany pierwszy start

```bash przepis
timeout 20 autossh -M 0 -N -o BatchMode=yes -o ConnectTimeout=3 -p 1 nikt@127.0.0.1 > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'Connection refused' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Connection refused
```

Z domyślnym `AUTOSSH_GATETIME=30` błąd w pierwszych 30 s kończy autossh — złą konfigurację widać
od razu. W usłudze, która ma czekać na powrót serwera, ustaw `AUTOSSH_GATETIME=0`.

### Wzór usługi systemd

```bash przepis
cp "$SKILL_DIR/assets/tunel-autossh.service" .
grep -E '^(ExecStart|Restart|Environment)=' tunel-autossh.service | cut -d= -f1 | tr '\n' ' '
# oczekiwane: Environment ExecStart Restart
```

Trwały tunel u klienta to jednostka systemd z `Restart=always` i osobnym kluczem, który w
`authorized_keys` serwera ma ograniczenie `restrict,port-forwarding,permitopen="127.0.0.1:5432"`
— klucz otwiera tylko ten jeden port, nie powłokę. Instalację jednostki w `/etc/systemd/system`
wykonuje się na polecenie właściciela.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tunel „działa”, a port nie odpowiada | ssh nie przekierował portu i nie zakończył się | `-o ExitOnForwardFailure=yes` |
| autossh restartuje ssh w kółko | ssh pyta o hasło albo klucz hosta | `BatchMode=yes`, znany klucz hosta |
| martwy tunel wisi minutami | brak `ServerAliveInterval` przy `-M 0` | `ServerAliveInterval=30`, `ServerAliveCountMax=3` |
| autossh kończy się po chwilowej awarii na starcie | `AUTOSSH_GATETIME` 30 s | `AUTOSSH_GATETIME=0` |
| `$!` wskazuje proces, którego już nie ma | `-f` przechodzi w tło po połączeniu | bez `-f`; PID z `$!` albo `AUTOSSH_PIDFILE` |
| po `kill` procesu ssh tunel nie wrócił | SIGTERM daje kod 0, autossh kończy pracę | do testu zerwania `kill -9`; tunel zatrzymuj przez PID autossh |
| tunel został po zadaniu | proces działa bez końca | `kill` PID autossh, `ss -ltn` |

Procesy zatrzymuj po PID z pliku; nigdy `pkill -f wzorzec` — może trafić we własną powłokę.

## Pliki paczki

- `scripts/proba-tunelu.sh` — kompletna próba tunelu z prywatnym `sshd` w bieżącym katalogu;
  użyj, by sprawdzić autossh albo zmienione opcje bez dostępu do serwera klienta.
- `assets/tunel-autossh.service` — wzór jednostki systemd stałego tunelu do bazy klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autossh` · danaco-id-0248 · plik `SKILL.md`
