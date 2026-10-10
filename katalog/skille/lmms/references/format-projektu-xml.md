---
skill: lmms
danaco-id: danaco-id-0508
program: lmms
plik: references/format-projektu-xml.md
temat: "Format projektu LMMS 1.2.2 (.mmp i .mmpz) jako XML: ścieżki, ticki, numeracja klawiszy, presety, sample i bezpieczna edycja kodem"
---

# Format projektu LMMS jako XML

## Kiedy czytać ten plik

Czytaj go, gdy projekt `.mmp` albo `.mmpz` trzeba obejrzeć, zmienić kodem (tempo, głośność, wyciszenie ścieżki,
transpozycja) albo wygenerować od zera, gdy melodia gra o oktawę za wysoko lub za nisko, gdy sampel nie ładuje
się z podanej ścieżki albo gdy trzeba wybrać preset instrumentu spośród dostarczonych z programem.

## Spis treści

1. Dwa pliki projektu: `.mmp` i `.mmpz`
2. Szkielet dokumentu XML
3. Typy ścieżek
4. Ticki, takty i długości nut
5. Numeracja klawiszy
6. Katalog danych programu
7. Presety instrumentów
8. Sample i ich ścieżki
9. Bezpieczna edycja projektu kodem
10. Generator podkładu z kodu

## 1. Dwa pliki projektu: `.mmp` i `.mmpz`

`.mmp` jest zwykłym XML, `.mmpz` jest jego skompresowaną postacią. Bez okna i bez ekranu rozpakowanie do
czytelnego XML wykonuje akcja `upgrade`, która zapisuje projekt w bieżącym formacie:

```bash
lmms upgrade projekt.mmpz projekt.mmp -c ./lmmsrc
```

Akcja `dump` wypisuje XML skompresowanego projektu na wyjście, ale wymaga ekranu (`xvfb-run -a`), więc na
serwerze używaj `upgrade`. Skompresowany plik to 4 bajty długości i dane zlib; do samego odczytu bez programu
wystarczy `zlib.decompress` z modułu standardowego Pythona na bajtach od piątego.

Zapis XML bez wiersza `<!DOCTYPE lmms-project>` program przyjmuje bez ostrzeżeń, dlatego projekt można składać
zwykłą biblioteką XML.

## 2. Szkielet dokumentu XML

| Element | Znaczenie |
|---|---|
| `lmms-project` | korzeń: atrybuty `version`, `creator`, `creatorversion`, `type="song"` |
| `head` | `bpm` (tempo), `mastervol` (głośność główna w procentach), `masterpitch` (transpozycja w półtonach), `timesig_numerator`, `timesig_denominator` |
| `song` | zawartość utworu |
| `trackcontainer` | kontener ścieżek (`type="song"`), zawiera elementy `track` |
| `track` | ścieżka: `type`, `name`, `muted`, `solo` |
| `instrumenttrack` | ustawienia instrumentu ścieżki: `vol` (0 do 200 procent), `pan`, `fxch`, `pitch`, `basenote` |
| `pattern` | wzorzec nut: `pos` (początek w tickach), `name`, `steps` |
| `note` | nuta: `pos`, `key`, `len`, `vol`, `pan` |
| `fxmixer` | mikser efektów; kanał `Master` ma numer 0 |
| `timeline` | znaczniki pętli `lp0pos` i `lp1pos` w tickach, `lpstate` |
| `projectnotes` | notatki autora projektu, zwykle imię i źródło |

Czytanie struktury ścieżek jednym poleceniem Pythona:

```python
import xml.etree.ElementTree as ET
korzen = ET.parse("projekt.mmp").getroot()
for sciezka in korzen.iter("track"):
    print(sciezka.get("type"), sciezka.get("name"))
```

Projekt demonstracyjny `Root84-TrancyLoop.mmpz` po rozpakowaniu ma 49 kB XML, tempo 133 i głośność główną 10;
jego ścieżki to Beat/Bassline, sample perkusji, Bass, Pads, Lead i ścieżka automatyki.

