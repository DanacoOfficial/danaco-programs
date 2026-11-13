---
name: bat
description: "Wyświetla pliki z podświetlaniem składni (183 języki), numerami wierszy, znacznikami zmian względem git, zakresami wierszy z kontekstem i widocznymi znakami niedrukowalnymi (bat 0.26.1). Używaj zawsze, gdy trzeba pokazać fragment pliku z numerami przy analizie błędu (plik:wiersz z kompilatora, testu, lintera), sprawdzić, które wiersze zmieniły się względem git, znaleźć tabulatory, CRLF i spacje na końcu wierszy albo przygotować podgląd w fzf. Agent zawsze dodaje --paging=never; w potoku bat działa jak cat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/bat), offline, bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0637
  program: bat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.26.1"
---

# bat — podgląd plików z numerami i podświetlaniem

bat rozpoznaje język po rozszerzeniu, nazwie albo pierwszym wierszu i wypisuje treść z numerami,
nagłówkiem, znacznikami zmian git i kolorami. Najważniejsza cecha w pracy agenta: gdy wyjście nie
jest terminalem (potok, plik, przechwycenie przez narzędzie), bat przechodzi w tryb „jak cat” — bez
kolorów, numerów, nagłówków i pagera. Numery w potoku daje `-n`, pełny wygląd
`--decorations=always`, kolory `--color=always`. Przy zwykłym wyświetlaniu niczego nie zapisuje.

## Kiedy sięgać, a kiedy po inny program

- Fragment pliku wokół `plik:wiersz` z komunikatu błędu, z numerami — `bat -n -r N::K`.
- Które wiersze zmieniły się względem git, bez pełnego diffu — `bat --diff`.
- Niewidoczne znaki: tabulatory, CRLF, spacje na końcu, NUL — `bat -A`.
- Przetwarzanie tekstu w potoku — `cat`, `head`, `sed -n` (bat w potoku i tak działa jak cat).
- Różnice dwóch wersji z treścią usuniętych wierszy — `delta`; diff po składni — `difft`.
- Kolorowanie do HTML, LaTeX, RTF — `pygmentize` (bat koloruje tylko kodami ANSI).
- Szukanie w treści z numerami wierszy — `rg -n`.

## Zasady pracy

- **Zawsze `--paging=never`** (`-P`). Bez niego w terminalu startuje `less` i czeka na klawisz.
- **Do raportu `--color=never` i bez `-H`.** `-H` koloruje tło kodami ANSI nawet przy
  `--color=never`.
- **Wcięcia kopiuj z `--tabs=0`** albo z wyjścia bez numerów — przy numerach tabulatory są
  rozwijane do spacji.
- **Standardowe wejście: podaj język** (`-l python`) albo nazwę (`--file-name x.sql`).
- **Nieznany plik sprawdź `file`** — w potoku bat przepuszcza bajty binarne jak cat.

## Sposób użycia

Plik próbny paczki `assets/przyklad.py` ma 20 wierszy; w wierszu 7 jest `wynik = wynik + wartosc`.

```bash przepis
bat --paging=never -n -r 7::1 "$SKILL_DIR/assets/przyklad.py"
bat --paging=never "$SKILL_DIR/assets/przyklad.py" | cmp -s - "$SKILL_DIR/assets/przyklad.py" && echo "w potoku jak cat"
bat --paging=never --decorations=always --color=never --style=header,numbers -r 7:7 --terminal-width 60 "$SKILL_DIR/assets/przyklad.py"
# oczekiwane: 7         wynik = wynik + wartosc
# oczekiwane: w potoku jak cat
# oczekiwane: File: 
```

Zakres `N::K` to wiersz N z K wierszami kontekstu po obu stronach — pasuje wprost do zapisu
`plik:wiersz` z kompilatorów. Inne zapisy: `30:40`, `:40`, `40:`, `-10:` (ostatnie 10), `30:+10`.
Kilka miejsc naraz: powtórz `-r`.

### Znaki niewidoczne i tabulatory

```bash przepis
printf 'a\tb  \r\n' > znaki.txt
bat --paging=never -A znaki.txt
bat --paging=never -n znaki.txt | grep -q "$(printf '\t')" || echo "z -n tabulator rozwiniety"
bat --paging=never -n --tabs=0 znaki.txt | grep -q "$(printf '\t')" && echo "z --tabs=0 tabulator zachowany"
# oczekiwane: ├─┤b··␍␊
# oczekiwane: z -n tabulator rozwiniety
# oczekiwane: z --tabs=0 tabulator zachowany
```

