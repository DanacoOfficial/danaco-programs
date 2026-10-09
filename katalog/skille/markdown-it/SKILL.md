---
name: markdown-it
description: "markdown-it: markdown-it-py 4.2 (środowisko wiedza) zamienia Markdown w standardzie CommonMark na HTML na standardowe wyjście, z plików albo ze standardowego wejścia (--stdin); daje sam fragment HTML, bez szablonu strony i bez innych formatów (do tego pandoc). Sięgaj po ten skill przy zleceniach: Markdown do HTML bez pandoc, fragment HTML z pliku README.md, szybki podgląd Markdown jako HTML, strona HTML z notatki, dlaczego tabela nie została zamieniona, markdown-it wypisuje nieskończone znaki zachęty, czy Markdown od użytkownika jest bezpieczny. Tabele GitHuba obsługuje marko -e gfm, pełne dokumenty DOCX i PDF obsługuje pandoc."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program markdown-it (markdown-it-py): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie markdown-it; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0416
  program: markdown-it
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "4.2.0"
---

# markdown-it — Markdown do HTML

Polecenie `markdown-it` zamienia Markdown (CommonMark) na HTML i wypisuje wynik na standardowe wyjście. Czyta
pliki podane jako argumenty albo tekst ze standardowego wejścia (`--stdin`). Daje wyłącznie fragment HTML: bez
szablonu strony i bez innych formatów.

Najważniejsza wiedza: bez nazw plików i bez `--stdin` narzędzie wchodzi w tryb interaktywny i przy zamkniętym
wejściu zapętla się, wypisując `>>>`; tabele GitHuba (`|a|b|`) zostają zwykłym akapitem; a surowy HTML w Markdownie
przechodzi do wyniku bez sanityzacji, więc treści niezaufane renderuj bibliotekami z wyłączonym HTML.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `markdown-it`, jak go uruchamiać, jakie są pułapki i gdzie
szukać szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `markdown-it`

- Markdown do HTML bez `pandoc`.
- Fragment HTML z pliku `README.md`.
- Szybki podgląd Markdown jako HTML.
- Konwersja Markdown z potoku (`--stdin`).
- Samodzielna strona HTML z notatki (ze skryptem paczki).

## 2. Kiedy inny program zamiast `markdown-it`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Tabele GitHuba, listy zadań | `marko -e gfm` | `markdown-it` to czysty CommonMark |
| Pełne dokumenty, DOCX, PDF, szablony | `pandoc` | `markdown-it` daje tylko fragment HTML |
| Kontrola jakości Markdown | `markdownlint-cli2` | linter |
| HTML do PDF | `weasyprint` | `markdown-it` nie robi PDF |
| Treści niezaufane na stronę | biblioteka `markdown_it` z `html: False` | polecenie nie sanityzuje HTML |

