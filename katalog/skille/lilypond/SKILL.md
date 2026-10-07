---
name: lilypond
description: "GNU LilyPond 2.24.4 na serwerze Danaco: skład nut z tekstu .ly do PDF, SVG, PNG i MIDI (tekst pod nutami, akordy, tabulatura, transpozycja, śpiewniki A5), konwersje MusicXML, ABC i MIDI (musicxml2ly, abc2ly, midi2ly), aktualizacja składni (convert-ly), nuty w HTML i LaTeX (lilypond-book), praca wsadowa z -djob-count. Zawiera naprawę 10-sekundowego startu (FONTCONFIG_FILE) i bezpieczne składanie obcych plików w bwrap. Sięgaj, gdy pada: nuty, partytura, zapis nutowy, śpiewnik, LilyPond, .ly, MusicXML do PDF, nuty z MIDI."
---

# LilyPond 2.24 — skład nut z tekstu na serwerze Danaco

LilyPond zamienia plik tekstowy `.ly` (nuty, rytm, tekst pod nutami, akordy, układ strony) na partyturę
w PDF, SVG albo PNG oraz na MIDI z tego samego źródła. Składa nuty według reguł grawerskich: sam układa
odstępy, łamie systemy i strony oraz rozwiązuje kolizje. Źródło jest zwykłym tekstem, więc nadaje się
do gita, diffów i generowania skryptem.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`) na plikach
w `$TMPDIR/rozb/ly`.

## Do czego służy i kiedy sięgać

- nuty do druku albo PDF dla klienta: śpiewnik, materiały edukacyjne, aranżacje, partie instrumentów;
- partytura i MIDI z jednego źródła (`\layout` i `\midi` w tym samym `\score`);
- wiele partytur generowanych skryptem z danych, np. szablon plus tytuły i teksty;
- zamiana MusicXML, ABC i MIDI na nuty (`musicxml2ly`, `abc2ly`, `midi2ly`);
- fragmenty nut w dokumentach HTML i LaTeX (`lilypond-book`);
- transpozycja, akordy, tabulatura gitarowa i tekst pod nutami w jednym pliku.

### Kiedy nie używać i czym zastąpić

| Potrzeba | Narzędzie na serwerze | Różnica wobec LilyPonda |
|---|---|---|
| edycja nut z podglądem, import i eksport MusicXML w edytorze | `musescore` | edytor WYSIWYG, zapis binarny `.mscz`; LilyPond to wsadowy skład z tekstu |
| sam dźwięk z MIDI | `fluidsynth` | syntezator SoundFont, nie rysuje nut (przepis 14) |
| analiza i generowanie muzyki w Pythonie | `music21` w środowisku `python-dzwiek` | model muzyki w kodzie; do druku eksportuje MusicXML, który `musicxml2ly` zamienia na `.ly` |
| muzyka generowana przez AI | `ace-step`, `acestep-cpp` | nagranie audio, bez zapisu nutowego |
| diagram albo grafika, nie nuty | `mermaid`, `inkscape` | — |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco/programy/bin/lilypond` → `/usr/bin/lilypond` (pakiety Debiana `lilypond`, `lilypond-data`, `lilypond-fonts` 2.24.4-6) |
| Wersja | `lilypond --version` → `GNU LilyPond 2.24.4 (running Guile 3.0)`; Guile 3.0.11, Ghostscript 10.06.0 |
| Narzędzia towarzyszące (`/usr/bin`) | `convert-ly`, `musicxml2ly`, `midi2ly`, `abc2ly`, `etf2ly`, `lilypond-book`, `lilymidi`, `lilysong`, `lilypond-invoke-editor` |
| Dane programu | `/usr/share/lilypond/2.24.4/` (`ly/` z plikami startowymi, `scm/`, `fonts/`, `ps/`, `python/`) |
| SoundFont do odsłuchu | `/usr/share/sounds/sf2/FluidR3_GM.sf2` (148 MB), `FluidR3_GS.sf2` |
| Rejestr | `/danaco/programy/katalog/rejestr/dzwiek.json`: status „dziala”, zweryfikowano 2026-09-29. Wpis wspomina „ok. 8 s i komunikaty fontconfig”; przyczynę i naprawę opisuje sekcja niżej |

