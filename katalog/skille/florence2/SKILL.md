---
name: florence2
description: Florence-2 large (Microsoft, MIT) lokalnie na CPU — model wizyjny do opisu obrazu (krótki, szczegółowy, bardzo szczegółowy), wykrywania obiektów z ramkami, znajdowania ramki dla frazy (grounding), opisów regionów i OCR z ramkami; wyniki po angielsku, JSON dla ramek. Sięgaj po ten skill przy „opisz zdjęcie / zrób alt-tekst”, „co jest na obrazie”, „katalogowanie i tagowanie zdjęć”, „znajdź na zdjęciu logo/produkt i podaj współrzędne”, „ramki obiektów do kadrowania” — bez chmury i bez klucza; do dokładnego polskiego OCR używaj paddleocr.
---

# florence2 — opis obrazu, obiekty, grounding i OCR (Florence-2 large, CPU)

## 1. Do czego służy, mocne strony, kiedy nie używać

Florence-2 (Microsoft, 2024) to jeden model wizyjno-językowy (0,77 mld parametrów, wariant
**large**) sterowany tokenem zadania: ten sam model opisuje obraz, wykrywa obiekty, szuka ramki
dla podanej frazy, opisuje regiony i czyta tekst. Na serwerze działa przez polecenie `florence2`
(krótki skrypt nad `transformers` 5.17 i torch 2.14 CPU) — lokalnie, bez sieci, bez klucza.

**Mocne strony (sprawdzone próbami, sekcja 5):**
- **Opisy dobre jako szkic alt-tekstu i do katalogowania**: kawa → „a cup of coffee on a saucer
  with a spoon” (krótki, 4 s), szczegółowy opis z kolorami i układem (7–9 s).
- **Grounding frazy działa precyzyjnie**: „the cat's eyes” → osobne ramki każdego oka; „spoon” →
  ramka łyżki — do automatycznego kadrowania, znajdowania produktu/logo na zdjęciu, masek dla
  `iopaint`/`sam3`.
- **Ramki obiektów w JSON** (`od`, `regiony`) — pikselowe współrzędne w układzie oryginalnego obrazu.
- **OCR z ramkami linii** (`ocr-ramki`) — czytelne napisy na plakatach, zrzutach, banerach.
- **Szybki jak na model tej klasy na CPU**: 4–9 s na zadanie (z ładowaniem modelu ~2 s), wielkość
  wejścia nie ma znaczenia (model zawsze widzi 768×768).
- W pełni offline: `HF_HUB_OFFLINE=1`, model z dysku, zero zapisów do `$HOME`.

**Kiedy NIE używać i czym zastąpić:**
- **Polski tekst z dokumentu/skanu** → `paddleocr` (skill `paddleocr`). Florence-2 **gubi polskie
  znaki** („Wyprzedaż” → „Wyprzedaz”, „ciągu” → „cięgu”, „przesyłki” → „przesyki”), myli „z o.o.”
  z „Z 0.0.0” i nie czyta drobnego druku w długich paskach.
- **Odpowiedź na pytanie o obraz** („jaki kolor ma…”, „czy tekst jest czytelny?”) →
  `moondream` (VQA po angielsku); Florence-2 nie przyjmuje dowolnych pytań, tylko zadania z listy.
- **Opis po polsku wprost** → Florence-2 pisze tylko po angielsku; tłumacz `translateLocally -m en-pl-tiny`
  (przepis 18) albo przeredaguj.
- **Rozpoznanie marki, logo, konkretnej osoby, miejsca** → model **zmyśla** nazwy własne (logo Danaco
  opisał jako „Instagram logo”, ikonę Nexusa jako aplikację „napp”) — nie używaj go do identyfikacji,
  tylko do opisu tego, co widać.
- **Dokładne maski (piksel po pikselu)** → `sam3` (ramka z Florence-2 jako podpowiedź), `rembg`,
  `transparent-background`.
- **Dokumenty z układem, tabele** → `docling`.
- **Ocena estetyki, jakości zdjęcia** → `ocena-estetyki`, środowisko `python (ocena)`.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `florence2` = `/danaco/programy/bin/florence2` — nakładka ustawia
  `HF_HUB_OFFLINE=1`, `TRANSFORMERS_VERBOSITY=error`, `PYTHONWARNINGS=ignore` i uruchamia
  `/danaco/programy/obraz/python-obrazy/srodowisko/bin/python /danaco/programy/obraz/florence2/program/florence2.py`.
