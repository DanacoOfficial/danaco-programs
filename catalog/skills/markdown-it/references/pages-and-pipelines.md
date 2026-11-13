---
skill: markdown-it
danaco-id: danaco-id-0416
program: markdown-it
plik: references/pages-and-pipelines.md
temat: "markdown-it w praktyce: README do HTML, strona z szablonem, potoki, przejście do PDF i innych formatów, podgląd"
---

# Strony i potoki z markdown-it

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zamieniasz README lub notatkę na HTML, budujesz stronę z kilku plików Markdown, łączysz
`markdown-it` z innymi programami w potoku albo przechodzisz dalej do PDF lub innych formatów.

## Spis treści

1. README do HTML
2. Strona z szablonem
3. Wiele plików
4. Potoki
5. Przejście do PDF i innych formatów
6. Podgląd
7. Kontrola wyniku
8. Typowe błędy

## 1. README do HTML

```
markdown-it README.md > readme.html
```

Wynik to fragment HTML. Do osadzenia w istniejącym szablonie strony wystarczy. Gdy ma to być samodzielna strona,
dodaj szablon (sekcja 2).

## 2. Strona z szablonem

```
bash $SKILL_DIR/scripts/strona-z-markdown.sh README.md readme.html "Moja dokumentacja"
```

Skrypt tworzy dokument z `<!DOCTYPE html>`, `<html lang="pl">`, `<meta charset="utf-8">`, `<meta name="viewport">` i
tytułem, a zawartość `<body>` wypełnia wynikiem `markdown-it`. Wypisuje `zapisano <plik> (<liczba> bajtów)`. Brak pliku
wejściowego kończy się kodem 1. Stylów nie ma; dodaj arkusz CSS projektu w szablonie, gdy strona ma wyglądać zgodnie z
marką.

## 3. Wiele plików

`markdown-it` przyjmuje kilka plików naraz i konwertuje je kolejno:

```
markdown-it wstep.md rozdzial1.md rozdzial2.md > ksiazka.html
```

Pliki są łączone kolejno w jeden wynik. Nagłówki i identyfikatory nie są numerowane automatycznie; kolejność
rozdziałów ustala kolejność argumentów.

## 4. Potoki

| Potrzeba | Zapis |
|---|---|
| Markdown z poprzedniego kroku | `polecenie \| markdown-it --stdin > wynik.html` |
| fragment odpowiedzi API | `jq -r .opis odpowiedz.json \| markdown-it --stdin` |
| podgląd w terminalu | `markdown-it plik.md \| head -20` |
| test obecności nagłówka | `echo '# a' \| markdown-it --stdin \| grep -q h1` |

W potokach zawsze `--stdin` (inaczej pętla `>>>`) i limit czasu `timeout` w skryptach.

## 5. Przejście do PDF i innych formatów

`markdown-it` nie produkuje innych formatów niż HTML. Gdy potrzebny jest PDF, DOCX albo dokument z szablonem, użyj
`pandoc`. Z gotowego HTML do PDF prowadzi `weasyprint`. Dla tabel GFM `pandoc -f gfm`.

## 6. Podgląd

Wynik HTML otwórz w przeglądarce lub podejrzyj kilka pierwszych wierszy. Do oceny wyglądu strony użyj narzędzi
zrzutów ekranu z działu web. Sam fragment bez stylów wygląda surowo; to oczekiwane.

## 7. Kontrola wyniku

1. Nagłówki zamieniły się na `<h1>`...`<h6>`.
2. Listy na `<ul>` i `<li>`, linki na `<a href>`.
3. Tabele GFM, jeśli były, nie zostały zamienione (zostają akapitem).
4. Polskie litery są poprawne, a strona ma deklarację `utf-8`.
5. Dla treści niezaufanych użyto trybu bez surowego HTML (`references/html-security.md`).

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona bez stylów | sam fragment | dodaj arkusz CSS w szablonie |
| polskie litery zniekształcone | brak deklaracji kodowania | `strona-z-markdown.sh` |
| `>>>` bez końca | brak `--stdin` | `--stdin`, `timeout` |
| rozdziały w złej kolejności | kolejność argumentów | popraw kolejność |
| tabele jako akapity | brak GFM | `pandoc -f gfm`, `pandoc` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdown-it` · danaco-id-0416 · plik `references/pages-and-pipelines.md`