### Najważniejsza poprawka: 10 s → 1 s (fontconfig)

LilyPond przy starcie **sam ustawia `XDG_CACHE_HOME` na `/usr/share/lilypond/2.24.4`**. Pokazuje to
`lilypond --loglevel=DEBUG`: „Setting XDG_CACHE_HOME to '/usr/share/lilypond/2.24.4'”. Zakłada, że
w katalogu danych leży gotowa pamięć czcionek, ale w pakiecie Debiana jej nie ma. Pozostałe katalogi
pamięci też nie przyjmują zapisu: `/var/cache/fontconfig` należy do roota, a `~/.fontconfig` nie powstanie,
bo `~` jest zamknięty. Skutek: przy każdym uruchomieniu fontconfig skanuje wszystkie czcionki od nowa.
W próbie zajęło to **10,3 s i wypisało 449 bloków `Fontconfig error: No writable cache directories`**.

Naprawa bez uprawnień roota: własny plik konfiguracyjny fontconfig ze wskazaną zapisywalną pamięcią.

```bash
mkdir -p /danaco/cache/konta/$USER/lilypond
cat > /danaco/cache/konta/$USER/lilypond/fonts.conf <<EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <cachedir>${XDG_CACHE_HOME:-/danaco/cache/konta/$USER/xdg}/fontconfig</cachedir>
</fontconfig>
EOF
export FONTCONFIG_FILE=/danaco/cache/konta/$USER/lilypond/fonts.conf
```

Wynik:

- zero komunikatów fontconfig;
- pierwszy przebieg 1,00 s, bo pamięć konta w `xdg/fontconfig` już istniała (z pustym katalogiem
  pamięci pierwszy przebieg trwał 6,1 s);
- kolejne przebiegi: `hyperfine` 1,03 s ± 0,18 s.

Zmienną ustawiaj w skrypcie projektu albo przed poleceniem. Trwałe ustawienie dla wszystkich kont to
nakładka `/danaco/programy/bin/lilypond` albo wpis w plikach środowiska serwera, co należy do właściciela
serwera. We wszystkich przykładach niżej `FONTCONFIG_FILE` jest już ustawione.

## Pliki tymczasowe, pamięć podręczna i wyniki

- **Pośrednie pliki składu:** `$TMPDIR/lilypond-tmp-NNN` (PostScript), `$TMPDIR/gs_XXXX` (Ghostscript) oraz
  `./lilypond-tmp-NNN.pdf` w katalogu wyniku, zamieniany na docelową nazwę. Sprawdzone przez strace;
  po udanym składzie wszystko jest usuwane. **`TMPDIR` musi być zapisywalny**, co ma znaczenie w piaskownicy
  (przepis 15). Ustaw `export TMPDIR=/danaco/cache/konta/$USER/tmp`.
- **Pamięć czcionek:** `$XDG_CACHE_HOME/fontconfig` przez `FONTCONFIG_FILE` (sekcja wyżej).
- **Guile nie buduje pamięci podręcznej:** LilyPond ustawia `GUILE_AUTO_COMPILE=0` (log DEBUG).
- **Wyniki** zapisuj w katalogu projektu (np. `nuty/pdf/`). Katalog z `-o` musi istnieć (sekcja „Typowe
  błędy”). Nigdy nie zapisuj ich w `~`.

## Bezpieczeństwo: plik `.ly` to program

Plik `.ly` może wykonać dowolny kod Scheme, także polecenia systemowe. Próba z linią
`#(system "echo KOD_WYKONANY > wykonano.txt")` utworzyła plik. **Tryb bezpieczny usunięto**:
`lilypond -dsafe` kończy się błędem „fatal error: Due to security vulnerabilities deemed unfixable by
the developers, LilyPond's safe mode was removed in version 2.23.12” (kod 1). Opcja `-j`/`--jail`
wymaga roota (chroot). **Obcych plików `.ly`, np. od klienta albo z internetu, nie składaj bez
piaskownicy** (przepis 15).

## Przegląd opcji

### Wiersz poleceń

