---
name: doxygen
description: "Generuje dokumentację API z komentarzy w kodzie C, C++, Java, Python i innych (doxygen 1.18.0) do HTML i XML oraz sprawdza jej kompletność: WARN_IF_UNDOCUMENTED, WARN_NO_PARAMDOC i WARN_AS_ERROR = FAIL_ON_WARNINGS dają pełny raport braków (funkcje bez opisu, brakujące lub błędne \\param, nieopisany zwrot) i kod 1 jako kontrolę w CI; XML pozwala policzyć pokrycie dokumentacją. Używaj zawsze, gdy trzeba wygenerować dokumentację biblioteki C/C++ z komentarzy, sprawdzić, czy publiczne API jest opisane, przygotować Doxyfile albo raport pokrycia dla klienta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0696
  program: doxygen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.18.0"
---

# doxygen — dokumentacja API i jej kontrola

doxygen czyta komentarze dokumentacyjne (`/** … */`, `///`) i polecenia (`\brief`, `\param`, `\return`) i
generuje HTML, XML, LaTeX albo man. Najcenniejsze dla jakości jest to, że umie zgłosić braki: funkcję bez
opisu, parametr bez `\param` i `\param` nazwany inaczej niż w sygnaturze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `doxygen` → `/danaco-nexus/danaco-programs/bin/doxygen`; `doxygen --version` → `1.18.0` |
| diagramy | `dot` (Graphviz) w PATH — `HAVE_DOT = YES` działa, ale wydłuża generowanie wielokrotnie |
| kody wyjścia | 0; **1 z `WARN_AS_ERROR = FAIL_ON_WARNINGS`**, gdy są ostrzeżenia |

## Kiedy doxygen, a kiedy inny program

| Zadanie | Program |
|---|---|
| dokumentacja API C/C++ i jej kompletność | **doxygen** |
| Rust | `cargo doc` (`rustdoc`) |
| Java | `javadoc` |
| Python | Sphinx, `pydoc` |
| strona z plików Markdown | `pandoc`, generatory stron |

## Dobra dokumentacja API

- Każda funkcja publiczna ma `\brief` (co robi, jednym zdaniem), każdy parametr `\param` z jednostką i zakresem
  („kwota w groszach, > 0”), `\return` z wartościami błędów.
- Opisane są warunki brzegowe i własność pamięci: kto zwalnia wskaźnik, bezpieczeństwo wątkowe, zachowanie przy `NULL`.
- Dokumentuj nagłówki (interfejs), nie pliki `.c`.
- doxygen sprawdza tylko zgodność nazw z sygnaturą; prawdziwość opisu należy do przeglądu kodu.

## Przepisy

`assets/konto.h` ma celowe braki; `assets/doxyfile-kontrola.cfg` to ustawienia kontroli dopisywane do krótkiego
Doxyfile.

### Kontrola kompletności

```bash przepis
mkdir include && cp "$SKILL_DIR/assets/konto.h" include/
doxygen -s -g Doxyfile > /dev/null
cat "$SKILL_DIR/assets/doxyfile-kontrola.cfg" >> Doxyfile
doxygen Doxyfile || echo "kod=$?"
sed "s|$PWD/||" doxygen-ostrzezenia.txt | grep -oE "not documented\.|parameter 'na'|return type of member przelew is not documented|argument 'idd' of command @param is not found" | sort -u
# oczekiwane: kod=1
# oczekiwane: not documented.
# oczekiwane: parameter 'na'
# oczekiwane: return type of member przelew is not documented
# oczekiwane: argument 'idd' of command @param is not found
```

`FAIL_ON_WARNINGS` generuje całość i zwraca 1 na końcu (pełna lista braków naraz); `YES` przerywa na pierwszym
ostrzeżeniu. Bez `WARN_NO_PARAMDOC` brak `\param` nie jest zgłaszany.

### HTML, XML i pokrycie dokumentacją

```bash przepis
mkdir include && cp "$SKILL_DIR/assets/konto.h" include/
doxygen -s -g Doxyfile > /dev/null
cat "$SKILL_DIR/assets/doxyfile-kontrola.cfg" >> Doxyfile
doxygen Doxyfile > /dev/null 2>&1 || true
ls html/index.html xml/index.xml
ls | grep -c latex || true
python3 "$SKILL_DIR/scripts/pokrycie-dokumentacji.py" xml
# oczekiwane: html/index.html
# oczekiwane: xml/index.xml
# oczekiwane: 0
# oczekiwane: funkcje publiczne: 3, z opisem: 2 (67%)
```

`GENERATE_LATEX = NO` zapobiega tysiącom plików w `latex/`. Liczba z XML przydaje się w raporcie dla klienta;
porównuj trend, nie wartość z innym narzędziem.

### Szablon i konfiguracja z wiersza poleceń

```bash przepis
doxygen -s -g Doxyfile > /dev/null
printf '/** \\file s.h \\brief Arytmetyka. */\n/** \\brief Suma. \\param a pierwsza \\param b druga \\return suma */\nint suma(int a, int b);\n' > s.h
( cat Doxyfile; printf 'INPUT = s.h\nGENERATE_LATEX = NO\nQUIET = YES\nWARN_NO_PARAMDOC = YES\n' ) | doxygen -
grep -o 'int suma' html/s_8h.html | head -1
# oczekiwane: int suma
```

Bez komentarza `\file` funkcje z nagłówka nie trafiają do dokumentacji (powstaje tylko podgląd źródła), bo plik jest nieudokumentowany. `doxygen -` czyta konfigurację ze stdin — wygodne w skrypcie bez zapisywania zmienionego Doxyfile. `-s` daje
szablon bez komentarzy (do repozytorium); `doxygen -x Doxyfile` pokazuje tylko ustawienia różne od domyślnych.

## Wdrażanie w istniejącym projekcie

1. `WARN_AS_ERROR = NO`, policz ostrzeżenia (`wc -l doxygen-ostrzezenia.txt`) jako punkt odniesienia.
2. Wymagaj, by liczba nie rosła; kod wewnętrzny wyłącz przez `EXCLUDE_PATTERNS = */detail/*`, nie obniżaj progów.
3. Po uzupełnieniu przełącz na `FAIL_ON_WARNINGS`.
4. `EXTRACT_ALL = YES` tylko do zwiedzania cudzego kodu — wyłącza ostrzeżenia o brakach.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0, a funkcje bez opisu | brak `WARN_IF_UNDOCUMENTED`/`WARN_NO_PARAMDOC` albo `EXTRACT_ALL = YES` | ustawienia z `assets/doxyfile-kontrola.cfg` |
| katalog `latex/` z tysiącami plików | `GENERATE_LATEX` domyślnie YES | `GENERATE_LATEX = NO` |
| `argument 'x' of command @param is not found` | opis nie nadąża za sygnaturą | popraw `\param` — to realny błąd dokumentacji |
| generowanie trwa minuty | `HAVE_DOT`, `CALL_GRAPH` | włączaj diagramy tylko na życzenie |
| nic się nie generuje | brak Doxyfile albo zły `INPUT` | `doxygen -s -g`, `INPUT`, `RECURSIVE = YES` |

## Pliki paczki

- `assets/konto.h` — nagłówek z celowymi brakami dokumentacji do prób kontroli.
- `assets/doxyfile-kontrola.cfg` — ustawienia kontroli kompletności dopisywane do `Doxyfile`.
- `scripts/pokrycie-dokumentacji.py` — liczy publiczne funkcje z opisem w katalogu XML doxygena.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `doxygen` · danaco-id-0696 · plik `SKILL.md`
