---
name: ocr-vlm
description: "OCR modelem wizyjno-językowym lokalnie na CPU (llama.cpp, bez sieci): pismo odręczne i odręczne wpisy w formularzach, maszynopis, akta z kilkoma dokumentami na karcie, tabele z cyframi uciętymi na brzegu strony; trzy modele --model szybki (domyślny, sekundy), tabele (drobny druk) i dokladny (tylko wycinki). Używaj zawsze, gdy pada: przeczytaj odręczny wpis, datę lub podpis, OCR zdjęcia dokumentu, formularz wypełniony ręcznie, akta ze skanu, a także gdy tesseract albo paddleocr dają pusty lub błędny wynik. Model potrafi zmyślić płynne zdanie pod znakiem wodnym — pola krytyczne zawsze porównuj z drugim silnikiem. Przeszukiwalny PDF robi ocrmypdf, czysty druk w dużej ilości paddleocr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, modele GGUF z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0422
  program: ocr-vlm
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "llama-mtmd-cli 0.5.0-dev (308883b), nakładka Danaco"
---

# ocr-vlm

`ocr-vlm` to nakładka bash na `llama-mtmd-cli` (llama.cpp w trybie multimodalnym). Model
wizyjno-językowy czyta obraz jak człowiek: składa litery w słowa z kontekstu, dlatego radzi sobie
z pismem odręcznym, na którym `tesseract` daje bełkot. Ma też odwrotne ryzyko — na nieczytelnym
fragmencie potrafi zwrócić płynny, zmyślony tekst zamiast bełkotu.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ocr-vlm [--model szybki|tabele|dokladny] [--polecenie TEKST] [--ramki] [--watki N] [--tokeny N] OBRAZ…` |
| silnik | `kod/llama-cpp/program/src/build/bin/llama-mtmd-cli` 0.5.0-dev (308883b) |
| modele | `modele/dokumenty/ocr-szybki-gguf` (3,1 GB + 448 MB), `ocr-tabele-gguf` (PaddleOCR-VL 1.6, 1,8 GB), `ocr-dokladny-gguf` (Qwen3-VL-8B Q4_K_M, 6,2 GB) |
| wejście i wynik | PNG albo JPG (PDF najpierw `pdftoppm -r 300 -png`); Markdown na stdout, przy kilku obrazach z nagłówkiem `=== plik` |
| czas | `szybki`: 10–45 s na mały obraz przy 4 wątkach i obciążonym serwerze; `dokladny`: około 10 min na całą stronę |

## Wybór modelu i programu

| Materiał | Wybór | Dlaczego |
|---|---|---|
| pismo odręczne, formularz, akta, kilka dokumentów na karcie | `--model szybki` | jedyny na serwerze, który czyta rękopis sensownie |
| tabela, drobny druk, cyfry ucięte na brzegu | `--model tabele` | zachowuje więcej ogonków i odtwarza ucięte znaki |
| trudny wycinek (data, podpis, dopisek) po porażce dwóch powyższych | `--model dokladny` | najdokładniejszy, ale tylko na wycinkach |
| czysty druk w dużej ilości, ramki i pewność w pikselach | `paddleocr` | szybszy, bez ryzyka konfabulacji |
| cały dokument do Markdown z tabelami | `paddleocr pp_structurev3`, `docling` | stabilniejsza struktura |
| przeszukiwalny PDF | `ocrmypdf -l pol` | `ocr-vlm` zwraca tylko tekst |
| PDF z warstwą tekstu | `pdftotext -layout` | OCR niepotrzebny |
| mocno zabrudzona kserokopia, na której VLM się zapętla | `tesseract` po obróbce progu | ostateczność |
| historyczne rękopisy z własnym modelem | `kraken` | uczony na konkretnym piśmie |

## Opcje

- `--model` — zacznij od `szybki`; `dokladny` tylko na wycięty fragment (`magick obraz.png -crop
  SZERxWYS+X+Y +repage wycinek.png`), nigdy na całej zabrudzonej stronie.
- `--polecenie` — zastępuje prompt. Domyślne: `szybki` — `<|grounding|>Convert the document to
  markdown.`, `tabele` — `OCR:`, `dokladny` — polskie polecenie dosłownego przepisania. Na małym
  wycinku `"Free OCR."` jest około dwa razy szybszy. Pewny format tabeli wymuś poleceniem albo
  znormalizuj `pandoc -f html -t gfm`.
- `--watki N` (zmienna `OCR_VLM_WATKI`, domyślnie 16) — na współdzielonym serwerze 4–8. Liczba
  wątków zmienia wynik (inna kolejność sumowania), więc w jednym zadaniu trzymaj jedną wartość.
- `--tokeny N` (domyślnie 4096) — jedyny bezpiecznik długości; zbyt mały ucina wynik z kodem 0
  i może zostawić urwany znacznik `<|ref|>`. Używaj razem z zewnętrznym `timeout`.
- `--ramki` — zostawia znaczniki `<|ref|>…<|det|>[[x1,y1,x2,y2]]`; współrzędne są w siatce modelu,
  nie w pikselach pliku. Ramki w pikselach daje `paddleocr`.

Każdy obraz to osobne uruchomienie `llama-mtmd-cli` z ładowaniem modelu — kilka plików w jednym
poleceniu nie skraca czasu ładowania, tylko porządkuje wynik nagłówkami.

## Przepisy

### Pismo odręczne i druk w jednym wywołaniu

```bash przepis
bash "$SKILL_DIR/scripts/obraz_proba.sh" reka.png reka "Data: 14.04.2015" "Jan Żółkiewski, Łódź"
bash "$SKILL_DIR/scripts/obraz_proba.sh" druk.png druk "Sygnatura: KM 3391/26" "Kwota: 1 250,00 zł"
nice -n 10 ocr-vlm --watki 4 reka.png druk.png
# oczekiwane: === reka.png
# oczekiwane: Data: 14.04.2015
# oczekiwane: ółkiewski, Łódź
# oczekiwane: Sygnatura: KM 3391/26
# oczekiwane: Kwota: 1 250,00 zł
# limit: 900
```

W próbie z 10.10.2026 model odczytał „Zółkiewski” zamiast „Żółkiewski” — wielkie litery z kropką
i ogonkiem w piśmie odręcznym sprawdzaj zawsze ręcznie.

### Limit tokenów ucina wynik bez błędu

```bash przepis
bash "$SKILL_DIR/scripts/obraz_proba.sh" druk.png druk "Sygnatura: KM 3391/26"
nice -n 10 ocr-vlm --watki 4 --tokeny 8 druk.png; echo "kod=$?"
# oczekiwane: <|ref|>
# oczekiwane: kod=0
# limit: 600
```

### Kontrola liczb drugim silnikiem i wykrycie zapętlenia

```bash przepis
printf 'Sygnatura KM 3391/26, kwota 1250,00\n' > ocr-vlm.txt
printf 'Sygnatura KM 3341/26, kwota 1250,00\n' > tesseract.txt
python3 "$SKILL_DIR/scripts/sprawdz-liczby.py" ocr-vlm.txt tesseract.txt || echo "kod=$?"
for i in $(seq 1 30); do echo "to samo zdanie w kółko"; done | python3 "$SKILL_DIR/scripts/wykryj-petle.py" || echo "petla kod=$?"
# oczekiwane: tylko w ocr-vlm.txt: ['3391']
# oczekiwane: tylko w tesseract.txt: ['3341']
# oczekiwane: kod=1
# oczekiwane: PODEJRZENIE ZAPETLENIA: 1/30
# oczekiwane: petla kod=1
```

W prawdziwej pracy drugi plik pochodzi z `tesseract obraz.png - -l pol` albo `paddleocr`. Skrypt
zgłasza rozbieżność, nie rozstrzyga, który silnik ma rację — sprawdź oryginał albo sumę kontrolną
(NIP, REGON, PESEL; usługi `biala-lista-vat`, `gus-regon`).

### Pełny łańcuch dla PDF i stron obróconych

```bash przepis-bez-uruchomienia
# powód: kilka minut na stronę przy obciążonym serwerze; łańcuch sprawdzony 28.09.2026 (references/pomiary-i-scenariusze.md)
bash "$SKILL_DIR/scripts/przetworz-strone.sh" --model szybki --tokeny 2000 akta.pdf wyniki/
```

Skrypt rozbija PDF na strony 300 dpi, wykrywa i poprawia obrót (`tesseract --psm 0`, `magick
-rotate`), odczytuje stronę `ocr-vlm` i `tesseract`, a potem uruchamia `wykryj-petle.py`
i `sprawdz-liczby.py`. W `wyniki/` zostają `NN.png`, `NN.ocr-vlm.txt`, `NN.tesseract.txt`
i `NN.uwagi.txt` (pusty = brak zastrzeżeń).

## Najważniejsze ryzyko: konfabulacja

Pod ukośnym znakiem wodnym model `szybki` zwrócił zdanie „są to jedynie położenia, po których można
było się”, którego nie ma w źródle w żadnej postaci — powtarzalnie przy tych samych ustawieniach.
`scripts/ocen-slowa.py` ocenił je na 100% poprawnych słów, bo składa się z prawdziwych słów.
Dlatego:

1. Pola krytyczne (daty, kwoty, sygnatury, numery identyfikacyjne, nazwiska) porównuj z drugim
   silnikiem; sama rozbieżność wymaga sprawdzenia z oryginałem.
2. Szczególnie podejrzane są wiersze stykające się ze znakiem wodnym, pieczęcią albo zagięciem.
3. Zdanie niepasujące tematycznie do sąsiednich traktuj jako sygnał ostrzegawczy.
4. Ocena słownikowa (`ocen-slowa.py`, `hunspell`) wyłapuje bełkot, nie zmyślenie ani zgubione
   ogonki.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| płynne zdanie, którego nie ma w źródle | konfabulacja pod zasłoną | drugi silnik, oryginał |
| ogonki zgubione (ą→a, Ż→Z) | szum, niski kontrast, model `szybki` | `--model tabele`, ręczna kontrola nazw |
| inny odczyt przy kolejnym uruchomieniu | zmieniona liczba wątków | jedna wartość `--watki` w zadaniu |
| tabela raz w HTML, raz w Markdown | niestabilny format modelu `szybki` | `--polecenie` albo `pandoc -f html -t gfm` |
| ten sam wiersz w kółko | zapętlenie, zwykle `dokladny` na brudnej stronie | `wykryj-petle.py`, mniejszy wycinek, inny model |
| urwany znacznik `<|ref|>` | za mały `--tokeny` | większy limit albo `--ramki` |
| „podaj obraz (PNG/JPG)”, kod 2 | PDF na wejściu | `pdftoppm -r 300 -png` |
| minuty na stronę | `dokladny` na całej stronie, obciążony serwer | wycinki, `szybki`, `--watki 4–8` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/pomiary-i-scenariusze.md` | przy wyborze modelu do materiału, planowaniu czasu i uzasadnianiu weryfikacji: pomiary trzech modeli, zabrudzone kopie, znak wodny, wątki |
| `scripts/przetworz-strone.sh` | pełny łańcuch dla PDF albo obrazu: strony, obrót, dwa silniki, kontrole |
| `scripts/sprawdz-liczby.py` | porównanie ciągów cyfr z dwóch odczytów tej samej strony (kod 1 przy rozbieżności) |
| `scripts/wykryj-petle.py` | kontrola, czy wynik nie jest zapętlony (udział unikalnych wierszy) |
| `scripts/ocen-slowa.py` | szybki filtr na bełkot według `hunspell pl_PL` — nie dowód poprawności |
| `scripts/obraz_proba.sh` | obraz z drukiem albo pismem odręcznym (krój Caveat) do próby ustawień |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocr-vlm` · danaco-id-0422 · plik `SKILL.md`