| Opcja | Działanie |
|---|---|
| `-o PLIK` / `-o KATALOG` | przedrostek wyniku (rozszerzenie dopisuje program) albo istniejący katalog, do którego trafiają pliki z nazwą źródła |
| `--pdf` (domyślnie), `--svg`, `--png`, `--ps`, `-E/--eps`, `-f pdf,png` | formaty wyjścia |
| `-d OPCJA[=WARTOŚĆ]`, `-dno-OPCJA` | opcje Scheme (tabela niżej); `-dhelp` wypisuje wszystkie (118 linii) |
| `-s, --silent` | tylko błędy, równoważne `--loglevel=ERROR`, więc **ukrywa ostrzeżenia** |
| `-l, --loglevel=NONE/ERROR/WARNING/BASIC/PROGRESS/INFO/DEBUG` | poziom logu (domyślnie INFO) |
| `-V, --verbose` | log DEBUG, w tym ustawiane zmienne środowiska i wczytywane pliki |
| `-I KATALOG` | dodatkowy katalog dla `\include` |
| `-H POLE` | zapis pola `\header` do pliku `NAZWA.POLE` |
| `-e WYRAŻENIE`, `-i PLIK` | kod Scheme przed składem, własny plik startowy |
| `-O size/TeX/TeX-GS` | optymalizacja PS i PDF |
| `-j UŻYTKOWNIK,GRUPA,WIĘZIENIE,KATALOG` | chroot, tylko dla roota |

### Wybrane opcje `-d` (wartości domyślne z `-dhelp`)

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `backend` | `'ps` | `'svg` albo `cairo`; `-dbackend=cairo` daje PDF bez Ghostscriptu (przepis 3) |
| `resolution` | 101 | DPI dla PNG |
| `png-width`, `png-height`, `anti-alias-factor` | 0, 0, 1 | rozmiar PNG w pikselach, wygładzanie |
| `crop` | `#f` | dodatkowy plik `.cropped.*` przycięty do nut |
| `preview` | `#f` | dodatkowy podgląd pierwszego systemu (`.preview.*`) |
| `point-and-click` | `#t` | linki `textedit://` z **pełną ścieżką źródła** w PDF i SVG (przepis 4) |
| `paper-size` | `"a4"` | domyślny format, np. `-dpaper-size=\"a5\"` |
| `job-count` | `#f` | równoległe przetwarzanie wielu plików |
| `log-file`, `separate-log-files` | `#f` | log do pliku, osobny log na każdy plik |
| `include-settings` | `#f` | wspólny plik ustawień wczytywany przed każdą partyturą |
| `embed-source-code` | `#f` | osadzenie źródeł `.ly` w PDF |
| `warning-as-error` | `#f` | ostrzeżenia jako błędy, przydatne w CI |
| `midi-extension` | `"midi"` | np. `-dmidi-extension=\"mid\"` |
| `clip-systems`, `aux-files`, `delete-intermediate-files` | `#f`, `#t`, `#t` | wycinki, pliki pomocnicze dla lilypond-book, sprzątanie |
| `safe` | — | usunięte w 2.23.12; użycie kończy się błędem |

### Narzędzia towarzyszące

| Polecenie | Działanie | Sprawdzone |
|---|---|---|
| `convert-ly plik.ly` / `convert-ly -e plik.ly` | aktualizacja składni ze starszych wersji; bez `-e` wynik idzie na stdout, `-e` zmienia plik i zostawia kopię `plik.ly~` | przepis 9 |
| `musicxml2ly -o wy.ly we.musicxml` | MusicXML → `.ly` | przepis 10 |
| `midi2ly -o wy.ly we.midi` | MIDI → `.ly` (kwantyzacja rytmu) | przepis 11 |
| `abc2ly -o wy.ly we.abc` | notacja ABC → `.ly` | przepis 12 |
| `lilypond-book --format=html/latex/texinfo --output=KAT dok` | nuty wstawione w dokumenty | przepis 13 |
| `etf2ly`, `lilymidi`, `lilysong` | Finale ETF, analiza MIDI, odsłuch tekstu | nietestowane |

### Kody wyjścia (sprawdzone)

