---
name: lmms
description: "LMMS 1.2.2 (AppImage) to sekwencer muzyczny (DAW) z syntezatorami, samplerem i efektami, używany na serwerze bez okna: render projektów .mmp i .mmpz do WAV, OGG lub MP3 (render), osobne pliki ścieżek (rendertracks), rozpakowanie projektu do XML (upgrade) oraz podkłady generowane kodem. Sięgaj po ten skill, gdy pada: wyrenderuj projekt LMMS, podkład muzyczny z pliku mmpz, stemy i ścieżki osobno, zmień tempo projektu, pętla muzyczna, prosty podkład z nut i sampli perkusji. Import MIDI bez okna zawiesza się: plik mid renderuj fluidsynth; muzyka z opisu słownego to acestep-ace-synth lub python-stable-audio."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0508
  program: lmms
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.2.2"
---

# lmms

Skill programu `lmms`: sekwencer muzyczny uruchamiany bez okna. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `lmms`

`lmms` to cyfrowa stacja robocza (DAW): wbudowane syntezatory, odtwarzacz sampli, sekwencer perkusji
(Beat/Bassline), mikser i efekty. Na serwerze pracuje bez okna i robi trzy rzeczy:

- renderuje gotowy projekt `.mmp` albo `.mmpz` do pliku dźwiękowego,
- rozdziela projekt na osobne pliki ścieżek (stemy),
- przyjmuje projekt wygenerowany skryptem, bo projekt to zwykły XML.

Typowe zlecenia, w których `lmms` jest właściwym wyborem:

- podkład muzyczny z gotowego projektu `.mmp`,
- osobne ścieżki projektu do miksu albo montażu wideo,
- zmiana tempa, głośności lub wyciszenie ścieżki w istniejącym projekcie,
- krótki podkład lub pętla zbudowana z nut i sampli perkusji.

Czego `lmms` nie robi na serwerze:

- nie edytuje projektu "ręcznie" (to praca człowieka w oknie na jego komputerze),
- nie importuje MIDI bez okna: import zawiesza się,
- nie wyrenderuje FLAC wprost, mimo że pomoc programu wymienia ten format,
- nie ma limitera na sumie, więc nie zastępuje masteringu.

## 2. Kiedy `lmms`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| render projektu `.mmp` lub `.mmpz` | `lmms render` |
| osobne pliki ścieżek | `lmms rendertracks` |
| prosty podkład z nut i sampli | `lmms` i generator z tej paczki |
| plik `.mid` z bankiem SF2 | `fluidsynth` |
| instrumenty z próbek w formacie SFZ | `sfizz_render` |
| pojedynczy dźwięk z syntezatora | `zynaddsubfx` |
| muzyka z opisu słownego | `acestep-ace-synth`, `python-stable-audio` |
| nuty do druku | `lilypond`, `musescore` |
| obróbka gotowego nagrania | `sox`, `ffmpeg`, `ffmpeg-normalize` |
| edycja projektu w oknie | człowiek, na swoim komputerze |

