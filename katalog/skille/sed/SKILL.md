---
name: sed
description: "GNU sed 4.9 edytuje strumień tekstu wiersz po wierszu: podmiany wyrażeniem regularnym (s///, -E, grupy, flaga I), wybór i usuwanie wierszy po numerze, wzorcu lub zakresie między wzorcami, wstawianie wierszy, reguły wieloliniowe (N, -z), zmiana wielkości liter \\U \\L także dla polskich znaków, edycja w miejscu (-i). Sięgaj po ten skill, gdy trzeba podmienić tekst w potoku albo w wielu plikach, wypisać zakres wierszy, wyciąć blok między znacznikami, usunąć puste wiersze lub komentarze, przestawić format daty. Obliczenia na kolumnach to awk, samo szukanie to grep, prosta podmiana w plikach projektu to sd albo Edit, JSON i YAML to jq i yq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0212
  program: sed
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "4.9"
---

# sed

Skill opcjonalny: składnię sed znasz, ten plik podaje rozszerzenia GNU i zachowania zależne od serwera.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sed` → `/usr/bin/sed`, GNU sed 4.9 (nie BSD, nie uutils) |
| locale | `LANG=pl_PL.UTF-8`: `\w`, `.`, `\U`, `\L` obejmują polskie litery |
| komunikaty | po polsku (`sed: nie można otworzyć…`) — w skryptach sprawdzaj kod wyjścia, nie tekst |

Kiedy co innego: kolumny i liczby — `awk`; samo szukanie — `grep`/`rg`; pojedyncza zmiana w pliku
projektu — narzędzie Edit albo `sd` (prostsza składnia, bez ograniczników); JSON, YAML, CSV — `jq`,
`yq`, `mlr`, bo sed nie zna cudzysłowów ani zagnieżdżeń.

## Rozszerzenia GNU, których nie ma w sed z macOS

- `-i` bez argumentu (BSD wymaga `-i ''`), `-E`, `-z` (cały plik jako jeden rekord), `-s` (pliki osobno).
- `0,/wzorzec/` — zakres do pierwszego trafienia w całym pliku.
- Flaga `I` (bez rozróżniania wielkości liter), `\U` `\L` `\u` `\l` `\E` w zamianie.
- `--debug` — pokazuje bufor wzorca po każdym poleceniu; najszybsza diagnoza wyrażeń z `N`, `h`, `G`.
- `--sandbox` — wyłącza `e`, `r`, `w`. Używaj go, gdy skrypt sed pochodzi z danych zewnętrznych:
  flaga `e` wykonuje wynik jako polecenie powłoki.

## Przepisy

### Bez `g` podmiana dotyczy pierwszego trafienia w każdym wierszu, nie w pliku

```bash przepis
printf 'ZADANIE a\nZADANIE b\nZADANIE c\n' > t.txt
sed 's/ZADANIE/X/' t.txt | paste -sd' '
sed '0,/ZADANIE/s//X/' t.txt | paste -sd' '
# oczekiwane: X a X b X c
# oczekiwane: X a ZADANIE b ZADANIE c
```

### Polskie litery w `\U`, `\u` i `\w` działają tylko w locale UTF-8

```bash przepis
echo 'zażółć gęślą' | LC_ALL=pl_PL.UTF-8 sed -E 's/(\w+)/\u\1/g'
echo 'żółw' | LC_ALL=C sed 's/.*/\U&/' | od -An -c | tr -s ' '
# oczekiwane: Zażółć Gęślą
# oczekiwane: 377
```

`LC_ALL=C` (dodawane „dla szybkości”) rozbija znaki wielobajtowe na bajty i psuje wynik. Na polskim
tekście zostaw locale serwera albo ustaw `LC_ALL=C.UTF-8`.

### Data ISO na polski zapis, wycięcie bloku między znacznikami

```bash przepis
echo 'termin 2026-10-10 godz. 9' | sed -E 's/([0-9]{4})-([0-9]{2})-([0-9]{2})/\3.\2.\1/'
printf 'a\n# START\nx=1\n# KONIEC\nb\n' | sed -n '/^# START/,/^# KONIEC/{//!p}'
# oczekiwane: termin 10.10.2026 godz. 9
# oczekiwane: x=1
```

`//!p` drukuje zakres bez samych znaczników (puste `//` to ostatnio użyty wzorzec).

### Reguły wieloliniowe: `N` łączy pary wierszy, `-z` czyta plik jako całość

```bash przepis
printf 'klucz1\nwartosc1\nklucz2\nwartosc2\n' | sed 'N;s/\n/ = /'
printf '<p>\nAla\n</p>\n' | sed -z 's/<p>\n/<p>/; s/\n<\/p>/<\/p>/'
# oczekiwane: klucz1 = wartosc1
# oczekiwane: <p>Ala</p>
```

### `-i` zamienia dowiązanie symboliczne w zwykły plik

```bash przepis
echo stare > cel.txt && ln -s cel.txt link.txt
sed -i 's/stare/nowe/' link.txt
test -L link.txt || echo "link.txt to teraz zwykły plik, cel.txt: $(cat cel.txt)"
echo stare > link2-cel.txt && ln -s link2-cel.txt link2.txt
sed -i --follow-symlinks 's/stare/nowe/' link2.txt && echo "z --follow-symlinks cel: $(cat link2-cel.txt)"
# oczekiwane: link.txt to teraz zwykły plik, cel.txt: stare
# oczekiwane: z --follow-symlinks cel: nowe
```

### `-i` potrzebuje prawa zapisu do katalogu, nie tylko do pliku

```bash przepis
mkdir zamkniety && echo a > zamkniety/plik && chmod 666 zamkniety/plik && chmod 555 zamkniety
sed -i 's/a/b/' zamkniety/plik 2>/dev/null || echo "kod=$? — sed -i tworzy plik tymczasowy obok"
chmod 755 zamkniety
# oczekiwane: kod=4
```

Dlatego `sed -i` nie zadziała na `~/CLAUDE.md` (katalog domowy `root:<konto>` 0750) — taki plik
edytuj w miejscu (Edit, `vim`) albo `sed … plik > "$TMPDIR/x" && cat "$TMPDIR/x" > plik`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `(a\|b)+` nic nie trafia | domyślnie BRE | `-E` |
| `.` w `3.14` trafia `3a14` | kropka to dowolny znak | `3\.14` |
| `&` w zamianie wstawia dopasowanie | `&` to całe trafienie | `\&` |
| wzorzec z `$` nie trafia w pliku z Windows | wiersze kończą się `\r` | najpierw `s/\r$//` |
| brak błędu, brak zmian | wzorzec nic nie trafił, kod 0 | porównaj `diff <(sed … plik) plik` przed `-i` |
| `sed -n '$p' a b` daje tylko ostatni wiersz `b` | pliki to jeden strumień | `-s` |
| zepsute polskie znaki | `LC_ALL=C` | locale UTF-8 |
| dowiązanie stało się plikiem | `-i` bez `--follow-symlinks` | `--follow-symlinks` |
| `sed -i` odmawia w katalogu bez zapisu | plik tymczasowy obok | edycja w miejscu innym narzędziem |

Masowa podmiana w drzewie: `find … -print0 | xargs -0 sed -i …` (nazwy ze spacjami), a wcześniej
`git status`, żeby po zmianie zobaczyć `git diff`. Kopii `-i.bak` nie zostawiaj w projekcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sed` · danaco-id-0212 · plik `SKILL.md`