`0` oznacza skład bez błędów, także z ostrzeżeniami (brak `\version` daje tylko ostrzeżenie). `1` pojawia
się przy błędzie składni („fatal error: failed files”), przy nieistniejącym katalogu z `-o` („fatal
error: unable to change directory to”), przy `-dsafe` i przy `-dwarning-as-error` z ostrzeżeniem.
**Po błędzie składni PDF i tak może powstać** z poprawną częścią utworu, więc zawsze sprawdzaj kod
wyjścia, a nie obecność pliku.

## Składnia w pigułce

```lilypond
\version "2.24.4"                      % zawsze pierwsza linia
\language "deutsch"                    % polskie nazwy: h = H, b = B (domyślnie holenderskie: b = H, bes = B)
\header { title = "Tytuł" composer = "Autor" tagline = ##f }   % tagline = ##f usuwa stopkę LilyPonda
\paper { #(set-paper-size "a5") indent = 0 }
#(set-global-staff-size 18)            % wielkość pięciolinii (domyślnie 20)
melodia = \relative c'' {              % oktawy względne: kolejna nuta najbliżej poprzedniej
  \key g \major \time 3/4 \tempo 4 = 100
  g4 a8( h) c4 | d2. ~ | d4 r d-> \f | g,2. \bar "|."
}                                       % 4 ćwierćnuta, 8 ósemka, . kropka, ~ łuk, ( ) legato, r pauza
tekst = \lyricmode { Sło -- wa pio -- sen -- ki }             % -- dzieli sylaby
\score {
  << \new Staff \new Voice = "m" \melodia
     \new Lyrics \lyricsto "m" \tekst >>
  \layout { }                            % jest \layout → powstaje PDF
  \midi { }                              % jest \midi → powstaje MIDI
}
```

Wysokości: `c d e f g a h`, krzyżyki `cis`, `fis`, bemole `es`, `as`, `b` (w `deutsch`). Oktawę w górę
dopisuje `'`, w dół `,`. Równoczesność zapisuje się jako `<< … >>`, akord jako `<c e g>4`. Konteksty to
m.in. `Staff`, `Voice`, `Lyrics`, `ChordNames` (`\chordmode { c1 a:m g:7 }`), `TabStaff`, `PianoStaff`,
`StaffGroup` i `DrumStaff`. Sprawdzone: `\language "deutsch"` z `h4 b a as | g1` dał kolejno H, B, A,
As i G.

## Przepisy krok po kroku

Na początku sesji ustaw środowisko:

```bash
. /danaco/programy/katalog/sciezki.sh
export TMPDIR=/danaco/cache/konta/$USER/tmp FONTCONFIG_FILE=/danaco/cache/konta/$USER/lilypond/fonts.conf
```

### 1. Pierwszy skład i pomiar

Użyj pliku `proba.ly` z „Wlazł kotek na płotek”: `\relative c''`, metrum 3/4, `\tempo 4 = 100`,
tekst z `\lyricsto`, bloki `\layout` i `\midi`.

```bash
/usr/bin/time -f '%e s' lilypond -o kotek proba.ly
```

Log przechodzi przez etapy Parsing, Interpreting music, `MIDI output to 'kotek.midi'`, Fitting music
on 1 page, `Converting to 'kotek.pdf'` i kończy się `Success: compilation successfully completed`.
Powstały `kotek.pdf` (58 223 B) i `kotek.midi` (457 B). Z `FONTCONFIG_FILE` całość trwała 1,0 s,
bez niego 10,3 s.

### 2. Kontrola PDF bez przeglądarki

```bash
pdfinfo kotek.pdf | grep -E 'Title|Creator|Pages|Page size'
pdftotext -layout kotek.pdf - | head -3
pdffonts kotek.pdf
```

Wynik:

- `pdfinfo`: `Title: Wlazł kotek na płotek`, `Creator: LilyPond 2.24.4`, `Pages: 1`, rozmiar A4.
- `pdftotext` odczytał tytuł z polskimi znakami.
- `pdffonts`: osadzone podzbiory C059-Roman i C059-Bold (tekst) oraz Emmentaler-18 i Emmentaler-20
  (nuty).

### 3. Formaty wyjścia: porównanie