- Brak `--version`; wersje: transformers 5.17.0, torch 2.14.0+cpu (środowisko `python-obrazy`),
  architektura `Florence2ForConditionalGeneration` (natywna w transformers — bez `trust_remote_code`).
- **Model**: `/danaco/programy/modele/obraz/florence-2-large-hf/` (1,5 GB, `model.safetensors`,
  tylko do odczytu). Inny katalog modelu: zmienna `FLORENCE2_MODEL` (np. wariant base, jeśli
  kiedyś trafi na dysk).
- **Wątki**: `--watki N` albo `FLORENCE2_WATKI` (domyślnie 8).
- **Piaskownica `run_program`** (bez okna, CPU, zapis tylko w katalogu roboczym, HOME w katalogu
  roboczym, sieć przez pośrednika). Wynik weryfikacji z `HOME` i `TMPDIR` w katalogu prób:
  **działa bez żadnych dodatkowych flag**. Model jest ładowany ze ścieżki lokalnej, więc pamięć
  podręczna Hugging Face (`~/.cache/huggingface`) nie jest używana — w `$HOME` nie powstał żaden
  plik (sprawdzone `find` po 21 próbach), także przy uruchomieniu skryptu **bez** `HF_HUB_OFFLINE`
  (przepis 21). Jedyny zapis: pusty `$TMPDIR/torchinductor_<użytkownik>/` (4 KB, PyTorch).
  Wynik idzie na stdout (tekst albo JSON), czas zadania na stderr `[zadanie, X s]`.
- **Zasoby**: RSS **5,0 GB**, ~6 rdzeni (615% CPU) przez kilka sekund — uruchamiaj pojedynczo.

## 3. Zadania (`--zadanie`) i opcje

```
florence2 OBRAZ [--zadanie ZADANIE] [--tekst FRAZA] [--watki N]
```

| `--zadanie` | Token modelu | Wynik (stdout) | Typowy czas zadania |
|---|---|---|---|
| `krotki-opis` | `<CAPTION>` | jedno zdanie | 4 s |
| `opis` | `<DETAILED_CAPTION>` | 2–4 zdania | 6–8 s |
| `dlugi-opis` (**domyślne**) | `<MORE_DETAILED_CAPTION>` | akapit | 8–13 s |
| `od` | `<OD>` | `{"bboxes": [[x1,y1,x2,y2],…], "labels": […]}` | 4–5 s |
| `regiony` | `<DENSE_REGION_CAPTION>` | jak `od`, etykiety opisowe | 4 s |
| `fraza` + `--tekst "…"` | `<CAPTION_TO_PHRASE_GROUNDING>` | jak `od`, etykiety = fragmenty frazy | 4–5 s |
| `ocr` | `<OCR>` | tekst (linie rozdzielone `\n`) | 4 s |
| `ocr-ramki` | `<OCR_WITH_REGION>` | `{"quad_boxes": [[x1,y1,…,x4,y4]], "labels": […]}` | 8 s |

Generacja: `num_beams=3`, `max_new_tokens=1024`, bez losowania — ten sam obraz daje zawsze ten
sam wynik. Współrzędne ramek są w pikselach **oryginalnego** obrazu (skrypt przelicza z 768×768).
`--tekst` ma znaczenie tylko dla `fraza` i musi być **po angielsku**. Czas całkowity polecenia =
~2 s (start + ładowanie 1,5 GB wag z pamięci podręcznej dysku) + czas zadania.

## 4. Skrypty skilla

- `scripts/florence2_wsad.py` — wiele obrazów (pliki/katalogi) × wiele zadań przy **jednym**
  ładowaniu modelu; wynik JSONL `{"plik","zadanie","wynik","s"}`; opcje `--zadania`, `--tekst`,
  `--watki`, `--beams` (1 = szybciej), `--max-tokenow`. Uruchamiaj:
  `HF_HUB_OFFLINE=1 /danaco/programy/obraz/python-obrazy/srodowisko/bin/python SKILL_DIR/scripts/florence2_wsad.py …`
- `scripts/rysuj_ramki.py OBRAZ WYNIK.json PODGLAD.png` — rysuje ramki i etykiety z wyniku
  `od`/`regiony`/`fraza`/`ocr-ramki` (czyta ostatnią linię pliku) — do kontroli wzrokowej.

(`SKILL_DIR` = katalog tego skilla.)

## 5. Przepisy (przetestowane na ns341156)

