---
name: pycaps
description: "pycaps 0.2.1: wypala na filmie animowane napisy stylizowane CSS słowo po słowie (rolki, reklamy, wideo z lektorem) z transkrypcji Whisper turbo albo z własnych czasów słów; 12 szablonów, nadpisywanie stylu, układ napisów, własny szablon marki. Używaj zawsze, gdy zlecenie dotyczy napisów animowanych na wideo w stylu TikToka lub Reels, podpisów słowo po słowie, napisów w stylu marki albo wypalenia napisów z transkrypcji, także bez słowa pycaps. Paczka podaje obserwacje szablonów na kadrze 9:16 (polskie znaki), poprawę treści napisów i szybkie warianty stylu z jednej transkrypcji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pycaps (Whisper turbo na CPU, Chromium przez Playwright); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1153
  program: pycaps
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.2.1"
---

# pycaps — animowane napisy CSS na filmie

pycaps bierze film i słowa z czasami (z Whispera albo z własnego pliku), układa je w segmenty i rysuje napisy
przeglądarką bezokienkową według szablonu CSS: słowo czytane w danej chwili jest podświetlone. Wynik to ten sam
film z wypalonymi napisami w rozdzielczości wejścia. Napisy to część przekazu, nie ozdoba: styl i pozycja
decydują, czy odbiorca w ogóle je przeczyta na telefonie.

## 1. Kiedy pycaps, a kiedy inny program

| Zadanie | Program |
|---|---|
| napisy animowane słowo po słowie na gotowym filmie | `pycaps` |
| napisy statyczne SRT lub VTT bez animacji | `ffmpeg` (filtr `subtitles`), `srt` |
| napisy jako element kompozycji HTML z pełną kontrolą ruchu | `hyperframes` |
| sama transkrypcja, diaryzacja mówców | `whisperx` |
| lektor | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |
| wycięcie ciszy przed napisami | `auto-editor` |

## 2. Koncepcja przed renderem

1. **Gdzie widz patrzy?** Ustal pas kadru wolny od twarzy, produktu i interfejsu aplikacji; napisy idą tam
   (`--layout-align`, `--layout-align-offset`). Domyślny `word-focus` leży na środku i zasłania treść.
2. **Jaki charakter ma mieć mowa?** Wiadomość handlowa: duże wersaliki z akcentem na aktywnym słowie; wykład:
   spokojny, cały segment. Styl dobieraj do energii lektora, nie do mody.
3. **Treść najpierw.** Popraw transkrypcję, zanim oglądasz style (`references/transkrypcja-i-poprawki.md`):
   błędne słowo w dużym napisie jest gorsze niż brak napisu.
4. **Test koncepcji:** render z gotowych słów (8–10 s) i arkusz czterech klatek, nie pełny przebieg Whispera.

Banały: napis `hype` bez sprawdzenia polskich liter, minimalny napis nieczytelny w pionie, ten sam szablon do
każdego materiału, napisy na twarzy.

## 3. Przebieg pracy

1. Transkrypcja z czasami słów (`whisperx` albo pierwszy render pycaps), poprawa treści.
2. Warianty stylu: `bash $SKILL_DIR/scripts/napisy.sh film.mp4 wynik.mp4 word-focus --transcript slowa.json
   --transcript-format whisper_json --layout-align bottom` (kontrola pliku i długości w jednym kroku).
3. Kontrola: `bash $SKILL_DIR/scripts/arkusz-klatek.sh wynik.mp4 arkusz.png 4` i obejrzenie arkusza.
4. Szablon marki: `references/szablony-i-styl.md`, rozdz. 3.
5. Próbny materiał, gdy nie ma prawdziwego: `bash $SKILL_DIR/scripts/klip-testowy.sh katalog`.

## 4. Pułapki

- Szablon `hype` nie ma pełnych polskich znaków w kroju (`ń`, `ł`); `word-focus` ma.
- Zawsze `--lang pl`; podpowiedź słownika `--whisper-prompt "Danaco"` poprawia nazwy własne.
- Pierwszy render z Whisperem trwa ok. 80 s (ładowanie modelu); z `--transcript` albo `--subtitle-data` 8–10 s.
- Po zmianie rozmiaru czcionki lub kroju nie używaj starego `--subtitle-data` (napis wychodzi poza kadr): podaj
  `--transcript`.