Zasada wyboru: jeśli źródłem jest projekt LMMS albo melodia ma grać brzmieniami syntezatorów LMMS, użyj `lmms`.
Jeśli źródłem jest sam plik MIDI albo opis słowny, `lmms` jest zbędne.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `lmms` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/lmms` |
| program | `/danaco-nexus/danaco-programs/audio/lmms/program/app` (rozpakowany AppImage) |
| dane programu | `/danaco-nexus/danaco-programs/audio/lmms/program/app/usr/share/lmms` (dalej `$LM`) |
| wtyczki | `/danaco-nexus/danaco-programs/audio/lmms/program/app/usr/lib/lmms` |
| wersja | `lmms --version` zwraca `LMMS 1.2.2` |
| dziedzina w rejestrze | dzwiek |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `fluidsynth`, `sfizz_render`, `sox`, `ffmpeg-normalize` |

Gdzie działa:

- na `danaco-nexus` polecenie `lmms` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Konfiguracja: dom konta jest zamknięty do zapisu, więc w każdym wywołaniu podawaj `-c ./lmmsrc`. Plik
konfiguracji powstaje w katalogu roboczym. Pliki robocze trzymaj w katalogu zadania albo w `$TMPDIR`.

Komunikaty o bibliotece Carla, o bibliotece Jack i o braku priorytetu czasu rzeczywistego pojawiają się przy
każdym starcie ze skryptu AppImage. Są nieszkodliwe.

## 4. Akcje wiersza poleceń

| Akcja | Działanie |
|---|---|
| `render <projekt>` | jeden plik dźwiękowy, nazwa z opcji `-o` |
| `rendertracks <projekt>` | jeden plik na ścieżkę, katalog z opcji `-o` musi istnieć |
| `upgrade <wej> [wyj]` | zapis projektu w bieżącym formacie; z `.mmpz` daje czytelny XML, bez ekranu |
| `dump <wej>` | XML skompresowanego projektu na wyjście; wymaga ekranu |
| bez akcji | okno edytora; tylko dla człowieka, na serwerze nie używać |

Nazwy plików stemów mają postać `1_Melodia.wav`, `2_Stopa.wav`, czyli numer ścieżki i jej nazwa.

## 5. Opcje renderu

| Opcja | Znaczenie |
|---|---|
| `-f wav`, `-f ogg`, `-f mp3` | format wyniku; `-f flac` zwraca `Invalid output format flac.` |
| `-o` | plik lub katalog wyjścia; bez `-o` render nadpisuje plik projektu |
| `-b 192` | przepływność OGG i MP3 w kb/s (domyślnie 160) |
| `-s 48000` | częstotliwość próbkowania (od 44100 do 192000) |
| `-a` | WAV 32-bit zmiennoprzecinkowy, zapas na dalszą obróbkę |
| `-i sincbest` | interpolacja: `linear`, `sincfastest` (domyślna), `sincmedium`, `sincbest` |
| `-x 1`, `-x 2`, `-x 4`, `-x 8` | nadpróbkowanie (domyślnie 2) |
| `-l` | render jako pętla, długość według znaczników pętli |
| `-m s`, `-m j`, `-m m` | stereo MP3: stereo, joint (domyślnie), mono |
| `-p plik` | profilowanie renderu |
| `-c plik` | plik konfiguracji; opcja globalna, zawsze `-c ./lmmsrc` |

Pasek postępu idzie na stderr setkami linii, dlatego przekierowuj `2>render.err` albo `2>/dev/null`.

## 6. Zasady działania

1. Każde wywołanie `lmms` ma `-c ./lmmsrc`, `-o` z nazwą wyniku i przekierowany stderr.
2. Oryginał projektu jest nietykalny: zmiany zapisuj do nowego pliku, a przy `render` nigdy nie pomijaj `-o`.
3. Kod wyjścia 0 nie dowodzi dźwięku: po renderze zawsze zmierz długość i poziom (`scripts/pomiar-wyniku.sh`).
4. Okna edytora nie uruchamiaj; wszystko, co robisz, to render, stemy, `upgrade` i edycja XML.
5. Plik MIDI renderuj programem `fluidsynth`, nie importem do `lmms`.
7. Wynik FLAC otrzymujesz z WAV przez `ffmpeg`.
8. Przesterowaną sumę naprawiasz obniżeniem `vol` ścieżek w projekcie, nie zwiększaniem głośności wyniku.

## 7. Katalog danych w skrócie

Pełny opis katalogów, presetów i sampli: `references/xml-project-format.md`. Tu tylko zakres:

| Zasób | Ilość |
|---|---|
| projekty demonstracyjne w `$LM/projects/demos` | 27 |
| krótkie projekty w `$LM/projects/shorties` | 8 |
| szablony w `$LM/projects/templates` | 6 |
| presety TripleOscillator | 72 |
| presety ZynAddSubFX (`.xiz`) | 954 |
| werble w `$LM/samples/drums` | 17 odmian |

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Projekt
testowy powstaje w przepisach generatorem `scripts/generuj-podklad.py`, więc nie potrzeba plików wejściowych.
Każdy przepis jest samodzielny.

### Przepis 1: wersja programu

```bash przepis
timeout 10 lmms --version > wersja.txt 2>&1 || true
grep -o 'LMMS 1.2.2' wersja.txt | head -n 1
# oczekiwane: LMMS 1.2.2
```

### Przepis 2: projekt wygenerowany kodem

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
grep -o 'bpm="[0-9]*"' utwor.mmp
# oczekiwane: bpm="110"
```