Próby: `flock … nice -n 19 ionice -c3 timeout 900`, `HOME` i `TMPDIR` w katalogu prób; obrazy
400×267 JPG ~25 KB (zdjęcia przykładowe scikit-image: kawa, kot, rakieta), PNG z tekstem, logo
192×192. Czasy: „całość” = zegar ścienny polecenia, w nawiasie czas zadania ze stderr.

**1. Krótki opis (podpis, nazwa pliku, tag)**
```
florence2 kawa.jpg --zadanie krotki-opis 2>/dev/null
```
Wynik: „a cup of coffee on a saucer with a spoon” — całość 6,2 s (4,2 s). Małe litery, bez kropki.

**2. Szczegółowy opis — szkic alt-tekstu**
```
florence2 kawa.jpg --zadanie opis 2>/dev/null
```
Wynik (9,4 s / 7,5 s): „The image shows a cup of espresso sitting on top of a wooden table, with
a saucer and spoon beside it. The cup is filled with a dark liquid, likely espresso, and the saucer
is a light color. The spoon is silver and has a curved handle.” — alt-tekst skróć do 1–2 zdań.

**3. Bardzo szczegółowy opis (domyślne zadanie) — katalog zdjęć, brief dla grafika**
```
florence2 kawa.jpg 2>/dev/null
```
Wynik (10,4 s / 8,5 s): akapit o kolorze filiżanki (biała z czerwonym uchem), spodku, łyżce,
„rustic and weathered” stole. Uwaga: w opisie z przepisu 2 ten sam spodek był „light color”,
tu „red” — szczegóły kolorów między zadaniami bywają sprzeczne; sprawdzaj na obrazie.

**4. Obiekty z ramkami + podgląd**
```
florence2 kot.jpg --zadanie od 2>/dev/null > od.json
$PY SKILL_DIR/scripts/rysuj_ramki.py kot.jpg od.json kot-od.png
```
(`$PY` = `/danaco/programy/obraz/python-obrazy/srodowisko/bin/python`.) Wynik (5,7 s / 3,7 s):
`{"bboxes": [[0, 0, 357, 264]], "labels": ["cat"]}`; `rysuj_ramki.py` → „1 ramek → kot-od.png”
(155 KB, ramka obejmuje kota — obejrzane).

**5. Ramka dla frazy (grounding) — znajdź element na zdjęciu**
```
florence2 kot.jpg --zadanie fraza --tekst "the cat's eyes" 2>/dev/null
florence2 kawa.jpg --zadanie fraza --tekst "spoon" 2>/dev/null
```
Wynik: kot (7,1 s) — 6 ramek, w tym oczy razem `[117,73,308,147]` i każde oko osobno
`[118,74,186,131]`, `[260,96,306,146]` (plus ramki całego kota z etykietą „the cat”); kawa
(7,4 s) — `{"bboxes": [[215,42,283,218]], "labels": ["spoon"]}`. Etykiety to fragmenty frazy —
filtruj po nich (`jq '[.labels, .bboxes] | transpose | map(select(.[0]=="eyes"))'`).

**6. Pułapka: fraza po polsku**
```
florence2 kot.jpg --zadanie fraza --tekst "oczy kota" 2>/dev/null
```
Wynik (6,1 s): dwie ramki prawie całego obrazu z etykietą „oczy kota” — model nie rozumie
polskiego, zwraca „cokolwiek”. Frazy zawsze po angielsku (`translateLocally -m pl-en-tiny`).

**7. Opisy regionów (gęste)**
```
florence2 rakieta.jpg --zadanie regiony 2>/dev/null
```
Wynik (6,3 s): `{"bboxes": [[193,79,209,254],[43,216,55,266]], "labels": ["rocket","street light"]}`.

**8. Pułapka: `od` pomija główny obiekt**
```
florence2 rakieta.jpg --zadanie od 2>/dev/null
```
Wynik (6,8 s): tylko dwie latarnie („street light”), **bez rakiety**, którą znalazły `regiony`
i opisy. `od` zwraca tylko obiekty, których jest „pewny” w swoim zbiorze klas, i potrafi pominąć
najważniejszy obiekt kadru. Gdy wiesz,
czego szukasz, używaj `fraza`; gdy nie — `regiony`.

