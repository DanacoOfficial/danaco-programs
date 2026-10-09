---
name: lilypond
description: "lilypond składa nuty z zapisu tekstowego .ly do PDF, SVG, PNG i MIDI bez okna (GNU LilyPond 2.24.4): partytury, śpiewniki z tekstem pod nutami, akordami i tabulaturą, transpozycja, praca wsadowa z -djob-count, konwersje z MusicXML, MIDI i ABC (musicxml2ly, midi2ly, abc2ly), aktualizacja składni convert-ly, nuty w HTML i LaTeX (lilypond-book). Sięgaj po ten skill przy zleceniach: nuty do druku, partytura PDF i MIDI z pliku .ly, śpiewnik, zapis nutowy, MusicXML do PDF, wersjonowalne partytury w gicie. Plik .ly wykonuje kod, więc obcych plików nie składa się poza piaskownicą. Edycję z podglądem daje musescore, odsłuch MIDI fluidsynth."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program LilyPond: GPL-3.0-or-later; czcionki nutowe Emmentaler: OFL-1.1; dokumentacja: GFDL-1.3+"
compatibility: "danaco-nexus: uruchamianie po nazwie lilypond; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0507
  program: lilypond
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2.24.4"
---

# lilypond — skład nut z tekstu do PDF, SVG, PNG i MIDI

## 1. Do czego służy i kiedy go użyć

`lilypond` zamienia plik tekstowy `.ly` (nuty, rytm, tekst pod nutami, akordy, układ strony) na partyturę w PDF, SVG albo PNG
oraz na MIDI z tego samego źródła. Składa nuty według reguł grawerskich: sam układa odstępy, łamie systemy i strony
oraz rozwiązuje kolizje. Źródło jest zwykłym tekstem, więc nadaje się do gita, porównań i generowania skryptem.

Użyj `lilypond`, gdy zlecenie brzmi:

- nuty do druku lub PDF dla klienta: śpiewnik, materiały edukacyjne, aranżacje, partie instrumentów;
- partytura i MIDI z jednego źródła (`\layout` i `\midi` w tym samym `\score`);
- wiele partytur generowanych skryptem z danych;
- zamiana MusicXML, ABC i MIDI na nuty (`musicxml2ly`, `abc2ly`, `midi2ly`);
- fragmenty nut w dokumentach HTML i LaTeX (`lilypond-book`);
- transpozycja, akordy, tabulatura gitarowa i tekst pod nutami w jednym pliku.

## 2. Kiedy inny program

| Potrzeba | Program |
|---|---|
| edycja nut z podglądem, import i eksport MusicXML w edytorze | `musescore` |
| sam dźwięk z MIDI bankiem brzmień | `fluidsynth` |
| analiza i generowanie muzyki w Pythonie | `music21` w środowisku `python-dzwiek` |
| muzyka generowana przez AI | `ace-step`, `acestep-cpp` |
| diagram albo grafika, nie nuty | `mermaid`, `inkscape` |

## 3. Instalacja, ścieżki i wersje

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lilypond` (nakładka) wywołuje `/usr/bin/lilypond` |
| wersja | GNU LilyPond 2.24.4 (Guile 3.0), pakiety Debiana `lilypond`, `lilypond-data`, `lilypond-fonts` |
| narzędzia towarzyszące | `convert-ly`, `musicxml2ly`, `midi2ly`, `abc2ly`, `etf2ly`, `lilypond-book`, `lilymidi`, `lilysong` w `/usr/bin` |
| dane programu | `/usr/share/lilypond/2.24.4/` |
| bank brzmień | `/usr/share/sounds/sf2/FluidR3_GM.sf2` |

Nakładka ustawia pamięć czcionek konta (`FONTCONFIG_FILE`), dzięki czemu start trwa około 1 s i nie ma komunikatów
`Fontconfig error`. Szczegóły i wcześniejsza diagnoza: `references/srodowisko-i-bezpieczenstwo.md`.

## 4. Procedura: od pliku .ly do PDF dla klienta

1. Pierwsza linia pliku to `\version "2.24.4"`. Starsze pliki najpierw przepuść przez `convert-ly -e`.
2. Plik pochodzi z zaufanego źródła albo jest składany w piaskownicy (`.ly` wykonuje kod Scheme).
3. Utwórz katalog wyniku: `mkdir -p nuty/pdf`. Katalog z `-o` musi istnieć.
4. Złóż: `lilypond -s -dno-point-and-click -o nuty/pdf/utwor utwor.ly` i sprawdź kod wyjścia.
5. W `\header` ustaw `tagline = ##f`, jeśli stopka programu ma zniknąć.
6. Sprawdź PDF: `sh $SKILL_DIR/scripts/kontrola-pdf.sh nuty/pdf/utwor.pdf`.
7. Dla MIDI sprawdź, że w `\score` jest blok `\midi { }`, i odsłuchaj wynik (`fluidsynth`).
8. W raporcie podaj plik wynikowy, liczbę stron, kod wyjścia i uwagi o ostrzeżeniach.

