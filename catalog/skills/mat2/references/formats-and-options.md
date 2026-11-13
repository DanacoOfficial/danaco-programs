---
skill: mat2
danaco-id: danaco-id-0070
program: mat2
plik: references/formats-and-options.md
temat: "Obsługiwane formaty, zależności, tryb pełny i lekki, katalogi i wiele plików, wejścia nietypowe"
---

# Formaty i opcje mat2

## Kiedy czytać ten plik

Czytaj go, gdy trzeba ustalić, czy dany format klienta nadaje się do automatycznego czyszczenia, który tryb
wybrać (pełny czy lekki), jak program traktuje katalogi i wiele plików naraz, albo gdy `mat2` zgłasza brak
wsparcia dla formatu. Wartości pochodzą z poleceń `mat2 -l`, `mat2 --check-dependencies` i prób wykonanych na
serwerze w wersji 0.14.0. Politykę kopii i nadpisania oraz politykę dla nierozpoznanych składników archiwów
opisuje `SKILL.md`.

## Spis treści

1. Obsługiwane formaty
2. Zależności
3. Tryb pełny i tryb lekki
4. Katalogi i wiele plików
5. Wejścia nietypowe

## 1. Obsługiwane formaty

Polecenie `mat2 -l` wypisuje 35 typów MIME wraz z rozszerzeniami:

| Grupa | Formaty |
|---|---|
| obrazy | JPEG, PNG, GIF, BMP, TIFF, WebP, HEIC, SVG, PPM |
| dokumenty | PDF, DOCX, XLSX, PPTX, ODT, ODS, ODP, ODG, ODI, ODF, ODC, EPUB, XHTML, HTML, CSS, TXT |
| audio | MP3, FLAC, OGG/Opus, WAV, AIFF |
| wideo | MP4, AVI, WMV |
| archiwa | ZIP, TAR, TORRENT |

Format spoza listy kończy się czytelnym błędem `[-] plik's format (None) is not supported`. Plik pozostaje
nietknięty, a kopia `*.cleaned.*` nie powstaje. Typ pliku program rozpoznaje po zawartości, a nie po
rozszerzeniu ustalonym dla całego wywołania, więc w jednym poleceniu można podać pliki różnych formatów.

Wniosek praktyczny: przed czyszczeniem paczki od klienta uruchom `mat2` (albo `mat2 --show`) na wszystkim i
zbierz pliki, które zgłosiły brak wsparcia. Dla nich zaplanuj inne narzędzie, na przykład `exiftool`.

## 2. Zależności

`mat2 --check-dependencies` pokazuje, które biblioteki pomocnicze są aktywne. Na serwerze według stanu z
1 października 2026 wszystkie są włączone:

| Biblioteka | Do czego | Stan |
|---|---|---|
| Cairo | rysowanie, PDF | yes |
| GLib, GdkPixbuf, PyGObject | obrazy | yes |
| Mutagen | audio | yes |
| Poppler, PyGObject | PDF | yes |
| Exiftool | opcjonalnie, wzbogaca wykrywane metadane | yes (optional) |
| Ffmpeg | opcjonalnie, audio i wideo | yes (optional) |

Pełen zestaw oznacza, że wszystkie 35 formatów jest w pełni obsługiwanych, a nie tylko częściowo. Gdy na innym
serwerze któraś pozycja ma wartość `no`, powiązane formaty mogą nie działać; sprawdź to przed obietnicą
klientowi.

## 3. Tryb pełny i tryb lekki

| Cecha | Tryb pełny (domyślny) | `--lightweight` (`-L`) |
|---|---|---|
| zakres czyszczenia | wszystkie wykryte metadane | tylko część metadanych |
| re-kodowanie obrazu | tak, przez własną bibliotekę | nie |
| rozmiar JPEG po czyszczeniu | większy niż oryginał (26 355 B z 18 357 B) | niemal taki sam (18 042 B) |
| czas | 0,267 s na JPEG ~20 KB | poniżej 0,01 s |
| zastosowanie | dane osobowe, lokalizacja, tożsamość autora | masowa, szybka kosmetyka bez twardych wymagań prywatności |

Pełny tryb re-koduje obraz zamiast wycinać same segmenty EXIF, więc rozmiar końcowy zależy od ustawień jej
kompresji, a nie od pierwotnego kodera. Gdy rozmiar ma znaczenie, kompresję wykonaj po `mat2` osobnym
narzędziem, a potem sprawdź, że nie wróciły metadane. Najlepiej, gdy `mat2` jest ostatnim krokiem; kolejność w
potoku opisuje `references/pitfalls-and-file-preparation.md`.

## 4. Katalogi i wiele plików

- `mat2 partia1.jpg partia2.png` czyści oba pliki jednym wywołaniem, mimo różnych formatów.
- `mat2 podkatalog` przyjmuje ścieżkę katalogu i sam do niego wchodzi, bez rozwijania globu przez powłokę.
- Uruchomienie zaraz potem `mat2 podkatalog/*.jpg` dopasowuje także świeżo utworzony
  `w_katalogu.cleaned.jpg` i produkuje `w_katalogu.cleaned.cleaned.jpg`. Jest to nieszkodliwe, ale marnuje czas i
  miejsce. W skryptach wsadowych pomijaj pliki z `.cleaned.` w nazwie; robi to `scripts/czysc-katalog.sh`.
- Kod wyjścia sygnalizuje powodzenie; w skryptach sprawdzaj go, żeby pojedynczy nieobsługiwany format nie
  przeszedł niezauważony.

## 5. Wejścia nietypowe

| Wejście | Zachowanie |
|---|---|
| format spoza listy | błąd `is not supported`, plik bez zmian |
| PDF zaszyfrowany hasłem | `[-] something went wrong when processing ...:` bez opisu przyczyny, plik bez zmian |
| `--no-sandbox` | flaga przestarzała w 0.14.0: wypisuje `DeprecationWarning: sandboxing support has been removed` i nie zmienia działania |

Piaskownica `bubblewrap` istniała w starszych wersjach; w 0.14.0 jest z projektu usunięta, więc zwykłe
`mat2 plik` działa identycznie z flagą i bez niej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mat2` · danaco-id-0070 · plik `references/formats-and-options.md`
