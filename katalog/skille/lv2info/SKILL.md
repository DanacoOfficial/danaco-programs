---
name: lv2info
description: "Wypisuje pełny opis zainstalowanej wtyczki audio LV2 po jej URI (lilv 0.26.2): porty audio i sterujące z symbolami, zakresami i wartościami domyślnymi, wymagane i opcjonalne funkcje hosta, presety, bundel i pliki opisu; zapisuje opis wtyczki do pliku Turtle (-p, -m). Używaj zawsze przed nałożeniem efektu w lv2apply, gdy pada: jakie parametry ma ta wtyczka, jak nazywa się symbol progu kompresora, jaki jest zakres i wartość domyślna, czy wtyczka ma porty MIDI albo atom, czy zadziała w prostym hoście, ile kanałów przyjmuje. Listę wtyczek i ich URI daje lv2ls, samo nałożenie efektu lv2apply."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0510
  program: lv2info
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "lilv 0.26.2"
---

# lv2info

Czyta opis RDF wtyczki LV2 wskazanej pełnym URI i wypisuje go w czytelnej postaci. Na tym serwerze służy
głównie do jednego: ustalić symbole i zakresy parametrów przed `lv2apply -c SYMBOL WARTOŚĆ` oraz ocenić bez
uruchamiania, czy wtyczka ma szansę zadziałać w minimalnym hoście.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lv2info` → `/danaco-nexus/danaco-programs/bin/lv2info` → `/usr/bin/lv2info` (pakiet `lilv-utils`) |
| wersja | lilv 0.26.2 (`lv2info --version`) |
| opcje | `-p PLIK` zapis opisu wtyczki (Turtle), `-m PLIK` dopisanie wpisu do manifestu, `-V`, `-h` |
| wtyczki | ścieżki `LV2_PATH`; domyślnie systemowe: 360 wtyczek LSP, x42, Calf, Dragonfly |
| kod wyjścia | 0 opis wypisany; 255 i „Plugin not found.”, gdy URI nie istnieje |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| lista URI albo nazw wszystkich wtyczek | `lv2ls` |
| nałożenie efektu na plik WAV | `lv2apply` |
| łańcuch efektów VST3, mastering | `python-dzwiek` (pedalboard) |

## Co jest w wyniku

| Pole | Znaczenie |
|---|---|
| `Name:`, `Author:`, `Bundle:` | nazwa wyświetlana, autor, katalog bundla |
| `Required Features:` | funkcje, bez których host nie wczyta wtyczki |
| `Optional Features:`, `Extension Data:` | funkcje opcjonalne; `worker#schedule`, `options`, `inlinedisplay` często oznaczają błąd w `lv2apply` |
| `Presets:` | presety zapisane w bundlu (bywa pusta lista) |
| `Port N:` → `Type:` | `AudioPort` / `ControlPort` / `AtomPort`, wejście lub wyjście |
| `Symbol:` | nazwa parametru do `lv2apply -c` (wielkość liter ma znaczenie) |
| `Minimum:`, `Maximum:`, `Default:` | zakres i wartość domyślna portu sterującego |

## Przepisy

### Symbole parametrów z zakresem i wartością domyślną

```bash przepis
lv2info 'http://gareus.org/oss/lv2/darc#mono' \
  | awk '/Symbol:/ {s=$2} /Minimum:/ {mi=$2} /Maximum:/ {ma=$2} /Default:/ {print s, mi, ma, $2}'
# oczekiwane: threshold -50.000000 -10.000000 -30.000000
# oczekiwane: Ratio 0.000000 1.000000 0.000000
```

Wiersze mają postać `symbol minimum maksimum domyślna`; porty audio nie mają wartości domyślnej i nie trafiają do listy.

### Liczba kanałów: porty audio wejściowe

```bash przepis
lv2info http://calf.sourceforge.net/plugins/Reverb > reverb.txt
awk '/Port [0-9]+:/ {a=0} /AudioPort/ {a=1} a && /InputPort/ {n++; a=0} END {print "wejscia-audio=" n}' reverb.txt
# oczekiwane: wejscia-audio=2
```

Dwa wejścia audio oznaczają wtyczkę stereo: plik mono trzeba najpierw zamienić na stereo albo wybrać wariant `#mono`.

### Sygnały ostrzegawcze przed użyciem w lv2apply

```bash przepis
lv2info http://lsp-plug.in/plugins/lv2/limiter_mono > lsp.txt
grep -c 'AtomPort' lsp.txt | sed 's/^/porty-atom=/'
grep -q 'ext/options#options' lsp.txt && echo funkcja-options
# oczekiwane: porty-atom=2
# oczekiwane: funkcja-options
```

Porty atom i funkcje opcjonalne hosta to sygnał, że `lv2apply` zakończy się kodem 5–6 albo 139 (ten limiter
rzeczywiście pada). Sygnał nie jest dowodem — rozstrzyga próba na 1 s szumu.

### Zapis opisu wtyczki do pliku Turtle

```bash przepis
lv2info -m manifest.ttl -p darc.ttl 'http://gareus.org/oss/lv2/darc#mono' > /dev/null
grep -c 'lv2:symbol' darc.ttl | sed 's/^/symbole=/'
grep -o 'rdfs:seeAlso <darc.ttl>' manifest.ttl
# oczekiwane: symbole=12
# oczekiwane: rdfs:seeAlso <darc.ttl>
```

Przydatne, gdy opis wtyczki ma trafić do dokumentacji projektu albo do porównania po aktualizacji pakietu.

### Nieznany URI

```bash przepis
k=0; lv2info 'http://nie.ma/wtyczki' > wynik.txt 2>&1 || k=$?
echo "kod=$k"; cat wynik.txt
# oczekiwane: kod=255
# oczekiwane: Plugin not found.
```

Program przyjmuje wyłącznie pełny URI z `lv2ls`; nazwa wyświetlana (`Reverb`) też kończy się tym błędem.

### Wtyczka spoza katalogów systemowych

```bash przepis
LV2_PATH=/danaco-nexus/danaco-programs/wideo/shotcut/program/app/usr/bin/lib/lv2 \
  lv2info 'http://breakfastquay.com/rdf/lv2-rubberband#mono' | grep -o 'Symbol: *semitones' | tr -s ' '
# oczekiwane: Symbol: semitones
```

## Pułapki

- `Name:` służy tylko do wyświetlania; do `-c` zawsze `Symbol:` (`Ratio` w darc wielką literą).
- Wynik bywa długi (Calf Reverb ma 26 portów) — filtruj `awk` jak w pierwszym przepisie zamiast czytać całość.
- `LV2_PATH` zastępuje ścieżki wyszukiwania; ustawiaj ją tylko dla jednego polecenia.
- Zakres z opisu nie gwarantuje sensownego brzmienia — wartości dobieraj próbą i pomiarem w `lv2apply`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2info` · danaco-id-0510 · plik `SKILL.md`