## 5. Przepisy

Przepisy używają plików z `assets/` i tworzą wyniki w katalogu przepisu. Wartości oczekiwane pochodzą z prób na serwerze
z 29 września 2026 (LilyPond 2.24.4).

**Przepis 1. Wersja programu**

```bash przepis
lilypond --version
# oczekiwane: GNU LilyPond 2.24.4
```

**Przepis 2. Pierwszy skład: PDF i MIDI z jednego pliku**

```bash przepis
mkdir wynik
lilypond -o wynik/gama $SKILL_DIR/assets/gama.ly 2>&1
test -s wynik/gama.pdf && test -s wynik/gama.midi && echo pdf-i-midi
# oczekiwane: Success: compilation successfully completed
# oczekiwane: pdf-i-midi
```

**Przepis 3. Kontrola PDF dla klienta**

```bash przepis
mkdir wynik
lilypond -s -dno-point-and-click -o wynik/czysty $SKILL_DIR/assets/gama.ly
sh $SKILL_DIR/scripts/kontrola-pdf.sh wynik/czysty.pdf
# oczekiwane: strony: 1
# oczekiwane: twórca: LilyPond 2.24.4
# oczekiwane: linki-textedit: 0
# oczekiwane: stopka-lilypond: nie
```

**Przepis 4. Domyślny PDF ujawnia ścieżki serwera**

```bash przepis
mkdir wynik
lilypond -s -o wynik/domyslny $SKILL_DIR/assets/gama.ly
sh $SKILL_DIR/scripts/kontrola-pdf.sh wynik/domyslny.pdf 2>&1; echo kod=$?
# oczekiwane: uwaga: PDF zawiera ścieżki serwera
# oczekiwane: kod=1
```

Domyślnie PDF ma linki `textedit://` z pełną ścieżką pliku źródłowego. Dla plików dla klienta dodaj `-dno-point-and-click`.

**Przepis 5. Linki point-and-click: z opcją i bez**

```bash przepis
mkdir wynik
lilypond -s -o wynik/domyslny $SKILL_DIR/assets/gama.ly
lilypond -s -dno-point-and-click -o wynik/czysty $SKILL_DIR/assets/gama.ly
test "$(grep -a -c 'textedit://' wynik/domyslny.pdf)" -gt 0 && echo domyslny-ma-linki
echo czysty=$(grep -a -c 'textedit://' wynik/czysty.pdf || true)
# oczekiwane: domyslny-ma-linki
# oczekiwane: czysty=0
```

**Przepis 6. Stopka programu znika po tagline = ##f**

```bash przepis
mkdir wynik
printf '\\version "2.24.4"\n\\header { title = "T" }\n{ c4 d e f }\n' > ze-stopka.ly
lilypond -s -o wynik/ze-stopka ze-stopka.ly
lilypond -s -o wynik/gama $SKILL_DIR/assets/gama.ly
pdftotext wynik/ze-stopka.pdf - | grep -o 'Music engraving by LilyPond'
echo gama-stopka=$(pdftotext wynik/gama.pdf - | grep -c 'Music engraving' || true)
# oczekiwane: Music engraving by LilyPond
# oczekiwane: gama-stopka=0
```

**Przepis 7. Formaty PNG: domyślna i druga rozdzielczość**

```bash przepis
mkdir wynik
lilypond -s --png -o wynik/domyslny $SKILL_DIR/assets/gama.ly
lilypond -s --png -dresolution=300 -o wynik/druk $SKILL_DIR/assets/gama.ly
python3 $SKILL_DIR/scripts/rozmiar-png.py wynik/domyslny.png
python3 $SKILL_DIR/scripts/rozmiar-png.py wynik/druk.png
# oczekiwane: 835x1181
# oczekiwane: 2480x3508
```

Domyślne 101 dpi wystarcza tylko do podglądu całej strony A4. Do druku użyj PDF albo `-dresolution=300`.

**Przepis 8. SVG i backend cairo**