### Przepis 3: render do WAV i pomiar długości

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
lmms render utwor.mmp -f wav -o utwor.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
soxi -D utwor.wav
# oczekiwane: 6.5
```

Dwa takty przy 110 uderzeniach na minutę dają około 6,55 s razem z wybrzmieniem. Render trwa ułamek sekundy.

### Przepis 4: pomiar poziomu skryptem kontrolnym

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
lmms render utwor.mmp -f wav -o utwor.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
sh $SKILL_DIR/scripts/pomiar-wyniku.sh utwor.wav 6.5
# oczekiwane: dlugosc_s=6.5
```

Skrypt kończy się kodem 1, gdy wynik jest cichy, przesterowany albo ma długość różną o więcej niż 15 procent od
oczekiwanej.

### Przepis 5: formaty MP3, OGG i FLAC

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 120
lmms render utwor.mmp -f mp3 -b 192 -o utwor.mp3 -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
lmms render utwor.mmp -f ogg -o utwor.ogg -c ./lmmsrc 2>>render.err || echo "lmms: kod=$?"
lmms render utwor.mmp -f wav -a -s 48000 -o utwor32.wav -c ./lmmsrc 2>>render.err || echo "lmms: kod=$?"
ffmpeg -v error -y -i utwor32.wav -c:a flac utwor.flac
ls utwor.mp3 utwor.ogg utwor.flac
# oczekiwane: utwor.flac
```

FLAC powstaje z WAV przez `ffmpeg`, bo `lmms` odrzuca `-f flac`.

### Przepis 6: stemy, czyli każda ścieżka osobno

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
mkdir -p sciezki
lmms rendertracks utwor.mmp -f wav -o sciezki -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
for plik in sciezki/*.wav; do
  echo "$plik $(sox "$plik" -n stats 2>&1 | awk '/Pk lev dB/ {print "szczyt=" $4}')"
done
# oczekiwane: sciezki/1_Melodia.wav
```

Katalog `sciezki` musi istnieć przed renderem, inaczej program zgłasza `Could not open file`. Z listy od razu
widać, która ścieżka ma najwyższy szczyt.

### Przepis 7: inny preset i inne tempo

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py kwas.mmp 120 LB302/AcidLead.xpf 4
lmms render kwas.mmp -f wav -o kwas.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
soxi -D kwas.wav | awk '{print ($1 > 8 && $1 < 11) ? "dlugosc-ok" : "zla-dlugosc " $1}'
# oczekiwane: dlugosc-ok
```

Cztery takty przy 120 uderzeniach na minutę trwają 8 s nut; z ogonem wybrzmienia LB302 plik miał 10,0 s (10.10.2026).

### Przepis 8: pętla bez ogona

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
lmms render utwor.mmp -l -f wav -o petla.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
sox petla.wav petla4.wav repeat 3
soxi -D petla.wav petla4.wav
# oczekiwane: 4.36
```

Z opcją `-l` długość to dokładnie dwa takty (4,362 s), bez niej wynik ma ogon (6,545 s).

### Przepis 9: projekt demonstracyjny jako XML

```bash przepis
# limit: 120
LM=/danaco-nexus/danaco-programs/audio/lmms/program/app/usr/share/lmms
lmms upgrade "$LM/projects/shorties/Root84-TrancyLoop.mmpz" tr.mmp -c ./lmmsrc >/dev/null 2>&1
grep -o '<head [^>]*>' tr.mmp | grep -o 'bpm="[0-9]*"'
# oczekiwane: bpm="133"
```

Akcja `upgrade` nie potrzebuje ekranu. Plik `tr.mmp` ma około 49 kB.

### Przepis 10: zmiana tempa i wyciszenie ścieżki w istniejącym projekcie

```bash przepis
# limit: 180
LM=/danaco-nexus/danaco-programs/audio/lmms/program/app/usr/share/lmms
lmms upgrade "$LM/projects/shorties/Root84-TrancyLoop.mmpz" tr.mmp -c ./lmmsrc >/dev/null 2>&1
python3 - <<'KONIEC'
import xml.etree.ElementTree as ET
drzewo = ET.parse("tr.mmp")
korzen = drzewo.getroot()
korzen.find("head").set("bpm", "100")
for sciezka in korzen.iter("track"):
    if sciezka.get("name") == "Lead":
        sciezka.set("muted", "1")
drzewo.write("tr100.mmp", encoding="unicode", xml_declaration=True)
KONIEC
lmms render tr100.mmp -f wav -o tr100.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
soxi -D tr100.wav | awk '{printf "%.1f\n", $1}'
# oczekiwane: 12.0
```

