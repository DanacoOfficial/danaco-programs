---
name: tmux
description: "Uruchamia sesje terminala w tle z prawdziwym pseudoterminalem (tmux 3.6): długie zadanie przetrwa rozłączenie, a skrypt steruje programem interaktywnym (send-keys), czyta jego ekran i historię (capture-pane), czeka na koniec bez zgadywania (wait-for) i odczytuje kod wyjścia (remain-on-exit). Używaj zawsze, gdy zadanie ma działać dalej po zamknięciu połączenia SSH, program nie ma trybu wsadowego i pyta w terminalu (REPL, kreator, instalator, edytor), zachowanie programu zależy od tego, czy widzi terminal, albo trzeba obserwować kilka procesów w jednej sesji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0350
  program: tmux
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.6"
---

# tmux

Multiplekser terminala: serwer tmux trzyma sesje, okna i panele z prawdziwym PTY. Program
w panelu widzi terminal (`[ -t 1 ]` prawdziwe, kolory, paski postępu, pytania), a skrypt
sterujący wysyła mu klawisze i czyta wyrenderowany ekran.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tmux` → `/danaco-nexus/danaco-programs/bin/tmux` |
| wersja | tmux 3.6 |
| gniazda | `/tmp/tmux-<uid>/<nazwa>`; serwer `default` należy do ludzi i innych sesji konta |
| historia | domyślnie `history-limit 2000` wierszy na panel |

**Zawsze własny serwer `-L nazwa-zadania`.** Bez `-L` polecenia trafiają do domyślnego serwera
konta i mogą wpisać coś do sesji człowieka albo ją zabić. Na końcu `kill-server` własnego serwera.
W skryptach zawsze `new-session -d` — bez `-d` tmux próbuje przejąć terminal i kończy się błędem
„not a terminal”.

Kiedy co innego: krótkie polecenie w tle bez interakcji — `&` albo `nohup`; usługa działająca
stale — jednostka systemd; program z trybem wsadowym (`--yes`, plik odpowiedzi) — wywołaj go
wprost; równoległe przetwarzanie plików — `parallel`; praca na innym serwerze — `ssh`, a tmux
dopiero tam.

## Przepisy

### Długie zadanie w tle, czekanie bez sleep i odczyt ekranu

```bash przepis
T="tmux -L proba-$$"; trap '$T kill-server 2>/dev/null' EXIT
$T new-session -d -s zadanie -x 120 -y 30
$T send-keys -t zadanie "sleep 1; echo 'import zakonczony'; tmux -L proba-$$ wait-for -S gotowe" Enter
timeout 30 $T wait-for gotowe
$T capture-pane -p -t zadanie | grep -cx 'import zakonczony'
# oczekiwane: 1
```

`wait-for -S` w sesji budzi `wait-for` w skrypcie dokładnie po zakończeniu polecenia. Wynik `2` to
wpisane polecenie i jego wyjście — przy parsowaniu szukaj wierszy wyniku, nie samego słowa.

### Kod wyjścia procesu w panelu

```bash przepis
T="tmux -L proba-$$"; trap '$T kill-server 2>/dev/null' EXIT
$T new-session -d -s z -x 120 -y 30 \; set-option -t z remain-on-exit on
$T respawn-pane -k -t z 'sh -c "echo start; sleep 0.3; exit 3"'
for _ in $(seq 50); do [ "$($T display -p -t z '#{pane_dead}')" = 1 ] && break; sleep 0.1; done
$T display -p -t z 'martwy=#{pane_dead} kod=#{pane_dead_status}'
# oczekiwane: martwy=1 kod=3
```

Bez `remain-on-exit` panel i sesja znikają razem z procesem, a z nimi kod wyjścia i ostatni ekran.

### Program interaktywny: REPL sterowany klawiszami

```bash przepis
T="tmux -L proba-$$"; trap '$T kill-server 2>/dev/null' EXIT
$T new-session -d -s repl -x 100 -y 30 'python3 -q'
for _ in $(seq 50); do $T capture-pane -p -t repl | grep -q '>>>' && break; sleep 0.1; done
$T send-keys -t repl -l 'x = 21*2'; $T send-keys -t repl Enter
$T send-keys -t repl -l 'print("wynik:", x)'; $T send-keys -t repl Enter
for _ in $(seq 50); do $T capture-pane -p -t repl | grep -q '^wynik' && break; sleep 0.1; done
$T capture-pane -p -t repl | grep '^wynik'
# oczekiwane: wynik: 42
```

Tekst wysyłaj z `-l` (dosłownie, także polskie znaki i słowa w rodzaju `Enter`), klawisze osobno
nazwami (`Enter`, `Escape`, `C-c`, `Up`, `F5`). Zamiast stałego `sleep` czekaj w pętli na
oczekiwany tekst na ekranie.

### Historia dłuższa niż ekran

```bash przepis
T="tmux -L proba-$$"; trap '$T kill-server 2>/dev/null' EXIT
$T set-option -g history-limit 100000 \; new-session -d -s h -x 80 -y 10
$T send-keys -t h "seq 1 3000; tmux -L proba-$$ wait-for -S koniec" Enter
timeout 30 $T wait-for koniec
n=$($T capture-pane -p -t h | wc -l); echo "ekran: $n wierszy, wysokość $($T display -p -t h '#{pane_height}')"
echo "historia: wiersz 1 $($T capture-pane -p -t h -S - | grep -qx 1 && echo jest || echo przepadl)"
# oczekiwane: ekran: 10 wierszy, wysokość 10
# oczekiwane: historia: wiersz 1 jest
```

`capture-pane -p` daje tylko widoczny ekran (`-y` wierszy); `-S -` całą historię. Przy domyślnym
limicie 2000 wiersz `1` z 3000 by przepadł. `history-limit` dotyczy paneli tworzonych po
ustawieniu, dlatego ustawiaj go z `-g` w tym samym wywołaniu co `new-session`.

## Wzorce

```bash
tmux -L import new-session -d -s import -x 160 -y 40 'bash skrypty/import.sh 2>&1 | tee import.log'
tmux -L import ls                                   # czy jeszcze działa
tmux -L import capture-pane -p -t import -S -50     # ostatnie 50 wierszy
tmux -L import attach -t import                     # człowiek dołącza z terminala; odłączenie: Ctrl-b d
```

Dziennik zadania i tak zapisuj `tee` do pliku — ekran tmux to podgląd, nie archiwum.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `open terminal failed: not a terminal` | brak `-d` w skrypcie | `new-session -d` |
| sesja człowieka dostała cudze klawisze | domyślny serwer konta | `tmux -L nazwa` |
| pusty lub niepełny ekran | `capture-pane` przed reakcją programu | `wait-for` albo pętla na oczekiwany tekst |
| brak starszych wierszy | `history-limit 2000` | `-g history-limit` przed `new-session`, dziennik w pliku |
| `Enter` w tekście zamienił się w klawisz | `send-keys` bez `-l` | tekst z `-l`, klawisze osobno |
| brak kodu wyjścia | panel zniknął razem z procesem | `remain-on-exit on`, `#{pane_dead_status}` |
| procesy żyją po skrypcie | sesje przeżywają koniec skryptu | `kill-server` w `trap` |

## Pliki paczki

- `references/sterowanie-i-dzienniki.md` — sięgaj przy programach pełnoekranowych (edytor,
  instalator, `top`), panelach i oknach, ciągłym dzienniku `pipe-pane`, kolorach w przechwyceniu
  i różnicy TTY kontra potok.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tmux` · danaco-id-0350 · plik `SKILL.md`
