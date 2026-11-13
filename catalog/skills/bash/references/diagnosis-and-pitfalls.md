---
skill: bash
danaco-id: danaco-id-0251
program: bash
plik: references/diagnosis-and-pitfalls.md
temat: "Diagnoza skryptów: set -x z PS4, maskowanie kodu przez local, SIGPIPE, set -e w warunkach i podpowłokach, CRLF, kontrola shellcheck"
---

# Diagnoza i pułapki

## Kiedy czytać ten plik

Gdy skrypt zachowuje się inaczej, niż wynika z kodu: kończy się bez komunikatu, nie zatrzymuje się na
błędzie, zwraca zły kod albo działa u autora, a nie na serwerze. Pierwszy krok zawsze: `shellcheck`
na pliku (skill `shellcheck`) — wychwytuje większość poniższych przypadków statycznie.

## Ślad wykonania

```bash
PS4='+ ${BASH_SOURCE##*/}:${LINENO}: ' bash -x skrypt.sh 2> slad.txt
```

`-x` wypisuje każde polecenie po rozwinięciu na stderr, a `PS4` dopisuje plik i wiersz. W `bash -c`
`BASH_SOURCE` jest puste, więc nazwa pliku znika, a numer wiersza zostaje. Fragment śledź przez
`set -x … set +x`. Ślad zawiera wartości zmiennych — nie publikuj go, jeśli skrypt używa haseł.

## Kod wyjścia maskowany i wyjątki od `set -e`

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `local x=$(false); echo $?` daje `0` | `local` zwraca własny kod i przesłania kod podstawienia | `local x; x=$(false)` — wtedy `-e` zatrzyma skrypt |
| `yes \| head -1` kończy się kodem 141 pod `pipefail` | `head` zamyka potok, a `yes` dostaje SIGPIPE (128+13) | `\|\| [ "${PIPESTATUS[0]}" -eq 141 ]` albo unikaj nieskończonych źródeł |
| funkcja wywołana w `if f; then` nie zatrzymuje się na `false` w środku | `set -e` jest wyłączone we wszystkich poleceniach warunku | sprawdzaj kod jawnie: `f \|\| return` |
| `( false; echo x )` pod `set -e` kończy cały skrypt | podpowłoka zwraca 1, a polecenie nadrzędne to jej wywołanie | `( … ) \|\| true` tylko świadomie |
| `a \| while read …; do false; done` kończy skrypt bez słowa | kod pętli to kod potoku | obsłuż błąd wewnątrz pętli |
| zmienna z pętli po potoku pusta | pętla działa w podpowłoce | `< <(polecenie)` zamiast potoku |

## Pliki z Windows

Plik z końcami CRLF: bezpośrednie uruchomienie kończy się `env: $'bash\r': No such file or directory`,
a `bash plik.sh` wypisuje `\r` na końcu każdego wiersza `echo`. Zmienne ze źródłowanego pliku
konfiguracyjnego z CRLF mają `\r` na końcu wartości (`[wartosc\r]`) i psują porównania oraz ścieżki.
Sprawdź `file skrypt.sh` (napis „CRLF”), napraw `sed -i 's/\r$//' skrypt.sh`; pojedynczą wartość
przytnij `${wartosc%$'\r'}`.

## Wejście, czas i środowisko

- Polecenie czekające na wejście wisi do limitu zadania: `< /dev/null`, `-y`, `timeout`.
- `read` bez `-r` zjada odwrotne ukośniki; bez `IFS=` obcina spacje na brzegach wiersza.
- `[ ]` nie rozwija wzorców i wymaga cudzysłowów (`[ "$x" = a ]`), `[[ ]]` jest tylko w bashu — skrypt
  z `#!/bin/sh` używa `[ ]`, bo `/bin/sh` to dash.
- Skrypt uruchomiony z harmonogramu lub z `uruchom` ma inne `PATH` i katalog bieżący niż sesja
  interaktywna: podawaj pełne ścieżki programów katalogu (`/danaco-nexus/danaco-programs/bin/…`)
  i zaczynaj od `cd "$(dirname "$0")"`.
- Wiele plików tymczasowych i wynik pośredni zapisuj w `$TMPDIR`; katalog domowy konta jest zamknięty
  do zapisu, a `/` jest tylko dla systemu.
- Zapis do pliku, który skrypt czyta w tym samym potoku (`sort plik > plik`), opróżnia plik —
  zapisuj do pliku tymczasowego i przenieś `mv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bash` · danaco-id-0251 · plik `references/diagnosis-and-pitfalls.md`