Ten sam projekt przy 133 uderzeniach na minutę trwa 9,02 s, przy 100 trwa 12,00 s.

### Przepis 11: przegląd kilku brzmień w jednym pliku

```bash przepis
for preset in TripleOscillator/Bell.xpf LB302/AcidLead.xpf Organic/organ_blues.xpf; do
  nazwa=$(basename "$preset" .xpf)
  python3 $SKILL_DIR/scripts/generuj-podklad.py "pr_$nazwa.mmp" 110 "$preset"
  lmms render "pr_$nazwa.mmp" -f wav -o "pr_$nazwa.wav" -c ./lmmsrc 2>/dev/null || echo "render $nazwa: kod=$?"
done
sox pr_*.wav przeglad.wav
soxi -D przeglad.wav
# oczekiwane: 19.
```

Kolejność w sklejce to kolejność nazw plików (alfabetycznie). Człowiekowi podaj sklejkę i listę nazw presetów.

### Przepis 12: głośność docelowa do publikacji

```bash przepis
python3 $SKILL_DIR/scripts/generuj-podklad.py utwor.mmp 110
lmms render utwor.mmp -f wav -o utwor.wav -c ./lmmsrc 2>render.err || echo "lmms: kod=$?"
ffmpeg -v error -y -i utwor.wav -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 publikacja.wav
ffmpeg -hide_banner -i publikacja.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep ' I:'
# oczekiwane: LUFS
```

Wynik zmierzony po normalizacji powinien być bliski -14 LUFS. Inne głośności docelowe: `references/midi-publishing-and-integrations.md`.

### Przepis 13: import MIDI do projektu (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: import MIDI bez okna zawiesza się i wymaga ekranu, więc to proces okienkowy poza zakresem testu
xvfb-run -a timeout 60 lmms -c ./lmmsrc --import plik.mid -e
```

Zamiast tego plik `.mid` renderuje `fluidsynth` (patrz sekcja „Plik MIDI: co zamiast importu”).

### Przepis 14: zrzut XML skompresowanego projektu przez ekran (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: akcja dump wymaga ekranu i uruchamia proces okienkowy poza zakresem testu
xvfb-run -a lmms dump projekt.mmpz -c ./lmmsrc > projekt.xml
```

Bez ekranu użyj akcji `upgrade` (przepis 9).

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| projekt nadpisany plikiem dźwiękowym | brak `-o` przy `render` | zawsze `-o`; oryginał trzymaj osobno |
| `Could not open file ... for writing` | katalog dla `rendertracks` nie istnieje | `mkdir -p sciezki` przed renderem |
| `Invalid output format flac.` | ta wersja nie obsługuje FLAC | WAV, potem `ffmpeg -c:a flac` |
| tysiące linii z procentami w dzienniku | pasek postępu na stderr | `2>render.err` albo `2>/dev/null` |
| próba zapisu `~/.lmmsrc.xml` i `Permission denied` | brak `-c` | `-c ./lmmsrc` w każdym wywołaniu |
| komunikat o bibliotece Carla | skrypt AppImage | nieszkodliwy |
| komunikat o priorytecie czasu rzeczywistego | skrypt AppImage | nieszkodliwy |
| wynik przesterowany (szczyt 0 dB) | suma ścieżek bez limitera | obniż `vol` ścieżek, zmierz ponownie |
| cisza przy kodzie wyjścia 0 | instrument niedostępny albo zła ścieżka sampla | `rendertracks`, sprawdź `src` w XML |
| `--import plik.mid -e` wisi | import wymaga okna | `fluidsynth` dla pliku MIDI |
| `dump` kończy się błędem ekranu | `dump` wymaga X | `upgrade` |
| melodia o oktawę za wysoko lub nisko | numeracja klawiszy LMMS nie jest numeracją MIDI | klawisz LMMS = nuta MIDI minus 12 |
| kod 134 albo 139 po `render`, plik zapisany | LMMS 1.2.2 bywa przerywany przy zamykaniu (10.10.2026 losowo w kilku przepisach) | od 12.10.2026 nakładka `bin/lmms` przy takim kodzie i zapisanym pliku z `-o` zwraca 0 z ostrzeżeniem na stderr; mimo to sprawdź długość (`soxi -D`) i poziom (`scripts/pomiar-wyniku.sh`); przy braku pliku kod zostaje 134/139 — powtórz render |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie lub skrypt |
|---|---|
| wyrenderować projekt do WAV | `lmms render p.mmpz -f wav -o w.wav -c ./lmmsrc` |
| wyrenderować do MP3 | `lmms render p.mmpz -f mp3 -b 192 -o w.mp3 -c ./lmmsrc` |
| wyrenderować do OGG | `lmms render p.mmpz -f ogg -o w.ogg -c ./lmmsrc` |
| uzyskać stemy | `lmms rendertracks p.mmpz -o katalog -c ./lmmsrc` |
| zajrzeć do projektu | `lmms upgrade p.mmpz p.mmp -c ./lmmsrc` |
| zbudować podkład z nut | `scripts/generuj-podklad.py` |
| sprawdzić wynik | `scripts/pomiar-wyniku.sh` |
| wykonać pętlę | `lmms render p.mmp -l -f wav -o petla.wav -c ./lmmsrc` |
| wynik w FLAC | `lmms` do WAV, potem `ffmpeg` |
| zmienić tempo lub głośność | edycja XML, potem `lmms render` |

