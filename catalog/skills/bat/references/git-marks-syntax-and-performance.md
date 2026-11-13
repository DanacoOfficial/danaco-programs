---
skill: bat
danaco-id: danaco-id-0637
program: bat
plik: references/git-marks-syntax-and-performance.md
temat: "bat 0.26.1: znaki niewidoczne, znaczniki zmian git, pliki binarne, własne składnie przez bat cache, kody ANSI, tabulator w YAML, wydajność na dużych plikach"
---

# Znaki niewidoczne, git, własne składnie i wydajność

**Kiedy czytać ten plik.** Sięgnij po niego, gdy szukasz tabulatorów, CRLF i spacji na końcu linii, chcesz zobaczyć zmiany względem git, dodajesz własną składnię albo bat działa zbyt wolno na dużym pliku. Fakty z prób z 29.09.2026.

## Znaki niewidoczne (-A)

- `bat -A` pokazuje tabulator jako `├─┤`, spację jako `·`, CRLF jako `␍␊` i bajt NUL jako `␀`.
- Polskie litery są pokazywane jako kody `\u{…}`; nie myl tego z błędnym kodowaniem pliku.
- `--nonprintable-notation caret` zmienia zapis na daszkowy (`^M` dla CR, `^J` dla LF, `^@` dla NUL).
- Do samych końców linii bez efektu na polskie litery użyj `cat -A` lub `rg -n '\r$'`.
- Tabulator w YAML jest błędem składni, a w zwykłym widoku wygląda jak cztery spacje; `bat -A` go ujawnia.

## Znaczniki zmian git (--diff)

- `bat --diff` porównuje plik z indeksem git: zmiany już dodane przez `git add` nie są pokazywane.
- Dodane linie mają znacznik `+`, zmienione `~`, miejsce po usuniętej linii `_`.
- Treści usuniętych linii bat nie pokazuje; do tego służy `delta` lub `git diff`.
- `--diff-context N` ogranicza liczbę linii kontekstu wokół zmian.

## Pliki binarne

- Z dekoracjami nagłówek ma postać `File: plik.bin   <BINARY>` i nie ma treści.
- W potoku bat przepuszcza surowe bajty jak `cat`.
- `--binary=as-text` wymusza wypisanie jako tekst.
- Przy nieznanych plikach sprawdź najpierw `file plik`.

## Kody ANSI z wejścia

- Bez przetwarzania (`-p` w potoku) kody ANSI zostają w wyniku.
- `--strip-ansi=always` usuwa je, ale tylko gdy bat faktycznie przetwarza tekst (numery, dekoracje, kolory).

## Własna składnia

Plik `danaco-log.sublime-syntax` w katalogu `syntaxes` zbudowanego źródła:

```yaml
%YAML 1.2
---
name: Danaco Log
file_extensions: [dlog]
scope: source.dlog
contexts:
  main:
    - match: '\b(BLAD|ERROR)\b'
      scope: invalid.illegal
    - match: '\b(OSTRZEZENIE|WARN)\b'
      scope: keyword.control
```

Budowa: `bat cache --build --source ŹRÓDŁO --target CEL`, użycie: `BAT_CACHE_PATH=CEL bat plik.dlog`. Cache zawiera wszystkie wbudowane składnie i własne (około 1 MB). Motywy dodaje się tak samo w `themes/*.tmTheme`. Cache buduj w `$TMPDIR` lub w katalogu projektu, nie w katalogu domowym.

## Wydajność

| Przypadek | Czas |
|---|---|
| czysty potok, 52 200 linii | 0,01 s |
| podświetlanie, 435 linii Pythona | 0,045 s |
| podświetlanie, 52 200 linii | 2,8 s |
| zakres `-r 30000:30010` z kolorami | 1,5 s |

Z kolorami bat analizuje składnię od początku pliku, więc zakres z końca dużego pliku też trwa. Dla logów i zrzutów SQL użyj wyjścia bez kolorów albo `sed -n`.

## Dłuższe linie

Przy dekoracjach bat zawija linie do `--terminal-width`; zawinięte kontynuacje nie mają numeru. Do dokładnej pozycji znaku użyj `rg -n --column`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bat` · danaco-id-0637 · plik `references/git-marks-syntax-and-performance.md`