**9. OCR napisu na zdjęciu/plakacie**
```
magick rakieta.jpg -fill '#00000080' -draw "rectangle 0,0 400,40" -font DejaVu-Sans-Bold \
  -pointsize 22 -fill white -gravity North -annotate +0+8 "Start misji 2026" plakat.jpg
florence2 plakat.jpg --zadanie ocr 2>/dev/null
```
Wynik (6,0 s / 3,9 s): „Start misji 2026” — dokładnie. Napisy bez polskich znaków czyta dobrze.

**10. Pułapka: polskie znaki w OCR**
```
florence2 baner.png --zadanie ocr 2>/dev/null
```
Wynik (5,9 s): „Wyprzedaz -40%” (oryginał „Wyprzedaż”). `paddleocr` i `tesseract -l pol` czytają „ż” poprawnie.

Pomiar 02.10.2026 — trzy linie polskiego tekstu (13 liter z ogonkami), CER = odsetek błędnych
znaków (`scripts/cer.py WZORZEC.txt WYNIK.txt`):

| Obraz | Florence-2 `ocr` | `tesseract -l pol` |
|---|---|---|
| czysty, 1200×300 | CER 8,8%, ogonki 6/13, 19,5 s | **CER 0,8%, ogonki 13/13, < 1 s** |
| obrócony, perspektywa, szum, rozmycie | CER 10,4%, ogonki 3/13 („Zážótć géšla jázř”) | CER 2,4%, ogonki 13/13 |

Wniosek: polski tekst — nigdy Florence-2. Skan/zrzut dokumentu: `tesseract obraz.png wynik -l pol`
(pakiet systemowy, dane `pol` są), zdjęcia i trudny układ: `paddleocr`/`ocr-vlm`. Florence-2 zostaw
do opisu, wykrywania obiektów i ramek (np. `ocr-ramki` dla położenia linii, a tekst z tesseract).

**11. OCR z ramkami linii (dokument)**
```
florence2 faktura.png --zadanie ocr-ramki 2>/dev/null
```
Wynik (10,4 s / 8,4 s): 4 czworokąty `quad_boxes` + etykiety „Faktura nr FV/2026/09/123”,
„Sprzedawca: Danaco Sp. Z 0.0.0”, „NIP: 123-456-78-90”, „Kwota: 1 234,56 zł”. Ramki poprawne,
tekst gorszy niż `paddleocr` (który dał „Sp. z o.o.”).

**12. Pułapka: drobny tekst w długim pasku — i obejście kaflem**
```
florence2 drobny.png --zadanie ocr 2>/dev/null        # pasek 900×60, druk 11 pt
magick drobny.png -depth 8 -crop 450x60+0+0 +repage -resize 200% \
  -background white -gravity center -extent 900x300 PNG24:kafel.png
florence2 kafel.png --zadanie ocr 2>/dev/null
```
Wynik: pasek — „-” (nic, 3,9 s): procesor skaluje każdy obraz do 768×768 **bez zachowania
proporcji**, pasek 15:1 zostaje ściśnięty w pionie. Kafel (połowa paska, ×2, dopełniony do 3:1):
„Regulamin: zwrot towaru w cięgu 14 dni od doreczenia przesyki, ul. Zrodlan” (7,7 s) — czytelne,
ale bez ogonków. Długie paski i panoramy tnij na kafle o proporcjach bliskich 1:1–3:1.

**13. Pułapka: logo i ikony — zmyślone nazwy własne**
```
florence2 logo-danaco.png --zadanie opis 2>/dev/null
florence2 ikona-nexus.png --zadanie opis 2>/dev/null
```
Wynik: „The image shows the Instagram logo in the center of a dark background…” (logo Danaco);
„…a colorful icon with a white letter 'n'… likely a representation of the app 'napp', which is
available for both Android and iOS devices.” (ikona Nexusa). Kształt i kolory opisane poprawnie,
nazwy marek wymyślone. Z opisu usuń każdą nazwę własną, której nie potwierdza kontekst zadania.

**14. Wątki CPU**
```
florence2 kot.jpg --zadanie dlugi-opis --watki 4 2>&1 >/dev/null | tail -1
florence2 kot.jpg --zadanie dlugi-opis --watki 16 2>&1 >/dev/null | tail -1
```
Wynik: 4 wątki — 12,7 s zadania (całość 14,9 s); 16 wątków — 8,6 s (10,8 s); domyślne 8 —
ok. 8,5 s w innych próbach. Tekst identyczny. 8 to rozsądne maksimum na współdzielonym serwerze.