## 11. Plik MIDI: co zamiast importu

Gdy zlecenie zawiera plik `.mid`, wykonaj kolejno:

1. Sprawdź, czy chodzi o samo odtworzenie pliku z bankiem General MIDI. Jeśli tak, użyj `fluidsynth`.
2. Jeśli melodia ma zagrać brzmieniami LMMS, odczytaj nuty w Pythonie i wpisz je jako elementy `note` w
   generatorze; przeliczenia pozycji i klawisza opisuje `references/xml-project-format.md`.
3. Jeśli użytkownik chce pracować w oknie, przekaż plik człowiekowi.
4. Wynik zmierz i znormalizuj, bo render `fluidsynth` bywa cichy.

Nie próbuj `--import ... -e` bez okna: proces będzie wisiał do limitu czasu.

## 12. Diagnoza: wynik jest zły

### Cisza w wyniku

1. Zmierz poziom: `sox wynik.wav -n stats`. RMS równe `-inf` to cisza.
2. Wyrenderuj stemy i sprawdź, która ścieżka ma sygnał.
3. Wyszukaj w XML ścieżki `src` sampli i sprawdź, czy pliki istnieją.
4. Zobacz, czy ścieżka nie ma `muted="1"`.
5. Jeśli instrument pochodzi z wtyczki Carla lub VST, w tej instalacji nie zagra.

### Przester

1. Zmierz `sox wynik.wav -n stats`; szczyt blisko 0 dB i tysiące próbek na szczycie to przester.
2. Wyrenderuj stemy i znajdź ścieżkę o najwyższym szczycie.
3. Obniż jej `vol` w projekcie i wyrenderuj ponownie.

### Zła długość

1. Policz oczekiwaną długość z tempa i liczby taktów (4 uderzenia na takt).
2. Pamiętaj o ogonie wybrzmienia: render bez `-l` jest dłuższy.
3. Dla pętli użyj `-l` i sprawdź znaczniki `lp0pos` oraz `lp1pos`.

### Brak pliku wynikowego

1. Zajrzyj do pliku `render.err`.
2. Sprawdź, czy katalog docelowy istnieje (stemy).
3. Sprawdź, czy format jest jednym z `wav`, `ogg`, `mp3`.

## 13. Wzorce wywołań

Render gotowego projektu z komentarzem w dzienniku:

```
lmms render projekt.mmpz -f wav -o podklad.wav -c ./lmmsrc 2>render.err
```

Wzorzec podstawowy ma zawsze cztery części:

- akcja (`render`, `rendertracks`, `upgrade`),
- plik projektu,
- opcje formatu i wyjścia (`-f`, `-o`),
- opcja konfiguracji `-c ./lmmsrc` i przekierowanie stderr.