Znaczniki `-A`: `├─┤` tabulator, `·` spacja, `␍` CR, `␊` LF, `␀` NUL. `-A` pokazuje też litery spoza
ASCII jako kody (`\u{17c}`) — do samego wykrycia CRLF w tekście polskim wygodniejsze jest
`rg -n '\r$' plik`.

### Zmiany względem git i kontekst zgłoszeń lintera

```bash przepis
git init -q && printf 'a\nb\nc\n' > k.py && git add k.py
git -c user.email=a@example.com -c user.name=a commit -qm start
printf 'a\nB\nc\nd\n' > k.py
bat --paging=never --diff --decorations=always --color=never --style=changes,numbers k.py
printf '%s\n' "k.py:2:1: uwaga" | bash "$SKILL_DIR/scripts/kontekst-zgloszen.sh" -k 1
# oczekiwane: 2 ~ B
# oczekiwane: 4 + d
# oczekiwane: Pokazano zgłoszeń: 1
```

`--diff` porównuje z indeksem git: zmiany już dodane (`git add`) nie są widoczne, a usunięte wiersze
mają tylko znacznik `_` bez treści — treść pokaże `delta` albo `git diff`. Skrypt
`kontekst-zgloszen.sh` czyta zgłoszenia `plik:wiersz:kolumna: komunikat` (staticcheck, ruff,
shellcheck w formacie gcc) i dla każdego pokazuje fragment z numerami; `-k` kontekst, `-m` limit.

### Standardowe wejście

```bash przepis
printf 'SELECT 1;\n' | bat --paging=never --file-name zapytanie.sql --decorations=always --color=never --style=header
printf '\033[31mczerwony\033[0m\n' | bat --paging=never --strip-ansi=always -n | cat -v
# oczekiwane: File: zapytanie.sql
# oczekiwane: 1 czerwony
```

## Najczęstsze opcje

| Opcja | Działanie |
|---|---|
| `-n`, `-p` | tylko numery / bez dekoracji (`-pp` także bez pagera) |
| `-r ZAKRES`, `-H ZAKRES` | zakres wierszy / podświetlenie tła wierszy |
| `-d`, `--diff-context N` | tylko wiersze zmienione względem git, z kontekstem |
| `-l JĘZYK`, `-m 'glob:Nazwa'` | wymuszenie języka / przypisanie składni do wzorca (nazwy z `bat -L`) |
| `--style LISTA` | `full`, `plain`, `changes`, `header`, `grid`, `rule`, `numbers`, `snip` |
| `--decorations`, `--color`, `--paging` | `auto`, `never`, `always` |
| `--tabs N`, `--wrap never`, `--terminal-width N` | tabulatory, zawijanie, szerokość bez terminala |
| `--theme NAZWA` | motyw (28 wbudowanych, `--list-themes`) |

## Pułapki

- Polecenie „wisi” — brak `--paging=never` w terminalu.
- `--style=numbers,header` w potoku nic nie zmienia — dodaj `--decorations=always`.
- Duży plik z kolorami jest wolny (analiza składni od początku pliku, także dla zakresu z końca) —
  `--color=never` albo `sed -n`.
- Konfigurację (`BAT_CONFIG_PATH`) i własny cache składni (`bat cache --build --target …`,
  `BAT_CACHE_PATH`) trzymaj w `$TMPDIR` albo w projekcie; `~/.config/bat` nie istnieje, a `~` jest
  zamknięty do zapisu.
- Podgląd w `fzf --preview 'bat --color=always …'` działa tylko dla człowieka w terminalu.

## Pliki paczki

- `references/options-ranges-and-style.md` — czytaj, gdy potrzebujesz pełnej listy opcji, składni
  zakresów, komponentów stylu, motywów albo zmiennych `BAT_*` i pliku konfiguracji.
- `references/git-marks-syntax-and-performance.md` — czytaj przy szukaniu niewidocznych znaków, pracy
  ze znacznikami git, dodawaniu własnej składni i przy dużych plikach.
- `scripts/kontekst-zgloszen.sh` — uruchamiaj, gdy linter albo kompilator zwraca wiele zgłoszeń
  `plik:wiersz:kolumna` i każde trzeba obejrzeć w kontekście.
- `assets/przyklad.py` — plik próbny do przepisów i własnych prób.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bat` · danaco-id-0637 · plik `SKILL.md`