**15. Wiele obrazów × wiele zadań jednym ładowaniem modelu**
```
HF_HUB_OFFLINE=1 $PY SKILL_DIR/scripts/florence2_wsad.py kawa.jpg kot.jpg rakieta.jpg \
  --zadania krotki-opis opis > opisy.jsonl
```
Wynik (33,7 s za 6 generacji, model 0,6 s): np.
`{"plik": "kot.jpg", "zadanie": "krotki-opis", "wynik": "a close up of a cat with green eyes", "s": 3.9}`.
Oszczędza ~2 s na każdym wywołaniu względem pętli po `florence2`.

**16. Szybszy wsad: `--beams 1`**
```
HF_HUB_OFFLINE=1 $PY SKILL_DIR/scripts/florence2_wsad.py kawa.jpg kot.jpg rakieta.jpg --zadania opis --beams 1
```
Wynik: 17,1 s zamiast ~19 s (opis kota 3,9 s vs 5,5 s), opisy krótsze i nieco inne. Przy okazji:
opis rakiety nocą z `beams 3` zawierał „clear blue sky”, z `beams 1` — „starry sky”; różne
ustawienia mogą ujawnić halucynacje — jeśli dwa warianty się wykluczają, sprawdź obraz.

**17. Duży obraz wejściowy**
```
magick kawa.jpg -resize 1600x kawa-duza.jpg
florence2 kawa-duza.jpg --zadanie krotki-opis 2>/dev/null
```
Wynik: „A cup of coffee on a saucer with a spoon.” w 6,6 s (4,3 s) — tak samo jak dla 400 px.
Nie trzeba zmniejszać zdjęć przed opisem; ramki wracają we współrzędnych dużego obrazu.

**18. Alt-tekst po polsku (łańcuch offline)**
```
florence2 kawa.jpg --zadanie opis 2>/dev/null | translateLocally -m en-pl-tiny
```
Wynik (10,4 s razem): „Obraz pokazuje filiżankę espresso siedzącego na drewnianym stole, z spodkiem
i łyżką obok niego. Kubek jest wypełniony ciemnym płynem, prawdopodobnie espresso, a spodek ma
jasny kolor. łyżka jest srebrna i ma zakrzywiony uchwyt.” — szkic do redakcji (błędy: „siedzącego”,
„z spodkiem”, mała litera; usuń „Obraz pokazuje”). Po redakcji: „Filiżanka espresso na spodku
z łyżeczką, na drewnianym stole.”

**19. Zużycie pamięci**
```
/usr/bin/time -v florence2 kawa.jpg --zadanie krotki-opis
```
Wynik: „Maximum resident set size: 4997284 kB” (5,0 GB), „Percent of CPU: 615%”, 6,9 s.

**20. Weryfikacja piaskownicy**
```
env HOME=$PWD/h TMPDIR=$PWD/h/tmp florence2 kawa.jpg --zadanie krotki-opis; find h
```
Wynik: w `h/` tylko `tmp/torchinductor_admin/` (pusty) — żadnego `.cache/huggingface`.

**21. Bez `HF_HUB_OFFLINE` (skrypt wprost)**
```
env -u HF_HUB_OFFLINE $PY /danaco/programy/obraz/florence2/program/florence2.py kawa.jpg --zadanie krotki-opis
```
Wynik: ten sam opis w 6,9 s, brak prób sieciowych do zapisu — model z lokalnej ścieżki. Mimo to
w skryptach własnych ustawiaj `HF_HUB_OFFLINE=1` (żadnych zapytań do huggingface.co przez pośrednika).

## 6. Jakość, wydajność, limity, pułapki

**Jakość studyjna (alt-teksty, katalogi, opisy dla klienta):**
- Opis modelu to **szkic**: przetłumacz, skróć, usuń zwroty „The image shows”, sprawdź kolory,
  liczby i nazwy własne na obrazie. Alt-tekst WCAG: co jest na obrazie i po co (kontekst strony),
  zwykle ≤ 125 znaków, bez „zdjęcie przedstawia”.
- Nazwy marek, osób, miejsc, modeli produktów z opisu — **usuń**, chyba że potwierdza je brief
  (przepis 13).
- Do ramek używaj `fraza` (konkretne rzeczy) i kontroluj `rysuj_ramki.py` + Read; `od` pomija
  obiekty spoza słownika klas (przepis 8).
- Tekst: napisy krótkie i bez polskich znaków — Florence-2; wszystko inne — `paddleocr`.