## 3. Typy ścieżek

| Wartość `type` | Rodzaj |
|---|---|
| 0 | instrument (syntezator, sampler) |
| 1 | Beat/Bassline |
| 2 | sample, czyli ścieżka audio |
| 5 i 6 | automatyka |

Jeśli po odczycie typ jest inny niż w tabeli, nie zgaduj: pokaż użytkownikowi nazwę i atrybuty ścieżki.

## 4. Ticki, takty i długości nut

Pozycje i długości w `pattern` oraz `note` są liczone w tickach.

| Wartość muzyczna | Ticki |
|---|---|
| takt 4/4 | 192 |
| ćwierćnuta | 48 |
| ósemka | 24 |
| szesnastka | 12 |

Czas utworu wynika z tempa: dwa takty 4/4 przy 110 uderzeniach na minutę trwają 2 × 4 × 60 / 110, czyli
około 4,36 s. Render bez opcji `-l` dodaje ogon wybrzmienia i pogłosu, dlatego wynik bywa dłuższy niż
obliczenie z nut (6,55 s dla tego samego utworu).

Zmiana tempa skaluje czas odwrotnie proporcjonalnie: ten sam projekt przy 133 uderzeniach na minutę trwał
9,02 s, a przy 100 trwał 12,00 s.

## 5. Numeracja klawiszy

Klawisz 57 w LMMS to A4 (440 Hz), klawisz 60 to C5. Numeracja jest przesunięta o 12 względem MIDI, w którym
A4 ma numer 69:

- klawisz LMMS = nuta MIDI minus 12,
- nuta MIDI = klawisz LMMS plus 12.

Melodia, która gra o oktawę za wysoko albo za nisko po przeniesieniu nut z MIDI, ma zwykle właśnie ten błąd.
Pozycja w tickach LMMS po przeniesieniu z MIDI to tick MIDI razy 48 podzielony przez PPQ pliku.

## 6. Katalog danych programu

Dane programu leżą pod `/danaco-nexus/danaco-programs/dzwiek/lmms/program/app/usr/share/lmms/`, dalej `$LM`.

| Katalog | Zawartość |
|---|---|
| `$LM/projects/demos/` | 27 projektów demonstracyjnych, na przykład `Root84-Initialize.mmpz`, `unfa-Spoken.mmpz` |
| `$LM/projects/shorties/` | 8 krótkich projektów, na przykład `Root84-TrancyLoop.mmpz` |
| `$LM/projects/templates/` | `default.mpt`, `Empty.mpt`, `TR808.mpt`, `CR8000.mpt`, `AcousticDrumset.mpt`, `ClubMix.mpt` |
| `$LM/presets/` | presety instrumentów `.xpf` w katalogach po nazwie instrumentu |
| `$LM/samples/` | sample dźwiękowe |

Wtyczki leżą w `/danaco-nexus/danaco-programs/dzwiek/lmms/program/app/usr/lib/lmms/`; są wśród nich tripleoscillator, lb302,
organic, zynaddsubfx, sf2player, audiofileprocessor, kicker, monstro, watsyn, reverbsc, delay, eq, bitcrush,
dynamicsprocessor, ladspaeffect, midiimport i midiexport.

## 7. Presety instrumentów

Liczba presetów `.xpf` w katalogach `$LM/presets/`:

| Instrument | Presety |
|---|---|
| TripleOscillator | 72 |
| OpulenZ | 15 |
| BitInvader | 14 |
| Kicker | 10 |
| Organic | 10 |
| LB302 | 6 |
| SID | 6 |
| AudioFileProcessor | 6 |
| Nescaline | 5 |
| Monstro | 4 |
| Watsyn | 3 |
| Vibed | 2 |
| ZynAddSubFX | 954 plików `.xiz` w podkatalogach |

