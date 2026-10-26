---
skill: tmux
danaco-id: danaco-id-0350
program: tmux
plik: references/sterowanie-i-dzienniki.md
temat: "Programy pełnoekranowe, okna i panele, pipe-pane, kolory w przechwyceniu, TTY kontra potok"
---

# Sterowanie programami pełnoekranowymi i dzienniki sesji

## Kiedy czytać ten plik

Gdy w tmux trzeba obsłużyć program pełnoekranowy (edytor, instalator, menu konfiguracyjne, `top`),
podzielić pracę na okna i panele, zapisywać przebieg sesji na bieżąco do pliku albo zachować kolory
z ekranu.

## Program pełnoekranowy: edycja pliku w vim

```bash
T="tmux -L edycja"
$T new-session -d -s ed -x 100 -y 30 "vim -u NONE -N notatka.txt"
sleep 0.5
$T send-keys -t ed i
$T send-keys -t ed -l 'Zażółć gęślą jaźń'
$T send-keys -t ed Escape ':wq' Enter
$T has-session -t ed 2>/dev/null || echo "sesja zamknięta"
```

Sprawdzone 10.10.2026: plik zawiera `Zażółć gęślą jaźń`, sesja zakończyła się razem z vim. Po
każdym kroku programu pełnoekranowego sprawdź `capture-pane -p`, czy ekran jest w oczekiwanym
stanie, zamiast wysyłać całą sekwencję na ślepo. Gdy program ma tryb nieinteraktywny (flagi, plik
odpowiedzi, `--batch`), użyj go — tmux jest ostatecznością.

## Okna i panele

```bash
$T new-window -t praca -n serwer             # cel: praca:serwer
$T split-window -h -t praca:serwer           # panele praca:serwer.0 i praca:serwer.1
$T send-keys -t praca:serwer.0 'python3 -m http.server 8080' Enter
$T send-keys -t praca:serwer.1 'curl -s localhost:8080 | head -3' Enter
$T list-panes -t praca:serwer -F '#{pane_index} #{pane_current_command}'
```

Adres celu: `sesja:okno.panel`. Panel serwera i panel klienta w jednym oknie ułatwiają obserwację
dwóch procesów naraz.

## Dziennik na bieżąco: pipe-pane kontra capture-pane

```bash
$T pipe-pane -t praca -o 'cat >> surowy.log'   # strumień bajtów z sekwencjami terminala
$T capture-pane -p -t praca                     # wyrenderowany ekran, czysty tekst
$T capture-pane -p -e -t praca                  # ekran z kodami kolorów ANSI
```

Sprawdzone: po `printf "\033[31mczerwony\033[0m\n"` plik z `pipe-pane` zawierał 3 wiersze
z sekwencjami sterującymi (kolor i sekwencje integracji powłoki serwera), `capture-pane -p` czysty
tekst, a `capture-pane -p -e` kod `\033[31m`. Do analizy skryptem używaj `capture-pane -p`;
`pipe-pane` służy do ciągłego zapisu dla człowieka, `-e` do zrzutów z kolorami.

## TTY kontra potok

`[ -t 1 ] && echo TTY-TAK` w zwykłym skrypcie (wyjście do pliku lub potoku) nic nie wypisuje,
w panelu tmux wypisuje `TTY-TAK`. Programy sprawdzające `isatty()` zmieniają wtedy zachowanie:
kolory, pasek postępu zamiast wierszy, pytania zamiast błędu. Rozmiar terminala ustawiaj jawnie
`-x` i `-y` — tabele i zawijanie zależą od szerokości, a bez dołączonego klienta tmux przyjmuje
80×24.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tmux` · danaco-id-0350 · plik `references/sterowanie-i-dzienniki.md`
