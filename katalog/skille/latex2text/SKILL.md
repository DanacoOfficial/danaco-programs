---
name: latex2text
description: "latex2text (pylatexenc 2.11) zamienia kod LaTeX na czysty tekst Unicode: usuwa polecenia i środowiska, zostawia treść, zamienia akcenty i polskie znaki zapisane makrami (\\k{a}, \\L{}) na litery, nagłówki na wiersze z §, listy na punkty, wzory na znaki Unicode, z ogranicznikami, w oryginale albo usuwa je (--math-mode); wejście z pliku, stdin albo --code. Używaj, gdy pada: tekst z pliku .tex do korekty, liczenia słów, streszczenia albo wyszukiwania, LaTeX bez znaczników, sprawdź pisownię pracy w LaTeX. Konwersja LaTeX do DOCX lub HTML ze strukturą to pandoc, wzór na stronę latex2mathml."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0412
  program: latex2text
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "pylatexenc 2.11"
---

# latex2text

Do korekty pisowni, liczenia słów, indeksu wyszukiwania albo streszczenia przez model potrzebna jest
proza bez znaczników. `latex2text` daje ją jednym poleceniem, ale tylko dla prozy: wzory zamienia
na tekst liniowy, który bywa niejednoznaczny, a odsyłacze — na znaczniki zastępcze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `latex2text` w środowisku `dokumenty/python-dokumenty/srodowisko` (moduł Pythona: `pylatexenc`) |
| wersja | pylatexenc 2.11 |
| wejście | pliki, stdin albo `--code 'KOD'` (wtedy pliki i stdin są pomijane) |

Kiedy co innego: LaTeX do DOCX, HTML, Markdown ze strukturą i przypisami — `pandoc -f latex`;
wzór do MathML — `latex2mathml`; kompilacja do PDF — `tectonic`; korekta wyniku — `hunspell`,
`languagetool`.

## Opcje

| Opcja | Działanie |
|---|---|
| `--math-mode text` | domyślnie: wzory na znaki Unicode (`α+β`, `\frac{a+b}{c}` → `a+b/c`) |
| `--math-mode with-delimiters` | jak `text`, z zachowaniem `$…$` |
| `--math-mode verbatim` | wzór w oryginalnym zapisie LaTeX |
| `--math-mode remove` | usuwa wzory — do liczenia słów i korekty prozy |
| `--fill-text [N]` | łamie tekst do N kolumn (domyślnie 80) |
| `--keep-comments` | zostawia komentarze `%` |
| `--no-tolerant-parsing` | błąd zamiast cichego obejścia przy złej składni |

## Przepisy

### Proza z pliku: polskie znaki z makr, nagłówki, listy

```bash przepis
cat > praca.tex <<'EOF'
\begin{document}
\section{Wstęp}
Za\.z\'o\l\'c g\k{e}\'sl\k{a} ja\'z\'n. \L{}\'od\'z % komentarz
\begin{itemize}
\item pierwszy
\end{itemize}
\end{document}
EOF
latex2text praca.tex | grep -v '^$'
latex2text --keep-comments praca.tex | grep -c komentarz
# oczekiwane: § WSTĘP
# oczekiwane: Zażółć gęślą jaźń. Łódź
# oczekiwane: * pierwszy
# oczekiwane: 1
```

Wynik ma dużo pustych wierszy po środowiskach i preambule — przy dalszej obróbce ściśnij je
(`cat -s`, `grep -v '^$'`).

### Wzory: cztery tryby i zmiana znaczenia w trybie tekstowym

```bash przepis
latex2text --code 'Wynik $\frac{a+b}{c}$ i $\alpha+\beta$.'
latex2text --math-mode with-delimiters --code 'x $\alpha$ y'
latex2text --math-mode verbatim --code '$\frac{a+b}{c}$'
latex2text --math-mode remove --code 'Wzór $\frac{a+b}{c}$ koniec.' | tr -s ' '
# oczekiwane: Wynik a+b/c i α+β.
# oczekiwane: x $α$ y
# oczekiwane: $\frac{a+b}{c}$
# oczekiwane: Wzór koniec.
```

`a+b/c` czytane dosłownie znaczy co innego niż `(a+b)/c`. Tekst dla ludzi ze wzorami zostaw w
`verbatim` albo daj MathML (`latex2mathml`); tryb `text` nadaje się do wyszukiwania i indeksu.

### Odsyłacze, cytowania i makra pakietów

```bash przepis
latex2text --code 'Patrz~\cite{kow} i rys.~\ref{r1}. Masa \SI{5}{kg}, \textit{ważne}.' > t.txt
grep -c $'\u00a0' t.txt
sed -e 's/\xc2\xa0/ /g' t.txt
sed -e 's/\xc2\xa0/ /g' -e 's/<cit\.>/[cytowanie]/g' -e 's/<ref>/[odsyłacz]/g' t.txt
# oczekiwane: 1
# oczekiwane: Patrz <cit.> i rys. <ref>. Masa 5kg, ważne.
# oczekiwane: Patrz [cytowanie] i rys. [odsyłacz]. Masa 5kg, ważne.
```

`\cite` i `\ref` stają się znacznikami `<cit.>` i `<ref>`, a nieznane makra pakietów sklejają treść
argumentów (`\SI{5}{kg}` → `5kg`) bez ostrzeżenia. Tylda `~` zamienia się w twardą spację U+00A0 —
przy wyszukiwaniu i porównaniach zamień ją na zwykłą.

### Praca w wielu plikach i liczba słów

```bash przepis
printf '\\section{Wstęp}\nTekst główny ma pięć słów.\n\\input{rozdzial1}\n' > glowny.tex
printf 'Rozdział pierwszy ma cztery słowa.\n' > rozdzial1.tex
latex2text glowny.tex | grep -c 'Rozdział' || true
latex2text --math-mode remove glowny.tex rozdzial1.tex | wc -w
# oczekiwane: 0
# oczekiwane: 12
```

`\input` i `\include` są pomijane po cichu. Podaj wszystkie pliki rozdziałów jako argumenty (w
kolejności dokumentu) — program skleja je w jeden strumień.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `a+b/c` zamiast ułamka | liniowy zapis wzoru gubi nawiasy | `--math-mode verbatim` albo `latex2mathml` |
| `<cit.>`, `<ref>` w tekście | znaczniki zastępcze odsyłaczy | usuń albo zamień `sed` |
| brak treści rozdziałów | `\input` nie jest rozwijane | wszystkie pliki jako argumenty |
| `5kg` sklejone | nieznane makro pakietu (`\SI`) | uzupełnij spację po konwersji albo rozwiń makro w źródle |
| liczba słów zawyżona | wzory zamienione na znaki | `--math-mode remove` |
| `import latex2text` zawodzi w Pythonie | moduł nazywa się inaczej | `from pylatexenc.latex2text import LatexNodes2Text` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `latex2text` · danaco-id-0412 · plik `SKILL.md`