Presety `.xpf` wczytuje generator z `scripts/generuj-podklad.py`; presetów ZynAddSubFX w formacie `.xiz` ten
generator nie wczyta, bo to inny format. Brzmienia ZynAddSubFX renderuje osobny skill `zynaddsubfx`.

Próby generatora z różnymi presetami (szczyt po renderze): `LB302/AcidLead.xpf` -0,48 dB, `Organic/organ_blues.xpf`
-1,66 dB. Każdy render takiego prostego utworu trwa od 0,2 do 0,5 s, więc przegląd kilku brzmień zajmuje
sekundy.

## 8. Sample i ich ścieżki

Katalogi pod `$LM/samples/`: `drums` (na przykład `kick01.ogg`, `snare01.ogg` w 17 odmianach werbla,
`hihat_closed01.ogg`, `clap01.ogg`, `crash01.ogg`), `basses`, `bassloops`, `beats`, `drumsynth`, `effects`,
`instruments`, `latin`, `misc`, `shapes`, `stringsnpads` i `waveforms`.

W atrybucie `src` elementu `audiofileprocessor` ścieżka względna (`drums/kick01.ogg`) liczy się od `$LM/samples`.
Własny plik podawaj ścieżką bezwzględną; sprawdzono to z plikiem WAV wygenerowanym programem ZynAddSubFX. Cisza
w wyniku przy kodzie wyjścia 0 jest najczęściej skutkiem złej ścieżki `src` albo instrumentu niedostępnego w
tej instalacji (VST, wtyczki Carla).

## 9. Bezpieczna edycja projektu kodem

Zasady, które chronią projekt:

1. Zapisuj zmiany do nowego pliku; oryginał zostaje nietknięty.
2. Edytuj atrybuty, nie przebudowuj drzewa, jeśli nie trzeba.
3. Nazwy ścieżek są etykietami człowieka; wyszukuj ścieżkę po `name`, a gdy jest ich kilka o tej samej nazwie,
   po pozycji na liście.
4. Po edycji wyrenderuj projekt i porównaj długość z oczekiwaną z tempa.

Przykład zmiany tempa i wyciszenia ścieżki po nazwie:

```python
import xml.etree.ElementTree as ET
drzewo = ET.parse("tr.mmp")
korzen = drzewo.getroot()
naglowek = korzen.find("head")
naglowek.set("bpm", "100")
for sciezka in korzen.iter("track"):
    if sciezka.get("name") == "Lead":
        sciezka.set("muted", "1")
drzewo.write("tr100.mmp", encoding="unicode", xml_declaration=True)
```

Inne pokrętła: `mastervol` w `head` (procent głośności głównej), `masterpitch` w `head` (na przykład `-2` dla dwóch
półtonów w dół), `vol` w `instrumenttrack` (głośność ścieżki, 0 do 200 procent).

## 10. Generator podkładu z kodu

`scripts/generuj-podklad.py` buduje projekt z jedną ścieżką melodii z presetu `.xpf` i dwiema ścieżkami
perkusji z sampli (stopa na każdej ćwierćnucie, werbel na co drugiej). Parametry w kolejności:

| Parametr | Domyślnie | Znaczenie |
|---|---|---|
| plik wyjściowy | wymagany | ścieżka projektu `.mmp` |
| tempo | 110 | uderzenia na minutę |
| preset | `TripleOscillator/Bell.xpf` | ścieżka względna od `$LM/presets` |
| liczba taktów | 2 | długość melodii w taktach |

Zmienna środowiskowa `LMMS_DANE` pozwala wskazać inny katalog danych. Głośności ścieżek są dobrane tak, by suma
nie przesterowała: z wartościami 45, 100 i 80 szczyt dotykał 0 dBFS (2 040 próbek na granicy), a z wartościami
20, 40 i 60 szczyt wynosi -0,67 dB, a RMS -18,3 dB.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lmms` · danaco-id-0508 · plik `references/format-projektu-xml.md`