Wybierz `markdown-it`, gdy wystarczy szybki fragment HTML z zaufanego Markdowna.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `markdown-it`, plik `/danaco-nexus/danaco-programs/bin/markdown-it` |
| Wersja | markdown-it-py 4.2.0 |
| Środowisko | `wiedza` (`/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza`) |
| Dział | dokumenty |
| Wywołanie | `markdown-it README.md > readme.html` |
| Sprawdzenie działania | `echo '# a' \| markdown-it --stdin \| grep -q h1` |
| Powiązane | `marko`, `pandoc`, `markdownlint-cli2` |
| Serwer | tylko danaco-nexus |

Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
printf '# Tytuł\n\nAkapit z **pogrubieniem**.\n' > test.md
markdown-it test.md
echo '# a' | markdown-it --stdin
```

Pierwsze polecenie tworzy plik, drugie zamienia go na HTML, trzecie robi to samo z potoku.

## 5. Wywołania i pułapki wejścia

| Wywołanie | Zachowanie |
|---|---|
| `markdown-it plik.md` | konwertuje plik na standardowe wyjście |
| `markdown-it a.md b.md` | konwertuje kolejno oba pliki |
| `... \| markdown-it --stdin` | czyta Markdown ze standardowego wejścia |
| `markdown-it` bez plików i bez `--stdin` | tryb interaktywny; przy zamkniętym wejściu pętla `>>>` bez końca |

W potokach i skryptach zawsze `--stdin` i `timeout`. Szczegóły zakresu CommonMark: `references/commonmark-i-ograniczenia.md`.

## 6. Cztery pułapki

1. **Czysty CommonMark.** Tabela GFM zostaje akapitem; do tabel `marko -e gfm` lub `pandoc`.
2. **Tryb interaktywny.** Brak `--stdin` i plików powoduje pętlę `>>>`.
3. **Sam fragment.** Brak `<html>`, `<head>` i kodowania; do strony dodaj szablon z `<meta charset="utf-8">`.
4. **Surowy HTML bez sanityzacji.** `<script>alert(1)</script>` przechodzi bez zmian; treści niezaufane renderuj z
   `html: False` (`references/bezpieczenstwo-html.md`).

## 7. Zmierzone wyniki

| Wejście | Wynik |
|---|---|
| `# Tytul` | `<h1>Tytul</h1>` |
| `**pogrubieniem**` i link | `<strong>pogrubieniem</strong>`, `<a href="https://danaco.pl">linkiem</a>` |
| lista dwóch punktów | `<ul>`, `<li>punkt 1</li>`, `<li>punkt 2</li>` |
| `<script>alert(1)</script>` | bez zmian (surowy HTML) |
| `<b>pogrubione</b> i *kursywa*` | `<p><b>pogrubione</b> i <em>kursywa</em></p>` |
| tabela `\|a\|b\|` | zwykły akapit `<p>` |
| `[klik](javascript:alert(2))` | nie staje się odnośnikiem |

## 8. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/strona-z-markdown.sh` | `PLIK.md WYJŚCIE.html [TYTUŁ]` | kompletna strona HTML (UTF-8, viewport, tytuł) z treścią z `markdown-it` |
| `scripts/render-bezpieczny.py` | `PLIK\|- [--wyjscie PLIK] [--zachowaj-html]` | Markdown do HTML z wyłączonym surowym HTML (biblioteka, interpreter środowiska `wiedza`) |

Skrypt Pythona uruchamiaj interpreterem `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python`.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje katalog tej
paczki. Zmienna `PY` w przepisach to interpreter środowiska `wiedza`.

### Przepis 1: test działania

```bash przepis
echo '# a' | markdown-it --stdin | grep -q h1 && echo markdown-it-dziala
# oczekiwane: markdown-it-dziala
```

### Przepis 2: konwersja pliku

```bash przepis
cat > test.md <<'MD'
# Tytul

Akapit z **pogrubieniem** i [linkiem](https://danaco.pl).

- punkt 1
- punkt 2
MD
markdown-it test.md
# oczekiwane: <h1>Tytul</h1>
# oczekiwane: <strong>pogrubieniem</strong>
# oczekiwane: <a href="https://danaco.pl">linkiem</a>
# oczekiwane: <li>punkt 1</li>
```

### Przepis 3: ten sam wynik ze standardowego wejścia

```bash przepis
printf '# Tytul\n\n- punkt 1\n- punkt 2\n' | markdown-it --stdin
# oczekiwane: <h1>Tytul</h1>
# oczekiwane: <li>punkt 2</li>
```

### Przepis 4: polskie znaki

```bash przepis
echo '# Zażółć gęślą jaźń' | markdown-it --stdin
# oczekiwane: <h1>Zażółć gęślą jaźń</h1>
```

### Przepis 5: tabela GFM zostaje akapitem

```bash przepis
printf '|a|b|\n|-|-|\n|1|2|\n' | markdown-it --stdin
# oczekiwane: <p>|a|b|
```

### Przepis 6: surowy HTML przechodzi bez zmian

Polecenie nie sanityzuje wyniku, więc skrypt w Markdownie trafia do HTML.

```bash przepis
echo '<script>alert(1)</script>' | markdown-it --stdin
# oczekiwane: <script>alert(1)</script>
```

### Przepis 7: tryb bezpieczny zamienia surowy HTML na encje