**Wydajność (ns341156, CPU, nice 19):** start + ładowanie wag ~2 s (pamięć podręczna dysku ciepła);
zadania: krótki opis / od / ocr / fraza 4–5 s, opis 6–8 s, długi opis 8–13 s, ocr-ramki 8 s.
RSS 5 GB, ~6 rdzeni. Skracanie: wsad (`florence2_wsad.py`, jedno ładowanie), `--beams 1` (~30%
szybciej, inne sformułowania), `krotki-opis` zamiast `dlugi-opis`. Nie zmniejszaj obrazów — nie
przyspiesza (przepis 17). Nie uruchamiaj kilku instancji naraz (5 GB każda).

**Pułapki i naprawy:**
1. **Polskie znaki w OCR** znikają → `paddleocr`.
2. **Frazy po polsku** nie działają → tłumacz na angielski.
3. **Proporcje**: obraz zawsze skalowany do 768×768 bez zachowania proporcji → drobny tekst w długich
   paskach ginie; tnij na kafle ≤ 3:1 (przepis 12).
4. **Halucynacje nazw własnych** (Instagram, „napp”) i sprzeczne szczegóły (kolor spodka, niebo)
   → weryfikacja wzrokowa, porównanie dwóch zadań/ustawień.
5. **`od` pomija obiekty** (nawet główny obiekt kadru) → `regiony` albo `fraza`.
6. **Wynik JSON jest w składni z `ensure_ascii=False`** — parsuj `jq` z ostatniej linii stdout;
   czas zadania jest na stderr (`2>/dev/null`, żeby go nie mieszać).
7. **Duże ramki „całego obrazu”** w `fraza` = model nie znalazł frazy (przepis 6) — odrzucaj
   ramki pokrywające > 90% obrazu.
8. **Pamięć**: 5 GB RSS; w piaskownicy z limitem pamięci < 6 GB proces zostanie zabity.

**Limity**: tylko angielski na wyjściu; brak dowolnych pytań (VQA → `moondream`); brak segmentacji
pikselowej; maksymalnie 1024 tokenów na odpowiedź; tylko obrazy (PDF → `pdftoppm -r 150 -png`).

## 7. Łączenie z innymi programami i sprawdzanie wyniku

- **Alt-teksty dla strony** (SEO, WCAG): `florence2_wsad.py katalog/ --zadania opis` →
  `jq -r .wynik` → `translateLocally -m en-pl-tiny` → redakcja (usuń nazwy własne, skróć) →
  `typograf` → wpis do `alt=""`; kontrola dostępności strony `pa11y`/`axe`.
- **Katalogowanie zdjęć**: `krotki-opis` jako tytuł/tag, `od` jako lista obiektów → `exiftool
  -XMP-dc:Description="…" plik.jpg` (opis w metadanych) albo baza `sqlite-utils insert`.
- **Kadrowanie na produkt**: `fraza --tekst "the bottle"` → ramka → `magick in.jpg -crop
  WxH+X+Y +repage out.jpg` (W = x2−x1, H = y2−y1, dodaj margines 5–10%).
- **Maska obiektu**: ramka z `fraza` → `sam3` (dokładna maska od ramki) → `iopaint` (usunięcie)
  albo `rembg`/`transparent-background` (wycięcie tła).
- **Tekst + opis**: `paddleocr` (dokładny polski tekst) + `florence2 --zadanie opis` (kontekst
  wizualny) — np. opis plakatu z pełną treścią napisów.
- **Pytania szczegółowe o obraz**: `moondream` („Is the text readable?”).
- **Sprawdzanie**: ramki → `rysuj_ramki.py` → Read (podgląd); `jq '.bboxes|length'` (liczba
  obiektów); opis ↔ obraz — porównaj wzrokowo co najmniej kolory i liczby.

## 8. Licencja

- **Model Florence-2 large** (`microsoft/Florence-2-large`, wersja `-hf` natywna dla transformers):
  **MIT** (karta modelu na dysku: `license: mit`). Użycie komercyjne dozwolone, bez klauzuli
  niekomercyjnej; zachowaj informację o licencji przy redystrybucji wag.
- **transformers** — Apache 2.0; **PyTorch** — BSD-3-Clause; skrypt `florence2.py` — narzędzie serwera.
- Wygenerowane opisy nie podlegają ograniczeniom licencyjnym, ale odpowiedzialność za ich
  prawdziwość (nazwy marek, osób) spoczywa na użytkowniku — model zmyśla (przepis 13).