```bash przepis
mkdir wynik
lilypond -s --svg -o wynik/gama $SKILL_DIR/assets/gama.ly
grep -q '<svg' wynik/gama.svg && echo svg-ok
lilypond -s -dbackend=cairo -o wynik/cairo $SKILL_DIR/assets/gama.ly
test -s wynik/cairo.pdf && echo pdf-cairo
# oczekiwane: svg-ok
# oczekiwane: pdf-cairo
```

**Przepis 9. Śpiewnik: akordy, tekst, tabulatura, transpozycja**

```bash przepis
mkdir wynik
lilypond -s -dno-point-and-click -o wynik/spiewnik $SKILL_DIR/assets/spiewnik.ly
test -s wynik/spiewnik.midi && echo spiewnik-midi
pdftotext wynik/spiewnik.pdf - | grep -o 'Piosenka'
# oczekiwane: spiewnik-midi
# oczekiwane: Piosenka
```

Transpozycję trzeba dać każdemu kontekstowi: melodii, akordom i tabulaturze, jak w `assets/spiewnik.ly`.

**Przepis 10. Wiele plików naraz z liczbą zadań**

```bash przepis
mkdir zrodla pdf
for n in 1 2 3; do printf '\\version "2.24.4"\n{ c4 d e f }\n' > zrodla/utwor$n.ly; done
lilypond -s -djob-count=3 -o pdf zrodla/utwor1.ly zrodla/utwor2.ly zrodla/utwor3.ly
echo pdf=$(find pdf -name '*.pdf' | wc -l)
# oczekiwane: pdf=3
```

**Przepis 11. Plik zamiast katalogu w -o nadpisuje wynik**

```bash przepis
mkdir zrodla
for n in 1 2 3; do printf '\\version "2.24.4"\n{ c4 d e f }\n' > zrodla/utwor$n.ly; done
lilypond -s -o j zrodla/utwor1.ly zrodla/utwor2.ly zrodla/utwor3.ly
echo j-pdf=$(find . -maxdepth 1 -name 'j*.pdf' | wc -l)
# oczekiwane: j-pdf=1
```

Trzy pliki wejściowe dały jeden `j.pdf`. Przy wielu plikach podawaj istniejący katalog.

**Przepis 12. Skrypt do składania katalogu**

```bash przepis
mkdir zrodla
for n in 1 2 3; do printf '\\version "2.24.4"\n{ c4 d e f }\n' > zrodla/utwor$n.ly; done
sh $SKILL_DIR/scripts/sklad-katalog.sh zrodla wyniki 3
# oczekiwane: pliki ly: 3, pdf: 3, ostrzeżenia: 0, kod lilypond: 0
```

**Przepis 13. Skrypt zgłasza brak katalogu źródeł**

```bash przepis
sh $SKILL_DIR/scripts/sklad-katalog.sh brak wyniki 2>&1; echo kod=$?
# oczekiwane: brak katalogu źródeł: brak
# oczekiwane: kod=2
```

**Przepis 14. Błąd składni: miejsce i kod wyjścia**

```bash przepis
mkdir pdf
printf '\\version "2.24.4"\n{ c4 d e zzz }\n' > zly.ly
lilypond -s -o pdf zly.ly 2>&1; echo kod=$?
# oczekiwane: not a note name: zzz
# oczekiwane: failed files
# oczekiwane: kod=1
```

Po błędzie składni PDF może powstać z częścią utworu, więc decyduj po kodzie wyjścia, a nie po obecności pliku.

**Przepis 15. Ostrzeżenia widać dopiero od poziomu WARNING**

```bash przepis
mkdir bw
echo '{ c4 d e f }' > bezwersji.ly
lilypond -s -o bw/a bezwersji.ly; echo cichy-kod=$?
lilypond --loglevel=WARNING -o bw/b bezwersji.ly 2>&1
lilypond -s -dwarning-as-error -o bw/c bezwersji.ly 2>&1; echo kod=$?
# oczekiwane: cichy-kod=0
# oczekiwane: warning: no \version statement found
# oczekiwane: kod=1
```

W bramce CI używaj `--loglevel=WARNING`. Jeśli ostrzeżenie ma zatrzymać budowanie, dodaj `-dwarning-as-error`.

**Przepis 16. Nazwy dźwięków: bez i z \language deutsch**

