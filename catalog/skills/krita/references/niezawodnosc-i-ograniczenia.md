---
skill: krita
danaco-id: danaco-id-0575
program: krita
plik: references/niezawodnosc-i-ograniczenia.md
temat: "Niezawodność eksportu Krity, ograniczenia trybu wsadowego i diagnoza"
---

# Niezawodność eksportu Krity, ograniczenia trybu wsadowego i diagnoza

## Kiedy czytać ten plik

Czytaj go, gdy eksport kończy się kodem 134 albo 0 bez pliku, gdy przetwarzasz wiele plików, gdy serwer jest mocno obciążony
albo gdy próbujesz `--new-image`, `--file-layer` lub `--export-sequence`. Zasada ogólna: kod wyjścia Krity nie jest wiarygodny,
sprawdzaj istnienie i rozmiar pliku wynikowego (`scripts/eksport-krita.sh` robi to i ponawia).

## Spis treści

- Wiele plików: po kolei, nie równolegle
- Eksport przy obciążonym serwerze
- Ograniczenia trybu wsadowego
- Pliki tymczasowe i zasoby
- Objawy, przyczyny, naprawy

## Wiele plików: po kolei, nie równolegle

`scripts/partia-krita.sh katalog-we katalog-wy png` przetwarza `.kra` i `.psd` seryjnie, około 1,4 s na plik, i wypisuje listę nieudanych. Równoległe
uruchamianie zawodzi: `xargs -P 2` z `xvfb-run -a` dał 5 z 6 plików, a z osobnymi numerami ekranów (`xvfb-run -n 301…306`) jedno wywołanie zawisło do `timeout`.
Kilka instancji Krity jednocześnie zakłóca się.

## Eksport przy obciążonym serwerze

Kod 134 bez pliku to przerwanie przy starcie: wtyczka xcb nie połączyła się z Xvfb. W próbach przy obciążeniu serwera około 90–99 zawodziło prawie każde
wywołanie, przy niższym 10 z 10 przechodziło. Zapis z próby: cztery porażki (kod 134) co 20 s przy load 94–99 i sukces przy load 89,7. Pętla z przerwami
(`eksport-krita.sh` czeka `5·n` s między próbami i wypisuje obciążenie z `/proc/loadavg`) przeczekuje szczyt zamiast zgłaszać fałszywą awarię pliku.
Do samego podglądu użyj `mergedimage.png` z archiwum (`plik-kra.md`).

## Ograniczenia trybu wsadowego

- `--new-image` z `--export` kończy się kodem 139 (naruszenie ochrony pamięci) i brakiem pliku. Nowy obraz zrób w `magick`
  (`magick -size 400x300 xc:none nowy.png`) i dopiero go eksportuj Kritą, jeśli potrzebny jest `.kra`.
- `--file-layer` w trybie `--export` kończy się kodem 0, ale warstwy nie dodaje (w `maindoc.xml` tylko `Tło`). Złóż warstwy w `magick` lub `gimp`.
- `--export-sequence` działa wyłącznie na animowanych plikach `.kra` przygotowanych w oknie Krity; GIF daje `This file has no animation.`, kod 1.
  Klatki GIF rozbijesz `magick anim.gif -coalesce k-%03d.png`. Animowanego `.kra` na serwerze nie było, więc eksport sekwencji jest niesprawdzony.

## Pliki tymczasowe i zasoby

Pierwszy start kopiuje zasoby (pędzle, pakiety, palety) do `$XDG_DATA_HOME/krita`, na serwerze `/danaco-nexus/danaco-cache/accounts/$USER/local/share/krita`
(145 MB); nie usuwaj ich przy każdym przebiegu. Ustawienia `~/.config/kritarc` i `~/.config/kritadisplayrc` są nadpisywane przy każdym starcie.
Pliki `.kra` od grafika traktuj jako oryginały i nie eksportuj do tej samej nazwy. Nakładka ustawia `FONTCONFIG_FILE=/etc/fonts/fonts.conf`.

## Objawy, przyczyny, naprawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Available platform plugins are: wayland, xcb.` | brak serwera X i wtyczki offscreen | `xvfb-run -a krita …` |
| kod 134, brak pliku; `Could not load the Qt platform plugin "xcb"`, `Aborted (core dumped)` | wtyczka xcb nie połączyła się z Xvfb przy obciążeniu | ponowienie z przerwą, praca seryjna |
| kod 1: `Błąd analizy składni w root` | znaki NUL w nazwach warstw (PSD z `magick`) | `scripts/napraw-kra.py` |
| kod 0, pliku brak | kod nie jest wiarygodny | `[ -s plik ]` po każdym eksporcie |
| kod 139 przy `--new-image` | błąd tej wersji | nowy obraz z `magick` |
| `This file has no animation.`, kod 1 | `--export-sequence` na pliku bez animacji | animowany `.kra` z okna Krity |
| `QDomDocument called with unopened QIODevice`, `some tiles have leaked`, `Fontconfig error` | szum diagnostyczny | pomiń, wynik był poprawny |
| TIFF tylko 8-bitowy | źródło 8-bitowe | głębia wyniku = głębia dokumentu |
| jedno z równoległych wywołań wisi | kilka instancji naraz | seryjnie, z `timeout` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita` · danaco-id-0575 · plik `references/niezawodnosc-i-ograniczenia.md`