| Polecenie | Czas | Wynik |
|---|---|---|
| `lilypond -s -o b proba.ly` | 1,13 s | PDF 58 223 B (PostScript i Ghostscript) |
| `lilypond -s -dbackend=cairo -o b proba.ly` | 1,02 s | PDF 38 921 B bez Ghostscriptu |
| `lilypond -s --svg -o b proba.ly` | 1,35 s | SVG 20 580 B |
| `lilypond -s --png -o b proba.ly` | 1,14 s | PNG 835x1181 (101 dpi, cała strona A4) |
| `lilypond -s --png -dresolution=300 -o b proba.ly` | 1,05 s | PNG 2480x3508, 72 686 B |
| `lilypond -s -dcrop --png -o b proba.ly` | 0,89 s | dodatkowy `b.cropped.png` 756x130, do wstawienia w dokument |

Do druku bierz PDF, do stron WWW SVG albo przycięty PNG. Wartość 101 dpi wystarcza tylko do podglądu.

### 4. PDF dla klienta: bez ścieżek serwera i stopki

```bash
grep -a -c 'textedit://' kotek.pdf
lilypond -s -dno-point-and-click -o czysty proba.ly && grep -a -c 'textedit://' czysty.pdf
```

Domyślny PDF miał 38 linków w rodzaju `textedit:///danaco/cache/konta/admin/tmp/rozb/ly/proba.ly:4:40:41`,
które ujawniają ścieżki serwera. Z `-dno-point-and-click` jest ich 0, a plik zmalał z 58 223 B do
50 156 B. Stopka „Music engraving by LilyPond 2.24.4—www.lilypond.org” na ostatniej stronie znika po
`tagline = ##f` w `\header`. `-dembed-source-code` robi odwrotnie: dołącza źródło do PDF
(`pdfdetach -list` pokazał `1: proba.ly`).

### 5. Śpiewnik: akordy, tekst, tabulatura, transpozycja, A5

```lilypond
\version "2.24.4"
#(set-global-staff-size 18)
\paper { #(set-paper-size "a5") indent = 0 }
\header { title = "Piosenka" subtitle = "wersja z akordami" arranger = "oprac. Danaco" tagline = ##f }
akordy = \chordmode { c1 g a:m f }
melodia = \relative c'' { \set Staff.midiInstrument = "flute" e4 d c2 | d4 c b2 | c4 b a2 | a4 g f2 \bar "|." }
tekst = \lyricmode { Ła -- two, zgrab -- nie, ży -- wo, cie -- pło }
\score {
  <<
    \new ChordNames \transpose c d \akordy
    \new Staff \new Voice = "m" \transpose c d \melodia
    \new Lyrics \lyricsto "m" \tekst
    \new TabStaff \transpose c d \melodia
  >>
  \layout { }
  \midi { \tempo 4 = 90 }
}
```

```bash
lilypond -s -dno-point-and-click -o spiewnik spiewnik.ly
lilypond -s -dno-point-and-click --png -dresolution=150 -o spiewnik-podglad spiewnik.ly
```

Wynik: PDF w formacie A5 (419,53 x 595,28 pt, 51 855 B), MIDI z fletem i podgląd 874x1240 px.
Pułapka sprawdzona na podglądzie: w pierwszej wersji transpozycję dostała tylko melodia, więc nuty były
w D-dur, a akordy dalej C, G, Am, F. **`\transpose` trzeba dać każdemu kontekstowi**, także
`ChordNames`. Po poprawce akordy zaczynają się od D.

### 6. Wiele plików naraz

```bash
mkdir -p pdf
lilypond -s -djob-count=8 -o pdf utwor*.ly
```

| Sposób (8 plików) | Czas |
|---|---|
| pętla `for f in utwor*.ly; do lilypond …; done` | 7,21 s |
| jedno wywołanie `lilypond -s -o pdf utwor*.ly` | 2,35 s |
| `-djob-count=8 -o pdf` | 1,08 s |

Pułapka: `-o j utwor*.ly`, czyli **plik zamiast katalogu, przy wielu wejściach za każdym razem nadpisuje
ten sam `j.pdf`**. Zostały tylko `j.pdf` i `j.midi`. Przy wielu plikach podawaj istniejący katalog.

