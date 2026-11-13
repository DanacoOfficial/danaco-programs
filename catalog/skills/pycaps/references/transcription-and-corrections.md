---
skill: pycaps
danaco-id: danaco-id-1153
program: pycaps
plik: references/transcription-and-corrections.md
temat: "pycaps: transkrypcja Whisper, własna transkrypcja (whisper_json, SRT, VTT), plik subtitle-data, poprawa nazw własnych, czasy"
---

# Transkrypcja i poprawki treści

## Kiedy czytać ten plik

Czytaj, gdy napisy mają błędy w słowach, gdy chcesz wyrenderować kilka wariantów stylu bez ponownego
rozpoznawania mowy, albo gdy transkrypcja pochodzi z innego programu (`whisperx`). Pomiary z 10.10.2026
(klip 6,9 s, serwer obciążony).

## 1. Skąd pycaps bierze słowa

| Źródło | Opcja | Czas całego renderu |
|---|---|---|
| Whisper `large-v3-turbo` wbudowany | (domyślnie) | pierwszy render ok. 80 s (ładowanie modelu 1,6 GB), kolejne ok. 15 s |
| plik JSON zapisany przez pycaps obok poprzedniego wyniku | `--subtitle-data plik.json` | 7–9 s |
| transkrypcja z innego programu | `--transcript plik --transcript-format whisper_json\|srt\|vtt\|pycaps_json\|auto` | 8–10 s |

- Model to wyłącznie `turbo`: nakładka `pycaps` dodaje `--whisper-model turbo` do `render`; inne modele nie są
  pobrane. Zawsze podawaj `--lang pl` dla polskiego materiału.
- `--whisper-prompt "Danaco"` podpowiada słownik nazw własnych. W próbie lektor przeczytał „Danako”, a napis
  pokazał poprawnie „Danaco” dzięki podpowiedzi; bez niej rozpoznawanie dzieli nazwy („da na co”).
- Obok wyniku pycaps zapisuje `<wynik>.json` (transkrypcja z czasami i układem słów). Sprzątaj go albo wykorzystaj.
- `--preview-time "0,2"` i `--preview` pomijają transkrypcję i wstawiają tekst zastępczy (ostrzeżenie „using dummy
  text”): oceniają wygląd i tempo, nie treść. Render 2 s trwał 5 s.
- `pycaps preview-styles` otwiera okno (pywebview) i bez środowiska graficznego kończy się `WebViewException`.
  `--transcription-preview` wymaga człowieka przy terminalu: nie używaj w automatyzacji.

## 2. Poprawianie treści napisów

Transkrypcja trafia na ekran bez korekty, a błąd w napisie jest widoczny dla odbiorcy. Kolejność:

1. Raz zrób transkrypcję (`whisperx` z czasami słów albo pierwszy render pycaps).
2. Popraw słowa. W pliku `<wynik>.json` pycaps tekst słowa to pole `text` w `segments[].lines[].words[]`
   (czasy w `time.start` i `time.end`, nie zmieniaj ich). W formacie `whisper_json`: `segments[].words[].word`.
3. Wyrenderuj warianty stylu z poprawionego pliku.

Format `whisper_json`: `{"segments":[{"start":0,"end":6.9,"text":"…","words":[{"word":"Dzień","start":0.0,"end":0.18}, …]}]}`
(sprawdzone na pliku o tym kształcie; JSON z `whisperx --output_format json` ma ten sam układ pól `segments` i `words`).
Słowo bez `start` i `end` (liczba, skrót) trzeba uzupełnić ręcznie. SRT i VTT są przyjmowane, ale dają czasy
fraz, nie słów, więc animacja „słowo po słowie” jest wtedy przybliżona.

## 3. Warianty stylu z jednej transkrypcji

```bash
bash $SKILL_DIR/scripts/napisy.sh film.mp4 a.mp4 word-focus --transcript slowa.json --transcript-format whisper_json --layout-align bottom
bash $SKILL_DIR/scripts/napisy.sh film.mp4 b.mp4 classic    --transcript slowa.json --transcript-format whisper_json
```

Plik `--subtitle-data` jest szybszy tylko przy tym samym układzie: po zmianie rozmiaru czcionki lub kroju użyj
`--transcript` (`references/templates-and-style.md`, rozdział „Własny szablon (styl marki)”).

## 4. Pułapki

- Automatyczne emoji w szablonach (np. `hype`) wymagają klucza zewnętrznego API; bez klucza log ostrzega „Ignoring AI
  auto emojis” i render kończy się normalnie, bez emoji.
- Whisper zgaduje język bez `--lang`, co na krótkich lub cichych fragmentach bywa błędne.
- Lektor Pipera czyta „Danaco” jako „danatso”; jeśli film ma poprawnie brzmieć, napis i wymowę uzgodnij osobno
  (zapis fonetyczny „Danako” dla lektora, poprawna nazwa przez `--whisper-prompt` albo ręczna poprawka JSON).
- Rozmiar wynikowego pliku rośnie z gęstością napisów (szablon `hype` dał plik ok. 1,5 razy większy niż prostszy).
- Render korzysta z Chromium (Playwright) i modelu Whisper: jeden render naraz, `nice -n 10`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pycaps` · danaco-id-1153 · plik `references/transcription-and-corrections.md`
