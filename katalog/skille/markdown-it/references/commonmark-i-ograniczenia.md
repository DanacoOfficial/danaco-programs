---
skill: markdown-it
danaco-id: danaco-id-0416
program: markdown-it
plik: references/commonmark-i-ograniczenia.md
temat: "Zakres markdown-it: czysty CommonMark, fragment HTML bez szablonu, brak tabel GFM, pułapka trybu interaktywnego bez --stdin"
---

# Zakres markdown-it: CommonMark i jego granice

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `markdown-it` nie zamienia tabeli, wisi bez końca w pętli `>>>`, daje HTML bez nagłówka strony
albo gdy wybierasz między `markdown-it`, `marko` i `pandoc`.

## Spis treści

1. Co robi markdown-it
2. CommonMark bez rozszerzeń
3. Tabele GFM
4. Fragment, nie strona
5. Wejście: plik, stdin, pułapka interaktywna
6. Polskie znaki
7. Dobór narzędzia
8. Typowe błędy

## 1. Co robi markdown-it

Polecenie `markdown-it` (markdown-it-py 4.2, środowisko `wiedza`) zamienia Markdown na HTML na standardowe wyjście.
Przyjmuje pliki jako argumenty albo tekst ze standardowego wejścia (`--stdin`). Daje wyłącznie fragment HTML i nie
konwertuje do innych formatów.

## 2. CommonMark bez rozszerzeń

Narzędzie działa w trybie czystego CommonMark. Obsługuje nagłówki, akapity, pogrubienie, kursywę, listy, linki, bloki
kodu i cytaty. Zmierzone dla pliku z nagłówkiem, akapitem z pogrubieniem i linkiem oraz listą:

```
<h1>Tytul</h1>
<p>Akapit z <strong>pogrubieniem</strong> i <a href="https://danaco.pl">linkiem</a>.</p>
<ul>
<li>punkt 1</li>
<li>punkt 2</li>
</ul>
```

## 3. Tabele GFM

Rozszerzenia GitHub Flavored Markdown nie są włączone. Tabela zapisana potokami (`|a|b|`) zostaje zwykłym akapitem
`<p>`. Do tabel użyj `marko -e gfm` albo `pandoc`. Podobnie nie ma automatycznego linkowania gołych adresów ani list
zadań.

## 4. Fragment, nie strona

Wynik to sam fragment HTML: bez `<html>`, `<head>`, kodowania i tytułu. Zapis strony wymaga szablonu z
`<meta charset="utf-8">`; robi to skrypt paczki:

```
bash $SKILL_DIR/scripts/strona-z-markdown.sh README.md readme.html "Tytuł strony"
```

Skrypt dokłada `<!DOCTYPE html>`, `lang="pl"`, `<meta charset="utf-8">`, `<meta name="viewport">` i `<title>`, a
treść bierze z `markdown-it`.

## 5. Wejście: plik, stdin, pułapka interaktywna

| Wywołanie | Zachowanie |
|---|---|
| `markdown-it plik.md` | konwertuje plik, wynik na stdout |
| `markdown-it a.md b.md` | konwertuje kolejno oba pliki |
| `... \| markdown-it --stdin` | czyta Markdown ze standardowego wejścia |
| `markdown-it` bez plików i bez `--stdin` | tryb interaktywny |

Pułapka: bez nazw plików i bez `--stdin` narzędzie wchodzi w tryb interaktywny, a przy pustym lub zamkniętym
wejściu zapętla się, wypisując `>>>` bez końca. W potoku i w skryptach zawsze dodawaj `--stdin`, a polecenia
uruchamiaj z limitem czasu (`timeout`).

## 6. Polskie znaki

Plik musi być w UTF-8. Polskie litery przechodzą bez zmian: `# Zażółć` daje `<h1>Zażółć</h1>`. W stronie HTML
zadbaj o `<meta charset="utf-8">`, inaczej przeglądarka może zniekształcić litery.

## 7. Dobór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| Markdown do HTML bez pandoc, fragment | `markdown-it` |
| tabele GFM, listy zadań | `marko -e gfm` |
| pełne dokumenty, DOCX, PDF, szablony | `pandoc` |
| kontrola jakości Markdown | `markdownlint-cli2` |
| render w kodzie Pythona | biblioteka `markdown_it` w środowisku `wiedza` |

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tabela jako akapit | brak rozszerzenia GFM | `marko -e gfm` albo `pandoc` |
| nieskończone `>>>` | brak `--stdin` i plików | `--stdin`, `timeout` |
| brak `<html>` w wyniku | sam fragment | `strona-z-markdown.sh` |
| zniekształcone polskie litery w przeglądarce | brak deklaracji kodowania | `<meta charset="utf-8">` |
| surowy HTML w wyniku | brak sanityzacji | `references/bezpieczenstwo-html.md` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdown-it` · danaco-id-0416 · plik `references/commonmark-i-ograniczenia.md`