```bash przepis
printf '\\version "2.24.4"\n{ h4 b a as | g1 }\n' > bez-jezyka.ly
lilypond -s -o x bez-jezyka.ly 2>&1; echo kod=$?
printf '\\version "2.24.4"\n\\language "deutsch"\n{ h4 b a as | g1 }\n' > z-jezykiem.ly
lilypond -s -o y z-jezykiem.ly 2>&1; echo kod=$?
# oczekiwane: not a note name: h
# oczekiwane: kod=1
# oczekiwane: kod=0
```

**Przepis 17. MIDI powstaje tylko z blokiem \midi**

```bash przepis
printf '\\version "2.24.4"\n\\score { { c4 d e f } \\layout { } }\n' > bez-midi.ly
lilypond -s -o bm bez-midi.ly
test -s bm.pdf && echo pdf-jest
test -e bm.midi || echo brak-midi
# oczekiwane: pdf-jest
# oczekiwane: brak-midi
```

**Przepis 18. Nieistniejący katalog w -o**

```bash przepis
lilypond -s -o brak/gama $SKILL_DIR/assets/gama.ly 2>&1; echo kod=$?
# oczekiwane: unable to change directory
# oczekiwane: kod=1
```

**Przepis 19. Tryb bezpieczny został usunięty**

```bash przepis
echo '{ c4 }' > a.ly
lilypond -dsafe -o a a.ly 2>&1; echo kod=$?
# oczekiwane: safe mode was removed in version 2.23.12
# oczekiwane: kod=1
```

**Przepis 20. Plik .ly wykonuje kod Scheme**

```bash przepis
cat > wyk.ly <<'KONIEC'
\version "2.24.4"
#(system "echo KOD_WYKONANY > wykonano.txt")
{ c4 }
KONIEC
lilypond -s -o w wyk.ly
cat wykonano.txt
# oczekiwane: KOD_WYKONANY
```

Obcych plików `.ly` nie składaj poza piaskownicą. Opis i przykład z `bwrap`: `references/srodowisko-i-bezpieczenstwo.md`.

**Przepis 21. Stara składnia: convert-ly**

```bash przepis
cat > stary.ly <<'KONIEC'
\version "2.18.2"
{ \override Stem #'thickness = #2 c'4 d' e' f' }
KONIEC
convert-ly stary.ly 2>&1
# oczekiwane: Stem.thickness
# oczekiwane: 2.24.0
```

**Przepis 22. MusicXML do nut**

```bash przepis
musicxml2ly -o z-xml.ly $SKILL_DIR/assets/gama.musicxml 2>&1
grep -o 'title = "Gama C-dur"' z-xml.ly
lilypond -s -o z-xml z-xml.ly; echo kod=$?
# oczekiwane: title = "Gama C-dur"
# oczekiwane: kod=0
```

**Przepis 23. MIDI do nut**

```bash przepis
lilypond -s -o gama $SKILL_DIR/assets/gama.ly
midi2ly -o z-midi.ly gama.midi 2>&1
head -n 3 z-midi.ly
lilypond -s -o z-midi z-midi.ly; echo kod=$?
# oczekiwane: \version "2.14.0"
# oczekiwane: kod=0
```

`midi2ly` kwantyzuje rytm, więc nagrania grane na żywo dają nieczytelne nuty. Nadaje się do plików MIDI z sekwencera.

**Przepis 24. Notacja ABC do nut**

```bash przepis
printf 'X:1\nT:Test ABC\nM:3/4\nL:1/4\nK:C\nG E E | F D D | C/2E/2 G2 |]\n' > melodia.abc
abc2ly -o z-abc.ly melodia.abc 2>&1
grep -o 'title = "Test ABC"' z-abc.ly
lilypond -s -o z-abc z-abc.ly; echo kod=$?
# oczekiwane: title = "Test ABC"
# oczekiwane: kod=0
```

**Przepis 25. Nuty w dokumencie HTML**

```bash przepis
printf '<!DOCTYPE html>\n<html lang="pl"><head><meta charset="utf-8"><title>Lekcja</title></head><body>\n<p>Gama C-dur:</p>\n<lilypond fragment relative=1>c4 d e f g a b c</lilypond>\n</body></html>\n' > lekcja.html
lilypond-book --format=html --output=wynik lekcja.html > /dev/null 2>&1
grep -q 'lily-' wynik/lekcja.html && echo obrazek-wstawiony
# oczekiwane: obrazek-wstawiony
```

**Przepis 26. Odsłuch: MIDI do WAV**

```bash przepis
lilypond -s -o gama $SKILL_DIR/assets/gama.ly
fluidsynth -qni /usr/share/sounds/sf2/FluidR3_GM.sf2 gama.midi -F gama.wav -r 44100 > /dev/null 2>&1
test -s gama.wav && echo wav-gotowy
# oczekiwane: wav-gotowy
```