### 7. Błąd składni: gdzie i co

```bash
printf '\\version "2.24.4"\n{ c4 d e zzz }\n' > zly.ly
lilypond -s -o pdf zly.ly; echo "kod=$?"
```

Wynik: `zly.ly:2:10: error: not a note name: zzz`, pod nim fragment z miejscem błędu, potem
`fatal error: failed files: "zly.ly"` i `kod=1`. Mimo to powstał `pdf/zly.pdf` (27 496 B)
z poprawnym początkiem utworu. Decyduj po kodzie wyjścia.

### 8. Ostrzeżenia w CI

```bash
echo '{ c4 d e f }' > bezwersji.ly
lilypond -s -o bw bezwersji.ly                       # nic nie widać, kod 0
lilypond --loglevel=WARNING -o bw bezwersji.ly        # warning: no \version statement found
lilypond -s -dwarning-as-error -o bw bezwersji.ly     # fatal error: no \version …, kod 1
```

`-s` ukrywa ostrzeżenia. W bramce CI użyj `--loglevel=WARNING`: poprawny plik nie wypisuje wtedy żadnej
linii. Jeśli ostrzeżenie ma zatrzymać budowanie, dodaj `-dwarning-as-error`.

### 9. Stary plik z nowszą wersją: convert-ly

```bash
convert-ly stary.ly                # wynik na stdout
convert-ly -e stary.ly             # zmiana w miejscu, kopia stary.ly~
```

Plik z `\version "2.18.2"` i `\override Stem #'thickness = #2` przeszedł konwersje od 2.19.2 do 2.24.0.
Wynik to `\override Stem.thickness = #2` i `\version "2.24.0"`. Rób to przed składem cudzych i
archiwalnych plików. Kopię `~` usuń po sprawdzeniu diffu.

### 10. MusicXML do nut (np. eksport z MuseScore albo music21)

```bash
musicxml2ly -o gama.ly melodia.musicxml && lilypond -s -o gama gama.ly
```

Konwersja ręcznie napisanego MusicXML 4.0 (gama, dwa takty) trwała 0,08 s. Wynik zawiera
`\pointAndClickOff`, tytuł z `<work-title>`, `instrumentName` z `<part-name>` i zakomentowany blok
`\midi`: MIDI powstanie dopiero po odkomentowaniu. Skład przeszedł bez błędów (PDF 40 987 B).

Ta sama droga działa z Pythona. `music21` 10.5.0 ze środowiska `python-dzwiek` zapisał strumień przez
`s.write('musicxml', fp=…)`, a `musicxml2ly` i `lilypond` przetworzyły go bez błędów.

### 11. MIDI do nut: midi2ly

```bash
midi2ly -o z-midi.ly kotek.midi && lilypond -s -o z-midi z-midi.ly
```

Wynik zaczyna się od `\version "2.14.0"` i własnego `\layout` z `Completion_heads_engraver`, a mimo to
skład przeszedł bez błędów (kod 0). midi2ly kwantyzuje rytm, więc nagrania grane na żywo dają
nieczytelne nuty. Nadaje się do plików MIDI z sekwencera. Przed dalszą edycją przepuść wynik przez
`convert-ly -e`.

### 12. Notacja ABC do nut

```bash
printf 'X:1\nT:Test ABC\nM:3/4\nL:1/4\nK:C\nG E E | F D D | C/2E/2 G2 |]\n' > melodia.abc
abc2ly -o z-abc.ly melodia.abc && lilypond -s -o z-abc z-abc.ly
```

Wynik: `title = "Test ABC"` w nagłówku i skład z kodem 0. To wygodne dla melodii ludowych, bo w ABC
jest ich dużo.

### 13. Nuty w dokumencie HTML: lilypond-book

```bash
printf '<!DOCTYPE html>\n<html lang="pl"><head><meta charset="utf-8"><title>Lekcja</title></head><body>\n<p>Gama C-dur:</p>\n<lilypond fragment relative=1>c4 d e f g a b c</lilypond>\n</body></html>\n' > lekcja.html
lilypond-book --format=html --output=wynik lekcja.html
```