Biblioteka z wyłączonym HTML zamienia znaczniki na tekst.

```bash przepis
PY=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python
echo '<script>alert(1)</script>' | $PY $SKILL_DIR/scripts/render-bezpieczny.py -
# oczekiwane: &lt;script&gt;alert(1)&lt;/script&gt;
```

### Przepis 8: link javascript: nie jest odnośnikiem

Schemat `javascript:` jest odrzucany przy walidacji adresu w poleceniu.

```bash przepis
echo "odnośniki: $(echo '[klik](javascript:alert(2))' | markdown-it --stdin | grep -c '<a href' || true)"
# oczekiwane: odnośniki: 0
```

### Przepis 9: kompletna strona z fragmentu

Skrypt dodaje szablon z kodowaniem, viewport i tytułem.

```bash przepis
printf '# Witaj\n\nTreść strony.\n' > notatka.md
bash $SKILL_DIR/scripts/strona-z-markdown.sh notatka.md strona.html "Moja notatka"
grep -c 'meta charset="utf-8"' strona.html
grep -c '<h1>Witaj</h1>' strona.html
# oczekiwane: zapisano strona.html
# oczekiwane: <title>Moja notatka</title>
# limit: 300
```

### Przepis 10: kilka plików naraz

```bash przepis
printf '# Wstęp\n' > a.md
printf '## Rozdział\n' > b.md
markdown-it a.md b.md
# oczekiwane: <h1>Wstęp</h1>
# oczekiwane: <h2>Rozdział</h2>
```

### Przepis 11: pułapka trybu interaktywnego

```bash przepis-bez-uruchomienia
# powód: bez --stdin i plików narzędzie przechodzi w tryb interaktywny i przy zamkniętym wejściu zapętla się
markdown-it
```

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| README do HTML | `markdown-it README.md > readme.html` |
| z potoku | `polecenie \| markdown-it --stdin` |
| kilka plików | `markdown-it a.md b.md > calosc.html` |
| strona z szablonem | `bash $SKILL_DIR/scripts/strona-z-markdown.sh PLIK.md WYJSCIE.html "Tytuł"` |
| bezpieczny render | `$PY $SKILL_DIR/scripts/render-bezpieczny.py PLIK.md` |
| test obecności nagłówka | `... \| markdown-it --stdin \| grep -q h1` |
| tabele GFM | `marko -e gfm plik.md` |
| PDF, DOCX | `pandoc` |

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Nieskończone `>>>` | brak `--stdin` i plików | `--stdin`, `timeout` |
| Tabela jako akapit | brak GFM | `marko -e gfm`, `pandoc` |
| Brak `<html>` | sam fragment | `strona-z-markdown.sh` |
| Zniekształcone polskie litery | brak `<meta charset="utf-8">` | szablon strony |
| `<script>` w wyniku | surowy HTML bez sanityzacji | `html: False` w bibliotece |
| `ModuleNotFoundError: markdown_it` | zły interpreter | interpreter środowiska `wiedza` |
| Pusty wynik | pusty plik lub zła ścieżka | sprawdź plik |
| Stronie brak stylów | wynik bez CSS | dodaj arkusz CSS projektu |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 12. Weryfikacja wyniku

1. Nagłówki to `<h1>`...`<h6>`, listy `<ul>`/`<li>`, linki `<a href>`.
2. Polskie litery bez zmian; strona ma `<meta charset="utf-8">`.
3. Tabele GFM, jeśli były, nie zostały zamienione; zaplanuj inne narzędzie.
4. Dla treści niezaufanych użyto trybu bez surowego HTML.
5. Wynik zapisano w katalogu projektu; nic nie trafiło do `~` ani `/danaco-nexus/danaco-programs`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Zamień README na HTML” | `markdown-it README.md > readme.html` |
| „Zrób stronę z notatki” | `strona-z-markdown.sh notatka.md strona.html "Tytuł"` |
| „Tabele nie działają” | `marko -e gfm` albo `pandoc` |
| „Narzędzie się zawiesiło na >>>” | zabij proces, użyj `--stdin` i `timeout` |
| „Renderuj komentarze użytkowników” | `render-bezpieczny.py` (bez surowego HTML) |
| „Potrzebuję PDF” | `pandoc` albo HTML i `weasyprint` |
| „Sprawdź jakość Markdown” | `markdownlint-cli2` |