- `--preview` i `--preview-time` wstawiają tekst zastępczy i oceniają tylko wygląd; `preview-styles` wymaga okna
  graficznego i na serwerze zawodzi.
- `--style word.color=…` zmienia kolor wszystkich słów; kolor słowa aktywnego ustawia CSS własnego szablonu.
- Modele Whisper inne niż `turbo` nie są pobrane.
- Obok wyniku powstaje `<wynik>.json`; sprzątaj go albo użyj jako `--subtitle-data`.
- Kod wyjścia 0 nie gwarantuje poprawnego wyniku; `scripts/napisy.sh` sprawdza plik i długość.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/szablony-i-styl.md` | wybór szablonu, układ, kolor, własny szablon marki, czytelność |
| `references/transkrypcja-i-poprawki.md` | źródła słów, formaty transkrypcji, poprawa nazw, czasy, podgląd |
| `scripts/napisy.sh` | render z niskim priorytetem i kontrolą pliku wynikowego |
| `scripts/arkusz-klatek.sh` | arkusz klatek do oceny napisów wzrokiem |
| `scripts/klip-testowy.sh` | klip próbny z lektorem i plik słów `whisper_json` |

## 6. Przepisy

### Przepis 1: lista szablonów

```bash przepis
pycaps template list > szablony.txt
grep -E 'word-focus|hype|classic' szablony.txt
# oczekiwane: word-focus
# oczekiwane: hype
```

### Przepis 2: napisy ze słów własnych i arkusz kontrolny

```bash przepis
bash $SKILL_DIR/scripts/klip-testowy.sh praca > /dev/null
bash $SKILL_DIR/scripts/napisy.sh praca/klip.mp4 praca/wynik.mp4 word-focus \
  --transcript praca/slowa.json --transcript-format whisper_json --layout-align bottom --video-quality low
bash $SKILL_DIR/scripts/arkusz-klatek.sh praca/wynik.mp4 praca/arkusz.png 4
# oczekiwane: wynik: praca/wynik.mp4
# oczekiwane: arkusz: praca/arkusz.png (4 klatek
# limit: 300
```

### Przepis 3: nieznany szablon jest zgłaszany

```bash przepis
bash $SKILL_DIR/scripts/klip-testowy.sh praca > /dev/null
bash $SKILL_DIR/scripts/napisy.sh praca/klip.mp4 praca/wynik.mp4 nieistnieje --transcript praca/slowa.json \
  --transcript-format whisper_json 2>&1 || echo "kod=$?"
# oczekiwane: Template 'nieistnieje' not found
# oczekiwane: kod=1
# limit: 200
```

### Przepis 4: własny szablon z większą czcionką i napisem na dole

```bash przepis
bash $SKILL_DIR/scripts/klip-testowy.sh praca > /dev/null
mkdir szablony
cd szablony
pycaps template create -n marka -f word-focus > /dev/null
sed -i 's/font-size: 24px/font-size: 44px/; s/#f76f00/#e8b84a/' marka/styles.css
sed -i 's/"align": "center"/"align": "bottom"/' marka/pycaps.template.json
cd ..
bash $SKILL_DIR/scripts/napisy.sh praca/klip.mp4 praca/marka.mp4 szablony/marka \
  --transcript praca/slowa.json --transcript-format whisper_json --video-quality low
# oczekiwane: wynik: praca/marka.mp4
# limit: 300
```

### Przepis 5: pełna ścieżka z Whisperem i zapis transkrypcji

```bash przepis
bash $SKILL_DIR/scripts/klip-testowy.sh praca > /dev/null
bash $SKILL_DIR/scripts/napisy.sh praca/klip.mp4 praca/whisper.mp4 word-focus --lang pl \
  --whisper-prompt "Danaco" --video-quality low
test -s praca/whisper.json && echo transkrypcja-zapisana
# oczekiwane: wynik: praca/whisper.mp4
# oczekiwane: transkrypcja-zapisana
# limit: 600
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pycaps` · danaco-id-1153 · plik `SKILL.md`