Wynik: 0,89 s. Powstał `wynik/lekcja.html` z odnośnikiem do `9f/lily-87c24af4.ly` i obrazkiem
`9f/lily-87c24af4.png` (251x53 px) oraz pliki `.eps` i `-systems.*`. Tak samo działa `--format=latex`
dla dokumentów LaTeX.

### 14. Odsłuch: MIDI → WAV przez fluidsynth

```bash
fluidsynth -qni /usr/share/sounds/sf2/FluidR3_GM.sf2 kotek.midi -F kotek.wav -r 44100
ffprobe -v error -show_entries format=duration -of csv=p=0 kotek.wav
```

Render trwał 0,15 s i dał stereo 44,1 kHz o długości 13,59 s. Muzyka to 18 ćwierćnut przy 100 BPM,
czyli 10,8 s, a resztę stanowi wybrzmienie. Tempo MIDI ustawia `\tempo` w nutach albo w bloku `\midi`,
a instrument `\set Staff.midiInstrument = "flute"`. Komunikaty PipeWire i GLib przy starcie
fluidsyntha nie przeszkadzają.

### 15. Obcy plik `.ly` w piaskownicy bwrap

```bash
mkdir -p wynik
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --setenv TMPDIR /tmp \
  --bind "$PWD/wynik" "$PWD/wynik" --unshare-all --die-with-parent \
  lilypond -s -o "$PWD/wynik/obcy" "$PWD/obcy.ly"
```

Plik testowy próbował zapisać poza `wynik/`. Skończyło się komunikatem `cannot create …/poza.txt:
Read-only file system`, a skład przeszedł w 0,97 s (PDF 41 207 B). Ważne szczegóły:

- bez `--setenv TMPDIR /tmp` skład się nie udał, bo `TMPDIR` był tylko do odczytu;
- `--unshare-all` odcina też sieć;
- pamięć czcionek musi już istnieć, bo w piaskownicy jest tylko do odczytu.

## Integracja z innymi programami serwera

- **fluidsynth** i **ffmpeg9:** odsłuch i konwersja, np.
  `ffmpeg9 -i kotek.wav -c:a libmp3lame -q:a 4 kotek.mp3` (przepis 14).
- **musescore:** edycja i eksport MusicXML, potem `musicxml2ly`. **music21** (`python-dzwiek`): generowanie
  nut z danych.
- **pdfinfo, pdftotext, pdffonts, pdfdetach, mutool:** kontrola PDF (przepisy 2 i 4). **qpdf:** łączenie
  partii w jeden plik (`qpdf --empty --pages a.pdf b.pdf -- razem.pdf`).
- **magick:** podgląd i miniatury z PNG. **inkscape:** poprawki SVG.
- **watchexec:** ponowny skład po każdej zmianie, np.
  `watchexec -e ly -- lilypond -s -o pdf nuty.ly`. **make:** reguła `%.pdf: %.ly` dla katalogu partytur.
- **git:** źródła `.ly` w repozytorium. Do `.gitignore` dopisz `*.pdf`, `*.midi` i `*.ly~`.

## Wydajność

- `FONTCONFIG_FILE` skraca pojedynczy skład z 10,3 s do około 1 s (sekcja „Najważniejsza poprawka”).
- Wiele plików przetwarzaj jednym wywołaniem z `-djob-count=N`: 8 plików zajęło 1,08 s zamiast 7,21 s
  w pętli.
- Backend `cairo` był najszybszy (1,02 s) i dał najmniejszy PDF (38 921 B). Domyślny `ps` przez Ghostscript
  jest najlepiej sprawdzony. Przy druku porównaj oba wyniki.
- Rozdzielczość PNG prawie nie zmienia czasu (1,05 s przy 300 dpi), ale zwiększa plik.
- Duże partytury orkiestrowe liczą się dłużej. Pojedynczy proces zajmuje około 137 MB RAM
  (`/usr/bin/time`), więc `nice` przy pracy wsadowej wystarcza.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| setki linii `Fontconfig error: No writable cache directories`, 8–10 s na plik | LilyPond nadpisuje `XDG_CACHE_HOME`, a pamięć systemowa jest tylko do odczytu | `FONTCONFIG_FILE` z własnym `<cachedir>` |