## 14. Raport z użycia

Raport dla właściciela zawiera: polecenie i pliki wejściowe/wyjściowe, informację, czy wynik to fragment czy
strona, zastosowany tryb (zaufany lub bezpieczny), rozbieżności względem oczekiwań (tabele, surowy HTML) i następny
krok.

## 15. Pytania i odpowiedzi

### Czy `markdown-it` zapisuje wynik do pliku samo?

Nie. Wynik trafia na standardowe wyjście, więc plik powstaje przez przekierowanie (`> wynik.html`) albo przez
skrypt `strona-z-markdown.sh`, który zapisuje całą stronę i wypisuje liczbę bajtów.

### Dlaczego tabela wygląda jak zwykły tekst?

Polecenie działa w trybie czystego CommonMark. Tabele GitHuba są rozszerzeniem, które nie jest włączone, więc
wiersze z potokami zostają akapitem. Do tabel służy `marko -e gfm` albo `pandoc`.

### Dlaczego polecenie nie wraca po uruchomieniu bez argumentów?

Bez nazw plików i bez `--stdin` uruchamia się tryb interaktywny. Gdy wejście jest zamknięte, narzędzie powtarza
znak zachęty bez końca. Wyjście z tej sytuacji to przerwanie procesu i ponowne wywołanie z `--stdin` albo z plikiem.

### Czy wynik nadaje się do wklejenia na stronę z komentarzami użytkowników?

Nie bezpośrednio. Polecenie przepuszcza surowy HTML, więc skrypt w komentarzu trafi do wyniku. Dla treści
niezaufanych użyj `scripts/render-bezpieczny.py`, który wyłącza surowy HTML przed konwersją.

### Czy odnośnik `javascript:` jest groźny?

Zapis Markdown w postaci `[klik](javascript:alert(2))` nie staje się odnośnikiem, bo schemat jest odrzucany
przy walidacji adresu. Zabezpieczenie nie obejmuje jednak surowego HTML z takim odnośnikiem, który polecenie
przepuszcza.

### Czy polskie litery są bezpieczne?

Tak, pod warunkiem że plik wejściowy jest w UTF-8. Nagłówek `# Zażółć gęślą jaźń` daje `<h1>Zażółć gęślą jaźń</h1>`.
Przy zapisie strony zadbaj o deklarację `utf-8`, którą dodaje skrypt paczki.

### Jak połączyć kilka plików w jeden wynik?

Podaj je kolejno jako argumenty: `markdown-it a.md b.md`. Kolejność argumentów ustala kolejność w wyniku.
Numeracja rozdziałów nie jest dodawana automatycznie.

### Jak sprawdzić, że narzędzie działa, bez zapisywania plików?

Przepis 1 przesyła jeden nagłówek przez `--stdin` i szuka w wyniku znacznika `h1`. Nic nie jest zapisywane.

### Czy mogę użyć `markdown-it` do PDF?

Nie. Polecenie daje wyłącznie HTML. Do PDF służy `pandoc` albo przejście z gotowego HTML przez `weasyprint`.

### Gdzie zapisywać wyniki?

W katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` jest
tylko do odczytu.

## 16. Słownik pojęć

| Pojęcie | Znaczenie w tej paczce |
|---|---|
| CommonMark | specyfikacja składni Markdown, którą realizuje `markdown-it` |
| GFM | rozszerzenia GitHuba (tabele, listy zadań, autolinki), których polecenie nie włącza |
| fragment HTML | sama treść bez `<html>`, `<head>` i deklaracji kodowania |
| strona | pełny dokument HTML z kodowaniem, viewport i tytułem |
| surowy HTML | znaczniki wpisane w Markdownie, które trafiają do wyniku bez zmian |
| tryb bezpieczny | konwersja z wyłączonym surowym HTML (`html: False`) |
| `--stdin` | przełącznik, który każe czytać Markdown ze standardowego wejścia |
| tryb interaktywny | zachowanie bez plików i bez `--stdin`, kończące się pętlą znaku zachęty |
| środowisko `wiedza` | środowisko Pythona z biblioteką `markdown_it` |
| potok | łańcuch poleceń łączonych znakiem `\|` |

## 17. Czego nie robić

1. Nie uruchamiaj `markdown-it` bez argumentów w skryptach i potokach.
2. Nie wklejaj wyniku z treści niezaufanych na stronę bez trybu bezpiecznego.
3. Nie obiecuj tabel w wyniku, jeśli źródło jest w składni GitHuba.
4. Nie zakładaj, że wynik jest kompletną stroną: to sam fragment.
5. Nie zapisuj wyników w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
6. Nie wymyślaj opcji polecenia: potwierdzone są pliki jako argumenty i `--stdin`.
7. Nie uruchamiaj skryptu Pythona zwykłym `python3`, tylko interpreterem środowiska `wiedza`.
8. Nie zastępuj `pandoc` tam, gdzie potrzebny jest DOCX, PDF albo szablon dokumentu.
9. Nie opieraj się na automatycznej numeracji nagłówków: jej nie ma.
10. Nie kopiuj wyników do plików z sufiksami `_new` czy `_final`; nadpisuj plik docelowy.

## 18. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy źródło to zaufany tekst własny? | jeśli nie, tryb bezpieczny |
| 2 | Czy w źródle są tabele GFM? | jeśli tak, `marko -e gfm` albo `pandoc` |
| 3 | Czy ma powstać kompletna strona? | jeśli tak, `strona-z-markdown.sh` |
| 4 | Czy plik wejściowy jest w UTF-8? | jeśli nie, najpierw konwersja kodowania |
| 5 | Czy w potoku użyto `--stdin`? | bez tego grozi pętla |
| 6 | Czy wynik zapisano w katalogu projektu lub `$TMPDIR`? | bez zapisu w `~` |
| 7 | Czy nagłówki, listy i linki wyglądają poprawnie? | porównaj z tabelą z sekcji 7 |
| 8 | Czy raport wymienia użyty tryb? | zaufany albo bezpieczny |

## 19. Rozwiązywanie problemów krok po kroku

### Wynik jest pusty

1. Sprawdź, czy plik wejściowy istnieje i nie jest pusty.
2. Sprawdź, czy ścieżka jest poprawna względem bieżącego katalogu.
3. Przy potoku upewnij się, że poprzednie polecenie coś wypisuje i że użyto `--stdin`.

### Narzędzie nie kończy pracy

1. Przerwij proces.
2. Sprawdź, czy wywołanie ma plik albo `--stdin`.
3. Dodaj `timeout` w skryptach, aby błąd nie blokował zadania.

### Znaki wyglądają na zniekształcone

1. Sprawdź, czy źródło jest w UTF-8.
2. Sprawdź, czy strona ma `<meta charset="utf-8">`.
3. Użyj `strona-z-markdown.sh`, który dodaje deklarację.

### W wyniku jest nieoczekiwany skrypt

1. To skutek surowego HTML w źródle.
2. Użyj `render-bezpieczny.py` dla treści niezaufanych.
3. Dopisz tryb do raportu.

### Skrypt Pythona zgłasza brak biblioteki

1. Sprawdź, jakim interpreterem go uruchomiono.
2. Użyj interpretera środowiska `wiedza`.
3. Nie instaluj pakietów w systemie: biblioteka jest już w środowisku.

## 20. Współpraca z innymi programami

| Program | Rola obok `markdown-it` |
|---|---|
| `marko` | konwersja z rozszerzeniami GitHuba, w tym tabelami |
| `pandoc` | dokumenty z szablonem, DOCX, PDF i inne formaty |
| `markdownlint-cli2` | kontrola jakości źródła Markdown przed konwersją |
| `weasyprint` | HTML do PDF |
| `jq` | wyciąganie pola tekstowego z JSON do potoku |

Kolejność typowego potoku: kontrola źródła, konwersja, dodanie szablonu strony, ewentualnie PDF.

## 21. Sposób raportowania

Raport z użycia ma stałe elementy: polecenie, pliki wejściowe i wyjściowe, rodzaj wyniku (fragment albo strona),
tryb (zaufany albo bezpieczny), rozbieżności względem oczekiwań i rekomendowany następny krok. Rozbieżności to
przede wszystkim tabele niezamienione na HTML oraz surowy HTML przepuszczony do wyniku.

## 22. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| pliki źródłowe Markdown | katalog projektu | polecenie ich nie zmienia |
| wynik konwersji | katalog projektu lub `$TMPDIR` | tworzy go przekierowanie albo skrypt |
| strona z szablonem | wskazany plik `.html` | skrypt wypisuje liczbę bajtów |
| środowisko biblioteki | `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza` | tylko do odczytu |
| polecenie | `/danaco-nexus/danaco-programs/bin/markdown-it` | tylko do odczytu |

Polecenie nie tworzy plików konfiguracyjnych ani pamięci podręcznej, więc po pracy nie ma czego sprzątać poza
własnymi wynikami.

## 23. Zakres wiedzy potwierdzonej

W tej paczce występują wyłącznie informacje potwierdzone pomiarem lub wpisem rejestru.

1. Wersja biblioteki to markdown-it-py 4.2.0, środowisko `wiedza`.
2. Nagłówek, pogrubienie, odnośnik i lista zamieniają się na znaczniki `h1`, `strong`, `a` oraz `ul` z `li`.
3. Surowy HTML przechodzi do wyniku bez zmian.
4. Tabela zapisana potokami zostaje akapitem.
5. Odnośnik ze schematem `javascript:` nie staje się odnośnikiem.
6. Bez plików i bez `--stdin` uruchamia się tryb interaktywny, który przy zamkniętym wejściu zapętla się.
7. Biblioteka z opcją `html: False` zamienia surowe znaczniki na encje.

Czego paczka nie twierdzi: nie podaje innych opcji polecenia, bo nie zostały potwierdzone źródłem. Gdy zlecenie
wymaga takiej opcji, sprawdź pomoc programu w katalogu programów, zamiast ją zakładać.

## 24. Wskazówki dla agenta

1. Zacznij od pytania, czy źródło jest zaufane, bo od tego zależy wybór polecenia lub skryptu bezpiecznego.
2. Jeśli w źródle widzisz potoki tabelaryczne, od razu wybierz inne narzędzie i zapisz powód w raporcie.
3. W skryptach zawsze podawaj wejście jawnie: plik albo `--stdin`.
4. Wynik zawsze zapisuj poza katalogiem domowym i poza `/danaco-nexus/danaco-programs`.
5. Dla strony HTML użyj skryptu paczki, zamiast składać szablon ręcznie.
6. Po konwersji obejrzyj kilka pierwszych wierszy wyniku, aby potwierdzić nagłówki i listy.
7. Nie przepisuj ręcznie wyniku: jeśli coś jest źle, popraw źródło Markdown i powtórz konwersję.

## 25. Licencja programu

- markdown-it-py (polecenie `markdown-it`): licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 26. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/commonmark-i-ograniczenia.md](references/commonmark-i-ograniczenia.md) | gdy tabela nie działa, narzędzie wisi na `>>>` albo wybierasz między `markdown-it`, `marko` i `pandoc` |
| [references/bezpieczenstwo-html.md](references/bezpieczenstwo-html.md) | gdy renderujesz treści niezaufane albo pytasz o `<script>` w wyniku |
| [references/strony-i-potoki.md](references/strony-i-potoki.md) | gdy budujesz stronę, łączysz pliki lub potoki albo przechodzisz do PDF |
| [scripts/strona-z-markdown.sh](scripts/strona-z-markdown.sh) | gdy potrzebujesz kompletnej strony HTML z Markdowna |
| [scripts/render-bezpieczny.py](scripts/render-bezpieczny.py) | gdy renderujesz Markdown od użytkowników bez surowego HTML |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdown-it` · danaco-id-0416 · plik `SKILL.md`