**Przepis 27. Obcy plik w piaskownicy bwrap**

```bash przepis-bez-uruchomienia
# powód: przepis tworzy piaskownicę bwrap z odłączonymi przestrzeniami nazw, co zależy od środowiska uruchomienia; sprawdzone ręcznie 29.09.2026
mkdir -p wynik
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --setenv TMPDIR /tmp \
  --bind "$PWD/wynik" "$PWD/wynik" --unshare-all --die-with-parent \
  lilypond -s -o "$PWD/wynik/obcy" "$PWD/obcy.ly"
```

## 6. Typowe błędy: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| setki linii `Fontconfig error`, 8–10 s na plik | brak zapisywalnej pamięci czcionek | nakładka ustawia `FONTCONFIG_FILE`; nie zerój zmiennej |
| `error: not a note name: zzz` | literówka albo nazwa nuty z innego języka | popraw nutę albo dodaj `\language` |
| `fatal error: failed files` przy istniejącym PDF | błąd składni, PDF częściowy | sprawdzaj kod wyjścia |
| `warning: no \version statement found` | brak `\version` | pierwsza linia `\version "2.24.4"` |
| `fatal error: unable to change directory to` | katalog z `-o` nie istnieje | `mkdir -p` przed składem |
| przy wielu plikach jest jeden PDF | `-o PLIK` zamiast katalogu | `-o KATALOG` |
| `safe mode was removed` | `-dsafe` | piaskownica bwrap |
| akordy nie pasują do nut po transpozycji | `\transpose` tylko na melodii | transponuj każdy kontekst |
| w PDF są ścieżki `/danaco/…` | domyślne point-and-click | `-dno-point-and-click` |
| stopka „Music engraving by LilyPond” | domyślny `tagline` | `tagline = ##f` w `\header` |
| brak pliku MIDI | brak bloku `\midi { }` | dodaj albo odkomentuj `\midi` |
| rozmyty PNG | domyślne 101 dpi | `-dresolution=300` albo PDF |
| brak ostrzeżeń w logu CI | `-s` | `--loglevel=WARNING` |

## 7. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „zrób PDF z nutami do druku” | przepisy 3 i 9, `-dno-point-and-click`, `tagline = ##f` |
| „śpiewnik z akordami i tekstem” | `assets/spiewnik.ly` jako wzór, transpozycja na każdym kontekście |
| „partytura i MIDI do odsłuchu” | `\layout` i `\midi` w `\score`, potem przepis 26 |
| „złóż wszystkie utwory z katalogu” | `scripts/sklad-katalog.sh` |
| „zamień MusicXML na nuty” | przepis 22 |
| „zamień plik MIDI na nuty” | przepis 23 z zastrzeżeniem o kwantyzacji |
| „nuty w artykule na stronie” | przepis 25 albo SVG |
| „stary plik .ly nie składa się” | `convert-ly -e` (przepis 21) |

## 8. Czego nie robić

- Nie składaj obcych plików `.ly` bez piaskownicy: plik wykonuje kod Scheme.
- Nie oceniaj wyniku po obecności PDF: po błędzie składni PDF bywa częściowy. Sprawdzaj kod wyjścia.
- Nie dawaj klientowi PDF z domyślnymi linkami point-and-click: ujawniają ścieżki serwera.
- Nie podawaj pliku zamiast katalogu w `-o` przy wielu plikach wejściowych.
- Nie używaj `-s` w CI, gdy ostrzeżenia mają coś znaczyć.
- Nie zapisuj wyników ani pamięci podręcznych w katalogu domowym.

## 9. Weryfikacja wyniku

1. Kod wyjścia `lilypond` wynosi 0, a log na poziomie `--loglevel=WARNING` nie wypisuje ostrzeżeń.
2. PDF powstał w oczekiwanym katalogu; `kontrola-pdf.sh` zwraca liczbę stron i `linki-textedit: 0`.
3. Dla materiału klienta stopka programu jest usunięta, jeśli tak ustalono.
4. Jeśli zlecenie obejmuje MIDI, plik `.midi` istnieje i jest niepusty, a odsłuch (WAV) brzmi poprawnie.
5. Transpozycja objęła melodię, akordy i tabulaturę.
6. Raport zawiera pliki wynikowe, liczbę stron, kod wyjścia i uwagi.

## 10. Pytania, które padają najczęściej