| `error: not a note name: zzz` | literówka albo nazwa nuty z innego języka (`h` bez `\language "deutsch"`) | popraw nutę albo dodaj `\language` |
| `fatal error: failed files` przy istniejącym PDF | błąd składni, PDF jest częściowy | sprawdź kod wyjścia (przepis 7) |
| `warning: no \version statement found` | brak `\version` | pierwsza linia `\version "2.24.4"`; przy starszych plikach `convert-ly` |
| `fatal error: unable to change directory to` | katalog z `-o` nie istnieje | `mkdir -p` przed składem |
| wynik w `nazwa.pdf` zamiast w katalogu `nazwa/` | `-o nazwa/` przy nieistniejącym katalogu | utwórz katalog |
| przy wielu plikach jest jeden PDF | `-o PLIK` zamiast katalogu | `-o KATALOG` (przepis 6) |
| `fatal error: … safe mode was removed in version 2.23.12` | `-dsafe` | piaskownica bwrap (przepis 15) |
| akordy nie pasują do nut po transpozycji | `\transpose` tylko na melodii | transponuj każdy kontekst (przepis 5) |
| w PDF są ścieżki `/danaco/…` | domyślne point-and-click | `-dno-point-and-click` |
| stopka „Music engraving by LilyPond” | domyślny `tagline` | `tagline = ##f` w `\header` |
| brak pliku MIDI | brak bloku `\midi { }` w `\score` (np. po `musicxml2ly`) | dodaj albo odkomentuj `\midi` |
| rozmyty PNG | domyślne 101 dpi | `-dresolution=300` albo PDF |
| brak ostrzeżeń w logu CI | `-s` | `--loglevel=WARNING` |

## Checklista

- [ ] Ustawione są `FONTCONFIG_FILE` i `TMPDIR`, a log nie zawiera `Fontconfig error`.
- [ ] Pierwsza linia pliku to `\version "2.24.4"`, a starsze pliki przeszły `convert-ly`.
- [ ] Plik pochodzi z zaufanego źródła albo jest składany w bwrap.
- [ ] Katalog wyniku istnieje; przy wielu plikach `-o KATALOG` i `-djob-count`.
- [ ] Kod wyjścia wynosi 0, a `--loglevel=WARNING` nie wypisał ostrzeżeń.
- [ ] PDF dla klienta ma `-dno-point-and-click`, `tagline = ##f`, sprawdzone `pdfinfo` i `pdftotext`.
- [ ] Transpozycja objęła melodię, akordy i tabulaturę, a MIDI brzmi dobrze (fluidsynth).

## Ścieżka nauki

1. **Podstawy:** `\version`, `\relative`, wysokości i długości nut, takty, `\score` z `\layout` i `\midi`
   (przepis 1).
2. **Tekst i akordy:** `\lyricmode`, `\lyricsto`, `\chordmode`, `\language "deutsch"` (przepis 5).
3. **Strona i druk:** `\paper`, `set-global-staff-size`, formaty wyjścia, `-dno-point-and-click`,
   `tagline` (przepisy 2–4).
4. **Automatyzacja:** wiele plików, `-djob-count`, CI z `--loglevel=WARNING`, watchexec i make (przepisy
   6–8).
5. **Konwersje:** `convert-ly`, `musicxml2ly`, `midi2ly`, `abc2ly` (przepisy 9–12).
6. **Zaawansowane:** `lilypond-book`, zmienne i funkcje Scheme (`#(define …)`), własne `\include`
   z `-I`, `\override` i `\tweak` do poprawek graficznych, piaskownica (przepisy 13 i 15).
   Dokumentacja: `lilypond.org/doc/v2.24`.

## Licencja

Według `/usr/share/doc/lilypond/copyright`: program na **GPL-3.0-or-later**, czcionki nutowe (`mf/*`,
Emmentaler) na **OFL-1.1**, dokumentacja na GFDL-1.3+. Pliki PDF, SVG i MIDI powstałe ze składu nie są
objęte GPL. Prawa do nich wynikają z praw do samego utworu, a tekst i melodię trzeba mieć od autora
albo z domeny publicznej. Ghostscript (AGPL) działa tu jako osobny program pomocniczy.