Wzorzec stemów dodaje katalog docelowy utworzony wcześniej. Wzorzec jakości końcowej dodaje `-x 4 -i sincbest`.
Wzorzec szybkiego podglądu dodaje `-x 1 -i linear`. Wzorzec przetwarzania dalej dodaje `-a -s 48000`.

## 14. Szablon notatki do zlecenia

Przy zleceniu na muzykę zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| projekt źródłowy | ścieżka i format (`.mmp`, `.mmpz` albo wygenerowany) |
| zmiany w projekcie | tempo, głośność, wyciszone ścieżki |
| render | format, częstotliwość, przepływność, pętla lub bez |
| wynik | ścieżka pliku, długość w sekundach |
| poziom | szczyt i RMS po renderze |
| źródło | projekt i sample, z których powstał wynik |
| uwagi | komunikaty z `render.err`, o ile niosą informację |

## 15. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| użytkownik podaje `.mid` | `fluidsynth`, chyba że prosi o brzmienie LMMS |
| wynik ma być w FLAC | WAV z `lmms`, FLAC z `ffmpeg` |
| brak formatu w zleceniu | WAV 16 bit, 44,1 kHz |
| brak głośności docelowej | szczyt około -3 dBFS, bez normalizacji |
| przester | obniż `vol` ścieżek, nie dodawaj głośności |

## 16. Czego nie robić

- Nie uruchamiaj `lmms` bez akcji, bo otworzy okno edytora.
- Nie renderuj bez `-o`: plik projektu zostanie nadpisany.
- Nie importuj MIDI przez `--import` bez okna.
- Nie zakładaj `-f flac`: program go odrzuca.
- Nie zapisuj w `~`; konfiguracja idzie przez `-c ./lmmsrc`.
- Nie podawaj użytkownikowi wyniku bez pomiaru długości i poziomu.
- Nie zamieniaj klawiszy LMMS i MIDI bez przeliczenia o 12 półtonów.

## 17. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić z zlecenia:

1. Czy źródłem jest projekt LMMS, plik MIDI, czy opis słowny?
2. Jaki format i jakiej jakości ma mieć wynik?
3. Czy potrzebna jest pętla, czy zwykły utwór z wybrzmieniem?
4. Czy potrzebne są stemy, czy sam miks?
5. Do czego posłuży muzyka (wideo, gra, reklama), bo od tego zależy długość, pętla i głośność?

## 18. Pomiary czasu i pamięci

| Projekt | Długość | Czas renderu | Pamięć |
|---|---|---|---|
| `shorties/Root84-TrancyLoop.mmpz` | 9 s | 0,7 s | brak pomiaru |
| `demos/TobyDox-Psycho.mmpz` | 176 s | 8,6 s | 96 MB |
| `demos/Root84-Initialize.mmpz` | 365 s | 20,1 s | 158 MB |
| `demos/unfa-Spoken.mmpz` | 401 s | 53,0 s | 482 MB |

Render jest szybszy niż czas rzeczywisty. Limit czasu zadań dobieraj z zapasem względem długości utworu.

## 19. Lista kontrolna przed oddaniem wyniku

- [ ] Wywołanie miało `-c ./lmmsrc`, `-o` i przekierowany stderr.
- [ ] Długość zgodna z oczekiwaną (`soxi -D`).
- [ ] Brak ciszy i przesteru (`scripts/pomiar-wyniku.sh`).
- [ ] Stemy w istniejącym katalogu, gdy wynik idzie do miksu.
- [ ] Format i głośność dostosowane do odbiorcy.
- [ ] Wyniki w katalogu zadania; nic w `~`.
- [ ] Oryginał projektu bez zmian.

## 20. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/xml-project-format.md` | gdy projekt trzeba obejrzeć, zmienić kodem albo wygenerować, gdy chodzi o klawisze, ticki, presety i sample |
| `references/midi-publishing-and-integrations.md` | gdy wynik idzie do odbiorcy, trzeba dobrać głośność, zbudować pętlę, obsłużyć MIDI albo ocenić wydajność |
| `scripts/generuj-podklad.py` | gdy trzeba zbudować projekt z melodii i perkusji kodem (przepisy 2 do 8, 11 i 12) |
| `scripts/pomiar-wyniku.sh` | gdy trzeba sprawdzić długość, ciszę i przester w wyniku renderu (przepis 4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lmms` · danaco-id-0508 · plik `SKILL.md`