**Czy LilyPond ma okno edytora?**
Nie, składa nuty wsadowo z tekstu. Do edycji z podglądem służy `musescore`.

**Dlaczego PDF jest większy lub mniejszy zależnie od backendu?**
Domyślny backend `ps` przekazuje skład przez Ghostscript, a `cairo` robi PDF bez niego i daje mniejszy plik. Przy druku porównaj oba wyniki.

**Jak złożyć wiele partytur naraz?**
Jednym wywołaniem z `-djob-count=N` i istniejącym katalogiem w `-o`, na przykład przez `scripts/sklad-katalog.sh`.

**Skąd wziąć nuty z innego programu?**
Z MusicXML (`musicxml2ly`), MIDI (`midi2ly`) albo ABC (`abc2ly`). MIDI z gry na żywo wymaga ręcznej obróbki.

**Czy można składać pliki od klienta?**
Tylko w piaskownicy lub po przeczytaniu pliku przez człowieka, który rozumie ryzyko: plik `.ly` może wykonać polecenia systemowe.

## 11. Odczyt wyników skryptów paczki

| Skrypt | Kod 0 | Kod różny od 0 |
|---|---|---|
| `sklad-katalog.sh` | wszystkie pliki złożone, liczba PDF równa liczbie źródeł, brak ostrzeżeń | 1: błąd składu lub liczby PDF; 2: błędne argumenty; 3: są ostrzeżenia |
| `kontrola-pdf.sh` | PDF bez linków `textedit://` | 1: PDF ma linki ze ścieżką serwera; 2: błędne argumenty lub brak pliku |
| `rozmiar-png.py` | wypisany rozmiar w pikselach | 1: to nie jest PNG |

## 12. Łączenie z innymi programami

- `fluidsynth`: odsłuch MIDI bankiem brzmień. `ffmpeg`: zamiana WAV na MP3.
- `musescore`: edycja nut i eksport MusicXML. `music21` (`python-dzwiek`): generowanie nut z danych.
- `pdfinfo`, `pdftotext`, `pdffonts`, `qpdf`: kontrola i łączenie PDF.
- `watchexec`, `make`: ponowny skład po zmianie i reguły dla katalogu partytur.
- `git`: źródła `.ly` w repozytorium; do `.gitignore` dopisz `*.pdf`, `*.midi` i `*.ly~`.

## 13. Licencja programu

Według pliku praw autorskich pakietu: program na GPL-3.0-or-later, czcionki nutowe (Emmentaler) na OFL-1.1, dokumentacja na GFDL-1.3+.
Pliki PDF, SVG i MIDI powstałe ze składu nie są objęte GPL. Prawa do nich wynikają z praw do samego utworu, a tekst i melodię
trzeba mieć od autora albo z domeny publicznej. Ghostscript (AGPL) działa tu jako osobny program pomocniczy.

## 14. Pliki paczki

- `references/opcje-i-polecenia.md` — sięgnij przy doborze opcji, formatów, rozdzielczości, poziomu logu i przy ocenie kodów wyjścia; zawiera też narzędzia towarzyszące.
- `references/skladnia-i-partytury.md` — sięgnij przy pisaniu pliku `.ly`: składnia, polskie nazwy dźwięków, tekst, akordy, transpozycja, strona i PDF dla klienta.
- `references/konwersje-i-odsluch.md` — sięgnij przy konwersji z MusicXML, MIDI i ABC, nutach w HTML i LaTeX, odsłuchu i pracy wsadowej.
- `references/srodowisko-i-bezpieczenstwo.md` — sięgnij przy wolnym starcie, składaniu obcych plików w piaskownicy lub ocenie wydajności.
- `scripts/sklad-katalog.sh` — składa wszystkie pliki `.ly` z katalogu jednym wywołaniem i sprawdza liczbę wyników i ostrzeżenia.
- `scripts/kontrola-pdf.sh` — sprawdza liczbę stron, twórcę, linki ze ścieżką serwera i stopkę w PDF.
- `scripts/rozmiar-png.py` — wypisuje rozmiar pliku PNG w pikselach bez dodatkowych programów.
- `assets/gama.ly` — krótka partytura z `\layout` i `\midi` do prób składu i konwersji.
- `assets/spiewnik.ly` — wzór śpiewnika A5 z akordami, tekstem, tabulaturą i transpozycją.
- `assets/gama.musicxml` — wzór pliku MusicXML do próby `musicxml2ly`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lilypond` · danaco-id-0507 · plik `SKILL.md`
